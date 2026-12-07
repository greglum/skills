#!/usr/bin/env python3
"""Inventory unstructured agent-facing repo text and verify clean ablation commits.

Read-only against Git refs and worktree metadata. Uses Python 3.10+ stdlib and Git only.
Exit 0 on clean pass, 1 on coordination blockers or confounded ablation commits, 2 on CLI/repo errors.
"""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import os
import posixpath
import subprocess
import sys
from pathlib import Path
from typing import Any

MAX_BLOB_BYTES = 2 * 1024 * 1024
TEXT_SUFFIXES = {".md", ".mdx", ".txt", ".mdc", ".yaml", ".yml", ".toml", ".json", ".rules"}
ROOT_NAMES = {"AGENTS.md", "AGENTS.override.md", "CLAUDE.md", "CLAUDE.local.md", "GEMINI.md", "REVIEW.md", "COPILOT.md"}
ROOT_PATHS = {".github/copilot-instructions.md"}
RULE_EXACT = {".cursorrules", ".windsurfrules", ".clinerules", ".aider.conventions.md"}
RULE_PREFIXES = (
    ".cursor/rules/", ".claude/rules/", ".claude/agents/", ".antigravity/rules/",
    ".agent/rules/", ".agents/rules/", ".github/instructions/", ".windsurf/rules/", ".cline/rules/",
)
SKILL_PREFIXES = (
    "skills/", ".agents/skills/", ".agent/skills/", ".claude/skills/",
    ".codex/skills/", ".gemini/skills/", ".github/skills/", ".cursor/skills/",
)
DOC_NAMES = {"ARCHITECTURE.md", "SPEC.md", "DESIGN.md", "CONTRIBUTING.md", "DEVELOPMENT.md", "RUNBOOK.md", "PLAYBOOK.md"}
DOC_PREFIXES = ("docs/", "doc/", "adr/", "adrs/", "rfcs/", "specs/", "spec/", "architecture/")
BLOCKER_MARKERS = (
    ("index.lock", "active git index.lock"), ("MERGE_HEAD", "merge in progress"),
    ("REBASE_HEAD", "rebase in progress"), ("rebase-merge", "rebase-merge in progress"),
    ("rebase-apply", "rebase-apply in progress"), ("CHERRY_PICK_HEAD", "cherry-pick in progress"),
    ("REVERT_HEAD", "revert in progress"), ("BISECT_LOG", "bisect in progress"),
    ("packed-refs.lock", "active git packed-refs.lock"), ("config.lock", "active git config.lock"),
)
GIT_ENV = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C"}


class InventoryError(RuntimeError):
    """Raised on unreadable repository state or invalid CLI inputs."""


def validate_ref_arg(ref: str) -> str:
    """Reject empty or option-like Git refs."""
    cleaned = ref.strip()
    if not cleaned or cleaned.startswith("-"):
        raise InventoryError(f"invalid Git ref '{ref}': must be non-empty and must not start with '-'")
    return cleaned


def run_git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[bytes]:
    """Execute a git command with fixed safe environment and timeout."""
    try:
        proc = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, env=GIT_ENV, timeout=60, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise InventoryError(f"git command failed ({' '.join(args)}): {exc}") from exc
    if check and proc.returncode != 0:
        err = proc.stderr.decode("utf-8", "replace").strip()
        raise InventoryError(f"git {' '.join(args)} failed: {err or proc.returncode}")
    return proc


def resolve_repo(repo_arg: str) -> tuple[Path, Path, Path]:
    """Return resolved repository root, current git dir, and git common dir."""
    candidate = Path(repo_arg).expanduser()
    if not candidate.exists() or not candidate.is_dir():
        raise InventoryError(f"repository directory not found: {repo_arg}")
    top = run_git(candidate, "rev-parse", "--show-toplevel").stdout.decode("utf-8", "replace").strip()
    gdir = Path(run_git(candidate, "rev-parse", "--absolute-git-dir").stdout.decode("utf-8", "replace").strip()).resolve()
    cdir_raw = run_git(candidate, "rev-parse", "--git-common-dir").stdout.decode("utf-8", "replace").strip()
    root = Path(top).resolve()
    cdir = (root / cdir_raw).resolve() if not Path(cdir_raw).is_absolute() else Path(cdir_raw).resolve()
    return root, gdir, cdir


