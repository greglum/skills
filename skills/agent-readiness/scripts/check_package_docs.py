#!/usr/bin/env python3
"""Scan repository node_modules for package-shipped agent docs and check instruction routing."""

import argparse
import json
import os
import re
import sys
from pathlib import Path

DOC_FILENAMES = ("docs/llms.txt", "llms.txt")
INSTRUCTION_NAMES = frozenset({"AGENTS.md", "CLAUDE.md"})
SKIP_DIRS = frozenset({".git", ".hg", ".svn", ".venv", "venv", "__pycache__", "dist", "build"})


def safe_resolve(path: Path) -> Path | None:
    """Resolve path, returning None on symlink loops or OS errors."""
    try:
        return path.resolve()
    except (OSError, RuntimeError):
        return None


def is_within(path: Path, root: Path) -> bool:
    """Return True when resolved path sits inside resolved root."""
    resolved_path = safe_resolve(path)
    resolved_root = safe_resolve(root)
    if resolved_path is None or resolved_root is None:
        return False
    try:
        resolved_path.relative_to(resolved_root)
        return True
    except ValueError:
        return False


def find_node_modules_dirs(
    repo_root: Path,
    max_depth: int = 2,
    errors: list[str] | None = None,
) -> list[tuple[str, Path]]:
    """Find non-escaping node_modules directories and their owner paths up to max_depth."""
    results: list[tuple[str, Path]] = []
    visited: set[Path] = set()

    def walk(directory: Path, depth: int) -> None:
        resolved = safe_resolve(directory)
        if resolved is None or resolved in visited or not is_within(resolved, repo_root):
            return
        visited.add(resolved)

        candidate = directory / "node_modules"
        try:
            candidate_ok = not candidate.is_symlink() and candidate.is_dir() and is_within(candidate, repo_root)
        except OSError as exc:
            if errors is not None:
                errors.append(f"failed to inspect {candidate}: {exc}")
            candidate_ok = False
        if candidate_ok:
            owner_rel = "." if directory == repo_root else directory.relative_to(repo_root).as_posix()
            results.append((owner_rel, candidate))

        if depth >= max_depth:
            return

        try:
            entries = sorted(directory.iterdir(), key=lambda p: p.name)
        except OSError as exc:
            if errors is not None:
                errors.append(f"failed to read directory {directory}: {exc}")
            return

        for entry in entries:
            if (
                entry.name == "node_modules"
                or entry.name in SKIP_DIRS
                or entry.name.startswith(".")
                or entry.is_symlink()
            ):
                continue
            if entry.is_dir():
                walk(entry, depth + 1)

    walk(repo_root, 0)
    return results


def iter_packages(
    node_modules_dir: Path,
    repo_root: Path,
    errors: list[str] | None = None,
) -> list[tuple[str, Path, Path]]:
    """Return (package_name, package_link_path, resolved_dir) tuples under node_modules_dir."""
    packages: list[tuple[str, Path, Path]] = []
    try:
        entries = sorted(node_modules_dir.iterdir(), key=lambda p: p.name)
    except OSError as exc:
        if errors is not None:
            errors.append(f"failed to read {node_modules_dir}: {exc}")
        return packages

    for entry in entries:
        if entry.name.startswith("."):
            continue
        if entry.name.startswith("@"):
            if entry.is_symlink() or not entry.is_dir() or not is_within(entry, repo_root):
                continue
            try:
                scoped_entries = sorted(entry.iterdir(), key=lambda p: p.name)
            except OSError as exc:
                if errors is not None:
                    errors.append(f"failed to read {entry}: {exc}")
                continue
            for scoped in scoped_entries:
                if scoped.name.startswith("."):
                    continue
                resolved = safe_resolve(scoped)
                if resolved is not None and resolved.is_dir() and is_within(resolved, repo_root):
                    packages.append((f"{entry.name}/{scoped.name}", scoped, resolved))
        else:
            resolved = safe_resolve(entry)
            if resolved is not None and resolved.is_dir() and is_within(resolved, repo_root):
                packages.append((entry.name, entry, resolved))
    return packages


def discover_package_docs(
    repo_root: Path,
    max_depth: int = 2,
    errors: list[str] | None = None,
) -> list[dict[str, str]]:
    """Discover package-shipped llms.txt and SKILL.md files under repo_root."""
    discovered: list[dict[str, str]] = []
    seen: set[tuple[str, str, str]] = set()

    for owner_rel, nm_dir in find_node_modules_dirs(repo_root, max_depth=max_depth, errors=errors):
        for pkg_name, pkg_path, resolved_pkg in iter_packages(nm_dir, repo_root, errors=errors):
            pkg_rel = pkg_path.relative_to(repo_root).as_posix()
            doc_candidates: list[Path] = []
            for rel_doc in DOC_FILENAMES:
                candidate = resolved_pkg / rel_doc
                if candidate.is_file() and is_within(candidate, resolved_pkg):
                    doc_candidates.append(candidate)

            skills_dir = resolved_pkg / "skills"
            if skills_dir.is_dir() and is_within(skills_dir, resolved_pkg):
                for skill_file in sorted(skills_dir.glob("*/SKILL.md")):
                    if skill_file.is_file() and is_within(skill_file, resolved_pkg):
                        doc_candidates.append(skill_file)

            for doc_file in doc_candidates:
                doc_rel = doc_file.relative_to(resolved_pkg).as_posix()
                key = (pkg_name, pkg_rel, doc_rel)
                if key in seen:
                    continue
                seen.add(key)
                discovered.append(
                    {
                        "ownerDir": owner_rel,
                        "package": pkg_name,
                        "packagePath": pkg_rel,
                        "docPath": doc_rel,
                    }
                )
    return discovered


