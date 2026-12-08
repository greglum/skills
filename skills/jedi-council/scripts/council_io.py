"""Safe JSON I/O, validation helpers, and canonical provider-family normalization for jedi-council."""

from __future__ import annotations

import json
import os
import re
import stat
import sys
import tempfile
from pathlib import Path
from typing import Any

_OPTION_SEP_RE = re.compile(r"[\s_.\-\u2014]+")
_PROVIDER_TOKEN_RE = re.compile(r"[^a-z0-9]+")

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
    "meta": "meta",
    "llama": "meta",
    "deepseek": "deepseek",
    "qwen": "qwen",
    "alibaba": "qwen",
    "mistral": "mistral",
    "cohere": "cohere",
}

CANONICAL_FAMILIES = frozenset(PROVIDER_ALIASES.values())

MULTI_VENDOR_HOST_TOKENS = frozenset({
    "antigravity",
    "azure",
    "bedrock",
    "copilot",
    "cursor",
    "fireworks",
    "groq",
    "litellm",
    "local",
    "ollama",
    "openrouter",
    "together",
    "vertex",
})

MODEL_FAMILY_EXACT_HINTS: dict[str, str] = {
    "o1": "openai",
    "o3": "openai",
    "o4": "openai",
}

MODEL_FAMILY_PREFIX_HINTS: tuple[tuple[str, str], ...] = (
    ("claude", "anthropic"),
    ("opus", "anthropic"),
    ("sonnet", "anthropic"),
    ("haiku", "anthropic"),
    ("fable", "anthropic"),
    ("gpt", "openai"),
    ("codex", "openai"),
    ("gemini", "google"),
    ("gemma", "google"),
    ("grok", "xai"),
    ("llama", "meta"),
    ("deepseek", "deepseek"),
    ("qwen", "qwen"),
    ("mistral", "mistral"),
    ("mixtral", "mistral"),
    ("cohere", "cohere"),
    ("command", "cohere"),
)

CAPABILITY_TIER_RANKS: dict[str, int] = {
    "workhorse": 1,
    "flagship": 2,
    "apex": 3,
}

CAPABILITY_TIER_ALIASES: dict[str, str] = {
    "workhorse": "workhorse",
    "workhorse-frontier": "workhorse",
    "workhorse_frontier": "workhorse",
    "flagship": "flagship",
    "apex": "apex",
}


class CouncilInputError(ValueError):
    """Raised when input files or JSON payloads violate the council contract."""


def normalize_capability_tier(raw_tier: Any, context: str) -> str:
    """Validate and canonicalize an optional capability_tier value."""
    if raw_tier is None:
        return ""
    if not isinstance(raw_tier, str):
        raise CouncilInputError(f"{context}: 'capability_tier' must be a string when provided")
    cleaned = raw_tier.strip().lower()
    if not cleaned:
        return ""
    canonical = CAPABILITY_TIER_ALIASES.get(cleaned)
    if canonical is None:
        allowed = ", ".join(sorted(CAPABILITY_TIER_RANKS.keys()))
        raise CouncilInputError(f"{context}: invalid capability_tier '{raw_tier}' (expected one of {allowed})")
    return canonical


def evaluate_tier_parity(tiers: list[str]) -> tuple[str, bool, list[str]]:
    """Evaluate capability-tier parity across council seats."""
    present = [t for t in tiers if t]
    if not present:
        return "unspecified", False, []
    distinct = sorted(set(present), key=lambda t: (-CAPABILITY_TIER_RANKS[t], t))
    ranks = [CAPABILITY_TIER_RANKS[t] for t in present]
    span = max(ranks) - min(ranks)
    if span >= 2:
        return "mismatched", True, distinct
    if len(present) < len(tiers):
        return "partial_unspecified", False, distinct
    if span == 0:
        return "uniform", False, distinct
    return "adjacent", False, distinct


def format_verification_warning(
    echo_consensus_warning: bool,
    tier_mismatch_warning: bool,
) -> str:
    """Format Chairman verification warning labels for door-tier summaries."""
    reasons: list[str] = []
    if echo_consensus_warning:
        reasons.append("Single-Family Echo")
    if tier_mismatch_warning:
        reasons.append("Capability Tier Mismatch")
    if not reasons:
        return ""
    return f"{'; '.join(reasons)}; Chairman Verification Required"


