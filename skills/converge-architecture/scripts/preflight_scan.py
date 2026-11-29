#!/usr/bin/env python3
"""Read-only repository preflight scanner for converge-architecture."""

from __future__ import annotations

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Any

if sys.version_info < (3, 10):
    sys.exit(f"Python 3.10 or later is required; this python3 is {sys.version.split()[0]}.")

CONTROL_FILES = (
    "AGENTS.md",
    "CLAUDE.md",
    "REVIEW.md",
    "ARCHITECTURE.md",
    "CONTRIBUTING.md",
    "docs/adr",
    "docs/architecture.md",
    ".github/PULL_REQUEST_TEMPLATE.md",
)

TOOLING_PATHS = (
    "package.json",
    "tsconfig.json",
    ".dependency-cruiser.js",
    ".dependency-cruiser.cjs",
    ".dependency-cruiser.json",
    "eslint.config.js",
    "eslint.config.mjs",
    "eslint.config.ts",
    ".eslintrc.json",
    ".eslintrc.js",
    "biome.json",
    "pyproject.toml",
    "ruff.toml",
    ".importlinter",
    "sgconfig.yml",
    "Cargo.toml",
    "go.mod",
    ".golangci.yml",
    "pom.xml",
    "build.gradle",
    "build.gradle.kts",
    "Makefile",
    ".github/workflows",
    "lefthook.yml",
    ".pre-commit-config.yaml",
)

SKIP_LOCKFILES = {
    "package-lock.json",
    "uv.lock",
    "Cargo.lock",
    "pnpm-lock.yaml",
    "yarn.lock",
    "poetry.lock",
    "Gemfile.lock",
}

SKIP_BINARY_EXTS = {
    ".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico", ".woff", ".woff2", ".ttf",
    ".pdf", ".zip", ".gz", ".tar", ".mp4", ".webm", ".wav", ".mp3", ".bin",
    ".onnx", ".sqlite", ".wasm", ".parquet", ".so", ".dylib", ".mov", ".safetensors",
}

GIT_BLOCKER_ENTRIES = (
    ("MERGE_HEAD", "active git merge (MERGE_HEAD)"),
    ("REBASE_HEAD", "active git rebase (REBASE_HEAD)"),
    ("rebase-merge", "active git rebase directory (rebase-merge)"),
    ("rebase-apply", "active git rebase/am directory (rebase-apply)"),
    ("CHERRY_PICK_HEAD", "active git cherry-pick (CHERRY_PICK_HEAD)"),
    ("REVERT_HEAD", "active git revert (REVERT_HEAD)"),
    ("BISECT_LOG", "active git bisect (BISECT_LOG)"),
    ("index.lock", "stale or active git index.lock"),
)


def run_git_bytes(repo: Path, *args: str, timeout: int = 20) -> tuple[int, bytes, str]:
    """Run a git subcommand with isolated prompt settings and explicit timeout."""
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    env.setdefault("LC_ALL", "C")
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo), *args],
            capture_output=True,
            timeout=timeout,
            env=env,
        )
        return proc.returncode, proc.stdout, proc.stderr.decode("utf-8", "replace").strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 1, b"", str(exc)


def run_git_text(repo: Path, *args: str, timeout: int = 20) -> tuple[int, str, str]:
    """Run a git subcommand and decode stdout as UTF-8."""
    rc, out, err = run_git_bytes(repo, *args, timeout=timeout)
    return rc, out.decode("utf-8", "replace").strip(), err


def resolve_git_path(repo: Path, rel: str) -> Path | None:
    """Resolve a git metadata path relative to repo."""
    rc, out, _ = run_git_text(repo, "rev-parse", "--git-path", rel)
    if rc != 0 or not out:
        return None
    p = Path(out)
    return p if p.is_absolute() else (repo / p).resolve()


def parse_porcelain_z(raw: bytes) -> list[str]:
    """Extract repo-relative paths from git status --porcelain=v1 -z output."""
    tokens = raw.split(b"\x00")
    paths: list[str] = []
    idx = 0
    while idx < len(tokens):
        entry = tokens[idx]
        if not entry:
            idx += 1
            continue
        if len(entry) >= 3:
            xy = entry[:2].decode("utf-8", "replace")
            path_text = entry[3:].decode("utf-8", "replace")
            if path_text:
                paths.append(path_text)
            if ("R" in xy or "C" in xy) and idx + 1 < len(tokens):
                idx += 1
                orig = tokens[idx].decode("utf-8", "replace")
                if orig:
                    paths.append(orig)
        idx += 1
    return paths


