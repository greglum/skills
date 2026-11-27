#!/usr/bin/env python3
"""Plan, verify, and atomically apply candidate trees and bundles with journaled rollback.

Requires exclusive write ownership of the target directory; POSIX unlink/replace cannot prevent
races with a concurrent same-directory writer.
"""

from __future__ import annotations

import contextlib
import errno
import os
import signal
import stat
import sys
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any

from bundle_manifest import (
    ApplyError,
    bundle_entries,
    bundle_path,
    fd_entry_state,
    file_state,
    flatten_bundle_files,
    tree_files,
    write_fd_atomic,
)
from bundle_manifest import DIR_OPEN_FLAGS  # noqa: F401
from bundle_rollback import (
    Mutation,
    _copy_tree_private,
    _ensure_absent,
    _prepare_rollback_snapshot,
    _rollback_mutations,
    _stat_id,
    open_rel_dir,
    open_verified_dir,
    snapshot_bundle_paths,
    snapshot_tree_states,
    verify_parent_dir,
)


def _target_mode(base_mode: int | None, executable: bool) -> int:
    """Return the live mode with only its executable bits matched to the candidate, or a new file's default."""
    if base_mode is None:
        return 0o755 if executable else 0o644
    if bool(base_mode & 0o111) == executable:
        return base_mode
    return base_mode | stat.S_IXUSR if executable else base_mode & ~0o111


def copy_candidate_file(
    source: Path,
    destination: Path,
    candidate_state: dict[str, Any],
    content: bytes | None = None,
    *,
    parent_fd: int | None = None,
    no_clobber: bool = False,
    before_publish: Callable[[tuple[int, int]], None] | None = None,
    on_published: Callable[[tuple[int, int]], None] | None = None,
    on_aborted: Callable[[], None] | None = None,
    before_replace: Callable[[], None] | None = None,
) -> tuple[int, int]:
    """Copy content atomically, verifying the staged digest; return the staged inode identity."""
    own_fd = open_verified_dir(destination.parent) if parent_fd is None else None
    fd = own_fd if parent_fd is None else parent_fd
    try:
        try:
            dest_stat = os.stat(destination.name, dir_fd=fd, follow_symlinks=False)
        except FileNotFoundError:
            dest_stat = None
        if dest_stat is not None:
            if stat.S_ISLNK(dest_stat.st_mode) or stat.S_ISDIR(dest_stat.st_mode):
                raise ApplyError(f"refusing to replace non-regular target: {destination}")
        return write_fd_atomic(
            fd,
            destination.name,
            destination,
            _target_mode(None if dest_stat is None else stat.S_IMODE(dest_stat.st_mode), candidate_state["executable"]),
            content=content,
            source=None if content is not None else source,
            expected_sha256=candidate_state["sha256"],
            no_clobber=no_clobber,
            before_publish=before_publish,
            on_published=on_published,
            on_aborted=on_aborted,
            before_replace=before_replace,
        )
    finally:
        if own_fd is not None:
            os.close(own_fd)


def _remove_empty_dir_tree(
    parent_fd: int, name: str, rel_prefix: str, mutations: list[Mutation]
) -> None:
    """Recursively remove empty subdirectories below ``rel_prefix`` and ``rel_prefix`` itself if empty."""
    grand_id = _stat_id(os.fstat(parent_fd))
    try:
        st = os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
    except FileNotFoundError:
        return
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode):
        return
    dir_mode = stat.S_IMODE(st.st_mode)
    sub_fd = os.open(name, DIR_OPEN_FLAGS, dir_fd=parent_fd)
    try:
        for child in sorted(os.listdir(sub_fd)):
            cst = os.stat(child, dir_fd=sub_fd, follow_symlinks=False)
            if stat.S_ISDIR(cst.st_mode) and not stat.S_ISLNK(cst.st_mode):
                _remove_empty_dir_tree(sub_fd, child, f"{rel_prefix}/{child}", mutations)
    finally:
        os.close(sub_fd)
    pending_idx = len(mutations)
    mutations.append(Mutation("removed_dir", rel_prefix, grand_id, mode=dir_mode, pending=True))
    try:
        os.rmdir(name, dir_fd=parent_fd)
    except OSError as exc:
        mutations.pop(pending_idx)
        if exc.errno in (errno.ENOTEMPTY, errno.EEXIST, errno.ENOENT):
            return
        raise
    mutations[pending_idx] = Mutation("removed_dir", rel_prefix, grand_id, mode=dir_mode)