def normalize_provider_family(raw_provider: str) -> str:
    """Map provider aliases to a canonical model-family name."""
    cleaned = raw_provider.strip().lower()
    if cleaned in PROVIDER_ALIASES:
        return PROVIDER_ALIASES[cleaned]
    for token in _PROVIDER_TOKEN_RE.split(cleaned):
        if token in PROVIDER_ALIASES:
            return PROVIDER_ALIASES[token]
    return cleaned


def _resolve_model_hint(raw_model: str) -> str | None:
    cleaned = raw_model.strip().lower()
    ns_fam: str | None = None
    ns = ""
    if "/" in cleaned:
        ns, remainder = cleaned.split("/", 1)
        ns_fam = PROVIDER_ALIASES.get(ns.strip())
    else:
        remainder = cleaned
    tok_fam: str | None = None
    for token in _PROVIDER_TOKEN_RE.split(remainder):
        if not token:
            continue
        if token in MODEL_FAMILY_EXACT_HINTS:
            tok_fam = MODEL_FAMILY_EXACT_HINTS[token]
            break
        for prefix, family in MODEL_FAMILY_PREFIX_HINTS:
            if token.startswith(prefix):
                tok_fam = family
                break
        if tok_fam is not None:
            break
    if ns_fam is not None and tok_fam is not None and ns_fam != tok_fam:
        raise CouncilInputError(
            f"Model namespace '{ns}' contradicts model '{raw_model}' (resolved family '{tok_fam}')"
        )
    return tok_fam or ns_fam


def resolve_model_family(raw_provider: str, raw_model: str = "") -> str:
    """Resolve canonical model family, rejecting contradictions and unresolved proxy defaults."""
    prov_tokens = [tok for tok in _PROVIDER_TOKEN_RE.split(raw_provider.strip().lower()) if tok]
    prov_fam = normalize_provider_family(raw_provider)
    is_multi_vendor_host = any(tok in MULTI_VENDOR_HOST_TOKENS for tok in prov_tokens)
    model_fam = _resolve_model_hint(raw_model)
    if model_fam is not None:
        if is_multi_vendor_host or prov_fam not in CANONICAL_FAMILIES:
            return model_fam
        if model_fam != prov_fam:
            raise CouncilInputError(
                f"Provider family '{prov_fam}' contradicts model '{raw_model}' (resolved family '{model_fam}')"
            )
        return prov_fam
    if is_multi_vendor_host:
        return f"unresolved:{raw_provider.strip().lower()}"
    return prov_fam


def normalize_option_id(raw_option: str) -> str:
    """Normalize an option slug across case, whitespace, dot, underscore, hyphen, and dash variants."""
    cleaned = raw_option.strip().casefold()
    if not cleaned:
        raise CouncilInputError("option_id must be a non-empty string")
    collapsed = _OPTION_SEP_RE.sub("-", cleaned).strip("-")
    if not collapsed:
        raise CouncilInputError(f"option_id '{raw_option}' must contain identifier characters")
    return collapsed


def serialize_json_safe(payload: Any) -> str:
    """Serialize strict JSON with angle brackets escaped to prevent prompt delimiter breakout."""
    return (
        json.dumps(payload, indent=2, allow_nan=False)
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        + "\n"
    )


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


def _verify_no_symlink_components(path: Path) -> Path:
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
            raise CouncilInputError(f"Refusing to traverse or write symbolic link: {current}")
    return current


def write_text_atomic(destination: str | None, content: str) -> None:
    """Write UTF-8 text to stdout or atomically via temp file + replace without following symlinks."""
    if destination is None or destination == "-":
        sys.stdout.write(content)
        return
    path = _verify_no_symlink_components(Path(destination))
    if path.exists() and path.is_dir():
        raise CouncilInputError(f"Output path is a directory: {destination}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path = _verify_no_symlink_components(path)
    tmp_path: str | None = None
    try:
        fd, tmp_path = tempfile.mkstemp(prefix=".council-", suffix=".tmp", dir=str(path.parent))
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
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
