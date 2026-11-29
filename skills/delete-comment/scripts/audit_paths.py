#!/usr/bin/env python3
"""Path containment, root discovery, and atomic ratchet I/O for comment auditing."""

from __future__ import annotations

import contextlib
import json
import os
import stat
import subprocess
import tempfile
from pathlib import Path
from typing import BinaryIO

try:
    import fcntl
except ImportError:
    fcntl = None

from scanners import ScanError

NOFOLLOW = os.O_NOFOLLOW
DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | NOFOLLOW


def _has_symlink_component(base: Path, rel: Path) -> bool:
    current = base
    if current.is_symlink():
        return True
    for part in rel.parts:
        current = current / part
        if current.is_symlink():
            return True
    return False


def _is_contained(root: Path, rel: str) -> bool:
    path = Path(rel)
    if path.is_absolute() or ".." in path.parts or _has_symlink_component(root, path):
        return False
    return (root / path).resolve().is_relative_to(root.resolve())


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
    parent = _open_dir_chain(base, parts[:-1])
    try:
        fd = os.open(parts[-1], os.O_RDONLY | os.O_NONBLOCK | NOFOLLOW, dir_fd=parent)
    finally:
        os.close(parent)
    if not stat.S_ISREG(os.fstat(fd).st_mode):
        os.close(fd)
        raise ScanError(f"Not a regular file: {base.joinpath(*parts)}")
    return os.fdopen(fd, "rb")


def _open_source(root: Path, rel: str) -> BinaryIO:
    if not _is_contained(root, rel):
        raise ScanError(f"{rel}: refused, symlink component or path outside {root}")
    try:
        return _open_regular(root, Path(rel).parts)
    except OSError as exc:
        raise ScanError(f"{rel}: {exc}") from exc


def _safe_temp_anchors() -> list[tuple[Path, Path]]:
    """Return trusted temp directory anchors only when the configured temp path has no symlinks."""
    anchors: list[tuple[Path, Path]] = []
    for temp in (Path("/tmp"), Path("/var")):
        if temp.exists():
            real = temp.resolve()
            anchors.extend(((temp, real), (real, real)))
    env_tmp = Path(tempfile.gettempdir())
    if env_tmp.is_absolute() and env_tmp.is_dir() and not env_tmp.is_symlink():
        abs_tmp = Path(os.path.abspath(env_tmp))
        real_tmp = env_tmp.resolve()
        if abs_tmp == real_tmp and real_tmp != Path(real_tmp.anchor):
            anchors.append((real_tmp, real_tmp))
    return anchors


def _trusted_base_for(raw: Path) -> tuple[Path, Path]:
    """Return the longest known system or working base prefix matching ``raw``."""
    cwd = Path.cwd()
    candidates: list[Path] = [cwd, cwd.resolve(), *(pair[0] for pair in _safe_temp_anchors()), Path(raw.anchor)]
    matching = [base for base in candidates if raw.is_relative_to(base)]
    best = max(matching, key=lambda base: len(base.parts))
    return best, best.resolve()


def _lexical_target(target: str) -> Path:
    """Build an absolute path without resolving symlinks, rejecting symlinks traversed before '..'."""
    path = Path(target)
    if ".." in path.parts:
        cur = Path(path.anchor) if path.is_absolute() else Path.cwd()
        for part in path.parts:
            if part in ("", ".", path.anchor):
                continue
            if part == "..":
                cur = cur.parent
                continue
            nxt = cur / part
            if nxt.is_symlink():
                raise ScanError(f"Target traverses a symlink: {target}")
            cur = nxt
    return Path(os.path.abspath(target))


def _lexical_probe_dir(target: str) -> Path:
    """Return the deepest non-symlink directory along lexical ``target``."""
    raw = _lexical_target(target)
    prefix, resolved_prefix = _trusted_base_for(raw)
    cur = resolved_prefix
    for part in raw.relative_to(prefix).parts:
        nxt = cur / part
        if nxt.is_symlink() or not nxt.exists():
            break
        cur = nxt
    return cur if cur.is_dir() else cur.parent


def resolve_root(targets: list[str]) -> Path:
    """Resolve the git repository root lexically before following any target symlinks."""
    probe_dir = _lexical_probe_dir(targets[0]) if targets else Path.cwd().resolve()
    try:
        proc = subprocess.run(
            ["git", "--no-optional-locks", "-C", str(probe_dir), "rev-parse", "--show-toplevel"],
            capture_output=True,
            check=False,
        )
        raw_top = proc.stdout[:-1] if proc.stdout.endswith(b"\n") else proc.stdout
        if os.name == "nt" and raw_top.endswith(b"\r"):
            raw_top = raw_top[:-1]
        if proc.returncode == 0 and raw_top:
            return Path(os.fsdecode(raw_top)).resolve()
    except OSError:
        pass
    if not targets:
        return probe_dir
    dirs = [_lexical_probe_dir(t) for t in targets]
    try:
        return Path(os.path.commonpath(dirs)).resolve()
    except ValueError:
        return probe_dir.resolve()


