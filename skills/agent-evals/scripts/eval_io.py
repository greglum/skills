"""Safe JSON I/O, validation helpers, and atomic file writers for agent-evals."""

from __future__ import annotations

import hashlib
import json
import math
import os
import stat
import tempfile
from pathlib import Path
from typing import Any


def is_text(val: Any) -> bool:
    """Return True when val is a non-empty string."""
    return isinstance(val, str) and bool(val.strip())


def is_finite_number(val: Any) -> bool:
    """Return True when val is a finite int or float (excluding bool)."""
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val)


def require(cond: bool, msg: str) -> None:
    """Raise ValueError(msg) when cond is False."""
    if not cond:
        raise ValueError(msg)


def _reject_nonfinite_constant(token: str) -> Any:
    raise ValueError(f"non-finite JSON constant not allowed: {token}")


def load_json_regular(path: Path) -> Any:
    """Read a regular UTF-8 JSON file without following symlinks, duplicates, or NaN/Inf."""
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    try:
        fd = os.open(path, flags)
    except OSError as exc:
        raise ValueError(f"{path}: cannot open file: {exc}") from exc
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError(f"{path}: must be a regular file")
        with os.fdopen(fd, "rb") as handle:
            fd = -1
            raw = handle.read().decode("utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"{path}: cannot read UTF-8 JSON: {exc}") from exc
    finally:
        if fd >= 0:
            os.close(fd)

    def unique_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
        obj: dict[str, object] = {}
        for key, val in pairs:
            if key in obj:
                raise ValueError(f"{path}: duplicate JSON key {key!r}")
            obj[key] = val
        return obj

    try:
        return json.loads(raw, object_pairs_hook=unique_pairs, parse_constant=_reject_nonfinite_constant)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: invalid JSON: {exc}") from exc


def _trusted_bases() -> list[tuple[Path, Path]]:
    bases: list[tuple[Path, Path]] = []
    for candidate in (Path(tempfile.gettempdir()), Path("/tmp"), Path.cwd()):
        if candidate.exists():
            real = candidate.resolve()
            bases.append((candidate, real))
            if real != candidate:
                bases.append((real, real))
    return bases


def verify_no_symlink_ancestors(path: Path) -> Path:
    """Refuse a symbolic link target or any symlinked parent component below trusted OS roots."""
    raw = path if path.is_absolute() else (Path.cwd() / path)
    base = Path(raw.anchor)
    rel_parts = raw.parts[1:]
    for anchor, real_base in _trusted_bases():
        a_parts = anchor.parts
        if raw.parts[:len(a_parts)] == a_parts:
            base = real_base
            rel_parts = raw.parts[len(a_parts):]
            break
    current = base
    for part in rel_parts:
        if part in ("", "."):
            continue
        if part == "..":
            current = current.parent
            continue
        current = current / part
        if current.is_symlink():
            raise ValueError(f"{current}: refusing to traverse or write symbolic link")
    return current


def write_json_regular(path: Path, payload: Any, *, mode: int | None = None, exclusive: bool = False) -> Path:
    """Write canonical UTF-8 JSON atomically without following symlinks or hard links."""
    target = verify_no_symlink_ancestors(path)
    if target.exists():
        st = target.lstat()
        if stat.S_ISDIR(st.st_mode):
            raise ValueError(f"{target}: output path is a directory")
        if not stat.S_ISREG(st.st_mode):
            raise ValueError(f"{target}: output path is not a regular file")
        if st.st_nlink > 1:
            raise ValueError(f"{target}: refusing to overwrite hard-linked file")
        if exclusive:
            raise ValueError(f"{target}: refusing to overwrite existing file")
    target.parent.mkdir(parents=True, exist_ok=True)
    target = verify_no_symlink_ancestors(target)
    serialized = json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n"
    tmp_path: str | None = None
    try:
        fd, tmp_path = tempfile.mkstemp(prefix=".evalkit-", suffix=".tmp", dir=str(target.parent))
        if mode is not None:
            os.fchmod(fd, mode)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(serialized)
            handle.flush()
            os.fsync(handle.fileno())
        if target.is_symlink():
            raise ValueError(f"{target}: refusing to overwrite symbolic link")
        if exclusive:
            try:
                os.link(tmp_path, target)
            except FileExistsError as exc:
                raise ValueError(f"{target}: destination already exists") from exc
            os.unlink(tmp_path)
            tmp_path = None
        else:
            os.replace(tmp_path, target)
            tmp_path = None
    except OSError as exc:
        raise ValueError(f"{target}: cannot write JSON: {exc}") from exc
    finally:
        if tmp_path is not None:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass
    return target


def canonical_sha256(payload: Any) -> str:
    """Return SHA-256 hex digest of canonical JSON."""
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()
