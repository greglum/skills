"""Validate skill catalog manifests and report errors without reading files."""

import errno
import json
import os
import re
import stat
from collections import Counter
from pathlib import Path

NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_MANIFEST_OPEN_FLAGS = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)


def _read_regular_text(path: Path) -> str:
    """Read a regular non-symlink UTF-8 manifest file without blocking on FIFOs."""
    try:
        fd = os.open(path, _MANIFEST_OPEN_FLAGS)
    except OSError as error:
        if error.errno == errno.ELOOP:
            raise ValueError(f"{path}: manifest must not be a symbolic link") from error
        if error.errno in (errno.EISDIR, errno.ENXIO):
            raise ValueError(f"{path}: manifest must be a regular file") from error
        raise
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError(f"{path}: manifest must be a regular file")
        chunks = []
        while chunk := os.read(fd, 1 << 20):
            chunks.append(chunk)
    finally:
        os.close(fd)
    return b"".join(chunks).decode("utf-8")


def _unique_object_pairs(path: Path):
    def hook(pairs: list[tuple[str, object]]) -> dict[str, object]:
        obj: dict[str, object] = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError(f"{path}: duplicate JSON key '{key}'")
            obj[key] = value
        return obj
    return hook


def load_json_object_unique(path: Path) -> dict:
    """Read a JSON object from path, rejecting duplicate keys at any nesting level."""
    try:
        data = json.loads(_read_regular_text(path), object_pairs_hook=_unique_object_pairs(path))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError(f"{path}: invalid JSON: {error}") from error
    if not isinstance(data, dict):
        raise ValueError(f"{path}: top level must be an object")
    return data


def load_manifest(path: Path, validate, names: set[str] | None = None) -> dict:
    """Load and validate a JSON object manifest, raising ValueError on any error."""
    data = load_json_object_unique(path)
    errors = validate(path, data, names)
    if errors:
        raise ValueError("\n".join(errors))
    return data


def validate_packs_data(path: Path, data: object, names: set[str] | None = None) -> list[str]:
    if not isinstance(data, dict):
        return [f"{path}: top level must be an object"]
    errors = [f"{path}: unknown key '{key}'"
              for key in sorted(data.keys() - {"note", "packs", "companions"}, key=str)]
    groups = {}
    for key in ("packs", "companions"):
        value = data.get(key, {} if key == "companions" else None)
        if not isinstance(value, dict) or not all(
            isinstance(name, str) and isinstance(skills, list) and skills
            and all(isinstance(skill, str) for skill in skills)
            for name, skills in value.items()
        ):
            errors.append(f"{path}: '{key}' must map names to non-empty lists of skill names")
            value = {}
        groups[key] = value
    packs, companions = groups["packs"], groups["companions"]
    covered = set()
    for pack, skills in packs.items():
        if not NAME.fullmatch(pack):
            errors.append(f"{path}: pack name '{pack}' must be lowercase hyphen-case")
        counts = Counter(skills)
        errors.extend(f"{path}: pack '{pack}' lists '{s}' more than once"
                      for s, count in sorted(counts.items()) if count > 1)
        covered.update(counts)
        if names is not None:
            errors.extend(f"{path}: pack '{pack}' lists '{s}', which is not a catalog skill"
                          for s in sorted(counts.keys() - names))
            for skill in sorted(counts.keys() & companions.keys()):
                errors.extend(f"{path}: pack '{pack}' has '{skill}' but not its companion '{c}'"
                              for c in companions[skill] if c not in counts)
    for skill, needed in sorted(companions.items()):
        if skill in needed:
            errors.append(f"{path}: '{skill}' cannot list itself as a companion")
        errors.extend(f"{path}: companions for '{skill}' list '{c}' more than once"
                      for c, count in sorted(Counter(needed).items()) if count > 1)
        if names is not None:
            errors.extend(f"{path}: companions name '{s}', which is not a catalog skill"
                          for s in [skill, *needed] if s not in names)
    if names is not None and isinstance(data.get("packs"), dict):
        errors.extend(f"{path}: '{n}' is in no pack" for n in sorted(names - covered))
    return errors


def validate_harnesses_data(path: Path, data: object, names: set[str] | None = None) -> list[str]:
    if not isinstance(data, dict):
        return [f"{path}: top level must be an object"]
    errors = [f"{path}: unknown key '{key}'" for key in sorted(data.keys() - {"note", "codex_only"}, key=str)]
    skills = data.get("codex_only")
    if not isinstance(skills, list) or not all(isinstance(skill, str) for skill in skills):
        return [*errors, f"{path}: 'codex_only' must be a list of skill names"]
    counts = Counter(skills)
    errors.extend(f"{path}: 'codex_only' lists '{skill}' more than once"
                  for skill, count in sorted(counts.items()) if count > 1)
    if names is not None:
        errors.extend(f"{path}: '{skill}' is not a catalog skill" for skill in sorted(counts.keys() - names))
    return errors
