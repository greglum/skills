"""Isolated read-only git subprocess, checkout status, and worktree helpers."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
import stat
import subprocess

from gather_gh import sanitize_line

NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)
DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | NOFOLLOW
FILE_FLAGS = os.O_RDONLY | NOFOLLOW | getattr(os, "O_NONBLOCK", 0)

GIT_KEEP_ENV = frozenset({"GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM", "GIT_CONFIG_NOSYSTEM"})
CONFLICT_XY = frozenset({"DD", "AU", "UD", "UA", "DU", "AA", "UU"})
OP_MARKERS = (
    ("rebase", ("rebase-merge", "rebase-apply", "REBASE_HEAD")),
    ("merge", ("MERGE_HEAD",)),
    ("cherry-pick", ("CHERRY_PICK_HEAD",)),
    ("revert", ("REVERT_HEAD",)),
    ("bisect", ("BISECT_LOG",)),
)


class CliError(Exception):
    """CLI input error mapped to exit code 2."""


def _git_env() -> dict[str, str]:
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith("GIT_") or k in GIT_KEEP_ENV
    }
    env["GIT_OPTIONAL_LOCKS"] = "0"
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GIT_NO_LAZY_FETCH"] = "1"
    env["GIT_ALLOW_PROTOCOL"] = ""
    env["GIT_NO_REPLACE_OBJECTS"] = "1"
    return env


def git_exec(
    repo: Path,
    args: list[str],
    timeout: int = 15,
    extra_config: tuple[str, ...] | list[str] = (),
) -> subprocess.CompletedProcess:
    """Run an isolated read-only git command against repo."""
    cmd = [
        "git",
        "--no-pager",
        "--no-replace-objects",
        "--no-optional-locks",
        "-c",
        "core.fsmonitor=false",
        "-c",
        f"core.hooksPath={os.devnull}",
        "-c",
        f"core.attributesFile={os.devnull}",
        "-c",
        "log.showSignature=false",
        "-c",
        "diff.submodule=short",
        *extra_config,
        "-C",
        str(repo),
        *args,
    ]
    try:
        return subprocess.run(
            cmd,
            env=_git_env(),
            capture_output=True,
            shell=False,
            check=False,
            timeout=timeout,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise CliError(f"git command failed: {exc}") from exc


def git_text(
    repo: Path,
    args: list[str],
    timeout: int = 15,
    extra_config: tuple[str, ...] | list[str] = (),
) -> tuple[int, str]:
    """Run git_exec and decode stdout safely as UTF-8."""
    proc = git_exec(repo, args, timeout=timeout, extra_config=extra_config)
    return proc.returncode, proc.stdout.decode("utf-8", "replace")


def filter_disable_args(checkout: Path) -> list[str]:
    """Return -c flags neutralizing any configured clean/process/smudge filters."""
    proc = git_exec(checkout, ["config", "--includes", "--null", "--list"])
    if proc.returncode != 0:
        raise CliError("failed to inspect git filter config")
    args: list[str] = []
    seen: set[tuple[str, str]] = set()
    for rec in proc.stdout.split(b"\x00"):
        key = rec.split(b"\n", 1)[0].decode("utf-8", "surrogateescape")
        if "." not in key:
            continue
        sec, rest = key.split(".", 1)
        if "." not in rest:
            continue
        subsec, var = rest.rsplit(".", 1)
        var_low = var.lower()
        if sec.lower() != "filter" or var_low not in ("clean", "process", "smudge"):
            continue
        if "=" in key or "\n" in key:
            raise CliError(f"unsupported git filter key: {sanitize_line(key, 80)}")
        for suffix, val in ((var_low, ""), ("required", "false")):
            if (subsec, suffix) not in seen:
                seen.add((subsec, suffix))
                args.extend(["-c", f"filter.{subsec}.{suffix}={val}"])
    return args


def strip_git_eol(raw: bytes) -> bytes:
    """Strip only Git's single terminating newline, preserving trailing carriage returns."""
    return raw[:-1] if raw.endswith(b"\n") else raw


def detect_active_op(checkout: Path) -> str:
    """Return active merge, rebase, cherry-pick, revert, bisect, or none."""
    proc = git_exec(checkout, ["rev-parse", "--git-dir"])
    if proc.returncode != 0:
        return "none"
    raw_dir = strip_git_eol(proc.stdout)
    if not raw_dir:
        return "none"
    git_dir = Path(os.fsdecode(raw_dir))
    if not git_dir.is_absolute():
        git_dir = checkout / git_dir
    for op_name, markers in OP_MARKERS:
        if any((git_dir / marker).exists() for marker in markers):
            return op_name
    return "none"


