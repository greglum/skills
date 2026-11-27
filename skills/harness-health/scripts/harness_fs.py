#!/usr/bin/env python3
"""Containment and descriptor-pinned file operations under a harness home directory."""

from __future__ import annotations

import errno
import os
import stat
from pathlib import Path
from typing import Any

MAX_FILE_BYTES = 2 * 1024 * 1024
MAX_SYMLINK_HOPS = 16
DIR_OPEN_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
FILE_OPEN_FLAGS = os.O_RDONLY | os.O_NOFOLLOW | getattr(os, "O_NONBLOCK", 0)


class ContainmentError(OSError):
    """Raised when a path escapes home, is a dangling/looping link, or is non-regular."""


def _close_stack(stack: list[tuple[int, str]]) -> None:
    for fd, _ in stack:
        os.close(fd)


class HomeBoundary:
    """Read-only descriptor boundary pinning all config and rule reads inside ``home``."""

    def __init__(self, home: Path) -> None:
        self.raw_input = Path(home)
        self.raw_abs = Path(os.path.abspath(self.raw_input))
        self.resolved_home: Path = self.raw_input
        self.home_fd: int | None = None

    def open(self) -> HomeBoundary:
        if not self.raw_input.is_dir():
            raise FileNotFoundError(f"home directory not found: {self.raw_input}")
        os.listdir(self.raw_input)
        self.resolved_home = self.raw_input.resolve(strict=True)
        self.home_fd = os.open(self.resolved_home, os.O_RDONLY | os.O_DIRECTORY)
        return self

    def close(self) -> None:
        if self.home_fd is not None:
            os.close(self.home_fd)
            self.home_fd = None

    def __enter__(self) -> HomeBoundary:
        return self.open()

    def __exit__(self, *_: Any) -> None:
        self.close()

    def _normalize_parts(self, raw_parts: tuple[str, ...], display: str) -> tuple[str, ...]:
        parts: list[str] = []
        depth = 0
        for part in raw_parts:
            if part in ("", "."):
                continue
            if "/" in part or os.sep in part or "\x00" in part or Path(part).is_absolute():
                raise ContainmentError(f"path escapes home boundary: {display}")
            if part == "..":
                if depth <= 0:
                    raise ContainmentError(f"path escapes home boundary: {display}")
                depth -= 1
                parts.append(part)
            else:
                depth += 1
                parts.append(part)
        return tuple(parts)

    def rel_from_home(self, raw_path: str) -> tuple[str, ...]:
        """Map relative, ``~/...``, or home-prefixed path strictly to parts inside home."""
        if raw_path == "~":
            return ()
        if raw_path.startswith("~/"):
            rest = raw_path[2:]
            if rest.startswith("/") or os.path.isabs(rest):
                raise ContainmentError(f"path escapes home boundary: {raw_path}")
            return self._normalize_parts(Path(rest).parts, raw_path)
        if raw_path.startswith("~"):
            raise ContainmentError(f"unsupported tilde path outside home: {raw_path}")
        candidate = Path(raw_path)
        if candidate.is_absolute():
            for base in (self.resolved_home, self.raw_abs, self.raw_input):
                if candidate.is_relative_to(base):
                    return self._normalize_parts(candidate.relative_to(base).parts, raw_path)
            raise ContainmentError(f"path outside home boundary: {raw_path}")
        return self._normalize_parts(candidate.parts, raw_path)

    def resolve_relative_ref(self, base_rel: tuple[str, ...], target: str) -> tuple[str, ...]:
        """Resolve an include or symlink target from ``base_rel`` while enforcing home containment."""
        if target.startswith("~") or Path(target).is_absolute():
            return self.rel_from_home(target)
        return self._normalize_parts((*base_rel, *Path(target).parts), target)

    def _walk(
        self, rel_parts: tuple[str, ...], *, want_file: bool
    ) -> tuple[int, tuple[str, ...]] | None:
        if self.home_fd is None:
            raise RuntimeError("HomeBoundary is not open")
        if want_file and not rel_parts:
            raise ContainmentError("home root is a directory, not a file")
        stack: list[tuple[int, str]] = [(os.dup(self.home_fd), "")]
        pending: list[tuple[str, bool]] = [(part, False) for part in rel_parts]
        hops = 0
        try:
            while pending:
                part, from_link = pending.pop(0)
                if part in ("", "."):
                    continue
                if "/" in part or os.sep in part or "\x00" in part or Path(part).is_absolute():
                    raise ContainmentError(f"path escapes home boundary: {'/'.join(rel_parts)}")
                if part == "..":
                    if len(stack) <= 1:
                        raise ContainmentError(f"path escapes home boundary: {'/'.join(rel_parts)}")
                    fd, _ = stack.pop()
                    os.close(fd)
                    continue
                is_last_file = want_file and not pending
                parent_fd = stack[-1][0]
                flags = FILE_OPEN_FLAGS if is_last_file else DIR_OPEN_FLAGS
                try:
                    fd = os.open(part, flags, dir_fd=parent_fd)
                except OSError as exc:
                    if exc.errno in (errno.ELOOP, errno.ENOTDIR):
                        try:
                            lst = os.stat(part, dir_fd=parent_fd, follow_symlinks=False)
                        except FileNotFoundError as missing_exc:
                            if from_link:
                                raise ContainmentError(f"dangling symlink under home: {'/'.join(rel_parts)}") from missing_exc
                            return None
                        if stat.S_ISLNK(lst.st_mode):
                            hops += 1
                            if hops > MAX_SYMLINK_HOPS:
                                raise ContainmentError(f"symlink loop at {'/'.join(rel_parts)}") from exc
                            link_target = os.readlink(part, dir_fd=parent_fd)
                            if Path(link_target).is_absolute():
                                new_rel = self.rel_from_home(link_target)
                                _close_stack(stack)
                                stack = [(os.dup(self.home_fd), "")]
                                pending = [(item, True) for item in new_rel] + pending
                            else:
                                pending = [(item, True) for item in Path(link_target).parts] + pending
                            continue
                        if exc.errno == errno.ENOTDIR:
                            raise ContainmentError(f"non-directory component {part!r} in {'/'.join(rel_parts)}") from exc
                        raise ContainmentError(f"symlink loop at {'/'.join(rel_parts)}") from exc
                    if exc.errno == errno.ENOENT:
                        if from_link:
                            raise ContainmentError(f"dangling symlink under home: {'/'.join(rel_parts)}") from exc
                        return None
                    raise
                if is_last_file:
                    canonical = tuple([name for _, name in stack[1:]] + [part])
                    return fd, canonical
                stack.append((fd, part))
            fd, _ = stack[-1]
            canonical = tuple(name for _, name in stack[1:])
            return os.dup(fd), canonical
        finally:
            _close_stack(stack)

    def open_dir_contained(self, rel_parts: tuple[str, ...]) -> int | None:
        """Open a directory strictly within home; return None only when genuinely absent."""
        found = self._walk(rel_parts, want_file=False)
        if found is None:
            return None
        return found[0]

    def read_file_contained(
        self, rel_parts: tuple[str, ...], *, max_bytes: int = MAX_FILE_BYTES
    ) -> tuple[bytes, tuple[int, int], int, tuple[str, ...]] | None:
        """Open and read a regular file strictly inside home via pinned descriptors."""
        found = self._walk(rel_parts, want_file=True)
        if found is None:
            return None
        fd, canonical = found
        try:
            st = os.fstat(fd)
            if not stat.S_ISREG(st.st_mode):
                raise ContainmentError(f"non-regular file: {'/'.join(rel_parts)}")
            chunks: list[bytes] = []
            total = 0
            while True:
                chunk = os.read(fd, min(65536, max_bytes + 1 - total))
                if not chunk:
                    break
                total += len(chunk)
                if total > max_bytes:
                    raise ContainmentError(f"file exceeds {max_bytes} byte cap: {'/'.join(rel_parts)}")
                chunks.append(chunk)
            return b"".join(chunks), (st.st_dev, st.st_ino), st.st_mode, canonical
        finally:
            os.close(fd)

    def lstat_entry(self, rel_parts: tuple[str, ...]) -> os.stat_result | None:
        """Lstat a leaf entry inside a verified parent dir without following the leaf symlink."""
        if not rel_parts:
            return None
        parent_fd = self.open_dir_contained(rel_parts[:-1])
        if parent_fd is None:
            return None
        try:
            return os.stat(rel_parts[-1], dir_fd=parent_fd, follow_symlinks=False)
        except FileNotFoundError:
            return None
        finally:
            os.close(parent_fd)


def read_external_regular_file(path: Path, *, max_bytes: int = MAX_FILE_BYTES) -> tuple[bytes, int]:
    """Read an explicit regular file using O_NONBLOCK and descriptor fstat verification."""
    flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0)
    fd = os.open(path, flags)
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise ContainmentError(f"non-regular file: {path}")
        chunks: list[bytes] = []
        total = 0
        while True:
            chunk = os.read(fd, min(65536, max_bytes + 1 - total))
            if not chunk:
                break
            total += len(chunk)
            if total > max_bytes:
                raise ContainmentError(f"file exceeds {max_bytes} byte cap: {path}")
            chunks.append(chunk)
        return b"".join(chunks), st.st_mode
    finally:
        os.close(fd)


def is_exec_regular_file_path(path: Path) -> bool:
    """Return True only when ``path`` resolves to an executable regular file, never a FIFO or dir."""
    try:
        st = os.stat(path)
    except OSError:
        return False
    return stat.S_ISREG(st.st_mode) and os.access(path, os.X_OK)
