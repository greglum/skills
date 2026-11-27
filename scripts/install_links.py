"""Directory-descriptor-pinned stale-link discovery, pruning, and path resolution helpers."""

import contextlib
import errno
import os
import shutil
import signal
import stat
import sys
import threading
from pathlib import Path
from typing import Callable, NamedTuple

try:
    import fcntl
except ImportError:
    fcntl = None

REPO = Path(__file__).resolve().parent.parent
SKILLS = REPO / "skills"
AGENTS = ".agents/skills"
CLAUDE = ".claude/skills"
ANTIGRAVITY = ".gemini/config/skills"
ALL_ROOTS = (AGENTS, CLAUDE, ANTIGRAVITY)
_DIR_FLAGS = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_CLOEXEC", 0)
_FILE_FLAGS = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_CLOEXEC", 0)
DIR_FD_SUPPORTED = (
    os.open in os.supports_dir_fd
    and os.stat in os.supports_dir_fd
    and os.stat in os.supports_follow_symlinks
    and os.readlink in os.supports_dir_fd
    and os.unlink in os.supports_dir_fd
)
DIR_FD_OPS_SUPPORTED = (
    {os.open, os.mkdir, os.unlink, os.rmdir, os.symlink, os.readlink, os.rename} <= os.supports_dir_fd
    and os.listdir in os.supports_fd
)
PRUNE_UNAVAILABLE_ERROR = "safe directory-descriptor link pruning is unavailable on this platform"


class StaleLink(NamedTuple):
    link: Path
    reason: str
    parent: Path
    name: str
    raw_target: str
    parent_dev: int
    parent_ino: int
    dev: int
    ino: int
    root: str = ""


def resolve_path(path: Path) -> Path:
    """Resolve path, turning symlink loops into a clean ValueError on Python 3.10+."""
    try:
        return path.resolve()
    except RuntimeError as error:
        raise ValueError(f"symlink loop at {path}") from error
    except OSError as error:
        if error.errno == errno.ELOOP:
            raise ValueError(f"symlink loop at {path}") from error
        raise


def open_pinned_dir(path: Path) -> int:
    """Open a resolved directory without following symlinks on the leaf."""
    return os.open(path, _DIR_FLAGS)


def same_link_raw(pinned_parent: Path, raw: str, source: Path) -> bool:
    """Return True when raw symlink target in pinned_parent resolves to source."""
    try:
        return (pinned_parent / raw).resolve() == source.resolve()
    except (OSError, RuntimeError):
        return False


def _stale_reason(
    target: Path,
    root: str,
    codex_only: set[str],
    skills: Path = SKILLS,
    agents_root: str = AGENTS,
) -> str | None:
    if target.parent != skills:
        return None
    if not (target / "SKILL.md").is_file():
        return "no longer in the catalog"
    if root != agents_root and target.name in codex_only:
        return "Codex-only in harnesses.json"
    return None


def stale_links(
    home: Path,
    codex_only: set[str],
    *,
    skills: Path = SKILLS,
    roots: tuple[str, ...] = ALL_ROOTS,
    agents_root: str = AGENTS,
    dir_fd_supported: bool | None = None,
) -> list[StaleLink]:
    """Find links into this catalog that it no longer installs. Never other links or folders."""
    use_dir_fd = DIR_FD_SUPPORTED and (dir_fd_supported is None or dir_fd_supported)
    skills = resolve_path(skills)
    found, seen = [], set()
    for root in roots:
        directory = home / root
        if not os.path.lexists(directory):
            continue
        try:
            if not stat.S_ISDIR(directory.stat().st_mode):
                continue
        except OSError as error:
            if error.errno == errno.ELOOP:
                raise ValueError(f"symlink loop at {directory}") from error
            continue
        resolved = resolve_path(directory)
        if resolved in seen:
            continue
        seen.add(resolved)
        fd = None
        if use_dir_fd:
            try:
                fd = open_pinned_dir(resolved)
            except OSError:
                continue
        try:
            pstat = os.fstat(fd) if fd is not None else os.stat(resolved)
            entries = sorted(os.listdir(fd)) if fd is not None else sorted(p.name for p in resolved.iterdir())
            for name in entries:
                try:
                    st = _lstat_entry(fd, resolved / name, name)
                except OSError:
                    continue
                if st is None or not stat.S_ISLNK(st.st_mode):
                    continue
                try:
                    raw = _readlink_entry(fd, resolved / name, name)
                    target = (resolved / raw).resolve()
                except (OSError, RuntimeError):
                    continue
                reason = _stale_reason(target, root, codex_only, skills=skills, agents_root=agents_root)
                if reason is not None:
                    found.append(StaleLink(
                        directory / name, reason, resolved, name, raw,
                        pstat.st_dev, pstat.st_ino, st.st_dev, st.st_ino, root,
                    ))
        finally:
            if fd is not None:
                os.close(fd)
    return found


