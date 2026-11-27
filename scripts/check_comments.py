#!/usr/bin/env python3
"""Ban non-directive comments across repository code files using a per-file ratchet."""

from __future__ import annotations

import argparse
import contextlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import types
from typing import BinaryIO

if sys.version_info < (3, 10):
    sys.exit(f"Python 3.10 or later is required; this python3 is {sys.version.split()[0]}.")

_SCRIPT_PATH = Path(os.path.abspath(__file__))
_RAW_SCRIPT_DIR = _SCRIPT_PATH.parent
_RAW_REPO = _RAW_SCRIPT_DIR.parent
if _SCRIPT_PATH.is_symlink() or _RAW_SCRIPT_DIR.is_symlink() or _RAW_REPO.is_symlink():
    sys.exit(f"{_RAW_SCRIPT_DIR}: script path must not be a symbolic link")
try:
    SCRIPT_DIR = _RAW_SCRIPT_DIR.resolve(strict=True)
    REPO = _RAW_REPO.resolve(strict=True)
except (OSError, RuntimeError) as error:
    sys.exit(f"{_RAW_SCRIPT_DIR}: cannot verify script directory: {error}")
if not SCRIPT_DIR.is_dir() or not REPO.is_dir() or SCRIPT_DIR.parent != REPO:
    sys.exit(f"{_RAW_SCRIPT_DIR}: script directory must live directly under repository root")


def _load_comment_scanners() -> types.ModuleType:
    """Load comment_scanners.py from a pinned O_NOFOLLOW directory descriptor."""
    dir_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    file_flags = os.O_RDONLY | os.O_NOFOLLOW | getattr(os, "O_NONBLOCK", 0)
    target = SCRIPT_DIR / "comment_scanners.py"
    dir_fd = -1
    file_fd = -1
    try:
        try:
            dir_fd = os.open(_RAW_SCRIPT_DIR, dir_flags)
            dst = os.fstat(dir_fd)
            if not stat.S_ISDIR(dst.st_mode) or not os.path.samestat(dst, os.stat(SCRIPT_DIR)):
                sys.exit(f"{_RAW_SCRIPT_DIR}: expected verified scripts directory")
            file_fd = os.open("comment_scanners.py", file_flags, dir_fd=dir_fd)
            fst = os.fstat(file_fd)
            if not stat.S_ISREG(fst.st_mode):
                sys.exit(f"{target}: expected regular file")
            resolved_target = target.resolve(strict=True)
            if resolved_target.parent != SCRIPT_DIR or not os.path.samestat(fst, os.stat(resolved_target)):
                sys.exit(f"{target}: scanner path resolves outside scripts directory")
            existing = sys.modules.get("comment_scanners")
            ef = getattr(existing, "__file__", None)
            if isinstance(ef, str):
                try:
                    if Path(ef).resolve(strict=True) == resolved_target:
                        return existing
                except (OSError, RuntimeError):
                    pass
            handle = os.fdopen(file_fd, encoding="utf-8")
            file_fd = -1
            with handle:
                source = handle.read()
        except (OSError, RuntimeError, UnicodeDecodeError) as error:
            sys.exit(f"{target}: cannot load comment_scanners: {error}")
    finally:
        if file_fd >= 0:
            os.close(file_fd)
        if dir_fd >= 0:
            os.close(dir_fd)
    module = types.ModuleType("comment_scanners")
    module.__file__ = str(resolved_target)
    sys.modules["comment_scanners"] = module
    exec(compile(source, str(resolved_target), "exec"), module.__dict__)
    return module


comment_scanners = _load_comment_scanners()
CommentFinding = comment_scanners.CommentFinding
file_kind = comment_scanners.file_kind
scan_text = comment_scanners.scan_text

SKIP_DIRS = {"__pycache__", "node_modules"}
NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)
DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | NOFOLLOW


def _is_skipped_dir_part(part: str) -> bool:
    if part in SKIP_DIRS:
        return True
    return part.startswith(".") and part not in (".github", ".githooks")


def _has_symlink_component(base: Path, rel: Path) -> bool:
    """Return True if base, any component along rel, or rel itself is unsafe or a symlink."""
    if rel.is_absolute() or ".." in rel.parts:
        return True
    current = base
    if current.is_symlink():
        return True
    for part in rel.parts:
        current = current / part
        if current.is_symlink():
            return True
    return False