@contextlib.contextmanager
def _trap_termination():
    if threading.current_thread() is not threading.main_thread():
        yield (lambda: [], lambda: None)
        return
    sigint = getattr(signal, "SIGINT", None)
    sigs = [s for s in (getattr(signal, "SIGTERM", None), getattr(signal, "SIGHUP", None), sigint) if s is not None]
    prev = {sig: old for sig in sigs if (old := signal.getsignal(sig)) not in (signal.SIG_IGN, None)}
    deferred = [False]
    pending: list[int] = []

    def handle(signum: int, _frame: object) -> None:
        if deferred[0] or sys.exc_info()[0] is not None:
            pending.append(signum)
            return
        deferred[0] = True
        if signum == sigint:
            raise KeyboardInterrupt
        raise SystemExit(128 + signum)

    def begin_rollback() -> list[int]:
        deferred[0] = True
        return pending

    def check_pending() -> None:
        if pending and not deferred[0]:
            deferred[0] = True
            if pending[0] == sigint:
                raise KeyboardInterrupt
            raise SystemExit(128 + pending[0])

    try:
        for sig in prev:
            signal.signal(sig, handle)
        yield (begin_rollback, check_pending)
    finally:
        was_deferred = deferred[0]
        deferred[0] = True
        for sig, old in prev.items():
            signal.signal(sig, old)
        if pending and not was_deferred:
            os.kill(os.getpid(), pending[0])