def _same_stale_link(fd: int, entry: StaleLink) -> bool:
    st = os.stat(entry.name, dir_fd=fd, follow_symlinks=False)
    if not stat.S_ISLNK(st.st_mode) or (st.st_dev, st.st_ino) != (entry.dev, entry.ino):
        return False
    return os.readlink(entry.name, dir_fd=fd) == entry.raw_target


def prune_stale_link(
    entry: StaleLink,
    *,
    dir_fd_supported: bool | None = None,
    codex_only: set[str] | None = None,
    codex_only_loader: Callable[[], set[str]] | None = None,
    skills: Path = SKILLS,
    agents_root: str = AGENTS,
) -> bool:
    """Revalidate parent dir, link identity, and staleness via dir_fd under flock before removing; fail closed without dir_fd."""
    use_dir_fd = DIR_FD_SUPPORTED and (dir_fd_supported is None or dir_fd_supported)
    if not use_dir_fd:
        raise ValueError(PRUNE_UNAVAILABLE_ERROR)
    fd = None
    try:
        fd = open_pinned_dir(entry.parent)
        if fcntl is not None:
            fcntl.flock(fd, fcntl.LOCK_EX)
        pstat = os.fstat(fd)
        if (pstat.st_dev, pstat.st_ino) != (entry.parent_dev, entry.parent_ino):
            return False
        try:
            target = (entry.parent / entry.raw_target).resolve()
            resolved_skills = resolve_path(skills)
        except (OSError, RuntimeError, ValueError):
            return False
        if entry.root and (codex_only_loader is not None or codex_only is not None):
            try:
                active = codex_only_loader() if codex_only_loader is not None else codex_only
            except (OSError, ValueError):
                return False
            if active is None or _stale_reason(target, entry.root, active, skills=resolved_skills, agents_root=agents_root) is None:
                return False
        elif entry.reason == "no longer in the catalog":
            if target.parent != resolved_skills or (target / "SKILL.md").is_file():
                return False
        if not _same_stale_link(fd, entry):
            return False
        os.unlink(entry.name, dir_fd=fd)
        return True
    except OSError:
        return False
    finally:
        if fd is not None:
            _unlock_close(fd)


def _lstat_entry(parent_fd: int | None, path: Path, name: str) -> os.stat_result | None:
    try:
        return os.lstat(name, dir_fd=parent_fd) if parent_fd is not None else os.lstat(path)
    except FileNotFoundError:
        return None


def _readlink_entry(parent_fd: int | None, path: Path, name: str) -> str:
    return os.readlink(name, dir_fd=parent_fd) if parent_fd is not None else os.readlink(path)


def _symlink_entry(source: Path, parent_fd: int | None, path: Path, name: str) -> None:
    if parent_fd is not None:
        os.symlink(source, name, dir_fd=parent_fd)
    else:
        os.symlink(source, path)


def _rename_in_parent(parent_fd: int | None, parent: Path, old_name: str, new_name: str) -> None:
    if parent_fd is not None:
        os.rename(old_name, new_name, src_dir_fd=parent_fd, dst_dir_fd=parent_fd)
    else:
        os.rename(parent / old_name, parent / new_name)


def _rmtree_at(parent_fd: int | None, parent: Path, name: str, *, ignore_errors: bool = False) -> None:
    own_fd: int | None = None
    if parent_fd is None and DIR_FD_OPS_SUPPORTED:
        try:
            parent_fd = own_fd = open_pinned_dir(resolve_path(parent))
        except (OSError, ValueError):
            if not ignore_errors:
                raise
            return
    if parent_fd is None:
        shutil.rmtree(parent / name, ignore_errors=ignore_errors)
        return
    try:
        st = os.lstat(name, dir_fd=parent_fd)
        if not stat.S_ISDIR(st.st_mode):
            os.unlink(name, dir_fd=parent_fd)
            return
        dfd = os.open(name, _DIR_FLAGS, dir_fd=parent_fd)
        try:
            try:
                os.fchmod(dfd, 0o700)
            except OSError:
                pass
            for entry in os.listdir(dfd):
                _rmtree_at(dfd, parent / name, entry, ignore_errors=ignore_errors)
        finally:
            os.close(dfd)
        os.rmdir(name, dir_fd=parent_fd)
    except OSError:
        if not ignore_errors:
            raise
    finally:
        if own_fd is not None:
            os.close(own_fd)