def detect_git_dir_blockers(git_dir: Path, label_prefix: str = "") -> list[str]:
    """Check one git dir for active operations or lockfiles."""
    prefix = f"{label_prefix}: " if label_prefix else ""
    return [f"{prefix}{label}" for name, label in BLOCKER_MARKERS if (git_dir / name).exists()]


def parse_porcelain_z(raw: bytes) -> list[str]:
    """Extract dirty and untracked repository-relative paths from git status --porcelain -z."""
    if not raw:
        return []
    entries, paths, idx = raw.split(b"\0"), [], 0
    while idx < len(entries):
        item = entries[idx]
        idx += 1
        if len(item) < 4:
            continue
        status, path = item[:2].decode("ascii", "replace"), item[3:].decode("utf-8", "replace")
        if path:
            paths.append(path)
        if ("R" in status or "C" in status) and idx < len(entries):
            if orig := entries[idx].decode("utf-8", "replace"):
                paths.append(orig)
            idx += 1
    return sorted(set(paths))


def inspect_worktrees(repo: Path, common_dir: Path) -> tuple[list[dict[str, Any]], list[str], list[str]]:
    """Inspect all registered worktrees, collecting dirty paths and blockers across all of them."""
    raw = run_git(repo, "worktree", "list", "--porcelain").stdout.decode("utf-8", "replace")
    worktrees: list[dict[str, Any]] = []
    current: dict[str, Any] = {}
    for line in raw.splitlines():
        if not line.strip():
            if current:
                worktrees.append(current)
                current = {}
            continue
        key, _, value = line.partition(" ")
        if key in ("worktree", "HEAD", "branch"):
            current[key] = value
        elif key in ("bare", "detached", "locked", "prunable"):
            current[key] = True
    if current:
        worktrees.append(current)

    occupied: set[str] = set()
    blockers = detect_git_dir_blockers(common_dir)
    seen_dirs: set[Path] = {common_dir}

    for wt in worktrees:
        wt_str = wt.get("worktree", "")
        wt_path = Path(wt_str)
        if wt.get("bare"):
            wt["dirty_paths"] = []
            continue
        if not wt_path.is_dir():
            wt["dirty_paths"] = []
            blockers.append(f"missing worktree directory: {wt_str}")
            continue
        wt_gdir_proc = run_git(wt_path, "rev-parse", "--absolute-git-dir", check=False)
        if wt_gdir_proc.returncode == 0:
            wt_gdir = Path(wt_gdir_proc.stdout.decode("utf-8", "replace").strip()).resolve()
            if wt_gdir not in seen_dirs:
                seen_dirs.add(wt_gdir)
                blockers.extend(detect_git_dir_blockers(wt_gdir, "" if wt_path.resolve() == repo else wt_path.name))
        proc = run_git(wt_path, "status", "--porcelain=v1", "-z", "--untracked-files=all", check=False)
        if proc.returncode != 0:
            wt["dirty_paths"] = []
            blockers.append(f"git status failed in worktree: {wt_str}")
            continue
        dirty = parse_porcelain_z(proc.stdout)
        wt["dirty_paths"] = dirty
        occupied.update(dirty)
    return worktrees, sorted(occupied), sorted(set(blockers))


