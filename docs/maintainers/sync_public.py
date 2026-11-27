#!/usr/bin/env python3
"""Preview or apply a committed source snapshot to a clean public checkout.

Never mutates source; requires exclusive write ownership of target.
"""

import argparse
import errno
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import secrets
import stat
import subprocess
import tarfile
import tempfile
from typing import NamedTuple
import unicodedata

PUBLIC_REMOTES = {
    "https://github.com/greglum/agent-toolkit.git",
    "https://github.com/greglum/agent-toolkit",
}
SOURCE = Path(__file__).resolve().parents[2]
PUBLIC_ONLY = {".github/workflows/check.yml"}
NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)
CLOEXEC = getattr(os, "O_CLOEXEC", 0)
DIR_FLAGS = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | CLOEXEC
READ_NOFOLLOW = os.O_RDONLY | NOFOLLOW | CLOEXEC | getattr(os, "O_NONBLOCK", 0)
GIT_KEEP_ENV = ("GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM", "GIT_CONFIG_NOSYSTEM")


def git(root, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") or k in GIT_KEEP_ENV}
    env["GIT_NO_REPLACE_OBJECTS"] = "1"
    return subprocess.check_output(
        ["git", "--no-pager", "--no-optional-locks", "-c", "core.fsmonitor=false", "-C", str(root), *args],
        env=env,
    )


def _filter_disable_args(root: Path) -> list[str]:
    args: list[str] = []
    seen: set[tuple[str, str]] = set()
    for rec in git(root, "config", "--includes", "--null", "--list").split(b"\x00"):
        key = rec.split(b"\n", 1)[0].decode("utf-8", "surrogateescape")
        if "." not in key:
            continue
        sec, rest = key.split(".", 1)
        if "." not in rest:
            continue
        subsec, var = rest.rsplit(".", 1)
        var_low = var.lower()
        if sec.lower() != "filter" or var_low not in ("clean", "process", "smudge"):
            continue
        if "=" in key or "\n" in key:
            raise ValueError(f"Unsupported filter config key: {key}")
        for name, val in ((f"filter.{subsec}.{var_low}", ""), (f"filter.{subsec}.required", "false")):
            tag = (subsec, name.rsplit(".", 1)[1])
            if tag not in seen:
                seen.add(tag)
                args.extend(["-c", f"{name}={val}"])
    return args


def resolve_path(path: Path, *, strict: bool = False) -> Path:
    """Resolve path, turning symlink loops into a clean ValueError on Python 3.10+."""
    try:
        return path.resolve(strict=strict)
    except RuntimeError as error:
        raise ValueError(f"symlink loop at {path}") from error
    except OSError as error:
        if error.errno == errno.ELOOP:
            raise ValueError(f"symlink loop at {path}") from error
        raise


class Staged(NamedTuple):
    """Staged temp file identity and final mode."""

    tmp_name: str
    dev: int
    ino: int
    sha256: str
    mode: int


def _fold(text: str) -> str:
    return unicodedata.normalize("NFD", unicodedata.normalize("NFD", text).casefold())


def check_case_collisions(paths) -> None:
    """Reject case- or Unicode-colliding paths."""
    seen: dict[str, tuple[str, bool]] = {}
    for name in sorted(paths):
        parts = PurePosixPath(name).parts
        for depth in range(1, len(parts) + 1):
            entry = ("/".join(parts[:depth]), depth < len(parts))
            existing = seen.setdefault(_fold(entry[0]), entry)
            if existing != entry:
                first, second = (path + "/" * is_dir for path, is_dir in (existing, entry))
                raise ValueError(f"Case-insensitive path collision: {first} and {second}")


def open_root_dir(root: Path) -> int:
    """Open verified checkout root dir with O_DIRECTORY | O_NOFOLLOW."""
    return os.open(resolve_path(root, strict=True), DIR_FLAGS | NOFOLLOW)


def open_dir_nofollow(root: Path | int, rel_parts: tuple[str, ...], *, create: bool = False) -> int:
    """Open root or dup root fd and walk rel_parts with O_NOFOLLOW | O_DIRECTORY."""
    fd = os.dup(root) if isinstance(root, int) else open_root_dir(root)
    try:
        for part in rel_parts:
            if create:
                try:
                    os.mkdir(part, dir_fd=fd)
                except FileExistsError:
                    pass
            try:
                next_fd = os.open(part, DIR_FLAGS | NOFOLLOW, dir_fd=fd)
            except OSError as error:
                if error.errno in (errno.ELOOP, errno.ENOTDIR):
                    joined = "/".join(rel_parts)
                    raise ValueError(f"Target path traverses a symlink or non-directory: {joined}") from error
                raise
            os.close(fd)
            fd = next_fd
    except BaseException:
        os.close(fd)
        raise
    return fd


def _assert_regular_or_missing(parent_fd: int, leaf: str, name: str, *, require_exists: bool) -> None:
    try:
        st = os.stat(leaf, dir_fd=parent_fd, follow_symlinks=False)
    except FileNotFoundError as error:
        if require_exists:
            raise ValueError(f"Unsupported tracked removal: {name}") from error
        return
    if not stat.S_ISREG(st.st_mode):
        label = "Unsupported tracked removal" if require_exists else "Target leaf is not a regular file"
        raise ValueError(f"{label}: {name}")


def _read_target_nofollow(root_fd: int, name: str) -> tuple[bytes, int] | None:
    """Read regular file and mode via O_NOFOLLOW | O_NONBLOCK without blocking."""
    rel = PurePosixPath(name)
    try:
        parent_fd = open_dir_nofollow(root_fd, rel.parts[:-1], create=False)
    except FileNotFoundError:
        return None
    try:
        try:
            fd = os.open(rel.name, READ_NOFOLLOW, dir_fd=parent_fd)
        except FileNotFoundError:
            return None
        except OSError as error:
            if error.errno == errno.ELOOP:
                raise ValueError(f"Target path traverses a symlink: {name}") from error
            if error.errno in (errno.EISDIR, errno.ENXIO):
                raise ValueError(f"Snapshot would overwrite an unmanaged path: {name}") from error
            raise
        try:
            st = os.fstat(fd)
            if not stat.S_ISREG(st.st_mode):
                raise ValueError(f"Snapshot would overwrite an unmanaged path: {name}")
            chunks = []
            while chunk := os.read(fd, 1 << 20):
                chunks.append(chunk)
            return b"".join(chunks), st.st_mode
        finally:
            os.close(fd)
    finally:
        os.close(parent_fd)


def _fd_identity(fd: int) -> tuple[os.stat_result, str]:
    """Return fstat and content SHA-256 for open fd."""
    st = os.fstat(fd)
    if not stat.S_ISREG(st.st_mode):
        return st, ""
    digest = hashlib.sha256()
    while chunk := os.read(fd, 1 << 20):
        digest.update(chunk)
    return os.fstat(fd), digest.hexdigest()


def _read_regular_identity(
    parent_fd: int, leaf: str, name: str,
    missing_msg: str = "Unsupported tracked removal",
    link_msg: str = "Target path traverses a symlink",
    special_msg: str = "Unsupported tracked removal",
) -> tuple[str, int]:
    """Read leaf digest and mode under parent_fd via O_NOFOLLOW."""
    try:
        fd = os.open(leaf, READ_NOFOLLOW, dir_fd=parent_fd)
    except FileNotFoundError as error:
        raise ValueError(f"{missing_msg}: {name}") from error
    except OSError as error:
        if error.errno == errno.ELOOP:
            raise ValueError(f"{link_msg}: {name}") from error
        if error.errno in (errno.EISDIR, errno.ENXIO):
            raise ValueError(f"{special_msg}: {name}") from error
        raise
    try:
        st, digest = _fd_identity(fd)
    finally:
        os.close(fd)
    if not stat.S_ISREG(st.st_mode):
        raise ValueError(f"{special_msg}: {name}")
    return digest, stat.S_IMODE(st.st_mode)


def stage_file(target: Path | int, name: str, data: bytes, mode: int) -> Staged:
    """Write data to 0o600 temp sibling under parent_fd; return identity."""
    rel = PurePosixPath(name)
    parent_fd = open_dir_nofollow(target, rel.parts[:-1], create=True)
    tmp_name = f".sync-public-{secrets.token_hex(8)}.tmp"
    created = False
    try:
        _assert_regular_or_missing(parent_fd, rel.name, name, require_exists=False)
        tmp_fd = os.open(tmp_name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | NOFOLLOW | CLOEXEC, 0o600, dir_fd=parent_fd)
        created = True
        with os.fdopen(tmp_fd, "wb") as handle:
            os.fchmod(handle.fileno(), 0o600)
            handle.write(data)
            handle.flush()
            st = os.fstat(handle.fileno())
        return Staged(tmp_name, st.st_dev, st.st_ino, hashlib.sha256(data).hexdigest(), mode)
    except BaseException:
        if created:
            try:
                os.unlink(tmp_name, dir_fd=parent_fd)
            except FileNotFoundError:
                pass
        raise
    finally:
        os.close(parent_fd)


def _check_leaf(parent_fd: int, leaf: str, staged: Staged, message: str, *, before_replace: bool) -> None:
    """Verify staged inode or leaf digest and mode under parent_fd."""
    try:
        fd = os.open(leaf, READ_NOFOLLOW, dir_fd=parent_fd)
    except OSError as error:
        raise ValueError(message) from error
    try:
        st, digest = _fd_identity(fd)
        matched = ((st.st_dev, st.st_ino) == (staged.dev, staged.ino) and digest == staged.sha256 if before_replace
                   else digest == staged.sha256 and stat.S_IMODE(st.st_mode) == staged.mode)
        if not stat.S_ISREG(st.st_mode) or not matched:
            raise ValueError(message)
        if before_replace:
            os.fchmod(fd, staged.mode)
    finally:
        os.close(fd)


def replace_staged_file(
    target: Path | int, name: str, staged: Staged, *,
    expect_exists: bool | None = None, expected_existing: tuple[str, int] | None = None,
) -> None:
    """Verify staged file, replace inside parent_fd, and re-verify leaf."""
    rel = PurePosixPath(name)
    parent_fd = open_dir_nofollow(target, rel.parts[:-1], create=False)
    try:
        if expect_exists is not True:
            _assert_regular_or_missing(parent_fd, rel.name, name, require_exists=False)
        _check_leaf(parent_fd, staged.tmp_name, staged, f"Staged file changed before replace: {name}", before_replace=True)
        if expect_exists is False:
            try:
                os.link(staged.tmp_name, rel.name, src_dir_fd=parent_fd, dst_dir_fd=parent_fd)
            except FileExistsError as error:
                raise ValueError(f"Snapshot would overwrite an unmanaged path: {name}") from error
            os.unlink(staged.tmp_name, dir_fd=parent_fd)
        else:
            if expect_exists is True:
                if expected_existing is not None:
                    got = _read_regular_identity(
                        parent_fd, rel.name, name, "Tracked destination disappeared before replace",
                        "Target leaf is not a regular file", "Target leaf is not a regular file",
                    )
                    if got != expected_existing:
                        raise ValueError(f"Target file changed before replace: {name}")
                else:
                    try:
                        st = os.stat(rel.name, dir_fd=parent_fd, follow_symlinks=False)
                    except FileNotFoundError as error:
                        raise ValueError(f"Tracked destination disappeared before replace: {name}") from error
                    if not stat.S_ISREG(st.st_mode):
                        raise ValueError(f"Target leaf is not a regular file: {name}")
            os.replace(staged.tmp_name, rel.name, src_dir_fd=parent_fd, dst_dir_fd=parent_fd)
        _check_leaf(parent_fd, rel.name, staged, f"Installed file changed after replace: {name}", before_replace=False)
    finally:
        os.close(parent_fd)


def _unlink_staged_file(target: Path | int, name: str, tmp_name: str) -> None:
    rel = PurePosixPath(name)
    try:
        parent_fd = open_dir_nofollow(target, rel.parts[:-1], create=False)
    except (OSError, ValueError):
        return
    try:
        os.unlink(tmp_name, dir_fd=parent_fd)
    except FileNotFoundError:
        pass
    finally:
        os.close(parent_fd)


def remove_tracked_file(
    target: Path | int,
    name: str,
    *,
    expected_existing: tuple[str, int] | None = None,
) -> None:
    """Revalidate the full parent chain with O_NOFOLLOW and unlink a regular tracked file."""
    rel = PurePosixPath(name)
    parent_fd = open_dir_nofollow(target, rel.parts[:-1], create=False)
    try:
        if expected_existing is not None:
            if _read_regular_identity(parent_fd, rel.name, name) != expected_existing:
                raise ValueError(f"Target file changed before removal: {name}")
        else:
            _assert_regular_or_missing(parent_fd, rel.name, name, require_exists=True)
        os.unlink(rel.name, dir_fd=parent_fd)
    finally:
        os.close(parent_fd)


def snapshot(source, revision):
    """Export revision's tree; export-ignore applies, but export-subst cannot embed commit metadata."""
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull, GIT_ATTR_NOSYSTEM="1")
    with tempfile.TemporaryDirectory(prefix="skills-export-") as directory:
        bare = Path(directory) / "source.git"
        subprocess.run(["git", "clone", "--quiet", "--bare", "--shared", "--template=",
                        str(source), str(bare)], env=env, check=True)
        archive = subprocess.check_output(
            ["git", "--git-dir=" + str(bare), "-c", "core.attributesFile=" + os.devnull,
             "archive", "--format=tar", f"{revision}^{{tree}}"], env=env)
    folded_public = {_fold(p) for p in PUBLIC_ONLY}
    folded_priv = ((_fold("docs"), _fold("research")), (_fold("docs"), _fold("maintainers")))
    files = {}
    with tarfile.open(fileobj=io.BytesIO(archive)) as bundle:
        for member in bundle:
            path = PurePosixPath(member.name)
            fparts = tuple(_fold(part) for part in path.parts)
            if path.is_absolute() or ".." in path.parts or _fold(".git") in fparts:
                raise ValueError(f"Unsafe archive path: {member.name}")
            if member.isdir():
                continue
            if not member.isfile():
                raise ValueError(f"Only regular files are supported: {member.name}")
            if _fold(member.name) in folded_public:
                raise ValueError(f"Snapshot must not carry public-only file {member.name}")
            if fparts[:2] in folded_priv:
                raise ValueError("Snapshot contains internal files; repair committed export rules")
            files[member.name] = (bundle.extractfile(member).read(), 0o755 if member.mode & 0o111 else 0o644)
    if not {"README.md", "LICENSE", "scripts/verify.sh"} <= files.keys():
        raise ValueError("Snapshot lacks required toolkit files")
    check_case_collisions(files)
    return files