def _copytree_fds(src_fd: int, dst_fd: int) -> None:
    wflags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_CLOEXEC", 0)
    for entry in sorted(os.listdir(src_fd)):
        st = os.lstat(entry, dir_fd=src_fd)
        if stat.S_ISLNK(st.st_mode):
            os.symlink(os.readlink(entry, dir_fd=src_fd), entry, dir_fd=dst_fd)
        elif stat.S_ISDIR(st.st_mode):
            csrc = os.open(entry, _DIR_FLAGS, dir_fd=src_fd)
            try:
                _populate_dir(csrc, dst_fd, Path(entry), entry)
            finally:
                os.close(csrc)
        elif stat.S_ISREG(st.st_mode):
            rfd = os.open(entry, _FILE_FLAGS, dir_fd=src_fd)
            try:
                rst = os.fstat(rfd)
                if not stat.S_ISREG(rst.st_mode):
                    raise OSError(errno.EINVAL, f"expected regular file in directory copy: {entry}")
                wfd = os.open(entry, wflags, 0o600, dir_fd=dst_fd)
                try:
                    while chunk := os.read(rfd, 65536):
                        mv = memoryview(chunk)
                        while mv:
                            mv = mv[os.write(wfd, mv):]
                    os.fchmod(wfd, stat.S_IMODE(rst.st_mode))
                finally:
                    os.close(wfd)
            finally:
                os.close(rfd)
        else:
            raise OSError(errno.EINVAL, f"unsupported file type in directory copy: {entry}")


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

    def _abort(signum: int) -> None:
        deferred[0] = True
        raise (KeyboardInterrupt if signum == sigint else SystemExit(128 + signum))

    def handle(signum: int, _frame: object) -> None:
        if deferred[0] or sys.exc_info()[0] is not None:
            pending.append(signum)
            return
        _abort(signum)

    def begin_rollback() -> list[int]:
        deferred[0] = True
        return pending

    def check_pending() -> None:
        if pending and not deferred[0]:
            _abort(pending[0])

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


def _same_id(path: Path, exp: tuple[int, int] | None, fd: int | None = None, name: str = "") -> bool:
    if exp is None:
        return False
    try:
        st = _lstat_entry(fd, path, name) if name else os.lstat(path)
    except OSError:
        return False
    return st is not None and (st.st_dev, st.st_ino) == exp


def _rm_owned(
    pfd: int | None, parent: Path, name: str, eid: tuple[int, int] | None, *, ignore_errors: bool = False
) -> None:
    if _same_id(parent / name, eid, pfd, name):
        _rmtree_at(pfd, parent, name, ignore_errors=ignore_errors)


def _copy_fallback(src: Path, dst: Path) -> tuple[int, int]:
    shutil.copytree(src, dst, symlinks=True)
    st = os.lstat(dst)
    return (st.st_dev, st.st_ino)


def _populate_dir(src_fd: int, dst_parent_fd: int | None, dst_path: Path, dst_name: str) -> tuple[int, int]:
    if dst_parent_fd is not None:
        os.mkdir(dst_name, 0o700, dir_fd=dst_parent_fd)
        dst_fd = os.open(dst_name, _DIR_FLAGS, dir_fd=dst_parent_fd)
    else:
        os.mkdir(dst_path, 0o700)
        dst_fd = open_pinned_dir(dst_path)
    st = os.fstat(dst_fd)
    did = (st.st_dev, st.st_ino)
    try:
        _copytree_fds(src_fd, dst_fd)
        os.fchmod(dst_fd, stat.S_IMODE(os.fstat(src_fd).st_mode))
    except BaseException:
        os.close(dst_fd)
        _rm_owned(dst_parent_fd, dst_path.parent, dst_name, did, ignore_errors=True)
        raise
    os.close(dst_fd)
    return did


def _copytree_from_fd(src_parent_fd: int | None, src_path: Path, src_name: str, dst_dir: Path) -> tuple[int, int]:
    if src_parent_fd is None:
        return _copy_fallback(src_path, dst_dir)
    src_fd = os.open(src_name, _DIR_FLAGS, dir_fd=src_parent_fd)
    try:
        return _populate_dir(src_fd, None, dst_dir, dst_dir.name)
    finally:
        os.close(src_fd)


def _copytree_to_fd(src_dir: Path, dst_parent_fd: int | None, dst_path: Path, dst_name: str) -> tuple[int, int]:
    if dst_parent_fd is None:
        return _copy_fallback(src_dir, dst_path)
    src_fd = os.open(src_dir, _DIR_FLAGS)
    try:
        return _populate_dir(src_fd, dst_parent_fd, dst_path, dst_name)
    finally:
        os.close(src_fd)