def _open_dir_chain(base: Path, parts: tuple[str, ...], create: bool = False) -> int:
    """Open base, then each directory below it, refusing symlinks below base."""
    fd = os.open(base, DIR_FLAGS)
    try:
        for part in parts:
            if create:
                with contextlib.suppress(FileExistsError):
                    os.mkdir(part, dir_fd=fd)
            child = os.open(part, DIR_FLAGS, dir_fd=fd)
            os.close(fd)
            fd = child
    except BaseException:
        os.close(fd)
        raise
    return fd


def _open_regular(base: Path, parts: tuple[str, ...]) -> BinaryIO:
    """Open a regular file below base without following symlinks."""
    if not parts:
        raise ValueError(f"Expected file path below {base}")
    parent = _open_dir_chain(base, parts[:-1])
    try:
        fd = os.open(parts[-1], os.O_RDONLY | NOFOLLOW | getattr(os, "O_NONBLOCK", 0), dir_fd=parent)
    finally:
        os.close(parent)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError(f"Not a regular file: {base.joinpath(*parts)}")
        return os.fdopen(fd, "rb")
    except BaseException:
        os.close(fd)
        raise


def _trusted_anchors(root: Path | None) -> list[tuple[Path, Path]]:
    anchors: list[tuple[Path, Path]] = []
    if root is not None:
        real_root = root.resolve()
        anchors.append((real_root, real_root))
    for candidate in (Path(tempfile.gettempdir()), Path("/tmp")):
        if candidate.exists():
            real = candidate.resolve()
            anchors.extend(((candidate, real), (real, real)))
    cwd = Path.cwd().resolve()
    if cwd != Path(cwd.anchor):
        anchors.append((cwd, cwd))
    return anchors


def _ratchet_location(root: Path | None, ratchet_path: Path) -> tuple[Path, tuple[str, ...]]:
    """Split a ratchet path into a trusted base and parts that must not be symlinks."""
    refusal = f"Ratchet path must not use '..' or traverse a symlink: {ratchet_path}"
    if ".." in ratchet_path.parts:
        raise ValueError(refusal)
    full = Path(os.path.abspath(ratchet_path))
    if ratchet_path.is_symlink() or full.is_symlink():
        raise ValueError(refusal)
    if not ratchet_path.is_absolute():
        cwd = Path.cwd().resolve()
        if not ratchet_path.parts or _has_symlink_component(cwd, ratchet_path):
            raise ValueError(refusal)
        return cwd, ratchet_path.parts
    for anchor, base in _trusted_anchors(root):
        if full.is_relative_to(anchor):
            rel = full.relative_to(anchor)
            if not rel.parts:
                raise ValueError(f"Ratchet path must name a file: {ratchet_path}")
            if _has_symlink_component(base, rel):
                raise ValueError(refusal)
            return base, rel.parts
    base = Path(full.anchor)
    rel = full.relative_to(base)
    if not rel.parts:
        raise ValueError(f"Ratchet path must name a file: {ratchet_path}")
    if _has_symlink_component(base, rel):
        raise ValueError(refusal)
    return base, rel.parts


def _ratchet_exists(root: Path | None, ratchet_path: Path) -> bool:
    """Stat the ratchet through the no-follow chain; refuse a non-regular file."""
    base, parts = _ratchet_location(root, ratchet_path)
    try:
        parent = _open_dir_chain(base, parts[:-1])
        try:
            mode = os.stat(parts[-1], dir_fd=parent, follow_symlinks=False).st_mode
        finally:
            os.close(parent)
    except FileNotFoundError:
        return False
    if not stat.S_ISREG(mode):
        raise ValueError(f"Ratchet path is not a regular file: {ratchet_path}")
    return True


def discover_code_files(root: Path) -> list[str]:
    """List tracked and unignored untracked code files, or walk root without .git."""
    candidates: list[str] = []
    if (root / ".git").exists():
        raw = subprocess.check_output(
            ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"]
        )
        for entry in raw.split(b"\0"):
            if not entry:
                continue
            rel = entry.decode("utf-8", errors="surrogateescape")
            rel_path = Path(rel)
            if _has_symlink_component(root, rel_path):
                continue
            path = root / rel_path
            if file_kind(rel) is not None and path.is_file():
                candidates.append(rel)
    else:
        for path in root.rglob("*"):
            if not path.is_file() or path.is_symlink():
                continue
            rel = path.relative_to(root).as_posix()
            rel_path = Path(rel)
            if any(_is_skipped_dir_part(part) for part in rel_path.parts[:-1]):
                continue
            if _has_symlink_component(root, rel_path):
                continue
            if file_kind(rel) is not None:
                candidates.append(rel)
    return sorted(set(candidates))


