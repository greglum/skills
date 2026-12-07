"""Safe JSON I/O, validation helpers, and canonical provider-family normalization for jedi-council."""

from __future__ import annotations

import json
import os
import stat
import sys
import tempfile
from pathlib import Path
from typing import Any

PROVIDER_ALIASES: dict[str, str] = {
    "anthropic": "anthropic",
    "claude": "anthropic",
    "claudeagent": "anthropic",
    "openai": "openai",
    "gpt": "openai",
    "codex": "openai",
    "google": "google",
    "gemini": "google",
    "antigravity": "google",
    "xai": "xai",
    "grok": "xai",
    "cursor": "xai",
    "meta": "meta",
    "llama": "meta",
    "deepseek": "deepseek",
    "qwen": "qwen",
    "alibaba": "qwen",
    "mistral": "mistral",
    "cohere": "cohere",
}


class CouncilInputError(ValueError):
    """Raised when input files or JSON payloads violate the council contract."""


def normalize_provider_family(raw_provider: str) -> str:
    """Map provider aliases to a canonical model-family name."""
    cleaned = raw_provider.strip().lower()
    if cleaned in PROVIDER_ALIASES:
        return PROVIDER_ALIASES[cleaned]
    prefix = cleaned.split("-", 1)[0].split("_", 1)[0]
    return PROVIDER_ALIASES.get(prefix, cleaned)


def _unique_json_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    obj: dict[str, Any] = {}
    for key, val in pairs:
        if key in obj:
            raise CouncilInputError(f"Duplicate JSON key: {key}")
        obj[key] = val
    return obj


def _reject_nonfinite_constant(token: str) -> Any:
    raise CouncilInputError(f"Non-finite JSON constant not allowed: {token}")


def read_json_safe(source: str) -> Any:
    """Read UTF-8 JSON from stdin or a regular non-symlink file, rejecting duplicates and NaN/Inf."""
    if source == "-":
        raw = sys.stdin.read()
    else:
        path = Path(source)
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
        try:
            fd = os.open(path, flags)
        except OSError as exc:
            raise CouncilInputError(f"Cannot open {source}: {exc}") from exc
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise CouncilInputError(f"Input path is not a regular file: {source}")
            with os.fdopen(fd, "rb") as handle:
                fd = -1
                raw = handle.read().decode("utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            raise CouncilInputError(f"Cannot read UTF-8 input {source}: {exc}") from exc
        finally:
            if fd >= 0:
                os.close(fd)
    try:
        return json.loads(
            raw,
            object_pairs_hook=_unique_json_pairs,
            parse_constant=_reject_nonfinite_constant,
        )
    except json.JSONDecodeError as exc:
        raise CouncilInputError(f"Invalid JSON in {source}: {exc}") from exc


def _trusted_bases() -> list[tuple[Path, Path]]:
    bases: list[tuple[Path, Path]] = []
    for candidate in (Path(tempfile.gettempdir()), Path("/tmp"), Path.cwd()):
        if candidate.exists():
            real = candidate.resolve()
            bases.append((candidate, real))
            if real != candidate:
                bases.append((real, real))
    return bases


def _verify_no_symlink_components(path: Path) -> None:
    if path.is_symlink():
        raise CouncilInputError(f"Refusing to write to symbolic link: {path}")
    abs_path = Path(os.path.abspath(path))
    if abs_path.is_symlink():
        raise CouncilInputError(f"Refusing to write to symbolic link: {path}")
    base = Path(abs_path.anchor)
    rel = abs_path.relative_to(base)
    for anchor, real_base in _trusted_bases():
        if abs_path.is_relative_to(anchor):
            base = real_base
            rel = abs_path.relative_to(anchor)
            break
    current = base
    for part in rel.parts[:-1]:
        current = current / part
        if current.is_symlink():
            raise CouncilInputError(f"Refusing to write through symlinked parent directory: {current}")


def write_text_atomic(destination: str | None, content: str) -> None:
    """Write UTF-8 text to stdout or atomically via temp file + replace without following symlinks."""
    if destination is None or destination == "-":
        sys.stdout.write(content)
        return
    path = Path(destination)
    if path.exists() and path.is_dir():
        raise CouncilInputError(f"Output path is a directory: {destination}")
    _verify_no_symlink_components(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    _verify_no_symlink_components(path)
    tmp_path: str | None = None
    try:
        fd, tmp_path = tempfile.mkstemp(prefix=".council-", suffix=".tmp", dir=str(path.parent))
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(content)
        if path.is_symlink():
            raise CouncilInputError(f"Refusing to overwrite symbolic link: {destination}")
        os.replace(tmp_path, path)
        tmp_path = None
    except OSError as exc:
        raise CouncilInputError(f"Cannot write output {destination}: {exc}") from exc
    finally:
        if tmp_path is not None:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass


def require_non_empty_str(record: dict[str, Any], key: str, context: str) -> str:
    """Extract a required non-empty string field or raise CouncilInputError."""
    val = record.get(key)
    if not isinstance(val, str) or not val.strip():
        raise CouncilInputError(f"{context}: '{key}' must be a non-empty string")
    return val.strip()
