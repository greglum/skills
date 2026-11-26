"""Git and GitHub CLI workspace-state inspection helpers for preflight housekeeping."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
from typing import Any


def run_git(repo: Path, *args: str, timeout: int = 15) -> tuple[int, bytes, str]:
    """Run read-only git with optional locks disabled and timeout/OSError handling."""
    try:
        proc = subprocess.run(
            ["git", "--no-optional-locks", "-c", "core.quotePath=false", "-C", str(repo), *args],
            capture_output=True,
            timeout=timeout,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return -1, b"", str(exc)
    return proc.returncode, proc.stdout, proc.stderr.decode("utf-8", errors="replace").strip()


def run_git_text(repo: Path, *args: str, timeout: int = 15) -> tuple[int, str, str]:
    """Run git and return decoded UTF-8 stdout."""
    rc, out, err = run_git(repo, *args, timeout=timeout)
    return rc, out.decode("utf-8", errors="replace").strip(), err


def resolve_git_path(base: Path, raw_path: str) -> Path:
    """Resolve a git-reported path against base when relative."""
    candidate = Path(raw_path)
    return candidate.resolve() if candidate.is_absolute() else (base / candidate).resolve()


def resolve_default_branch(repo: Path) -> tuple[str | None, str | None]:
    """Return (default_branch_name, default_base_sha) if detectable."""
    rc, sym, _ = run_git_text(repo, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    branch = sym.removeprefix("origin/") if rc == 0 and sym.startswith("origin/") else None
    candidates = ([branch] if branch else []) + [n for n in ("main", "master") if n != branch]
    for name in candidates:
        for ref in (f"refs/remotes/origin/{name}", f"refs/heads/{name}"):
            rc_rev, sha, _ = run_git_text(repo, "rev-parse", "--verify", "--quiet", ref)
            if rc_rev == 0 and sha:
                return name, sha
    return branch, None


def collect_dirty_paths(repo: Path) -> tuple[list[str], str | None]:
    """Parse git status --porcelain=v1 -z into unique dirty paths and an optional error."""
    rc, raw, err = run_git(repo, "status", "--porcelain=v1", "-z", "--untracked-files=all")
    if rc != 0:
        return [], err or f"git status failed with exit {rc}"
    tokens = [chunk.decode("utf-8", errors="surrogateescape") for chunk in raw.split(b"\0")]
    paths: set[str] = set()
    idx = 0
    while idx < len(tokens):
        entry = tokens[idx]
        idx += 1
        if len(entry) < 4:
            continue
        if entry[3:]:
            paths.add(entry[3:])
        if ("R" in entry[:2] or "C" in entry[:2]) and idx < len(tokens):
            if tokens[idx]:
                paths.add(tokens[idx])
            idx += 1
    return sorted(paths), None


def detect_active_git_ops(git_dir: Path) -> list[str]:
    """Return active Git operation markers or lockfiles in git_dir."""
    markers = ("MERGE_HEAD", "REBASE_HEAD", "rebase-merge", "rebase-apply", "CHERRY_PICK_HEAD", "REVERT_HEAD", "BISECT_LOG", "index.lock")
    return [name for name in markers if (git_dir / name).exists()]


def parse_worktree_stanzas(raw: str) -> list[dict[str, Any]]:
    """Parse git worktree list --porcelain output."""
    stanzas: list[dict[str, Any]] = []
    current: dict[str, Any] = {}
    for line in raw.splitlines():
        if not line.strip():
            if current:
                stanzas.append(current)
                current = {}
            continue
        key, _, value = line.partition(" ")
        if key == "worktree":
            current["path"] = value
        elif key == "HEAD":
            current["head_sha"] = value
        elif key == "branch":
            current["branch"] = value.removeprefix("refs/heads/")
        elif key in ("bare", "detached", "locked", "prunable"):
            current[key] = True
    if current:
        stanzas.append(current)
    return stanzas


def sibling_branch_paths(wt_path: Path, default_base: str) -> tuple[list[str], bool, str | None]:
    """Return (paths, is_orphan, error) changed on a sibling worktree relative to default_base."""
    rc_mb, _, err_mb = run_git_text(wt_path, "merge-base", default_base, "HEAD")
    if rc_mb == 0:
        rc_diff, raw, err_diff = run_git(wt_path, "diff", "--name-only", "--no-renames", "-z", f"{default_base}...HEAD")
        if rc_diff != 0:
            return [], False, err_diff or f"git diff exited {rc_diff}"
        return sorted({p.decode("utf-8", errors="surrogateescape") for p in raw.split(b"\0") if p}), False, None
    if rc_mb == 1:
        rc_ls, raw_ls, err_ls = run_git(wt_path, "ls-files", "-z")
        if rc_ls != 0:
            return [], True, err_ls or f"git ls-files exited {rc_ls}"
        return sorted({p.decode("utf-8", errors="surrogateescape") for p in raw_ls.split(b"\0") if p}), True, None
    return [], False, err_mb or f"git merge-base exited {rc_mb}"


def inspect_worktrees(repo: Path, default_base: str | None) -> tuple[list[dict[str, Any]], set[str], list[str]]:
    """Inspect current and sibling worktrees, returning (records, occupied_paths, errors)."""
    rc, raw_bytes, err = run_git(repo, "worktree", "list", "--porcelain")
    if rc != 0:
        return [], set(), [f"git worktree list failed: {err or rc}"]
    repo_resolved = repo.resolve()
    occupied: set[str] = set()
    records: list[dict[str, Any]] = []
    errors: list[str] = []
    for entry in parse_worktree_stanzas(raw_bytes.decode("utf-8", errors="replace")):
        wt_path = Path(entry.get("path", ""))
        bare = bool(entry.get("bare"))
        missing = not wt_path.is_dir()
        is_current = not missing and wt_path.resolve() == repo_resolved
        dirty: list[str] = []
        committed_ahead: list[str] = []
        orphan = False
        if not bare and not missing:
            dirty, dirty_err = collect_dirty_paths(wt_path)
            if dirty_err:
                errors.append(f"Worktree status failed ({wt_path}): {dirty_err}")
            if not is_current and default_base and entry.get("head_sha"):
                committed_ahead, orphan, diff_err = sibling_branch_paths(wt_path, default_base)
                if diff_err:
                    errors.append(f"Worktree diff failed ({wt_path}): {diff_err}")
        wt_occupied = sorted(set(dirty) | set(committed_ahead))
        if not is_current:
            occupied.update(wt_occupied)
        records.append({
            "path": str(wt_path),
            "branch": entry.get("branch"),
            "head_sha": entry.get("head_sha"),
            "bare": bare,
            "detached": bool(entry.get("detached")),
            "locked": bool(entry.get("locked")),
            "prunable": bool(entry.get("prunable")),
            "missing": missing,
            "is_current": is_current,
            "orphan": orphan,
            "dirty_count": len(dirty),
            "occupied_paths": wt_occupied,
        })
    return records, occupied, errors


def inspect_open_prs(repo: Path, with_gh: bool) -> dict[str, Any]:
    """Optionally query open PR file sets via GitHub CLI without failing when unavailable."""
    if not with_gh:
        return {"status": "SKIPPED", "prs": []}
    try:
        proc = subprocess.run(
            ["gh", "pr", "list", "--state", "open", "--limit", "100", "--json", "number,title,headRefName,baseRefName,isDraft,files"],
            cwd=str(repo),
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"status": "UNAVAILABLE", "reason": str(exc), "prs": []}
    if proc.returncode != 0:
        return {"status": "UNAVAILABLE", "reason": proc.stderr.strip() or f"gh exited {proc.returncode}", "prs": []}
    try:
        items = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        return {"status": "UNAVAILABLE", "reason": f"invalid gh JSON: {exc}", "prs": []}
    if not isinstance(items, list):
        return {"status": "UNAVAILABLE", "reason": f"expected PR list from gh, got {type(items).__name__}", "prs": []}

    prs = [
        {
            "number": item.get("number"),
            "title": item.get("title"),
            "head": item.get("headRefName"),
            "base": item.get("baseRefName"),
            "draft": bool(item.get("isDraft")),
            "files": sorted({f["path"] for f in (item.get("files") or []) if isinstance(f, dict) and isinstance(f.get("path"), str)}),
        }
        for item in items
        if isinstance(item, dict)
    ]
    return {"status": "OK", "prs": prs}