def _execute_writes_and_deletes(
    target_root: Path,
    candidate_root: Path,
    write_paths: list[str],
    delete_paths: list[str],
    target_files: dict[str, dict[str, Any]],
    candidate_files: dict[str, dict[str, Any]],
    candidate_bytes: dict[str, bytes] | None,
    snapshot: Path,
    *,
    is_bundle: bool,
    expected_modes: dict[str, int],
    selected_paths: list[str] | None = None,
    create_dirs: list[str] | tuple[str, ...] = (),
    delete_dirs: list[str] | tuple[str, ...] = (),
) -> None:
    """Write and delete with drift checks on content, executable state, inode, and full mode; roll back on failure."""
    label = "bundle" if is_bundle else "target"
    mutations: list[Mutation] = []
    with _trap_termination() as (begin_rollback, check_pending):
        try:
            for rel_dir in sorted(create_dirs):
                dir_fd = open_rel_dir(target_root, Path(rel_dir).parts, create=True, mutations=mutations)
                os.close(dir_fd)
                check_pending()
            for relative in write_paths:
                check_pending()
                src = bundle_path(candidate_root, relative) if is_bundle else candidate_root / relative
                dst = bundle_path(target_root, relative) if is_bundle else target_root / relative
                expected, cand = target_files.get(relative), candidate_files[relative]
                payload = candidate_bytes[relative] if candidate_bytes is not None else None
                if payload is None and file_state(src) != cand:
                    raise ApplyError(f"candidate changed before write: {relative}")
                parent_fd, _parent, leaf = verify_parent_dir(target_root, relative, create=True, mutations=mutations)
                try:
                    check_pending()
                    parent_id = _stat_id(os.fstat(parent_fd))
                    cur = fd_entry_state(parent_fd, leaf)
                    if cur is not None:
                        if cur[1] != expected or cur[2] != expected_modes[relative]:
                            raise ApplyError(f"live {label} changed before write: {relative}")
                        kind = "overwritten"
                    elif expected is not None:
                        raise ApplyError(f"live {label} file disappeared before write: {relative}")
                    else:
                        kind = "created_file"
                    pre_sha, pre_mode = (expected["sha256"], cur[2]) if cur is not None else (None, None)
                    written_mode = _target_mode(pre_mode, cand["executable"])

                    def unchanged() -> None:
                        if fd_entry_state(parent_fd, leaf) != cur:
                            raise ApplyError(f"live {label} changed while the candidate was staged: {relative}")

                    pub_idx: int | None = None

                    def mark_pending(sid: tuple[int, int]) -> None:
                        nonlocal pub_idx
                        pub_idx = len(mutations)
                        mutations.append(
                            Mutation(kind, relative, parent_id, sid, cand, pre_mode, pre_sha, written_mode, pending=True)
                        )

                    def mark_committed(sid: tuple[int, int]) -> None:
                        assert pub_idx is not None
                        mutations[pub_idx] = Mutation(kind, relative, parent_id, sid, cand, pre_mode, pre_sha, written_mode)

                    def mark_aborted() -> None:
                        if pub_idx is not None and pub_idx == len(mutations) - 1:
                            mutations.pop(pub_idx)

                    staged_id = copy_candidate_file(
                        src, dst, cand, content=payload, parent_fd=parent_fd, no_clobber=kind == "created_file",
                        before_publish=mark_pending,
                        on_published=mark_committed,
                        on_aborted=mark_aborted,
                        before_replace=unchanged if kind == "overwritten" else None,
                    )
                    post = fd_entry_state(parent_fd, leaf)
                    if post is None or post[0] != staged_id or post[1] != cand or post[2] != written_mode:
                        raise ApplyError(f"candidate state was not preserved while writing: {relative}")
                finally:
                    os.close(parent_fd)
            for relative in delete_paths:
                check_pending()
                parent_fd, _parent, leaf = verify_parent_dir(target_root, relative, create=False)
                try:
                    parent_id = _stat_id(os.fstat(parent_fd))
                    cur = fd_entry_state(parent_fd, leaf)
                    if cur is None or cur[1] != target_files[relative] or cur[2] != expected_modes[relative]:
                        raise ApplyError(f"live {label} changed before delete: {relative}")
                    del_idx = len(mutations)
                    mutations.append(
                        Mutation(
                            "deleted_file", relative, parent_id, mode=cur[2],
                            pre_sha256=target_files[relative]["sha256"], pending=True,
                        )
                    )
                    os.unlink(leaf, dir_fd=parent_fd)
                    mutations[del_idx] = Mutation(
                        "deleted_file", relative, parent_id, mode=cur[2], pre_sha256=target_files[relative]["sha256"]
                    )
                    _ensure_absent(parent_fd, leaf, f"deleted {label} entry still exists: {relative}")
                finally:
                    os.close(parent_fd)
                parts = Path(relative).parts[:-1]
                for depth in range(len(parts), 0, -1):
                    cand_dir = "/".join(parts[:depth])
                    if selected_paths is not None and not any(cand_dir.startswith(sel + "/") for sel in selected_paths):
                        break
                    grand_fd = open_rel_dir(target_root, parts[: depth - 1], create=False)
                    try:
                        grand_id = _stat_id(os.fstat(grand_fd))
                        st = os.stat(parts[depth - 1], dir_fd=grand_fd, follow_symlinks=False)
                        if stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode):
                            break
                        dir_mode = stat.S_IMODE(st.st_mode)
                        rm_idx = len(mutations)
                        mutations.append(Mutation("removed_dir", cand_dir, grand_id, mode=dir_mode, pending=True))
                        try:
                            os.rmdir(parts[depth - 1], dir_fd=grand_fd)
                        except OSError as exc:
                            mutations.pop(rm_idx)
                            if exc.errno in (errno.ENOTEMPTY, errno.EEXIST):
                                break
                            raise
                        mutations[rm_idx] = Mutation("removed_dir", cand_dir, grand_id, mode=dir_mode)
                    finally:
                        os.close(grand_fd)
            for rel_dir in sorted(delete_dirs, key=lambda d: (-len(Path(d).parts), d)):
                check_pending()
                dir_parts = Path(rel_dir).parts
                grand_fd = open_rel_dir(target_root, dir_parts[:-1], create=False)
                try:
                    _remove_empty_dir_tree(grand_fd, dir_parts[-1], rel_dir, mutations)
                finally:
                    os.close(grand_fd)
            check_pending()
        except BaseException as exc:
            pending = begin_rollback()
            failures = _rollback_mutations(target_root, snapshot, mutations)
            if failures:
                raise ApplyError(
                    f"{exc}; rollback left {len(failures)} path(s) unrestored ({'; '.join(failures)}); "
                    f"snapshot retained at {snapshot}"
                ) from exc
            if pending and not isinstance(exc, (SystemExit, KeyboardInterrupt)):
                if pending[0] == getattr(signal, "SIGINT", None):
                    raise KeyboardInterrupt from exc
                raise SystemExit(128 + pending[0]) from exc
            raise