def classify_context_path(rel_path: str, extra_globs: list[str], *, include_skill_bundles: bool = False) -> str | None:
    """Return the agent-facing category for a repository-relative path, or None if not context text."""
    norm = posixpath.normpath(rel_path)
    if norm.startswith("../") or norm == ".":
        return None
    name = posixpath.basename(norm)
    suffix = Path(name).suffix.lower()

    if norm in ROOT_PATHS or ("/" not in norm and name in ROOT_NAMES):
        return "root_instruction"
    if "/" in norm and name in ROOT_NAMES:
        return "nested_instruction"
    if norm in RULE_EXACT or name in RULE_EXACT:
        return "harness_rule"
    if any(norm.startswith(p) for p in RULE_PREFIXES) and (suffix in TEXT_SUFFIXES or suffix == ""):
        return "harness_rule"
    if any(norm.startswith(p) for p in SKILL_PREFIXES) and (include_skill_bundles or suffix in TEXT_SUFFIXES):
        return "skill"
    if (("/" not in norm and name in DOC_NAMES) or any(norm.startswith(p) for p in DOC_PREFIXES)) and suffix in {".md", ".mdx", ".txt"}:
        return "architecture_or_spec_doc"
    if any(fnmatch.fnmatch(norm, pat) for pat in extra_globs):
        return "architecture_or_spec_doc"
    return None


def read_blobs_batch(repo: Path, oids: list[str]) -> dict[str, bytes]:
    """Read git blob contents through one git cat-file --batch process."""
    if not oids:
        return {}
    cmd = ["git", "-C", str(repo), "cat-file", "--batch"]
    results: dict[str, bytes] = {}
    with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=GIT_ENV) as proc:
        assert proc.stdin is not None and proc.stdout is not None
        for oid in dict.fromkeys(oids):
            proc.stdin.write(f"{oid}\n".encode("ascii"))
            proc.stdin.flush()
            header = proc.stdout.readline().split()
            if not header or len(header) < 2:
                proc.kill()
                raise InventoryError(f"git cat-file unexpected EOF for {oid}")
            if header[1] == b"missing":
                continue
            if len(header) != 3 or not header[2].isdigit() or int(header[2]) > MAX_BLOB_BYTES:
                proc.kill()
                raise InventoryError(f"git cat-file malformed or oversized blob {oid}")
            size = int(header[2])
            body = proc.stdout.read(size)
            proc.stdout.read(1)
            if len(body) != size:
                proc.kill()
                raise InventoryError(f"git cat-file truncated body for {oid}")
            results[oid] = body
        proc.stdin.close()
        ret = proc.wait(timeout=60)
    if ret != 0:
        raise InventoryError(f"git cat-file --batch exited {ret}")
    return results


def scan_inventory(repo: Path, ref: str, extra_globs: list[str]) -> dict[str, Any]:
    """Build the complete agent-facing text inventory and coordination snapshot at ref."""
    safe_ref = validate_ref_arg(ref)
    root, git_dir, common_dir = resolve_repo(str(repo))
    worktrees, occupied, blockers = inspect_worktrees(root, common_dir)
    if git_dir != common_dir:
        blockers = sorted(set(blockers) | set(detect_git_dir_blockers(git_dir)))

    head_sha = run_git(root, "rev-parse", "--verify", f"{safe_ref}^{{commit}}").stdout.decode("ascii").strip()
    branch_proc = run_git(root, "symbolic-ref", "--short", "-q", "HEAD", check=False)
    branch = branch_proc.stdout.decode("utf-8", "replace").strip() if branch_proc.returncode == 0 else "DETACHED"
    occupied_set = set(occupied)

    tree_raw = run_git(root, "ls-tree", "-r", "-z", "--long", head_sha).stdout.decode("utf-8", "replace")
    candidates: list[tuple[str, str, str, int]] = []
    skipped_oversized: list[dict[str, Any]] = []
    skipped_symlinks: list[dict[str, str]] = []
    for entry in tree_raw.split("\0"):
        if "\t" not in entry:
            continue
        meta, path = entry.split("\t", 1)
        parts = meta.split()
        if len(parts) != 4 or parts[1] != "blob":
            continue
        mode, _, oid, size_str = parts
        category = classify_context_path(path, extra_globs)
        if category is None:
            continue
        if mode == "120000":
            skipped_symlinks.append({"path": path, "category": category})
            continue
        size = int(size_str) if size_str.isdigit() else 0
        if size > MAX_BLOB_BYTES:
            skipped_oversized.append({"path": path, "category": category, "bytes": size})
            continue
        candidates.append((path, category, oid, size))

    blob_map = read_blobs_batch(root, [oid for _, _, oid, _ in candidates])
    files: list[dict[str, Any]] = []
    category_totals: dict[str, dict[str, int]] = {}
    total_bytes = 0
    for path, category, oid, _ in sorted(candidates, key=lambda item: item[0]):
        raw = blob_map.get(oid, b"")
        byte_len, line_count = len(raw), len(raw.splitlines())
        total_bytes += byte_len
        bucket = category_totals.setdefault(category, {"files": 0, "bytes": 0, "lines": 0})
        bucket["files"] += 1
        bucket["bytes"] += byte_len
        bucket["lines"] += line_count
        files.append({
            "path": path, "category": category, "bytes": byte_len, "lines": line_count,
            "sha256": hashlib.sha256(raw).hexdigest(), "occupied": path in occupied_set,
            "system_prompt_candidate": category in {"root_instruction", "nested_instruction", "harness_rule"},
        })

    return {
        "schema_version": 1, "repo": str(root), "ref": safe_ref, "head_sha": head_sha, "branch": branch,
        "blockers": blockers, "worktrees": worktrees, "occupied_paths": occupied,
        "total_files": len(files), "total_bytes": total_bytes, "category_totals": category_totals,
        "skipped_oversized": skipped_oversized,
        "skipped_symlinks": sorted(skipped_symlinks, key=lambda item: item["path"]),
        "files": files,
    }