def _is_dreams_relpath(rel_path: str) -> bool:
    norm = rel_path.rstrip("/")
    return norm == ".dreams" or norm.startswith(".dreams/")


def _hash_untracked_path(checkout: Path, rel_path: str) -> bytes:
    """Safely digest up to 64 KiB of a regular non-symlink untracked file."""
    parts = rel_path.rstrip("/").split("/")
    if not parts or any(p in ("", ".", "..") for p in parts):
        return b"skip"
    dfd = ffd = -1
    try:
        try:
            dfd = os.open(checkout, DIR_FLAGS)
            if not stat.S_ISDIR(os.fstat(dfd).st_mode):
                return b"skip"
            for part in parts[:-1]:
                nxt = os.open(part, DIR_FLAGS, dir_fd=dfd)
                os.close(dfd)
                dfd = nxt
                if not stat.S_ISDIR(os.fstat(dfd).st_mode):
                    return b"skip"
            ffd = os.open(parts[-1], FILE_FLAGS, dir_fd=dfd)
            st = os.fstat(ffd)
            if not stat.S_ISREG(st.st_mode):
                return b"skip"
            hasher = hashlib.sha256()
            remaining = 65536
            while remaining > 0:
                chunk = os.read(ffd, min(16384, remaining))
                if not chunk:
                    break
                hasher.update(chunk)
                remaining -= len(chunk)
            return hasher.digest() + str(st.st_size).encode("ascii")
        except OSError:
            return b"skip"
    finally:
        if ffd >= 0:
            os.close(ffd)
        if dfd >= 0:
            os.close(dfd)


def working_tree_status(checkout: Path, filter_args: list[str] | None = None) -> dict:
    """Summarize unmerged, staged, unstaged, and untracked paths excluding .dreams/."""
    filters = filter_disable_args(checkout) if filter_args is None else filter_args
    proc = git_exec(
        checkout,
        [
            "status",
            "--ignore-submodules=dirty",
            "--porcelain=v1",
            "-z",
            "--untracked-files=all",
        ],
        extra_config=filters,
    )
    if proc.returncode != 0:
        return {
            "ok": False,
            "error": "git-status-failed",
            "status_hash": "err",
            "unmerged": {"total": 0, "paths": []},
            "staged": {"total": 0, "paths": []},
            "unstaged": {"total": 0, "paths": []},
            "untracked": {"total": 0, "paths": []},
        }

    unmerged: list[str] = []
    staged: list[str] = []
    unstaged: list[str] = []
    untracked: list[str] = []
    status_hasher = hashlib.sha256()
    untracked_hashed = 0
    records = proc.stdout.split(b"\x00")
    idx = 0
    while idx < len(records):
        rec = records[idx]
        idx += 1
        if not rec:
            continue
        text = rec.decode("utf-8", "surrogateescape")
        if len(text) < 4:
            continue
        xy, path = text[:2], text[3:]
        src_path = None
        if xy[0] in ("R", "C") or xy[1] in ("R", "C"):
            if idx < len(records):
                src_path = records[idx].decode("utf-8", "surrogateescape")
                idx += 1
        if _is_dreams_relpath(path):
            if xy[0] == "R" and src_path and not _is_dreams_relpath(src_path):
                staged.append(sanitize_line(src_path, 120))
                status_hasher.update(
                    xy.encode("utf-8", "surrogateescape")
                    + b"\x00"
                    + src_path.encode("utf-8", "surrogateescape")
                    + b"\x01"
                )
            continue
        status_hasher.update(xy.encode("utf-8", "surrogateescape"))
        status_hasher.update(b"\x00")
        status_hasher.update(path.encode("utf-8", "surrogateescape"))
        if src_path is not None:
            status_hasher.update(b"\x00")
            status_hasher.update(src_path.encode("utf-8", "surrogateescape"))
        if xy == "??" and untracked_hashed < 25:
            untracked_hashed += 1
            status_hasher.update(b"\x00")
            status_hasher.update(_hash_untracked_path(checkout, path))
        status_hasher.update(b"\x01")
        clean = sanitize_line(path, 120)
        if xy in CONFLICT_XY:
            unmerged.append(clean)
        elif xy == "??":
            untracked.append(clean)
        else:
            if xy[0] not in (" ", "?"):
                staged.append(clean)
            if xy[1] not in (" ", "?"):
                unstaged.append(clean)

    def pack(items: list[str]) -> dict:
        return {"total": len(items), "paths": items[:25]}

    return {
        "ok": True,
        "error": None,
        "status_hash": status_hasher.hexdigest()[:16],
        "unmerged": pack(sorted(set(unmerged))),
        "staged": pack(staged),
        "unstaged": pack(unstaged),
        "untracked": pack(untracked),
    }


