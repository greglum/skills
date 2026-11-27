#!/usr/bin/env python3
"""Hash, select, and record the files of a skill tree or bundle."""

from __future__ import annotations

import errno
import hashlib
import json
import os
import secrets
import stat
import sys
import unicodedata
from collections.abc import Callable
from pathlib import Path
from typing import Any

from inspect_skill import check_bundle_entries

DIR_OPEN_FLAGS = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
FILE_OPEN_FLAGS = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
STAGE_OPEN_FLAGS = os.O_RDWR | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)


class ApplyError(Exception):
    """A safety condition that prevents candidate application."""


def _resolve_path(path: Path) -> Path:
    try:
        try:
            return path.resolve(strict=True)
        except FileNotFoundError:
            return path.resolve()
    except RuntimeError as exc:
        raise ApplyError(f"symlink loop at {path}") from exc
    except OSError as exc:
        if exc.errno == errno.ELOOP:
            raise ApplyError(f"symlink loop at {path}") from exc
        raise


def _no_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key!r}")
        result[key] = value
    return result


def load_json_object(manifest_path: Path, label: str) -> dict[str, Any]:
    """Load a JSON file as a dict, rejecting duplicate keys at any depth."""
    try:
        payload = json.loads(
            read_file_with_bytes(manifest_path)[1].decode("utf-8"),
            object_pairs_hook=_no_duplicate_keys,
        )
    except (ApplyError, OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise ApplyError(f"cannot read {label}: {manifest_path}: {exc}") from exc
    if not isinstance(payload, dict):
        raise ApplyError(f"{label} must be a JSON object: {manifest_path}")
    return payload


def _read_fd(fd: int, label: object) -> tuple[os.stat_result, dict[str, str | bool], bytes]:
    """Read one open descriptor after fstat proves a regular file; always close it."""
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise ApplyError(f"entry is not a regular file: {label}")
        chunks = []
        while chunk := os.read(fd, 1024 * 1024):
            chunks.append(chunk)
    finally:
        os.close(fd)
    data = b"".join(chunks)
    state = {"sha256": hashlib.sha256(data).hexdigest(), "executable": bool(st.st_mode & 0o111)}
    return st, state, data


def read_file_with_bytes(path: Path) -> tuple[dict[str, str | bool], bytes]:
    """Read state and bytes from one no-follow, nonblocking descriptor for a regular file."""
    try:
        fd = os.open(path, FILE_OPEN_FLAGS)
    except OSError as exc:
        raise ApplyError(f"cannot read regular file {path}: {exc}") from exc
    _st, state, data = _read_fd(fd, path)
    return state, data


def file_state(path: Path) -> dict[str, str | bool]:
    """Return content and Git-relevant executable state for one regular file."""
    return read_file_with_bytes(path)[0]


def _validated_tree_paths(root: Path) -> list[Path]:
    if root.is_symlink() or not root.is_dir():
        raise ApplyError(f"directory does not exist: {root}")
    findings = []
    if not check_bundle_entries(root, findings):
        reason = "symbolic links are not allowed: " if any(f.code == "bundle-symlink" for f in findings) else "invalid bundle entries: "
        raise ApplyError(reason + "; ".join(f"{f.path}: {f.message}" for f in findings))
    return [path for path in sorted(root.rglob("*")) if path.is_file()]


def tree_files(root: Path) -> dict[str, dict[str, str | bool]]:
    """Return sorted relative file states for a directory tree."""
    return {path.relative_to(root).as_posix(): file_state(path) for path in _validated_tree_paths(root)}


def read_tree_with_bytes(root: Path) -> tuple[dict[str, dict[str, str | bool]], dict[str, bytes]]:
    """Read file states and bytes once for a validated directory tree."""
    states: dict[str, dict[str, str | bool]] = {}
    contents: dict[str, bytes] = {}
    for path in _validated_tree_paths(root):
        rel = path.relative_to(root).as_posix()
        states[rel], contents[rel] = read_file_with_bytes(path)
    return states, contents


def _existing_ancestors(path: Path) -> list[tuple[tuple[int, int], tuple[str, ...]]]:
    out: list[tuple[tuple[int, int], tuple[str, ...]]] = []
    for cur in (path, *path.parents):
        try:
            st = cur.stat()
            out.append(((st.st_dev, st.st_ino), path.relative_to(cur).parts))
        except OSError:
            continue
    return out


def _parts_match(left: tuple[str, ...], right: tuple[str, ...]) -> bool:
    if left == right:
        return True
    if sys.platform == "darwin":
        norm = lambda s: unicodedata.normalize("NFD", unicodedata.normalize("NFD", s).casefold())
        return tuple(norm(p) for p in left) == tuple(norm(p) for p in right)
    if os.name == "nt":
        return tuple(p.casefold() for p in left) == tuple(p.casefold() for p in right)
    return False


def guard_output_path(output: Path, protected_paths: list[Path], protected_files: list[Path]) -> Path:
    """Keep generated manifests and rollback snapshots outside their inputs."""
    resolved = _resolve_path(output)
    out_ancestors = _existing_ancestors(resolved)
    for raw_prot in protected_paths:
        prot = _resolve_path(raw_prot)
        if resolved.is_relative_to(prot):
            raise ApplyError(f"output path overlaps protected input: {output}")
        prot_ancestors = _existing_ancestors(prot)
        if prot_ancestors:
            prot_id, prot_tail = prot_ancestors[0]
            for anc_id, out_tail in out_ancestors:
                if anc_id == prot_id and (not prot_tail or (len(out_tail) >= len(prot_tail) and _parts_match(out_tail[: len(prot_tail)], prot_tail))):
                    raise ApplyError(f"output path overlaps protected input: {output}")
    if resolved.exists() and any(path.exists() and resolved.samefile(path) for path in protected_files):
        raise ApplyError(f"output aliases protected input file: {output}")
    return resolved


def normalize_bundle_paths(paths: list[str]) -> list[str]:
    """Validate and normalize a non-overlapping repo-relative path selection."""
    normalized: list[str] = []
    for raw in paths:
        supplied = Path(raw)
        if supplied.is_absolute() or not supplied.parts or ".." in supplied.parts:
            raise ApplyError(f"bundle path must be repo-relative without traversal: {raw}")
        relative = supplied.as_posix().strip("/")
        if not relative or relative == ".":
            raise ApplyError("bundle path must select a file or directory below the root")
        if relative in normalized:
            raise ApplyError(f"duplicate bundle path: {relative}")
        normalized.append(relative)
    normalized.sort()
    for index, relative in enumerate(normalized):
        prefix = relative + "/"
        for other in normalized[index + 1 :]:
            if other.startswith(prefix):
                raise ApplyError(f"overlapping bundle paths are not allowed: {relative}, {other}")
    return normalized


def bundle_path(root: Path, relative: str) -> Path:
    """Resolve one selected path while rejecting symlinks in every path component."""
    selected = root
    for part in Path(relative).parts:
        selected /= part
        if selected.is_symlink():
            raise ApplyError(f"symbolic links are not allowed: {relative}")
    return selected


def bundle_entries(root: Path, paths: list[str]) -> dict[str, dict[str, Any]]:
    """Return kind and file states for selected file, directory, or absent paths."""
    if root.is_symlink() or not root.is_dir():
        raise ApplyError(f"bundle root does not exist: {root}")
    entries: dict[str, dict[str, Any]] = {}
    for relative in normalize_bundle_paths(paths):
        selected = bundle_path(root, relative)
        if not selected.exists():
            entries[relative] = {"kind": "absent", "files": {}}
        elif selected.is_file():
            entries[relative] = {"kind": "file", "files": {relative: file_state(selected)}}
        elif selected.is_dir():
            entries[relative] = {"kind": "directory", "files": {f"{relative}/{path}": state for path, state in tree_files(selected).items()}}
        else:
            raise ApplyError(f"unsupported bundle path: {relative}")
    return entries


def read_bundle_with_bytes(root: Path, paths: list[str]) -> tuple[dict[str, dict[str, Any]], dict[str, bytes]]:
    """Read selected bundle entries and file bytes once after entry validation."""
    if root.is_symlink() or not root.is_dir():
        raise ApplyError(f"bundle root does not exist: {root}")
    entries: dict[str, dict[str, Any]] = {}
    contents: dict[str, bytes] = {}
    for relative in normalize_bundle_paths(paths):
        selected = bundle_path(root, relative)
        if not selected.exists():
            entries[relative] = {"kind": "absent", "files": {}}
        elif selected.is_file():
            state, data = read_file_with_bytes(selected)
            entries[relative] = {"kind": "file", "files": {relative: state}}
            contents[relative] = data
        elif selected.is_dir():
            states, tree_data = read_tree_with_bytes(selected)
            entries[relative] = {"kind": "directory", "files": {f"{relative}/{path}": state for path, state in states.items()}}
            for path, data in tree_data.items():
                contents[f"{relative}/{path}"] = data
        else:
            raise ApplyError(f"unsupported bundle path: {relative}")
    return entries, contents


def validate_file_state(state: object, context: str) -> None:
    """Validate one portable file-state manifest value."""
    if not isinstance(state, dict) or set(state) != {"sha256", "executable"} or not isinstance(state["sha256"], str) or not isinstance(state["executable"], bool):
        raise ApplyError(f"invalid bundle manifest file state: {context}")


def flatten_bundle_files(entries: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Flatten validated bundle entry states into one repo-relative mapping."""
    files: dict[str, dict[str, Any]] = {}
    for relative, entry in entries.items():
        if not isinstance(entry, dict):
            raise ApplyError(f"invalid bundle manifest entry: {relative}")
        kind, entry_files = entry.get("kind"), entry.get("files")
        if kind not in {"absent", "file", "directory"} or not isinstance(entry_files, dict):
            raise ApplyError(f"invalid bundle manifest entry: {relative}")
        if kind == "absent" and entry_files:
            raise ApplyError(f"absent bundle entry contains files: {relative}")
        if kind == "file" and set(entry_files) != {relative}:
            raise ApplyError(f"file bundle entry has an invalid path: {relative}")
        for path, state in entry_files.items():
            if not isinstance(path, str):
                raise ApplyError(f"invalid bundle manifest file path: {relative}")
            validate_file_state(state, relative)
            supplied = Path(path)
            if supplied.is_absolute() or ".." in supplied.parts or supplied.as_posix() != path:
                raise ApplyError(f"invalid bundle file path: {path}")
            if kind == "directory" and not path.startswith(relative + "/"):
                raise ApplyError(f"bundle file escapes selected directory: {path}")
            if path in files:
                raise ApplyError(f"duplicate bundle file path: {path}")
            files[path] = state
    return files


def normalize_deletion_paths(paths: list[str], selected_paths: list[str]) -> list[str]:
    """Validate explicit deletion intents for exact selected bundle paths."""
    normalized = normalize_bundle_paths(paths) if paths else []
    unknown = sorted(set(normalized) - set(selected_paths))
    if unknown:
        raise ApplyError("deletion paths must be selected bundle paths: " + ", ".join(unknown))
    return normalized


def write_bundle_manifest(root: Path, paths: list[str], manifest_path: Path, deletion_paths: list[str] | None = None) -> None:
    """Write file states for an exact selected-path bundle."""
    normalized = normalize_bundle_paths(paths)
    deletions = normalize_deletion_paths(deletion_paths or [], normalized)
    entries = bundle_entries(root, normalized)
    present_deletions = [path for path in deletions if entries[path]["kind"] != "absent"]
    if present_deletions:
        raise ApplyError("explicit deletion paths must be absent from the bundle: " + ", ".join(present_deletions))
    payload = {"root": str(_resolve_path(root)), "paths": normalized, "deletions": deletions, "entries": entries}
    manifest_path = guard_output_path(
        manifest_path,
        [bundle_path(root, relative) for relative in normalized],
        [root / relative for relative in flatten_bundle_files(entries)],
    )
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def read_bundle_manifest(manifest_path: Path, root: Path) -> dict[str, Any]:
    """Load and validate one selected-path bundle manifest."""
    payload = load_json_object(manifest_path, "bundle manifest")
    if payload.get("root") != str(_resolve_path(root)):
        raise ApplyError("bundle manifest root does not match the selected root")
    raw_paths, raw_deletions, entries = payload.get("paths"), payload.get("deletions", []), payload.get("entries")
    if not isinstance(raw_paths, list) or not all(isinstance(path, str) for path in raw_paths):
        raise ApplyError("bundle manifest paths must be a list of strings")
    paths = normalize_bundle_paths(raw_paths)
    if not isinstance(raw_deletions, list) or not all(isinstance(path, str) for path in raw_deletions):
        raise ApplyError("bundle manifest deletions must be a list of strings")
    deletions = normalize_deletion_paths(raw_deletions, paths)
    if raw_paths != paths or not isinstance(entries, dict) or set(entries) != set(paths):
        raise ApplyError("bundle manifest paths and entries do not match")
    flatten_bundle_files(entries)
    present_deletions = [path for path in deletions if entries[path]["kind"] != "absent"]
    if present_deletions:
        raise ApplyError("explicit deletion paths must be absent from the bundle: " + ", ".join(present_deletions))
    return {"paths": paths, "deletions": deletions, "entries": entries}


def write_manifest(target: Path, manifest_path: Path) -> None:
    """Write a baseline manifest for the current target tree."""
    files = tree_files(target)
    payload = {"target": str(_resolve_path(target)), "files": files}
    manifest_path = guard_output_path(manifest_path, [target], [target / relative for relative in files])
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def read_manifest(manifest_path: Path, target: Path) -> dict[str, dict[str, Any]]:
    """Load and validate a baseline manifest for the selected target."""
    payload = load_json_object(manifest_path, "baseline manifest")
    if payload.get("target") != str(_resolve_path(target)):
        raise ApplyError("baseline manifest target does not match the live target")
    files = payload.get("files")
    if not isinstance(files, dict) or not all(isinstance(path, str) for path in files):
        raise ApplyError("baseline manifest files must be a path-to-state mapping")
    for path, state in files.items():
        validate_file_state(state, path)
    return files


def fd_entry_state(parent_fd: int, leaf: str) -> tuple[tuple[int, int], dict[str, Any], int] | None:
    """Return leaf's inode identity, file state, and permission bits without following links or blocking."""
    try:
        fd = os.open(leaf, FILE_OPEN_FLAGS, dir_fd=parent_fd)
    except FileNotFoundError:
        return None
    except OSError as exc:
        raise ApplyError(f"cannot inspect target file {leaf}: {exc}") from exc
    st, state, _data = _read_fd(fd, leaf)
    return (st.st_dev, st.st_ino), state, stat.S_IMODE(st.st_mode)


def _write_all(fd: int, data: bytes) -> None:
    view, written = memoryview(data), 0
    while written < len(view):
        written += os.write(fd, view[written:])


def write_fd_atomic(
    parent_fd: int, leaf: str, destination: Path, mode: int, *,
    content: bytes | None = None, source: Path | None = None, expected_sha256: str | None = None,
    no_clobber: bool = False, before_publish: Callable[[tuple[int, int]], None] | None = None,
    on_published: Callable[[tuple[int, int]], None] | None = None,
    on_aborted: Callable[[], None] | None = None, before_replace: Callable[[], None] | None = None,
) -> tuple[int, int]:
    """Stage, verify, chmod, and atomically place leaf; return staged inode.

    Callbacks run in order: before_replace (overwrites), before_publish(id),
    on_aborted (when no_clobber/replace fails cleanly), then on_published(id).
    """
    temp_name: str | None = None
    temp_fd: int | None = None
    try:
        for _ in range(32):
            candidate_name = f".tmp-{secrets.token_hex(8)}"
            try:
                temp_fd = os.open(candidate_name, STAGE_OPEN_FLAGS, 0o600, dir_fd=parent_fd)
                temp_name = candidate_name
                break
            except FileExistsError:
                continue
        if temp_fd is None or temp_name is None:
            raise ApplyError(f"cannot create temporary staging file for: {destination}")
        if content is not None:
            _write_all(temp_fd, content)
        elif source is not None:
            _write_all(temp_fd, read_file_with_bytes(source)[1])
        if expected_sha256 is not None:
            digest = hashlib.sha256()
            os.lseek(temp_fd, 0, os.SEEK_SET)
            while chunk := os.read(temp_fd, 1024 * 1024):
                digest.update(chunk)
            if digest.hexdigest() != expected_sha256:
                raise ApplyError(f"staged file digest mismatch before replace: {destination}")
        os.fchmod(temp_fd, mode)
        staged = os.fstat(temp_fd)
        os.close(temp_fd)
        temp_fd = None
        staged_id = (staged.st_dev, staged.st_ino)
        if before_replace is not None:
            before_replace()
        if before_publish is not None:
            before_publish(staged_id)
        try:
            if no_clobber:
                os.link(temp_name, leaf, src_dir_fd=parent_fd, dst_dir_fd=parent_fd)
            else:
                os.replace(temp_name, leaf, src_dir_fd=parent_fd, dst_dir_fd=parent_fd)
                temp_name = None
        except FileExistsError:
            if on_aborted is not None:
                on_aborted()
            if no_clobber:
                raise ApplyError(f"target file appeared concurrently before write: {destination}") from None
            raise
        except OSError:
            if on_aborted is not None:
                on_aborted()
            raise
        if on_published is not None:
            on_published(staged_id)
        if no_clobber:
            os.unlink(temp_name, dir_fd=parent_fd)
        temp_name = None
        return staged_id
    finally:
        if temp_fd is not None:
            os.close(temp_fd)
        if temp_name is not None:
            try:
                os.unlink(temp_name, dir_fd=parent_fd)
            except FileNotFoundError:
                pass