def verify_ablation_commits(repo: Path, commit_specs: list[str], allow_globs: list[str]) -> dict[str, Any]:
    """Verify ablation condition commits differ ONLY in agent-facing text/skill bundles and have distinct trees."""
    root, _, _ = resolve_repo(str(repo))
    if len(commit_specs) < 2:
        raise InventoryError("verify-commits requires at least two LABEL:REF arguments")

    resolved: list[dict[str, str]] = []
    seen_labels: set[str] = set()
    for spec in commit_specs:
        if ":" not in spec:
            raise InventoryError(f"invalid commit spec '{spec}'; expected LABEL:REF")
        label, ref = spec.split(":", 1)
        label, ref = label.strip(), validate_ref_arg(ref)
        if not label or label in seen_labels:
            raise InventoryError(f"invalid or duplicate condition label '{label}'")
        seen_labels.add(label)
        sha = run_git(root, "rev-parse", "--verify", f"{ref}^{{commit}}").stdout.decode("ascii").strip()
        tree = run_git(root, "rev-parse", "--verify", f"{sha}^{{tree}}").stdout.decode("ascii").strip()
        resolved.append({"label": label, "ref": ref, "sha": sha, "tree": tree})

    identical_tree_pairs: list[list[str]] = []
    confounded_paths: set[str] = set()
    changed_context_paths: set[str] = set()
    pair_diffs: list[dict[str, Any]] = []
    for i, left in enumerate(resolved):
        for right in resolved[i + 1 :]:
            if left["tree"] == right["tree"]:
                identical_tree_pairs.append([left["label"], right["label"]])
            diff_raw = run_git(root, "diff", "--name-status", "-z", "--no-renames", left["sha"], right["sha"]).stdout.decode("utf-8", "replace")
            tokens = [t for t in diff_raw.split("\0") if t]
            pair_ctx, pair_bad = [], []
            for idx in range(0, len(tokens) - 1, 2):
                path = tokens[idx + 1]
                if classify_context_path(path, allow_globs, include_skill_bundles=True) is not None:
                    pair_ctx.append(path)
                    changed_context_paths.add(path)
                else:
                    pair_bad.append(path)
                    confounded_paths.add(path)
            pair_diffs.append({"pair": [left["label"], right["label"]], "context_paths_changed": sorted(pair_ctx), "confounded_paths": sorted(pair_bad)})

    return {
        "schema_version": 1, "repo": str(root), "clean": not confounded_paths and not identical_tree_pairs,
        "commits": resolved, "identical_tree_pairs": identical_tree_pairs,
        "confounded_paths": sorted(confounded_paths), "changed_context_paths": sorted(changed_context_paths),
        "pair_diffs": pair_diffs,
    }


