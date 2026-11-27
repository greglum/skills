#!/usr/bin/env python3
"""Open contained directories, snapshot live state, and roll back recorded apply mutations.

Requires exclusive write ownership of the target directory; POSIX unlink/replace cannot prevent
races with a concurrent same-directory writer.
"""

from __future__ import annotations

import os
import stat
import tempfile
from pathlib import Path
from typing import Any, NamedTuple

from bundle_manifest import (
    DIR_OPEN_FLAGS,
    FILE_OPEN_FLAGS,
    STAGE_OPEN_FLAGS,
    ApplyError,
    _read_fd,
    _validated_tree_paths,
    _write_all,
    bundle_path,
    fd_entry_state,
    guard_output_path,
    write_fd_atomic,
)

HAS_DIR_FD = (
    os.open in os.supports_dir_fd
    and os.rename in os.supports_dir_fd
    and os.stat in os.supports_dir_fd
    and os.stat in os.supports_follow_symlinks
)


class Mutation(NamedTuple):
    """Applied filesystem mutation with parent identity, post-apply state and mode, and pre-apply digest and mode."""

    kind: str
    relative: str
    parent_id: tuple[int, int]
    entry_id: tuple[int, int] | None = None
    post_state: dict[str, Any] | None = None
    mode: int | None = None
    pre_sha256: str | None = None
    post_mode: int | None = None
    pending: bool = False


def _stat_id(st: os.stat_result) -> tuple[int, int]:
    return st.st_dev, st.st_ino


def open_verified_dir(directory: Path) -> int:
    """Open directory with O_DIRECTORY|O_NOFOLLOW and verify identity via fstat/lstat."""
    if not HAS_DIR_FD:
        raise ApplyError("platform does not support directory-descriptor containment")
    try:
        dir_fd = os.open(directory, DIR_OPEN_FLAGS)
    except OSError as exc:
        raise ApplyError(f"unsafe or missing target directory: {directory}") from exc
    try:
        dir_stat, path_stat = os.fstat(dir_fd), directory.lstat()
    except OSError as exc:
        os.close(dir_fd)
        raise ApplyError(f"cannot stat target directory: {directory}") from exc
    if stat.S_ISLNK(path_stat.st_mode) or not os.path.samestat(dir_stat, path_stat):
        os.close(dir_fd)
        raise ApplyError(f"target directory changed or is a symbolic link: {directory}")
    return dir_fd


def open_rel_dir(
    root: Path, parts: tuple[str, ...], *, create: bool = False, mutations: list[Mutation] | None = None
) -> int:
    """Walk components under root by dir_fd without traversing symlinks."""
    cur_fd = open_verified_dir(root)
    current = root
    for part in parts:
        current = current / part
        try:
            next_fd = os.open(part, DIR_OPEN_FLAGS, dir_fd=cur_fd)
        except FileNotFoundError as exc:
            if not create:
                os.close(cur_fd)
                raise ApplyError(f"live target directory disappeared: {current}") from exc
            parent_id = _stat_id(os.fstat(cur_fd))
            rel_posix = current.relative_to(root).as_posix()
            pending_idx: int | None = None
            if mutations is not None:
                pending_idx = len(mutations)
                mutations.append(Mutation("created_dir", rel_posix, parent_id, pending=True))
            try:
                os.mkdir(part, dir_fd=cur_fd)
            except OSError as mkdir_exc:
                if pending_idx is not None:
                    mutations.pop(pending_idx)
                os.close(cur_fd)
                raise ApplyError(f"cannot create target directory: {current}") from mkdir_exc
            try:
                next_fd = os.open(part, DIR_OPEN_FLAGS, dir_fd=cur_fd)
            except OSError as open_exc:
                os.close(cur_fd)
                raise ApplyError(f"symbolic links or non-directories are not allowed: {current}") from open_exc
            if pending_idx is not None:
                mutations[pending_idx] = Mutation("created_dir", rel_posix, parent_id, _stat_id(os.fstat(next_fd)))
        except OSError as exc:
            os.close(cur_fd)
            raise ApplyError(f"symbolic links or non-directories are not allowed: {current}") from exc
        os.close(cur_fd)
        cur_fd = next_fd
    return cur_fd