def restore_archived_dir(
    archived: Path, dest: Path, *, parent_fd: int | None = None, name: str | None = None
) -> None:
    """Restore an archived skill directory atomically inside parent_fd, copying on EXDEV."""
    if name is None:
        parent_fd = None
    target = name or dest.name
    if _lstat_entry(parent_fd, dest, target) is not None or not os.path.lexists(archived):
        return
    try:
        if parent_fd is not None:
            os.rename(archived, target, dst_dir_fd=parent_fd)
        else:
            os.rename(archived, dest)
        return
    except OSError as exc:
        if exc.errno != errno.EXDEV:
            raise
    dp, tn = dest.parent, f".restore-{dest.name}-{os.urandom(6).hex()}"
    tid: tuple[int, int] | None = None
    try:
        tid = _copytree_to_fd(archived, parent_fd, dp / tn, tn)
        if _lstat_entry(parent_fd, dest, target) is not None:
            _rm_owned(parent_fd, dp, tn, tid)
            return
        _rename_in_parent(parent_fd, dp, tn, target)
    except BaseException:
        _rm_owned(parent_fd, dp, tn, tid, ignore_errors=True)
        raise
    _rmtree_at(None, archived.parent, archived.name)


def _unlock_close(fd: int) -> None:
    if fcntl is not None:
        try:
            fcntl.flock(fd, fcntl.LOCK_UN)
        except OSError:
            pass
    os.close(fd)


def link_agents_locked(
    name: str,
    source: Path,
    dest: Path,
    archive: Path,
    *,
    dir_fd_supported: bool,
    same_tree_fn: Callable[[Path, Path], bool],
) -> str:
    """Pin parent_fd under flock, archive identical dir safely, and symlink source."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    pdir = resolve_path(dest.parent)
    pdst = pdir / name
    parent_fd = open_pinned_dir(pdir)
    fd_arg = parent_fd if (dir_fd_supported and DIR_FD_OPS_SUPPORTED) else None
    try:
        if fcntl is not None:
            fcntl.flock(parent_fd, fcntl.LOCK_EX)
        st = _lstat_entry(fd_arg, pdst, name)
        if st is not None:
            if stat.S_ISLNK(st.st_mode):
                raw = _readlink_entry(fd_arg, pdst, name)
                return "ok" if same_link_raw(pdir, raw, source) else f"conflict: {dest} links to {raw}"
            if not os.path.samestat(os.fstat(parent_fd), os.stat(pdir)):
                raise OSError(errno.ENOTDIR, "destination directory changed under lock", str(dest.parent))
            if not stat.S_ISDIR(st.st_mode) or not same_tree_fn(pdst, source):
                return f"conflict: {dest} differs from the catalog; copy its edits into {source} first"
            archive.mkdir(parents=True, exist_ok=True)
            archived = resolve_path(archive) / name
            dup_err = "archive target already exists"
            if os.path.lexists(archived):
                raise FileExistsError(errno.EEXIST, dup_err, str(archived))
            uid = os.urandom(6).hex()
            s_name = f".archive-{name}-{uid}"
            sp, ar = pdir / s_name, archived.parent
            tmp = ar / f".copy-{name}-{uid}"
            linked = False
            s_id = a_id = (st.st_dev, st.st_ino)
            t_id: tuple[int, int] | None = None
            with _trap_termination() as (begin_rollback, check_pending):
                try:
                    _rename_in_parent(fd_arg, pdir, name, s_name)
                    check_pending()
                    try:
                        if fd_arg is not None:
                            os.rename(s_name, archived, src_dir_fd=fd_arg)
                        else:
                            os.rename(sp, archived)
                    except OSError as exc:
                        if exc.errno != errno.EXDEV:
                            raise
                        check_pending()
                        t_id = _copytree_from_fd(fd_arg, sp, s_name, tmp)
                        check_pending()
                        if os.path.lexists(archived):
                            raise FileExistsError(errno.EEXIST, dup_err, str(archived))
                        a_id = t_id
                        os.rename(tmp, archived)
                    check_pending()
                    _symlink_entry(source, fd_arg, pdst, name)
                    linked = True
                except BaseException:
                    begin_rollback()
                    _rm_owned(None, ar, tmp.name, t_id, ignore_errors=True)
                    if not linked:
                        s_ok = _same_id(sp, s_id, fd_arg, s_name)
                        a_ok = _same_id(archived, a_id)
                        if _lstat_entry(fd_arg, pdst, name) is None:
                            if s_ok:
                                _rename_in_parent(fd_arg, pdir, s_name, name)
                                if a_ok:
                                    _rmtree_at(None, ar, archived.name, ignore_errors=True)
                            elif a_ok:
                                restore_archived_dir(archived, pdst, parent_fd=fd_arg, name=name)
                        elif s_ok and a_ok:
                            _rmtree_at(fd_arg, pdir, s_name, ignore_errors=True)
                    raise
            _rm_owned(fd_arg, pdir, s_name, s_id, ignore_errors=True)
            return f"linked (archived the identical copy to {archive / name})"
        _symlink_entry(source, fd_arg, pdst, name)
        return "linked"
    except OSError as error:
        for attr in ("filename", "filename2"):
            if getattr(error, attr, None) == name:
                setattr(error, attr, str(dest))
        raise
    finally:
        _unlock_close(parent_fd)
