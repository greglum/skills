#!/usr/bin/env python3
"""Read-only preflight scanner for repository housekeeping sweeps."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
from typing import Any

if sys.version_info < (3, 10):
    sys.exit(f"Python 3.10 or later is required; this python3 is {sys.version.split()[0]}.")

SCRIPT_DIR = str(Path(__file__).resolve().parent)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from preflight_git import (
    collect_dirty_paths,
    detect_active_git_ops,
    inspect_open_prs,
    inspect_worktrees,
    resolve_default_branch,
    resolve_git_path,
    run_git,
    run_git_text,
)

CORE_COMPANIONS = (
    "retro-guardrails",
    "retro-verification",
    "encode-correction",
    "simplify-code",
    "state-machine-audit",
    "tune-tests",
    "learn-taste",
)
EXPLICIT_COMPANIONS = ("delete-comment", "land-pr", "land-dirty-work")
CONFIRMATION_GATED_COMPANIONS = ("delete-first",)
CONTROL_FILES = (
    "AGENTS.md",
    "CLAUDE.md",
    "REVIEW.md",
    "CONTRIBUTING.md",
    "docs/GATES.md",
    "docs/AGENTS.md",
    "docs/agents.md",
    ".github/PULL_REQUEST_TEMPLATE.md",
)
CI_CONTROL_PATHS = (
    "Makefile",
    ".github/workflows",
    ".github/workflow-archive",
    ".husky",
    ".githooks",
    "lefthook.yml",
    ".lefthook.yml",
    ".pre-commit-config.yaml",
)
SKIP_NEAR_CAP_NAMES = {"package-lock.json", "uv.lock", "Cargo.lock", "pnpm-lock.yaml", "yarn.lock"}
SKIP_NEAR_CAP_EXTS = {
    ".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico", ".woff", ".woff2", ".ttf",
    ".pdf", ".zip", ".gz", ".tar", ".mp4", ".webm", ".wav", ".mp3", ".bin",
    ".onnx", ".sqlite", ".wasm", ".parquet", ".so", ".dylib", ".mov", ".safetensors",
}


def parse_merge_hold(path: Path, now_utc: datetime) -> dict[str, Any]:
    """Inspect a merge-hold file, treating unreadable, non-UTF-8, or malformed files as active."""
    try:
        lines = path.read_bytes().decode("utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as exc:
        return {"path": str(path), "active": True, "until": None, "source": None, "allow": [], "error": str(exc)}
    fields: dict[str, list[str]] = {}
    for line in lines:
        key, sep, value = line.partition("=")
        if sep:
            fields.setdefault(key.strip(), []).append(value.strip())
    until_vals = fields.get("until", [])
    source = fields.get("source", [""])[0] or None
    allow = fields.get("allow", [""])[0].split()
    if len(until_vals) != 1:
        return {"path": str(path), "active": True, "until": until_vals[0] if until_vals else None, "source": source, "allow": allow, "error": "missing or duplicate until= line"}
    try:
        parsed = datetime.strptime(until_vals[0], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError as exc:
        return {"path": str(path), "active": True, "until": until_vals[0], "source": source, "allow": allow, "error": f"invalid UTC timestamp: {exc}"}
    return {"path": str(path), "active": parsed > now_utc, "until": until_vals[0], "source": source, "allow": allow}


def inspect_merge_holds(hold_args: list[str] | None) -> list[dict[str, Any]]:
    """Inspect explicit or default merge-hold files."""
    if hold_args is not None:
        paths = [Path(p).expanduser() for p in hold_args]
    else:
        raw_state = os.environ.get("XDG_STATE_HOME")
        state_root = Path(raw_state).expanduser() if raw_state else (Path.home() / ".local/state")
        paths = sorted(state_root.glob("*-ci/merge-hold"))
    now_utc = datetime.now(timezone.utc)
    return [parse_merge_hold(p, now_utc) for p in paths if p.exists() or p.is_symlink()]


def inspect_repo_controls(repo: Path) -> dict[str, Any]:
    """Detect repository instructions (inode-deduplicated), CI definitions, and hook settings."""
    instructions: list[str] = []
    seen: set[tuple[int, int]] = set()
    for rel in CONTROL_FILES:
        path = repo / rel
        if not path.is_file():
            continue
        try:
            st = path.stat()
        except OSError:
            continue
        file_id = (st.st_dev, st.st_ino)
        if file_id in seen:
            continue
        seen.add(file_id)
        try:
            actual_name = next(
                (entry.name for entry in path.parent.iterdir() if entry.name.lower() == path.name.lower() and entry.samefile(path)),
                path.name,
            )
        except OSError:
            actual_name = path.name
        rel_parent = Path(rel).parent
        instructions.append((rel_parent / actual_name).as_posix() if rel_parent != Path(".") else actual_name)
    rc_hook, hook_path, _ = run_git_text(repo, "config", "--get", "core.hooksPath")
    return {
        "instruction_files": instructions,
        "ci_and_hooks": [rel for rel in CI_CONTROL_PATHS if (repo / rel).exists()],
        "hook_path": hook_path if rc_hook == 0 and hook_path else None,
    }


def _stream_text_stats(path: Path) -> tuple[int, int] | None:
    """Return (line_count, byte_count) for non-binary files, streaming after an 8 KB NUL probe."""
    try:
        with path.open("rb") as fh:
            head = fh.read(8192)
            if b"\x00" in head:
                return None
            total_bytes = len(head)
            newlines = head.count(b"\n")
            last_byte = head[-1:] if head else b""
            while chunk := fh.read(65536):
                total_bytes += len(chunk)
                newlines += chunk.count(b"\n")
                last_byte = chunk[-1:]
    except OSError:
        return None
    lines = 0 if total_bytes == 0 else newlines + (0 if last_byte == b"\n" else 1)
    return lines, total_bytes


def scan_near_cap_files(repo: Path, max_lines: int, max_bytes: int, limit: int) -> tuple[dict[str, Any], str | None]:
    """Find deduplicated tracked text files approaching line or byte pre-commit limits."""
    empty = {"max_lines": max_lines, "max_bytes": max_bytes, "total_count": 0, "omitted_count": 0, "files": []}
    rc, raw, err = run_git(repo, "ls-files", "-z")
    if rc != 0:
        return empty, err or f"git ls-files failed with exit {rc}"
    flagged: list[dict[str, Any]] = []
    seen_paths: set[str] = set()
    for raw_rel in raw.split(b"\0"):
        if not raw_rel:
            continue
        rel = raw_rel.decode("utf-8", errors="surrogateescape")
        if rel in seen_paths:
            continue
        seen_paths.add(rel)
        path = repo / rel
        if path.is_symlink() or not path.is_file() or path.name in SKIP_NEAR_CAP_NAMES or path.suffix.lower() in SKIP_NEAR_CAP_EXTS:
            continue
        stats = _stream_text_stats(path)
        if stats is None:
            continue
        line_count, byte_count = stats
        if line_count >= max_lines or byte_count >= max_bytes:
            flagged.append({"path": rel, "lines": line_count, "bytes": byte_count})
    flagged.sort(key=lambda item: (-item["bytes"], -item["lines"], item["path"]))
    shown = flagged[:limit]
    return {"max_lines": max_lines, "max_bytes": max_bytes, "total_count": len(flagged), "omitted_count": max(0, len(flagged) - len(shown)), "files": shown}, None


def inspect_companions(skills_dirs: list[str] | None) -> dict[str, Any]:
    """Check availability of core, explicit-only, and confirmation-gated companion skills."""
    home = Path.home()
    roots = [Path(d).expanduser() for d in skills_dirs] if skills_dirs is not None else [home / ".agents/skills", home / ".claude/skills", home / ".gemini/config/skills"]
    is_present = lambda name: any((root / name / "SKILL.md").is_file() for root in roots if root.is_dir())
    core_present = [n for n in CORE_COMPANIONS if is_present(n)]
    exp_present = [n for n in EXPLICIT_COMPANIONS if is_present(n)]
    gated_present = [n for n in CONFIRMATION_GATED_COMPANIONS if is_present(n)]
    return {
        "searched_dirs": [str(r) for r in roots if r.is_dir()],
        "present": core_present,
        "missing": [n for n in CORE_COMPANIONS if n not in core_present],
        "explicit_only_present": exp_present,
        "explicit_only_missing": [n for n in EXPLICIT_COMPANIONS if n not in exp_present],
        "confirmation_gated_present": gated_present,
        "confirmation_gated_missing": [n for n in CONFIRMATION_GATED_COMPANIONS if n not in gated_present],
    }


def inspect_host_load() -> dict[str, Any]:
    """Read host 1-minute load relative to logical CPU count when available."""
    cpus = os.cpu_count()
    try:
        load_1m = round(os.getloadavg()[0], 2)
    except (OSError, AttributeError):
        load_1m = None
    ratio = round(load_1m / cpus, 2) if load_1m is not None and cpus else None
    return {"load_1m": load_1m, "cpu_count": cpus, "ratio": ratio, "high_load": bool(ratio is not None and ratio >= 1.5)}


def inspect_repository(args: argparse.Namespace) -> tuple[int, dict[str, Any]]:
    """Run all read-only preflight checks and return (exit_code, report)."""
    if args.max_lines < 1 or args.max_bytes < 1 or args.max_near_cap < 0 or args.max_dirty < 0:
        return 1, {"error": "Threshold flags require --max-lines >= 1, --max-bytes >= 1, --max-near-cap >= 0, --max-dirty >= 0."}
    target = Path(args.repo).expanduser().resolve()
    if not target.is_dir():
        return 1, {"error": f"Target is not a directory: {args.repo}"}
    rc_top, top_str, err_top = run_git_text(target, "rev-parse", "--show-toplevel")
    if rc_top != 0 or not top_str:
        return 1, {"error": f"Not a Git repository ({args.repo}): {err_top}"}
    repo = Path(top_str).resolve()
    _, git_dir_raw, _ = run_git_text(repo, "rev-parse", "--git-dir")
    git_dir = resolve_git_path(repo, git_dir_raw or ".git")
    rc_head, head_sha, _ = run_git_text(repo, "rev-parse", "--verify", "--quiet", "HEAD")
    rc_branch, head_branch, _ = run_git_text(repo, "symbolic-ref", "--short", "HEAD")
    default_branch, default_base = resolve_default_branch(repo)
    dirty, dirty_err = collect_dirty_paths(repo)
    active_ops = detect_active_git_ops(git_dir)
    worktrees, sibling_occupied, wt_errors = inspect_worktrees(repo, default_base)
    open_prs = inspect_open_prs(repo, args.with_gh)
    merge_holds = inspect_merge_holds(args.merge_hold)
    near_cap, near_err = scan_near_cap_files(repo, args.max_lines, args.max_bytes, args.max_near_cap)
    occupied = sorted(set(dirty) | sibling_occupied | {p for pr in open_prs["prs"] for p in pr["files"]})

    blockers: list[str] = list(wt_errors)
    if dirty_err:
        blockers.append(f"Git status failed: {dirty_err}")
    if near_err:
        blockers.append(f"Near-cap scan failed: {near_err}")
    if active_ops:
        blockers.append(f"Active git operation or lock: {', '.join(active_ops)}")
    for hold in merge_holds:
        if hold["active"]:
            blockers.append(f"Active merge hold ({hold['path']}): {hold.get('error') or 'until ' + str(hold.get('until'))}")
    for wt in worktrees:
        if wt["missing"] and not wt["bare"]:
            blockers.append(f"Missing sibling worktree directory: {wt['path']}")

    shown_dirty = dirty[: args.max_dirty]
    report: dict[str, Any] = {
        "repo_root": str(repo),
        "default_branch": default_branch,
        "default_base": default_base,
        "head_branch": head_branch if rc_branch == 0 and head_branch else None,
        "head_sha": head_sha if rc_head == 0 and head_sha else None,
        "dirty_files": {"count": len(dirty), "paths": shown_dirty, "omitted_count": max(0, len(dirty) - len(shown_dirty))},
        "active_git_ops": active_ops,
        "worktrees": worktrees,
        "open_prs": open_prs,
        "occupied_paths": occupied,
        "merge_holds": merge_holds,
        "repo_controls": inspect_repo_controls(repo),
        "near_cap_files": near_cap,
        "companions": inspect_companions(args.skills_dir),
        "host_load": inspect_host_load(),
        "blockers": blockers,
    }
    return (2 if blockers else 0), report


def build_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser."""
    parser = argparse.ArgumentParser(description="Read-only preflight scanner for repo-housekeeping sweeps.")
    parser.add_argument("--repo", default=".", help="Target repository path (default: current directory).")
    parser.add_argument("--with-gh", action="store_true", help="Query open PR file lists via gh CLI.")
    parser.add_argument("--skills-dir", action="append", default=None, help="Override companion skills directory.")
    parser.add_argument("--merge-hold", action="append", default=None, help="Explicit merge-hold file path to check.")
    parser.add_argument("--max-lines", type=int, default=450, help="Near-cap line threshold (default: 450).")
    parser.add_argument("--max-bytes", type=int, default=18000, help="Near-cap byte threshold (default: 18000).")
    parser.add_argument("--max-near-cap", type=int, default=25, help="Max near-cap rows to include (default: 25).")
    parser.add_argument("--max-dirty", type=int, default=50, help="Max dirty file paths to include (default: 50).")
    parser.add_argument("--json", action="store_true", help="Emit compact JSON instead of pretty JSON.")
    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""
    args = build_parser().parse_args(argv)
    code, report = inspect_repository(args)
    print(json.dumps(report) if args.json else json.dumps(report, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())