def verify_parent_dir(
    root: Path, relative: str, *, create: bool, mutations: list[Mutation] | None = None
) -> tuple[int, Path, str]:
    """Open verified parent_fd for relative and ensure leaf is not a symlink or directory."""
    parts = Path(relative).parts
    parent_fd = open_rel_dir(root, parts[:-1], create=create, mutations=mutations)
    current, leaf = root.joinpath(*parts[:-1]), parts[-1]
    try:
        leaf_stat = os.stat(leaf, dir_fd=parent_fd, follow_symlinks=False)
    except FileNotFoundError:
        return parent_fd, current, leaf
    except OSError as exc:
        os.close(parent_fd)
        raise ApplyError(f"cannot inspect target entry: {current / leaf}") from exc
    if stat.S_ISLNK(leaf_stat.st_mode) or stat.S_ISDIR(leaf_stat.st_mode):
        os.close(parent_fd)
        raise ApplyError(f"target path is a symbolic link or directory: {current / leaf}")
    return parent_fd, current, leaf


def _mkdir_private(directory: Path) -> None:
    missing: list[Path] = []
    probe = directory
    while not probe.exists():
        missing.append(probe)
        probe = probe.parent
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    for created in reversed(missing):
        os.chmod(created, 0o700)


def _prepare_rollback_snapshot(
    prefix: str,
    snapshot_name: str,
    rollback_root: Path | None,
    protected_paths: list[Path],
    protected_files: list[Path],
) -> Path:
    if rollback_root is None:
        base = guard_output_path(Path(tempfile.gettempdir()), protected_paths, [])
    else:
        base = guard_output_path(rollback_root, protected_paths, protected_files)
        _mkdir_private(base)
    run_dir = Path(tempfile.mkdtemp(prefix=prefix, dir=base))
    os.chmod(run_dir, 0o700)
    snapshot = guard_output_path(run_dir / snapshot_name, protected_paths, protected_files)
    if snapshot.exists():
        raise ApplyError(f"rollback snapshot already exists: {snapshot}")
    return snapshot


def _copy_file_fd(src_fd: int, name: str, dst_fd: int, label: str) -> None:
    """Copy one regular file between pinned directories without following links, keeping its mode."""
    st, _state, data = _read_fd(os.open(name, FILE_OPEN_FLAGS, dir_fd=src_fd), label)
    out = os.open(name, STAGE_OPEN_FLAGS, 0o600, dir_fd=dst_fd)
    try:
        _write_all(out, data)
        os.fchmod(out, stat.S_IMODE(st.st_mode))
    finally:
        os.close(out)


def _copy_dir_fd(src_fd: int, dst_fd: int, label: str, names: list[str] | None = None) -> None:
    """Copy entries between pinned directories, refusing links and special files at any depth."""
    for name in sorted(os.listdir(src_fd)) if names is None else names:
        where = f"{label}/{name}" if label else name
        try:
            st = os.stat(name, dir_fd=src_fd, follow_symlinks=False)
            if stat.S_ISREG(st.st_mode):
                _copy_file_fd(src_fd, name, dst_fd, where)
                continue
            if not stat.S_ISDIR(st.st_mode):
                raise ApplyError(f"symbolic links or special files cannot be snapshotted: {where}")
            child = os.open(name, DIR_OPEN_FLAGS, dir_fd=src_fd)
            try:
                os.mkdir(name, 0o700, dir_fd=dst_fd)
                out = os.open(name, DIR_OPEN_FLAGS, dir_fd=dst_fd)
                try:
                    _copy_dir_fd(child, out, where)
                    os.fchmod(out, stat.S_IMODE(os.fstat(child).st_mode))
                finally:
                    os.close(out)
            finally:
                os.close(child)
        except OSError as exc:
            raise ApplyError(f"cannot snapshot {where}: {exc}") from exc