def write_output(path_str: str, payload: str) -> None:
    """Write output file safely, creating parent directories and wrapping OS errors."""
    out_path = Path(path_str)
    try:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(payload, encoding="utf-8")
    except OSError as exc:
        raise InventoryError(f"cannot write output file {path_str}: {exc}") from exc


def format_scan_table(report: dict[str, Any]) -> str:
    """Render a compact human-readable inventory summary."""
    lines = [
        f"Repo: {report['repo']} ({report['branch']} @ {report['head_sha'][:12]})",
        f"Files: {report['total_files']} | Total bytes: {report['total_bytes']}",
    ]
    if report["blockers"]:
        lines.append(f"BLOCKERS: {', '.join(report['blockers'])}")
    if report["occupied_paths"]:
        lines.append(f"Occupied paths ({len(report['occupied_paths'])}): {', '.join(report['occupied_paths'][:10])}")
    for cat, stats in sorted(report["category_totals"].items()):
        lines.append(f"  {cat}: {stats['files']} files, {stats['bytes']} bytes, {stats['lines']} lines")
    for entry in report["files"]:
        occ = " [OCCUPIED]" if entry["occupied"] else ""
        lines.append(f"  - {entry['path']} ({entry['category']}, {entry['bytes']} B, {entry['lines']} L){occ}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser."""
    parser = argparse.ArgumentParser(description="Inventory unstructured agent-facing repo text and verify ablation commits.")
    sub = parser.add_subparsers(dest="command", required=True)

    scan_p = sub.add_parser("scan", help="Inventory agent-facing files, byte sizes, and occupied paths.")
    scan_p.add_argument("--repo", default=".", help="Path to the target Git repository.")
    scan_p.add_argument("--ref", default="HEAD", help="Git ref to inspect (default: HEAD).")
    scan_p.add_argument("--extra-glob", action="append", default=[], help="Extra glob to classify as context doc.")
    scan_p.add_argument("--json", action="store_true", help="Emit JSON to stdout.")
    scan_p.add_argument("--output", help="Write JSON output to this file path.")

    verify_p = sub.add_parser("verify-commits", help="Verify ablation commits differ ONLY in context/skills.")
    verify_p.add_argument("--repo", default=".", help="Path to the target Git repository.")
    verify_p.add_argument("--commits", nargs="+", required=True, help="Condition commit specs in LABEL:REF format.")
    verify_p.add_argument("--allow-path", action="append", default=[], help="Extra glob allowed to vary.")
    verify_p.add_argument("--json", action="store_true", help="Emit JSON to stdout.")
    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint."""
    args = build_parser().parse_args(argv)
    try:
        if args.command == "scan":
            report = scan_inventory(Path(args.repo), args.ref, args.extra_glob)
            payload = json.dumps(report, indent=2, sort_keys=True) + "\n"
            if args.output:
                write_output(args.output, payload)
            if args.json or not args.output:
                sys.stdout.write(payload if args.json else format_scan_table(report) + "\n")
            return 1 if report["blockers"] else 0

        result = verify_ablation_commits(Path(args.repo), args.commits, args.allow_path)
        payload = json.dumps(result, indent=2, sort_keys=True) + "\n"
        if args.json:
            sys.stdout.write(payload)
        else:
            sys.stdout.write(f"Ablation commit check: {'CLEAN' if result['clean'] else 'CONFOUNDED'}\n")
            if result["identical_tree_pairs"]:
                sys.stdout.write(f"Identical tree pairs: {result['identical_tree_pairs']}\n")
            if result["confounded_paths"]:
                sys.stdout.write(f"Confounded non-context paths: {', '.join(result['confounded_paths'])}\n")
        return 0 if result["clean"] else 1
    except InventoryError as exc:
        sys.stderr.write(f"error: {exc}\n")
        return 2


if __name__ == "__main__":
    sys.exit(main())
