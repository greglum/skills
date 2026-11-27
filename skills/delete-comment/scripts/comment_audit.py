#!/usr/bin/env python3
"""Scan repositories for non-directive code comments and enforce comment ratchets."""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_paths import (  # noqa: E402
    _is_contained,
    _open_source,
    _ratchet_exists,
    _ratchet_lock,
    _write_ratchet,
    load_ratchet,
    resolve_root,
    target_rel_under_root,
    validate_targets,
)
from scanners import CommentHit, ScanError, detect_language, scan_file, split_lf_lines  # noqa: E402

SKIP_DIRS = {
    ".git", "node_modules", ".venv", "venv", "__pycache__", "dist",
    "build", "target", ".next", ".mypy_cache", ".pytest_cache", ".ruff_cache",
}


@dataclass(frozen=True)
class _Snapshot:
    """Hand scan_file the bytes already read safely, so it never reopens the path."""

    suffix: str
    data: bytes

    def read_bytes(self) -> bytes:
        return self.data


def _should_skip_dir(name: str) -> bool:
    if name in SKIP_DIRS:
        return True
    return name.startswith(".") and name not in (".github", ".githooks")


def discover_files(root: Path, targets: list[str], excludes: list[str]) -> list[tuple[Path, str]]:
    """List candidate files under root, using git ls-files when inside a git repo."""
    rel_paths: list[str] = []
    used_git = False
    target_rels = [target_rel_under_root(root, target) for target in targets]
    git_args = [
        "git", "--no-optional-locks", "-c", "core.fsmonitor=false", "--literal-pathspecs",
        "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard",
    ]
    if target_rels:
        git_args.append("--")
        for rel_target in target_rels:
            git_args.append(rel_target.as_posix())
    try:
        proc = subprocess.run(git_args, capture_output=True, check=False)
        if proc.returncode == 0:
            used_git = True
            seen: set[str] = set()
            for raw_entry in proc.stdout.split(b"\x00"):
                entry = os.fsdecode(raw_entry)
                if entry and entry not in seen:
                    seen.add(entry)
                    rel_paths.append(entry)
    except OSError:
        used_git = False

    if not used_git:
        search_roots = [root if rel == Path(".") else root / rel for rel in target_rels] if target_rels else [root]
        collected: set[str] = set()
        for item in search_roots:
            if item.is_symlink():
                continue
            if item.is_file():
                collected.add(item.relative_to(root).as_posix())
            elif item.is_dir():
                for walk_root, dirs, files in os.walk(item, followlinks=False):
                    dirs[:] = sorted(d for d in dirs if not _should_skip_dir(d))
                    for fname in sorted(files):
                        fpath = Path(walk_root) / fname
                        if fpath.is_symlink():
                            continue
                        collected.add(fpath.relative_to(root).as_posix())
        rel_paths = sorted(collected)

    results: list[tuple[Path, str]] = []
    for rel in sorted(rel_paths):
        if any(fnmatch.fnmatch(rel, pat) for pat in excludes):
            continue
        full = root / rel
        if not _is_contained(root, rel) or not full.is_file():
            continue
        results.append((full, rel))
    return results


def count_comment_blocks(hits: list[CommentHit]) -> int:
    """Count contiguous runs of non-directive standalone comments."""
    blocks = 0
    prev_file = None
    prev_end = -2
    for hit in hits:
        if hit.exempted:
            continue
        if hit.inline or hit.file != prev_file or hit.line > prev_end + 1:
            blocks += 1
        prev_file = hit.file
        prev_end = -2 if hit.inline else hit.end_line
    return blocks


def run_scan(
    root: Path, targets: list[str], excludes: list[str]
) -> tuple[list[str], list[CommentHit]]:
    validate_targets(targets)
    for target in targets:
        target_rel_under_root(root, target)
    files = discover_files(root, targets, excludes)
    all_hits: list[CommentHit] = []
    scanned_rels: list[str] = []
    for full, rel in files:
        with _open_source(root, rel) as handle:
            try:
                head = handle.readline()
                if detect_language(full, head.decode("utf-8", errors="replace")) is None:
                    continue
                data = head + handle.read()
            except OSError as exc:
                raise ScanError(f"{rel}: {exc}") from exc
        scanned_rels.append(rel)
        all_hits.extend(scan_file(_Snapshot(full.suffix, data), rel))
    return scanned_rels, all_hits