def scan_repo(root: Path) -> dict[str, list[CommentFinding]]:
    """Scan all discovered code files under root."""
    results: dict[str, list[CommentFinding]] = {}
    for rel in discover_code_files(root):
        kind = file_kind(rel)
        if kind is None:
            continue
        with _open_regular(root, Path(rel).parts) as handle:
            text = handle.read().decode("utf-8", errors="replace")
        results[rel] = scan_text(text, kind)
    return results


def load_ratchet(path: Path, root: Path | None = None) -> dict[str, int]:
    """Load per-file comment ceilings from a ratchet JSON file."""
    base, parts = _ratchet_location(root, path)
    with _open_regular(base, parts) as handle:
        data = json.loads(handle.read().decode("utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("files"), dict):
        raise ValueError(f"{path}: expected JSON object with a 'files' map")
    ceilings: dict[str, int] = {}
    for rel, limit in data["files"].items():
        if not isinstance(rel, str) or isinstance(limit, bool) or not isinstance(limit, int) or limit < 0:
            raise ValueError(f"{path}: invalid ceiling entry for {rel!r}: {limit!r}")
        ceilings[rel] = limit
    return ceilings


def save_ratchet(path: Path, files: dict[str, int], root: Path | None = None) -> None:
    """Write sorted non-zero per-file ceilings atomically to the ratchet JSON file."""
    cleaned = {rel: count for rel, count in sorted(files.items()) if count > 0}
    text = json.dumps({"files": cleaned}, indent=2) + "\n"
    base, parts = _ratchet_location(root, path)
    parent = _open_dir_chain(base, parts[:-1], create=True)
    temp = f".ratchet-{os.urandom(8).hex()}.tmp"
    pending = False
    try:
        try:
            existing_mode = os.stat(parts[-1], dir_fd=parent, follow_symlinks=False).st_mode
        except FileNotFoundError:
            existing_mode = None
        if existing_mode is not None and not stat.S_ISREG(existing_mode):
            raise ValueError(f"Ratchet path is not a regular file: {path}")
        fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | NOFOLLOW, 0o644, dir_fd=parent)
        pending = True
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
        os.replace(temp, parts[-1], src_dir_fd=parent, dst_dir_fd=parent)
        pending = False
    finally:
        try:
            if pending:
                os.unlink(temp, dir_fd=parent)
        finally:
            os.close(parent)


def format_comment_preview(text: str) -> str:
    """Format a comment for single-line diagnostic output."""
    first = text.splitlines()[0].strip()
    if len(text.splitlines()) > 1:
        first = f"{first} ..."
    if len(first) > 120:
        return first[:117] + "..."
    return first


def run_estimate(results: dict[str, list[CommentFinding]]) -> int:
    """Print comment totals across all scanned files."""
    total_non_directive = 0
    standalone_lines = 0
    inline_comments = 0
    exempt_directives = 0
    files_with_comments = 0

    for findings in results.values():
        file_non_directive = [f for f in findings if not f.exempt]
        if file_non_directive:
            files_with_comments += 1
        total_non_directive += len(file_non_directive)
        standalone_lines += sum(f.standalone_lines for f in file_non_directive)
        inline_comments += sum(1 for f in file_non_directive if f.is_inline)
        exempt_directives += sum(1 for f in findings if f.exempt)

    print(f"Files scanned: {len(results)}")
    print(f"Files with non-directive comments: {files_with_comments}")
    print(f"Total non-directive comments: {total_non_directive}")
    print(f"Standalone comment lines that will be shed: {standalone_lines}")
    print(f"Inline comments: {inline_comments}")
    print(f"Exempted directives and shebangs: {exempt_directives}")
    return 0


def run_update_ratchet(
    results: dict[str, list[CommentFinding]],
    ratchet_path: Path,
    allow_increase: bool,
    root: Path | None = None,
) -> int:
    """Create or tighten the ratchet baseline without raising ceilings unless allowed."""
    initializing = not _ratchet_exists(root, ratchet_path)
    existing = {} if initializing else load_ratchet(ratchet_path, root)
    updated: dict[str, int] = {}
    blocked: list[tuple[str, int, int]] = []

    for rel, findings in sorted(results.items()):
        count = sum(1 for f in findings if not f.exempt)
        if initializing or allow_increase:
            if count > 0:
                updated[rel] = count
            continue
        ceiling = existing.get(rel, 0)
        if count > ceiling:
            blocked.append((rel, count, ceiling))
            if ceiling > 0:
                updated[rel] = ceiling
        elif count > 0:
            updated[rel] = count

    save_ratchet(ratchet_path, updated, root)
    if blocked:
        for rel, count, ceiling in blocked:
            print(
                f"{rel}: {count} non-directive comments exceed ceiling {ceiling}; "
                "pass --allow-increase to raise ceilings",
                file=sys.stderr,
            )
        return 1
    action = "Initialized" if initializing else "Updated"
    print(f"{action} {ratchet_path} with {len(updated)} files ({sum(updated.values())} comments).")
    return 0


def run_check(
    results: dict[str, list[CommentFinding]],
    ratchet_path: Path,
    strict_ratchet: bool,
    root: Path | None = None,
) -> int:
    """Verify no file exceeds its ratchet ceiling and report tightenable entries."""
    if not _ratchet_exists(root, ratchet_path):
        print(
            f"Missing ratchet baseline at {ratchet_path}. "
            "Run: python3 scripts/check_comments.py --update-ratchet",
            file=sys.stderr,
        )
        return 1

    ceilings = load_ratchet(ratchet_path, root)
    violations: list[str] = []
    tightenable: list[tuple[str, int, int]] = []

    for rel, findings in sorted(results.items()):
        non_exempt = [f for f in findings if not f.exempt]
        count = len(non_exempt)
        ceiling = ceilings.get(rel, 0)
        if count > ceiling:
            violations.append(f"{rel}: {count} non-directive comments (ceiling {ceiling})")
            for finding in non_exempt:
                violations.append(f"  {rel}:{finding.line}: {format_comment_preview(finding.text)}")
        elif count < ceiling:
            tightenable.append((rel, count, ceiling))

    for rel, ceiling in sorted(ceilings.items()):
        if rel not in results and ceiling > 0:
            tightenable.append((rel, 0, ceiling))

    for line in violations:
        print(line)

    if tightenable:
        for rel, count, ceiling in tightenable:
            print(f"Notice: {rel} dropped from {ceiling} to {count} non-directive comments.")
        print("Notice: ratchet can be tightened; run: python3 scripts/check_comments.py --update-ratchet")

    if violations:
        return 1
    if strict_ratchet and tightenable:
        print("Strict ratchet check failed: tighten with --update-ratchet.")
        return 1

    total = sum(1 for findings in results.values() for f in findings if not f.exempt)
    print(f"Comment check passed: {len(results)} files scanned, {total} baseline comments allowed.")
    return 0


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""
    parser = argparse.ArgumentParser(description="Enforce a zero-new-comment ratchet across repository code files.")
    parser.add_argument("--root", type=Path, default=REPO, help="Repository root to scan.")
    parser.add_argument("--ratchet", type=Path, default=None, help="Path to comment-ratchet.json.")
    parser.add_argument("--update-ratchet", action="store_true", help="Initialize or tighten the ratchet baseline.")
    parser.add_argument("--allow-increase", action="store_true", help="Allow --update-ratchet to raise ceilings.")
    parser.add_argument("--strict-ratchet", action="store_true", help="Fail if any file is below its ratchet ceiling.")
    parser.add_argument("--estimate", action="store_true", help="Print comment counts and line-shedding estimates.")
    args = parser.parse_args(argv)

    try:
        root = args.root.resolve()
    except (OSError, RuntimeError) as error:
        parser.error(f"cannot resolve --root {args.root} (symlink loop?): {error}")
    ratchet_path = args.ratchet if args.ratchet is not None else (root / "scripts" / "comment-ratchet.json")
    try:
        if not args.estimate:
            _ratchet_location(root, ratchet_path)
        results = scan_repo(root)
        if args.estimate:
            return run_estimate(results)
        if args.update_ratchet:
            return run_update_ratchet(results, ratchet_path, args.allow_increase, root)
        return run_check(results, ratchet_path, args.strict_ratchet, root)
    except (OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