def _copy_tree_private(source: Path, destination: Path) -> None:
    destination.mkdir(mode=0o700, exist_ok=False)
    os.chmod(destination, 0o700)
    src_fd = open_verified_dir(source)
    try:
        dst_fd = open_verified_dir(destination)
        try:
            _copy_dir_fd(src_fd, dst_fd, source.name)
        finally:
            os.close(dst_fd)
    finally:
        os.close(src_fd)


def _open_verified_parent(
    root: Path,
    parts: tuple[str, ...],
    expected_id: tuple[int, int],
) -> int:
    parent_fd = open_rel_dir(root, parts, create=False)
    try:
        if _stat_id(os.fstat(parent_fd)) != expected_id:
            raise ApplyError(f"rollback parent directory identity changed: {root.joinpath(*parts)}")
        return parent_fd
    except Exception:
        os.close(parent_fd)
        raise


def _ensure_absent(parent_fd: int, leaf: str, message: str) -> None:
    try:
        os.stat(leaf, dir_fd=parent_fd, follow_symlinks=False)
    except FileNotFoundError:
        return
    raise ApplyError(message)


def _restore_snapshot_file(
    parent_fd: int, snapshot: Path, mut: Mutation, dest: Path, no_clobber: bool, check=None
) -> None:
    """Restore one snapshot file with its pre-apply mode only when its staged bytes match the pre-apply digest."""
    snap_file = snapshot / mut.relative
    snap_mode = stat.S_IMODE(snap_file.stat().st_mode) if mut.mode is None else mut.mode
    write_fd_atomic(
        parent_fd, dest.name, dest, snap_mode, source=snap_file, expected_sha256=mut.pre_sha256,
        no_clobber=no_clobber, before_replace=check,
    )


def _undo_mutation(root: Path, snapshot: Path, mut: Mutation, recreated: dict[str, tuple[int, int]]) -> None:
    kind, relative = mut.kind, mut.relative
    parts = Path(relative).parts
    expected_parent = recreated.get("/".join(parts[:-1]), mut.parent_id)
    parent_fd = _open_verified_parent(root, parts[:-1], expected_parent)
    leaf = parts[-1]
    dest = root / relative
    try:
        if kind == "removed_dir":
            if mut.pending:
                try:
                    st = os.stat(leaf, dir_fd=parent_fd, follow_symlinks=False)
                except FileNotFoundError:
                    st = None
                if st is not None:
                    if stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode):
                        raise ApplyError(f"cannot restore removed directory over existing entry: {dest}")
                    recreated[relative] = _stat_id(st)
                    return
            _ensure_absent(parent_fd, leaf, f"cannot restore removed directory over existing entry: {dest}")
            os.mkdir(leaf, 0o777 if mut.mode is None else mut.mode, dir_fd=parent_fd)
            new_fd = os.open(leaf, DIR_OPEN_FLAGS, dir_fd=parent_fd)
            try:
                if mut.mode is not None:
                    os.fchmod(new_fd, mut.mode)
                recreated[relative] = _stat_id(os.fstat(new_fd))
            finally:
                os.close(new_fd)
        elif kind == "deleted_file":
            if mut.pending:
                cur = fd_entry_state(parent_fd, leaf)
                if cur is not None and cur[1]["sha256"] == mut.pre_sha256 and cur[2] == mut.mode:
                    return
            _restore_snapshot_file(parent_fd, snapshot, mut, dest, True)
        elif kind in {"overwritten", "created_file"}:
            if mut.pending:
                cur = fd_entry_state(parent_fd, leaf)
                if kind == "created_file" and cur is None:
                    return
                if (
                    kind == "overwritten"
                    and cur is not None
                    and cur[0] != mut.entry_id
                    and cur[1]["sha256"] == mut.pre_sha256
                    and cur[2] == mut.mode
                ):
                    return
            def check() -> None:
                cur = fd_entry_state(parent_fd, leaf)
                if cur is None:
                    raise ApplyError(f"rollback target disappeared after apply: {dest}")
                if cur[0] != mut.entry_id or cur[1] != mut.post_state or mut.post_mode not in (None, cur[2]):
                    raise ApplyError(f"rollback target changed after apply: {dest}")
            check()
            if kind == "overwritten":
                _restore_snapshot_file(parent_fd, snapshot, mut, dest, False, check)
            else:
                os.unlink(leaf, dir_fd=parent_fd)
        elif kind == "created_dir":
            try:
                st = os.stat(leaf, dir_fd=parent_fd, follow_symlinks=False)
            except FileNotFoundError as exc:
                if mut.pending:
                    return
                raise ApplyError(f"created directory disappeared after apply: {dest}") from exc
            if stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode):
                raise ApplyError(f"created directory changed after apply: {dest}")
            if mut.entry_id is not None and _stat_id(st) != mut.entry_id:
                raise ApplyError(f"created directory changed after apply: {dest}")
            os.rmdir(leaf, dir_fd=parent_fd)
    finally:
        os.close(parent_fd)