def working_tree_diff_hash(
    root: Path,
    has_head: bool,
    filter_args: list[str] | None = None,
) -> str:
    """Hash raw tracked working-tree and staged index diffs without modifying index."""
    if not has_head:
        return ""
    filters = filter_disable_args(root) if filter_args is None else filter_args
    proc_wt = git_exec(
        root,
        [
            "diff-index",
            "-p",
            "--ignore-submodules=dirty",
            "--no-ext-diff",
            "--no-textconv",
            "--no-color",
            "HEAD",
            "--",
        ],
        extra_config=filters,
    )
    if proc_wt.returncode != 0:
        return "err"
    proc_idx = git_exec(
        root,
        [
            "diff-index",
            "--cached",
            "-p",
            "--ignore-submodules=dirty",
            "--no-ext-diff",
            "--no-textconv",
            "--no-color",
            "HEAD",
            "--",
        ],
        extra_config=filters,
    )
    if proc_idx.returncode != 0:
        return "err"
    payload = b"wt:" + proc_wt.stdout + b"\x00idx:" + proc_idx.stdout
    return hashlib.sha256(payload).hexdigest()[:16]


def checkout_ref_summary(checkout: Path) -> dict:
    """Return branch, short HEAD SHA, upstream, and ahead/behind counts."""
    rc_head, _ = git_text(checkout, ["rev-parse", "--verify", "HEAD"])
    has_head = rc_head == 0
    head_sha = "unborn"
    if has_head:
        rc_sha, sha_out = git_text(checkout, ["rev-parse", "--short", "HEAD"])
        if rc_sha == 0:
            head_sha = sha_out.strip() or "unborn"

    rc_br, br_out = git_text(checkout, ["symbolic-ref", "--short", "HEAD"])
    if rc_br == 0:
        branch, detached = br_out.strip(), False
    else:
        detached = has_head
        branch = "HEAD (detached)" if has_head else "unborn"

    upstream, ahead, behind = None, 0, 0
    if not detached and has_head:
        rc_up, up_out = git_text(
            checkout, ["rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}"]
        )
        if rc_up == 0 and up_out.strip():
            upstream = up_out.strip()
            rc_ab, ab_out = git_text(
                checkout, ["rev-list", "--left-right", "--count", "@{u}...HEAD"]
            )
            if rc_ab == 0:
                parts = ab_out.strip().split()
                if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
                    behind, ahead = int(parts[0]), int(parts[1])

    return {
        "has_head": has_head,
        "head": head_sha,
        "branch": sanitize_line(branch, 100),
        "detached": detached,
        "upstream": sanitize_line(upstream, 100) if upstream else None,
        "ahead": ahead,
        "behind": behind,
    }


def detect_default_branch(root: Path) -> str:
    """Resolve repository default branch from origin/HEAD or common branch names."""
    rc, out = git_text(root, ["symbolic-ref", "--short", "refs/remotes/origin/HEAD"])
    if rc == 0 and out.strip():
        return out.strip().removeprefix("origin/")
    for candidate in ("main", "master"):
        rc_ref, _ = git_text(root, ["show-ref", "--verify", "--quiet", f"refs/heads/{candidate}"])
        if rc_ref == 0:
            return candidate
    return "main"


def collect_stashes(root: Path) -> dict:
    """Summarize git stash entries without expanding diffs."""
    rc, out = git_text(root, ["stash", "list", "--format=%gd%x09%cr%x09%gs"])
    if rc != 0 or not out.strip():
        return {"total": 0, "items": []}
    lines = [ln for ln in out.split("\n") if ln.strip()]
    items = []
    for ln in lines[:10]:
        parts = ln.split("\t", 2)
        if len(parts) == 3:
            items.append(
                {
                    "ref": sanitize_line(parts[0], 30),
                    "age": sanitize_line(parts[1], 40),
                    "subject": sanitize_line(parts[2], 120),
                }
            )
        else:
            items.append({"ref": "stash", "age": "", "subject": sanitize_line(ln, 120)})
    return {"total": len(lines), "items": items}