def validate_targets(targets: list[str]) -> None:
    """Ensure every explicit target path exists before scanning."""
    for target in targets:
        if not Path(target).exists():
            raise ScanError(f"Target path not found: {target}")


def target_rel_under_root(root: Path, target: str) -> Path:
    """Return the verified non-symlink relative path of ``target`` under ``root``."""
    raw = _lexical_target(target)
    prefix, resolved_prefix = _trusted_base_for(raw)
    cur = resolved_prefix
    for part in raw.relative_to(prefix).parts:
        cur = cur / part
        if cur.is_symlink():
            raise ScanError(f"Target traverses a symlink: {target}")
    resolved_root = root.resolve()
    resolved_target = cur.resolve()
    if not resolved_target.is_relative_to(resolved_root):
        raise ScanError(f"Target is outside the scan root {root}: {target}")
    if resolved_target == resolved_root:
        return Path(".")
    rel = resolved_target.relative_to(resolved_root)
    if not _is_contained(resolved_root, rel.as_posix()):
        raise ScanError(f"Target traverses a symlink or escapes {root}: {target}")
    return rel


def _ratchet_location(root: Path, ratchet_path: Path) -> tuple[Path, tuple[str, ...]]:
    """Split a ratchet path into a trusted base and parts that must not be symlinks."""
    refusal = f"Ratchet path must not use '..' or traverse a symlink: {ratchet_path}"
    if ".." in ratchet_path.parts:
        raise ValueError(refusal)
    full = Path(os.path.abspath(ratchet_path))
    if ratchet_path.is_symlink() or full.is_symlink():
        raise ValueError(refusal)
    cwd = Path.cwd().resolve()
    if ratchet_path.is_absolute():
        top = root.resolve()
        bases = [(top, top), *_safe_temp_anchors(), *((cwd, cwd),) * (cwd != Path(cwd.anchor)), (Path(full.anchor),) * 2]
        raw_base, base = max(
            (pair for pair in bases if full.is_relative_to(pair[0])),
            key=lambda pair: len(pair[0].parts),
        )
        rel = full.relative_to(raw_base)
    else:
        full = cwd / ratchet_path
        base, rel = cwd, full.relative_to(cwd)
    if not rel.parts or _has_symlink_component(base, rel):
        raise ValueError(refusal)
    return base, rel.parts


def _ratchet_exists(root: Path, ratchet_path: Path) -> bool:
    """Stat the ratchet through the no-follow chain; refuse a non-regular file."""
    base, parts = _ratchet_location(root, ratchet_path)
    try:
        parent = _open_dir_chain(base, parts[:-1])
        try:
            mode = os.stat(parts[-1] if parts else ".", dir_fd=parent, follow_symlinks=False).st_mode
        finally:
            os.close(parent)
    except FileNotFoundError:
        return False
    if not stat.S_ISREG(mode):
        raise ValueError(f"Ratchet path is not a regular file: {ratchet_path}")
    return True


@contextlib.contextmanager
def _ratchet_lock(root: Path, ratchet_path: Path):
    """Serialize read-check-replace updates against an exclusive lock on the pinned parent directory."""
    base, parts = _ratchet_location(root, ratchet_path)
    parent = _open_dir_chain(base, parts[:-1], create=True)
    try:
        if fcntl is not None:
            fcntl.flock(parent, fcntl.LOCK_EX)
        yield
    finally:
        if fcntl is not None:
            try:
                fcntl.flock(parent, fcntl.LOCK_UN)
            except OSError:
                pass
        os.close(parent)


def _write_ratchet(root: Path, ratchet_path: Path, text: str) -> None:
    """Atomically replace the ratchet through a no-follow parent directory descriptor."""
    base, parts = _ratchet_location(root, ratchet_path)
    parent = _open_dir_chain(base, parts[:-1], create=True)
    temp = f".ratchet-{os.urandom(8).hex()}.tmp"
    pending = False
    try:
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


def load_ratchet(path: Path, root: Path) -> dict[str, int]:
    """Load and validate per-file comment ceilings from a ratchet JSON file."""
    with _open_regular(*_ratchet_location(root, path)) as handle:
        raw = handle.read()
    try:
        data = json.loads(raw.decode("utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: invalid JSON: {exc}") from exc
    if not isinstance(data, dict) or "files" not in data or not isinstance(data["files"], dict):
        raise ValueError(f"{path}: expected JSON object with a 'files' map")
    ceilings: dict[str, int] = {}
    for rel, limit in data["files"].items():
        if (
            not isinstance(rel, str)
            or not rel
            or isinstance(limit, bool)
            or not isinstance(limit, int)
            or limit < 0
        ):
            raise ValueError(f"{path}: invalid ceiling entry for {rel!r}: {limit!r}")
        ceilings[rel] = limit
    return ceilings