def apply_plan(target: Path, candidate: Path, plan: dict[str, Any], rollback_root: Path | None) -> Path:
    """Apply a validated plan and return the retained rollback snapshot path."""
    expected_target, expected_candidate = plan.get("_target_files"), plan.get("_candidate_files")
    if tree_files(target) != expected_target:
        raise ApplyError("live target changed after the synchronization plan was built")
    if tree_files(candidate) != expected_candidate:
        raise ApplyError("candidate changed after the synchronization plan was built")

    protected_paths = [target, candidate]
    protected_files = [target / r for r in expected_target] + [candidate / r for r in expected_candidate]
    snapshot = _prepare_rollback_snapshot(
        "harden-skill-rollback-", target.name, rollback_root, protected_paths, protected_files
    )
    _copy_tree_private(target, snapshot)
    snapshot_states, snapshot_modes = snapshot_tree_states(snapshot)
    if snapshot_states != expected_target:
        raise ApplyError(f"rollback snapshot does not match the live target: {snapshot}")
    if tree_files(target) != expected_target:
        raise ApplyError("live target changed while the rollback snapshot was created")
    if tree_files(candidate) != expected_candidate:
        raise ApplyError("candidate changed while the rollback snapshot was created")

    _execute_writes_and_deletes(
        target, candidate, plan["write"], plan["delete"], expected_target, expected_candidate,
        plan.get("_candidate_bytes"), snapshot, is_bundle=False, expected_modes=snapshot_modes,
    )
    return snapshot


def apply_bundle_plan(
    target_root: Path, candidate_root: Path, plan: dict[str, Any], rollback_root: Path | None
) -> Path:
    """Apply one selected-path transaction and roll back only recorded mutations."""
    paths = plan["_paths"]
    expected_target, expected_candidate = plan["_target_entries"], plan["_candidate_entries"]
    if bundle_entries(target_root, paths) != expected_target:
        raise ApplyError("live bundle changed after the synchronization plan was built")
    if bundle_entries(candidate_root, paths) != expected_candidate:
        raise ApplyError("candidate bundle changed after the synchronization plan was built")

    protected_paths = [bundle_path(r, rel) for r in (target_root, candidate_root) for rel in paths]
    t_files, c_files = flatten_bundle_files(expected_target), flatten_bundle_files(expected_candidate)
    protected_files = [target_root / r for r in t_files] + [candidate_root / r for r in c_files]
    snapshot = _prepare_rollback_snapshot(
        "harden-skill-bundle-rollback-", "bundle", rollback_root, protected_paths, protected_files
    )
    snapshot_bundle_paths(target_root, paths, snapshot)
    if bundle_entries(snapshot, paths) != expected_target:
        raise ApplyError(f"rollback snapshot does not match the live bundle: {snapshot}")
    snapshot_modes = snapshot_tree_states(snapshot, list(t_files))[1]
    if bundle_entries(target_root, paths) != expected_target:
        raise ApplyError("live bundle changed while the rollback snapshot was created")
    if bundle_entries(candidate_root, paths) != expected_candidate:
        raise ApplyError("candidate bundle changed while the rollback snapshot was created")

    _execute_writes_and_deletes(
        target_root, candidate_root, plan["write"], plan["delete"], t_files, c_files,
        plan.get("_candidate_bytes"), snapshot, is_bundle=True, expected_modes=snapshot_modes,
        selected_paths=paths, create_dirs=plan.get("_create_dirs", ()), delete_dirs=plan.get("_delete_dirs", ()),
    )
    return snapshot