def _rollback_mutations(root: Path, snapshot: Path, mutations: list[Mutation]) -> list[str]:
    """Undo every safe mutation in reverse order and return the paths that stayed unrestored."""
    recreated: dict[str, tuple[int, int]] = {}
    failed_dirs: set[str] = set()
    failures: list[str] = []
    for mut in reversed(mutations):
        parts = Path(mut.relative).parts[:-1]
        if any("/".join(parts[:i]) in failed_dirs for i in range(1, len(parts) + 1)):
            failures.append(f"{mut.relative}: skipped rollback beneath unrestored directory")
            continue
        try:
            _undo_mutation(root, snapshot, mut, recreated)
        except (ApplyError, OSError) as exc:
            if mut.kind == "removed_dir":
                failed_dirs.add(mut.relative)
            failures.append(f"{mut.relative}: {exc}")
    return failures


def snapshot_bundle_paths(root: Path, paths: list[str], snapshot: Path) -> None:
    """Copy the selected live state, including post-snapshot additions, for rollback."""
    snapshot.mkdir(mode=0o700, parents=True, exist_ok=False)
    os.chmod(snapshot, 0o700)
    for relative in paths:
        if not bundle_path(root, relative).exists():
            continue
        parts = Path(relative).parts
        src_fd = open_rel_dir(root, parts[:-1])
        try:
            dst_fd = open_rel_dir(snapshot, parts[:-1], create=True)
            try:
                _copy_dir_fd(src_fd, dst_fd, "/".join(parts[:-1]), [parts[-1]])
            finally:
                os.close(dst_fd)
        finally:
            os.close(src_fd)


def snapshot_tree_states(
    snapshot: Path, relatives: list[str] | None = None
) -> tuple[dict[str, dict[str, Any]], dict[str, int]]:
    """Return snapshot file states, as ``tree_files`` would, and modes read through contained descriptors."""
    states: dict[str, dict[str, Any]] = {}
    modes: dict[str, int] = {}
    if relatives is None:
        relatives = [path.relative_to(snapshot).as_posix() for path in _validated_tree_paths(snapshot)]
    for relative in relatives:
        parent_fd = open_rel_dir(snapshot, Path(relative).parts[:-1])
        try:
            entry = fd_entry_state(parent_fd, Path(relative).name)
        finally:
            os.close(parent_fd)
        if entry is None:
            raise ApplyError(f"rollback snapshot file disappeared: {relative}")
        states[relative], modes[relative] = entry[1], entry[2]
    return states, modes