def resolve_default_branch(repo: Path) -> str | None:
    """Detect origin/HEAD target or common local default branch."""
    rc, ref, _ = run_git_text(repo, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    if rc == 0 and ref:
        return ref.split("/", 1)[-1]
    for candidate in ("main", "master"):
        rc_ref, _, _ = run_git_text(repo, "show-ref", "--verify", f"refs/heads/{candidate}")
        if rc_ref == 0:
            return candidate
    return None


def detect_blockers(repo: Path) -> list[str]:
    """Detect active git operations or lock files that block safe worktree actions."""
    blockers: list[str] = []
    seen_paths: set[str] = set()
    for entry, label in GIT_BLOCKER_ENTRIES:
        target = resolve_git_path(repo, entry)
        if target is not None and (target.exists() or target.is_symlink()):
            key = str(target)
            if key not in seen_paths:
                seen_paths.add(key)
                blockers.append(f"{label}: {target}")
    rc_common, common_out, _ = run_git_text(repo, "rev-parse", "--git-common-dir")
    if rc_common == 0 and common_out:
        common_dir = Path(common_out)
        if not common_dir.is_absolute():
            common_dir = (repo / common_dir).resolve()
        common_lock = common_dir / "index.lock"
        if (common_lock.exists() or common_lock.is_symlink()) and str(common_lock) not in seen_paths:
            blockers.append(f"stale or active git index.lock: {common_lock}")
    return blockers


def inspect_worktrees(repo_root: Path) -> tuple[list[dict[str, Any]], list[str]]:
    """Inspect all registered git worktrees and collect dirty paths in each."""
    rc, out, _ = run_git_text(repo_root, "worktree", "list", "--porcelain")
    if rc != 0:
        return [], []
    entries: list[dict[str, Any]] = []
    current: dict[str, Any] = {}
    for line in out.splitlines():
        if not line.strip():
            if current:
                entries.append(current)
                current = {}
            continue
        key, _, value = line.partition(" ")
        if key == "worktree":
            current["path"] = value
        elif key == "HEAD":
            current["head"] = value
        elif key == "branch":
            current["branch"] = value.removeprefix("refs/heads/")
        elif key == "detached":
            current["detached"] = True
        elif key == "bare":
            current["bare"] = True
    if current:
        entries.append(current)

    resolved_self = repo_root.resolve()
    worktrees: list[dict[str, Any]] = []
    sibling_dirty: list[str] = []
    for entry in entries:
        wt_raw = entry.get("path", "")
        wt_path = Path(wt_raw)
        is_missing = not wt_path.is_dir()
        is_current = (not is_missing) and wt_path.resolve() == resolved_self
        wt_dirty: list[str] = []
        if not is_missing and not entry.get("bare"):
            rc_st, raw_st, _ = run_git_bytes(wt_path, "status", "--porcelain=v1", "-z", "-uall")
            if rc_st == 0:
                wt_dirty = sorted(
                    {
                        p for p in parse_porcelain_z(raw_st)
                        if not (p == ".convergence" or p.startswith(".convergence/"))
                    }
                )
                if not is_current:
                    sibling_dirty.extend(wt_dirty)
        worktrees.append(
            {
                "path": wt_raw,
                "branch": entry.get("branch"),
                "head": entry.get("head"),
                "current": is_current,
                "missing": is_missing,
                "dirty_paths": wt_dirty,
            }
        )
    return worktrees, sibling_dirty


def is_source_candidate(rel_path: str) -> bool:
    """Return True if repo-relative path should be included in source size/cochange scans."""
    norm = rel_path.replace("\\", "/")
    if norm == ".convergence" or norm.startswith(".convergence/"):
        return False
    p = Path(norm)
    if p.name in SKIP_LOCKFILES or p.suffix.lower() in SKIP_BINARY_EXTS:
        return False
    return True


def scan_near_cap_files(repo_root: Path, max_lines: int, max_bytes: int) -> list[dict[str, Any]]:
    """Find tracked non-binary files meeting or exceeding line or byte caps."""
    rc, raw, _ = run_git_bytes(repo_root, "ls-files", "-z")
    if rc != 0:
        return []
    results: list[dict[str, Any]] = []
    for token in raw.split(b"\x00"):
        if not token:
            continue
        rel = token.decode("utf-8", "replace")
        if not is_source_candidate(rel):
            continue
        full = repo_root / rel
        if full.is_symlink() or not full.is_file():
            continue
        try:
            byte_size = full.stat().st_size
            with full.open("rb") as handle:
                head = handle.read(8192)
                if b"\x00" in head:
                    continue
                line_count = head.count(b"\n")
                last_byte = head[-1:] if head else b""
                while chunk := handle.read(65536):
                    if b"\x00" in chunk:
                        line_count = -1
                        break
                    line_count += chunk.count(b"\n")
                    last_byte = chunk[-1:]
            if line_count < 0:
                continue
            if byte_size > 0 and last_byte != b"\n":
                line_count += 1
        except OSError:
            continue
        if line_count >= max_lines or byte_size >= max_bytes:
            results.append({"path": rel, "lines": line_count, "bytes": byte_size})
    results.sort(key=lambda item: (-item["bytes"], item["path"]))
    return results


def scan_cochange_hotspots(
    repo_root: Path,
    max_commits: int,
    max_commit_files: int,
    limit: int = 15,
) -> list[dict[str, Any]]:
    """Mine recent non-merge commits for frequently co-edited file pairs."""
    if max_commits <= 0:
        return []
    rc, out, _ = run_git_text(
        repo_root,
        "-c",
        "core.quotepath=false",
        "log",
        "--no-merges",
        f"-n{max_commits}",
        "--name-only",
        "--format=__COMMIT__%H",
        timeout=30,
    )
    if rc != 0 or not out:
        return []

    commits: list[list[str]] = []
    current_files: list[str] = []
    for line in out.splitlines():
        stripped = line.strip()
        if stripped.startswith("__COMMIT__"):
            if current_files:
                commits.append(current_files)
                current_files = []
        elif stripped and is_source_candidate(stripped):
            current_files.append(stripped)
    if current_files:
        commits.append(current_files)

    pair_counts: Counter[tuple[str, str]] = Counter()
    for files in commits:
        unique_files = sorted(set(files))
        if len(unique_files) < 2 or len(unique_files) > max_commit_files:
            continue
        for i, first in enumerate(unique_files):
            for second in unique_files[i + 1:]:
                pair_counts[(first, second)] += 1

    hotspots = [
        {"files": [first, second], "shared_commits": count}
        for (first, second), count in pair_counts.items()
        if count >= 2
    ]
    hotspots.sort(key=lambda item: (-item["shared_commits"], item["files"][0], item["files"][1]))
    return hotspots[:limit]


def scan_present_paths(repo_root: Path, candidates: tuple[str, ...]) -> list[str]:
    """Return candidate paths that exist inside repo_root while avoiding duplicate casing."""
    found: list[str] = []
    seen_inodes: set[tuple[int, int]] = set()
    for rel in candidates:
        target = repo_root / rel
        if not target.exists():
            continue
        try:
            st = target.stat()
            inode = (st.st_dev, st.st_ino)
        except OSError:
            continue
        if inode in seen_inodes:
            continue
        seen_inodes.add(inode)
        found.append(rel)
    return found


def build_report(
    repo_arg: str,
    cochange_commits: int,
    max_commit_files: int,
    max_lines: int,
    max_bytes: int,
) -> tuple[int, dict[str, Any]]:
    """Run read-only preflight discovery and return (exit_code, report_dict)."""
    target = Path(repo_arg)
    if not target.is_dir():
        return 1, {"error": f"Repository directory does not exist: {repo_arg}"}
    rc_top, top_out, top_err = run_git_text(target, "rev-parse", "--show-toplevel")
    if rc_top != 0 or not top_out:
        return 1, {"error": f"Not a valid Git repository: {repo_arg}", "detail": top_err}

    repo_root = Path(top_out).resolve()
    rc_head, head_out, _ = run_git_text(repo_root, "rev-parse", "HEAD")
    head_sha = head_out if rc_head == 0 and head_out else None
    rc_branch, branch_out, _ = run_git_text(repo_root, "symbolic-ref", "--short", "HEAD")
    branch = branch_out if rc_branch == 0 and branch_out else "HEAD"

    blockers = detect_blockers(repo_root)
    rc_st, raw_st, _ = run_git_bytes(repo_root, "status", "--porcelain=v1", "-z", "-uall")
    dirty_paths = (
        sorted(
            {
                p for p in parse_porcelain_z(raw_st)
                if not (p == ".convergence" or p.startswith(".convergence/"))
            }
        )
        if rc_st == 0
        else []
    )
    worktrees, sibling_dirty = inspect_worktrees(repo_root)
    occupied_paths = sorted(set(dirty_paths) | set(sibling_dirty))

    report: dict[str, Any] = {
        "repo_root": str(repo_root),
        "head_sha": head_sha,
        "branch": branch,
        "default_branch": resolve_default_branch(repo_root),
        "blockers": blockers,
        "dirty_paths": dirty_paths,
        "worktrees": worktrees,
        "occupied_paths": occupied_paths,
        "control_files": scan_present_paths(repo_root, CONTROL_FILES),
        "detected_tooling": scan_present_paths(repo_root, TOOLING_PATHS),
        "near_cap_files": scan_near_cap_files(repo_root, max_lines=max_lines, max_bytes=max_bytes),
        "cochange_hotspots": (
            scan_cochange_hotspots(repo_root, max_commits=cochange_commits, max_commit_files=max_commit_files)
            if head_sha
            else []
        ),
    }
    return (2 if blockers else 0), report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read-only preflight scanner for architectural convergence.")
    parser.add_argument("--repo", default=".", help="Path inside target Git repository.")
    parser.add_argument("--cochange-commits", type=int, default=80, help="Recent non-merge commits to mine.")
    parser.add_argument("--max-commit-files", type=int, default=20, help="Skip commits touching more files than this.")
    parser.add_argument("--max-lines", type=int, default=450, help="Near-cap line threshold.")
    parser.add_argument("--max-bytes", type=int, default=18000, help="Near-cap byte threshold.")
    args = parser.parse_args(argv)

    if args.cochange_commits < 0 or args.max_commit_files < 2 or args.max_lines < 1 or args.max_bytes < 1:
        print(json.dumps({"error": "Thresholds must be positive (and --max-commit-files >= 2)."}), file=sys.stderr)
        return 1

    code, report = build_report(
        args.repo,
        cochange_commits=args.cochange_commits,
        max_commit_files=args.max_commit_files,
        max_lines=args.max_lines,
        max_bytes=args.max_bytes,
    )
    print(json.dumps(report, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())