CONTROL_CHAR_RE = re.compile(r"[\x00-\x08\x0a-\x1f\x7f-\x9f]")


def _safe_text(text: str) -> str:
    clean = text.encode("utf-8", "surrogateescape").decode("utf-8", "backslashreplace")
    return CONTROL_CHAR_RE.sub(lambda m: f"\\x{ord(m.group(0)):02x}", clean)


def cmd_estimate(args: argparse.Namespace) -> int:
    root = resolve_root(args.paths)
    scanned_rels, hits = run_scan(root, args.paths, args.exclude)
    scanned = len(scanned_rels)
    active = [h for h in hits if not h.exempted]
    exempted = [h for h in hits if h.exempted]
    per_file: dict[str, int] = {}
    for hit in active:
        per_file[hit.file] = per_file.get(hit.file, 0) + 1
    top_files = sorted(per_file.items(), key=lambda kv: (-kv[1], kv[0]))[:10]
    summary = {
        "files_scanned": scanned,
        "files_with_comments": len(per_file),
        "comments": len(active),
        "comment_blocks": count_comment_blocks(hits),
        "standalone_lines_shed": sum(h.standalone_lines for h in active),
        "inline_comments": sum(1 for h in active if h.inline),
        "exempted_directives": len(exempted),
        "top_files": [{"file": f, "comments": c} for f, c in top_files],
    }
    if args.json:
        print(json.dumps(summary, indent=2))
        return 0
    print(f"Files scanned: {summary['files_scanned']}")
    print(f"Files with non-directive comments: {summary['files_with_comments']}")
    print(f"Non-directive comments: {summary['comments']} (in {summary['comment_blocks']} blocks)")
    print(f"Standalone lines shed on delete: {summary['standalone_lines_shed']}")
    print(f"Inline comments: {summary['inline_comments']}")
    print(f"Exempted directives/shebangs: {summary['exempted_directives']}")
    if top_files:
        print("Top files:")
        for fname, count in top_files:
            print(f"  {count:4d}  {_safe_text(fname)}")
    return 0


def cmd_inventory(args: argparse.Namespace) -> int:
    validate_targets(args.paths)
    root = resolve_root(args.paths)
    _, hits = run_scan(root, args.paths, args.exclude)
    selected = hits if args.include_exempted else [h for h in hits if not h.exempted]
    file_cache: dict[str, list[str]] = {}

    def get_context(rel: str, start_line: int, end_line: int) -> dict[str, list[str]]:
        if rel not in file_cache:
            with _open_source(root, rel) as handle:
                try:
                    file_cache[rel] = split_lf_lines(handle.read().decode("utf-8", errors="replace"))
                except OSError as exc:
                    raise ScanError(f"{rel}: {exc}") from exc
        lines = file_cache[rel]
        ctx = max(0, args.context)
        before_start = max(1, start_line - ctx)
        after_end = min(len(lines), end_line + ctx)
        return {
            "before": lines[before_start - 1 : start_line - 1],
            "after": lines[end_line:after_end],
        }

    if args.format == "json":
        records = []
        for idx, hit in enumerate(selected):
            rec = asdict(hit)
            rec["index"] = idx
            rec["context"] = get_context(hit.file, hit.line, hit.end_line)
            records.append(rec)
        print(json.dumps(records, indent=2))
        return 0

    for idx, hit in enumerate(selected):
        mode = "inline" if hit.inline else "standalone"
        status = ", exempted" if hit.exempted else ""
        print(f"[{idx}] {_safe_text(hit.file)}:{hit.line} ({hit.kind}, {mode}{status}): {_safe_text(hit.text)}")
        if args.context > 0:
            ctx = get_context(hit.file, hit.line, hit.end_line)
            for line_text in ctx["before"]:
                print(f"    | {_safe_text(line_text)}")
            for line_text in ctx["after"]:
                print(f"    > {_safe_text(line_text)}")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    validate_targets(args.paths)
    root = resolve_root(args.paths)
    ratchet_path = Path(args.ratchet)
    if not _ratchet_exists(root, ratchet_path):
        print(f"Ratchet file not found: {_safe_text(str(ratchet_path))}", file=sys.stderr)
        return 1
    ceilings = load_ratchet(ratchet_path, root)
    scanned_rels, hits = run_scan(root, args.paths, args.exclude)
    scanned_set = set(scanned_rels)
    active = [h for h in hits if not h.exempted]
    by_file: dict[str, list[CommentHit]] = {}
    for hit in active:
        by_file.setdefault(hit.file, []).append(hit)

    violations: list[str] = []
    tighten_count = 0
    for rel, file_hits in sorted(by_file.items()):
        ceiling = ceilings.get(rel, 0)
        if len(file_hits) > ceiling:
            violations.append(f"{_safe_text(rel)}: {len(file_hits)} non-directive comments (ceiling {ceiling})")
            for hit in file_hits:
                violations.append(f"  {_safe_text(hit.file)}:{hit.line}: {_safe_text(hit.text)}")
        elif len(file_hits) < ceiling:
            tighten_count += 1
    for rel, ceiling in sorted(ceilings.items()):
        if rel not in by_file and ceiling > 0 and (not (args.paths or args.exclude) or rel in scanned_set):
            tighten_count += 1

    if violations:
        for line_msg in violations:
            print(line_msg)
        return 1
    if tighten_count:
        print(
            f"Ratchet check passed; {tighten_count} file(s) are below ceiling. "
            f"Run update-ratchet --ratchet {_safe_text(str(ratchet_path))} to tighten."
        )
    else:
        print("Ratchet check passed.")
    return 0