def _parse_worktree_stanzas(raw: bytes) -> list[dict]:
    stanzas: list[dict] = []
    current: dict = {}
    for rec in raw.split(b"\x00"):
        if not rec:
            if current:
                stanzas.append(current)
                current = {}
            continue
        line = os.fsdecode(rec)
        if line.startswith("worktree "):
            current["path"] = line[len("worktree ") :]
        elif line.startswith("HEAD "):
            current["head"] = line[5:].strip()[:12]
        elif line.startswith("branch "):
            current["branch"] = line[7:].strip().removeprefix("refs/heads/")
        elif line == "detached":
            current["detached"] = True
        elif line == "bare":
            current["bare"] = True
        elif line == "prunable" or line.startswith("prunable "):
            current["prunable"] = True
        elif line == "locked" or line.startswith("locked "):
            current["locked"] = True
    if current:
        stanzas.append(current)
    return stanzas


def inspect_worktrees(
    root: Path | None,
    primary_summary: dict | None,
    primary_status: dict | None,
    primary_op: str | None,
    repo_handle: Path | None = None,
    primary_diff_hash: str | None = None,
) -> list[dict]:
    """Inspect all git worktrees via NUL-delimited porcelain output."""
    query_repo = repo_handle if repo_handle is not None else root
    if query_repo is None:
        return []
    proc = git_exec(query_repo, ["worktree", "list", "--porcelain", "-z"])
    if proc.returncode != 0 or not proc.stdout.strip():
        return []

    results: list[dict] = []
    for entry in _parse_worktree_stanzas(proc.stdout):
        wt_raw = entry.get("path", "")
        wt_path = Path(wt_raw)
        is_bare = bool(entry.get("bare"))
        is_prunable = bool(entry.get("prunable"))
        is_locked = bool(entry.get("locked"))
        skip_reason = None
        if is_bare:
            skip_reason = "bare"
        elif is_prunable:
            skip_reason = "prunable"
        elif wt_path.is_symlink():
            skip_reason = "symlink"
        elif not wt_path.is_dir():
            skip_reason = "missing"

        if skip_reason is not None:
            branch_label = entry.get("branch") or ("detached" if entry.get("detached") else "")
            results.append(
                {
                    "path": sanitize_line(wt_raw, 140),
                    "branch": sanitize_line(str(branch_label), 80),
                    "head": sanitize_line(str(entry.get("head") or ""), 12)[:8],
                    "is_current": False,
                    "locked": is_locked,
                    "skipped": True,
                    "skip_reason": skip_reason,
                }
            )
            continue

        resolved_wt = wt_path.resolve()
        is_current = root is not None and resolved_wt == root
        try:
            if is_current and primary_summary is not None and primary_status is not None and primary_op is not None:
                ref_info, status, active_op = primary_summary, primary_status, primary_op
                wt_diff_hash = (
                    primary_diff_hash
                    if primary_diff_hash is not None
                    else working_tree_diff_hash(resolved_wt, ref_info["has_head"])
                )
            else:
                wt_filters = filter_disable_args(resolved_wt)
                ref_info = checkout_ref_summary(resolved_wt)
                status = working_tree_status(resolved_wt, wt_filters)
                active_op = detect_active_op(resolved_wt)
                wt_diff_hash = working_tree_diff_hash(resolved_wt, ref_info["has_head"], wt_filters)
        except CliError:
            branch_label = entry.get("branch") or ("detached" if entry.get("detached") else "")
            results.append(
                {
                    "path": sanitize_line(str(resolved_wt), 140),
                    "branch": sanitize_line(str(branch_label), 80),
                    "head": sanitize_line(str(entry.get("head") or ""), 12)[:8],
                    "is_current": is_current,
                    "locked": is_locked,
                    "skipped": True,
                    "skip_reason": "error",
                }
            )
            continue

        dirty_count = (
            status["staged"]["total"]
            + status["unstaged"]["total"]
            + status["untracked"]["total"]
        )
        results.append(
            {
                "path": sanitize_line(str(resolved_wt), 140),
                "branch": ref_info["branch"],
                "head": ref_info["head"],
                "detached": ref_info["detached"],
                "upstream": ref_info["upstream"],
                "ahead": ref_info["ahead"],
                "behind": ref_info["behind"],
                "is_current": is_current,
                "locked": is_locked,
                "skipped": False,
                "skip_reason": None,
                "status_ok": status["ok"],
                "status_hash": status.get("status_hash", ""),
                "diff_hash": wt_diff_hash,
                "active_op": active_op,
                "unmerged_count": status["unmerged"]["total"],
                "dirty_count": dirty_count,
                "staged_count": status["staged"]["total"],
                "unstaged_count": status["unstaged"]["total"],
                "untracked_count": status["untracked"]["total"],
                "no_upstream": bool(ref_info["detached"] or ref_info["upstream"] is None),
            }
        )
    return results