def read_instruction_files(repo_root: Path) -> list[tuple[str, str, str]]:
    """Collect (relative_file, owner_dir, content) tuples for AGENTS.md/CLAUDE.md files."""
    files: list[tuple[str, str, str]] = []
    for root, dirs, filenames in os.walk(repo_root, followlinks=False):
        root_path = Path(root)
        if not is_within(root_path, repo_root):
            dirs[:] = []
            continue
        dirs[:] = sorted(
            d
            for d in dirs
            if d != "node_modules" and d not in SKIP_DIRS and not (root_path / d).is_symlink()
        )
        owner_dir = "." if root_path == repo_root else root_path.relative_to(repo_root).as_posix()
        for name in sorted(filenames):
            if name not in INSTRUCTION_NAMES:
                continue
            file_path = root_path / name
            if file_path.is_symlink() or not is_within(file_path, repo_root):
                continue
            try:
                text = file_path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            files.append((file_path.relative_to(repo_root).as_posix(), owner_dir, text))
    return files


def instruction_applies(instr_dir: str, package_owner_dir: str) -> bool:
    """Return True if an instruction file at instr_dir covers node_modules in package_owner_dir."""
    if instr_dir == ".":
        return True
    return package_owner_dir == instr_dir or package_owner_dir.startswith(f"{instr_dir}/")


def build_pointer_patterns(item: dict[str, str], instr_dir: str) -> list[re.Pattern[str]]:
    """Build boundary-aware regex patterns for a package doc or skill pointer."""
    pkg = item["package"]
    pkg_rel = item["packagePath"]
    doc_rel = item["docPath"]
    prefixes: list[str] = [pkg, pkg_rel]
    if instr_dir != "." and pkg_rel.startswith(f"{instr_dir}/"):
        rel_to_instr = pkg_rel[len(instr_dir) + 1 :]
        if rel_to_instr not in prefixes:
            prefixes.append(rel_to_instr)

    left_boundary = r"(?:^|[\s`\"'(\[<,])(?:\./)?"
    right_file_boundary = r"(?:#[^\s`\"'),;\]>]*)?(?:$|[\s`\"'),.;:\]>])"
    right_skill_dir_boundary = (
        r"(?:$|[\s`\"'),.;:\]>]|/(?:$|[\s`\"'),.;:\]>]|"
        r"(?:\*|[A-Za-z0-9._-]+)/(?:\*\.md|SKILL\.md)(?:#[^\s`\"'),;\]>]*)?(?:$|[\s`\"'),.;:\]>])))"
    )

    patterns: list[re.Pattern[str]] = []
    for prefix in prefixes:
        patterns.append(re.compile(f"{left_boundary}{re.escape(f'{prefix}/{doc_rel}')}{right_file_boundary}"))
        if doc_rel.startswith("skills/"):
            patterns.append(re.compile(f"{left_boundary}{re.escape(f'{prefix}/skills')}{right_skill_dir_boundary}"))
    return patterns


def is_doc_routed(item: dict[str, str], instructions: list[tuple[str, str, str]]) -> bool:
    """Return True if an applicable instruction file routes agents to this package doc."""
    owner_dir = item["ownerDir"]
    for _, instr_dir, content in instructions:
        if not instruction_applies(instr_dir, owner_dir):
            continue
        if any(pattern.search(content) for pattern in build_pointer_patterns(item, instr_dir)):
            return True
    return False


def main(argv: list[str] | None = None) -> int:
    """CLI entry point returning 0 if all package docs are routed, 1 if unrouted, 2 on error."""
    parser = argparse.ArgumentParser(
        description="Check whether package-shipped llms.txt or skills docs are routed in AGENTS.md/CLAUDE.md."
    )
    parser.add_argument("repo_root", help="Repository root directory to scan")
    parser.add_argument(
        "--max-depth",
        type=int,
        default=2,
        help="Maximum subdirectory depth below repo_root to scan for node_modules (default: 2)",
    )
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)

    if args.max_depth < 0:
        print(f"error: --max-depth must be non-negative, got {args.max_depth}", file=sys.stderr)
        return 2

    raw_root = Path(args.repo_root)
    if not raw_root.exists() or not raw_root.is_dir():
        print(f"error: repository root does not exist or is not a directory: {args.repo_root}", file=sys.stderr)
        return 2

    repo_root = safe_resolve(raw_root)
    if repo_root is None:
        print(f"error: failed to resolve repository root: {args.repo_root}", file=sys.stderr)
        return 2

    errors: list[str] = []
    discovered = discover_package_docs(repo_root, max_depth=args.max_depth, errors=errors)
    instructions = read_instruction_files(repo_root)

    unrouted = [item for item in discovered if not is_doc_routed(item, instructions)]

    for err in errors:
        print(f"error: {err}", file=sys.stderr)

    if args.json:
        payload: dict[str, object] = {
            "repoRoot": str(repo_root),
            "discovered": discovered,
            "unrouted": unrouted,
        }
        if errors:
            payload["errors"] = errors
        print(json.dumps(payload, indent=2))
    elif not errors:
        if not discovered:
            print("No package-shipped docs (llms.txt or skills/*/SKILL.md) found.")
        else:
            print(f"Found {len(discovered)} package doc pointer(s); {len(unrouted)} unrouted.")
            for item in unrouted:
                print(f"UNROUTED: {item['packagePath']}/{item['docPath']}")

    if errors:
        return 2
    return 1 if unrouted else 0


if __name__ == "__main__":
    raise SystemExit(main())