def cmd_update_ratchet(args: argparse.Namespace) -> int:
    validate_targets(args.paths)
    root = resolve_root(args.paths)
    ratchet_path = Path(args.ratchet)
    pre_existing = _ratchet_exists(root, ratchet_path) and not args.init
    if pre_existing:
        load_ratchet(ratchet_path, root)
    scanned_rels, hits = run_scan(root, args.paths, args.exclude)
    scanned_set = set(scanned_rels)
    counts: dict[str, int] = {}
    for hit in hits:
        if not hit.exempted:
            counts[hit.file] = counts.get(hit.file, 0) + 1

    with _ratchet_lock(root, ratchet_path):
        has_existing = _ratchet_exists(root, ratchet_path) and not args.init
        existing = load_ratchet(ratchet_path, root) if has_existing else {}
        if has_existing:
            regressions = [
                f"{_safe_text(rel)}: {count} exceeds existing ceiling {existing.get(rel, 0)}"
                for rel, count in sorted(counts.items())
                if count > existing.get(rel, 0)
            ]
            if regressions:
                for msg in regressions:
                    print(msg, file=sys.stderr)
                return 1

        merged = dict(existing) if (has_existing and (args.paths or args.exclude)) else {}
        for rel in scanned_set:
            merged.pop(rel, None)
        for rel, count in counts.items():
            if count > 0:
                merged[rel] = count
        new_files = {rel: count for rel, count in sorted(merged.items()) if count > 0}
        _write_ratchet(root, ratchet_path, json.dumps({"files": new_files}, indent=2) + "\n")
    print(f"Wrote {_safe_text(str(ratchet_path))} ({len(new_files)} file(s), {sum(new_files.values())} comment(s)).")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Audit and ratchet non-directive code comments.")
    sub = parser.add_subparsers(dest="command", required=True)

    for name in ("estimate", "inventory", "check", "update-ratchet"):
        p = sub.add_parser(name)
        p.add_argument("paths", nargs="*", help="Optional files or directories to scan.")
        p.add_argument("--exclude", action="append", default=[], help="Glob pattern to skip.")
        if name == "estimate":
            p.add_argument("--json", action="store_true", help="Emit JSON output.")
        elif name == "inventory":
            p.add_argument("--format", choices=("text", "json"), default="text")
            p.add_argument("--context", type=int, default=2)
            p.add_argument(
                "--include-exempted",
                action="store_true",
                help="Include exempted directives and shebangs.",
            )
        else:
            p.add_argument("--ratchet", required=True, help="Path to ratchet JSON file.")
        if name == "update-ratchet":
            p.add_argument("--init", action="store_true", help="Initialize or reset ceilings.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    commands = {"estimate": cmd_estimate, "inventory": cmd_inventory,
                "check": cmd_check, "update-ratchet": cmd_update_ratchet}
    try:
        return commands[args.command](args)
    except (ScanError, ValueError, OSError) as exc:
        print(_safe_text(str(exc)), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