def sync(source, revision, target, apply=False):
    source, target = resolve_path(source, strict=True), resolve_path(target, strict=True)
    root_fd = open_root_dir(target)
    try:
        root_stat = os.fstat(root_fd)
        toplevel = resolve_path(Path(git(target, "rev-parse", "--show-toplevel").decode().strip()), strict=True)
        if target == source or toplevel != target:
            raise ValueError("Target must be a separate Git checkout root")
        remote = git(target, "remote", "get-url", "origin").decode().strip()
        if remote.startswith("git@"):
            remote = "https://" + remote[4:].replace(":", "/", 1)
        if remote not in PUBLIC_REMOTES:
            raise ValueError("Target origin must be greglum/agent-toolkit")
        if any(e.startswith(b"160000 ") for e in git(target, "ls-files", "--stage", "-z").split(b"\0")):
            raise ValueError("Target must not contain Git submodules")
        if git(target, "-c", f"core.attributesFile={os.devnull}", *_filter_disable_args(target),
               "status", "--ignore-submodules=dirty", "--porcelain", "--untracked-files=all"):
            raise ValueError("Target must be clean, including untracked files")
        if any(entry and not entry.startswith(b"H ") for entry in git(target, "ls-files", "-v", "-z").split(b"\0")):
            raise ValueError("Target index marks files assume-unchanged or skip-worktree")
        revision = git(source, "rev-parse", "--verify", revision + "^{commit}").decode().strip()
        files = snapshot(source, revision)
        tracked = {p.decode() for p in git(target, "ls-files", "-z").split(b"\0") if p}
        removed = sorted(tracked - files.keys() - PUBLIC_ONLY)
        check_case_collisions(set(files) | set(removed) | PUBLIC_ONLY)
        changed: dict[str, tuple[str, int] | None] = {}
        for name, (data, mode) in files.items():
            existing = _read_target_nofollow(root_fd, name)
            if existing is not None and name not in tracked:
                raise ValueError(f"Snapshot would overwrite an unmanaged path: {name}")
            if existing is None or existing[0] != data or bool(existing[1] & 0o111) != bool(mode & 0o111):
                changed[name] = (hashlib.sha256(existing[0]).hexdigest(), stat.S_IMODE(existing[1])) if existing else None
        removed_expected: dict[str, tuple[str, int]] = {}
        for name in removed:
            rel = PurePosixPath(name)
            try:
                parent_fd = open_dir_nofollow(root_fd, rel.parts[:-1], create=False)
            except FileNotFoundError as error:
                raise ValueError(f"Unsupported tracked removal: {name}") from error
            try:
                removed_expected[name] = _read_regular_identity(parent_fd, rel.name, name)
            finally:
                os.close(parent_fd)
        if apply:
            current_stat = os.stat(target)
            if (current_stat.st_dev, current_stat.st_ino) != (root_stat.st_dev, root_stat.st_ino):
                raise ValueError("Target checkout root changed before apply")
            staged = []
            try:
                for name, expected_existing in changed.items():
                    data, mode = files[name]
                    staged.append((name, expected_existing, stage_file(root_fd, name, data, mode)))
                while staged:
                    name, expected_existing, record = staged[0]
                    replace_staged_file(root_fd, name, record, expect_exists=expected_existing is not None, expected_existing=expected_existing)
                    staged.pop(0)
            finally:
                for name, _, record in staged:
                    _unlink_staged_file(root_fd, name, record.tmp_name)
            for name in removed:
                remove_tracked_file(root_fd, name, expected_existing=removed_expected[name])
    finally:
        os.close(root_fd)
    return {"source_revision": revision, "target": str(target), "applied": apply,
            "changed": sorted(changed), "removed": removed, "file_count": len(files)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("revision", help="Committed private revision")
    parser.add_argument("target", type=Path, help="Clean public checkout")
    parser.add_argument("--apply", action="store_true", help="Apply previewed snapshot")
    args = parser.parse_args()
    try:
        print(json.dumps(sync(SOURCE, args.revision, args.target, args.apply), indent=2))
    except (OSError, ValueError, subprocess.SubprocessError, tarfile.TarError) as error:
        parser.exit(1, f"sync-public: {error}\n")


if __name__ == "__main__":
    main()
