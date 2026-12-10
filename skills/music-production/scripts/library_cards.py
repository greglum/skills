"""Portable UCS + FLAC + Markdown card schema, validation, credits, and audio encoding helpers."""

from __future__ import annotations

import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

SCRIPT_DIR = str(Path(__file__).resolve().parent)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import audio_qa

UCS_CATID_RE = re.compile(r"^[A-Z][A-Za-z0-9]{2,15}$")
TRACK_ID_RE = re.compile(r"^[A-Za-z0-9]+(?:[_-][A-Za-z0-9]+)*$")
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
KEY_RE = re.compile(r"^[A-G](?:#|b)? (?:major|minor|dorian|mixolydian|lydian|phrygian)$")
TIMESIG_RE = re.compile(r"^[1-9][0-9]?/(?:2|4|8|16)$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
ALLOWED_LICENSES = frozenset({
    "original-owned",
    "CC0-1.0",
    "CC-BY-4.0",
    "royalty-free-commercial",
    "ai-local-cleared",
    "personal-study-only",
    "CC-BY-NC-4.0",
    "CC-BY-SA-4.0",
})
UNCLEARED_LICENSES = frozenset({"personal-study-only", "CC-BY-NC-4.0", "CC-BY-SA-4.0"})
FILE_KEYS = ("flac", "wav", "m4a", "mp3")


def resolve_library(cli_lib: Path | None) -> Path:
    """Resolve library directory in order: --library, $AUDIO_LIBRARY_DIR, $MUSIC_LIBRARY_DIR, ~/AudioLibrary."""
    if cli_lib is not None:
        return cli_lib.expanduser().resolve()
    for env_key in ("AUDIO_LIBRARY_DIR", "MUSIC_LIBRARY_DIR"):
        raw = os.environ.get(env_key, "").strip()
        if raw:
            return Path(raw).expanduser().resolve()
    return (Path.home() / "AudioLibrary").resolve()


def _atomic_write_text(dest: Path, text: str, stop_at: Path | None = None) -> None:
    audio_qa.ensure_not_symlink(dest, stop_at=stop_at)
    dest.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(8):
        tmp = dest.with_name(f".{dest.name}.{os.getpid()}.{attempt}.tmp")
        try:
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644)
        except FileExistsError:
            continue
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write(text)
            os.replace(tmp, dest)
            return
        except Exception:
            if tmp.exists():
                tmp.unlink()
            raise
    raise RuntimeError(f"failed to allocate unique temp path for {dest}")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _safe_audio_relpath(lib_root: Path, rel: str) -> Path:
    if not isinstance(rel, str) or not rel or rel.startswith("/") or "\\" in rel:
        raise ValueError(f"invalid relative POSIX audio path: {rel!r}")
    parts = Path(rel).parts
    if not parts or parts[0] != "audio" or ".." in parts or "." in parts:
        raise ValueError(f"path must stay inside audio/: {rel!r}")
    candidate = lib_root.joinpath(*parts)
    audio_qa.ensure_not_symlink(candidate, stop_at=lib_root)
    resolved = candidate.resolve(strict=False)
    audio_root = (lib_root / "audio").resolve(strict=False)
    if not resolved.is_relative_to(audio_root):
        raise ValueError(f"path escapes audio root: {rel!r}")
    return candidate


def _parse_scalar(raw: str):
    val = raw.strip()
    if val in ("null", "~", ""):
        return None
    if val == "true":
        return True
    if val == "false":
        return False
    if (val.startswith('"') and val.endswith('"')) or val.startswith("[") or val.startswith("{"):
        return json.loads(val)
    if val.startswith("'") and val.endswith("'") and len(val) >= 2:
        return val[1:-1]
    if re.fullmatch(r"-?[0-9]+", val):
        return int(val)
    if re.fullmatch(r"-?[0-9]+\.[0-9]+", val):
        return float(val)
    return val


def parse_card(path: Path) -> tuple[dict, str]:
    """Parse Markdown YAML frontmatter with strict duplicate-key rejection."""
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if len(lines) < 3 or lines[0].strip() != "---":
        raise ValueError(f"{path}: missing YAML frontmatter delimiter")
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        raise ValueError(f"{path}: unterminated YAML frontmatter")

    meta: dict = {}
    i = 1
    while i < end_idx:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.startswith(" ") or line.startswith("\t"):
            raise ValueError(f"{path}:{i + 1}: unexpected indentation")
        if ":" not in line:
            raise ValueError(f"{path}:{i + 1}: expected key: value")
        key, rest = line.split(":", 1)
        key = key.strip()
        if not key:
            raise ValueError(f"{path}:{i + 1}: empty frontmatter key")
        if key in meta:
            raise ValueError(f"{path}:{i + 1}: duplicate frontmatter key {key!r}")
        rest_s = rest.strip()
        if rest_s:
            meta[key] = _parse_scalar(rest_s)
            i += 1
            continue
        items: list = []
        mapping: dict = {}
        mode: str | None = None
        i += 1
        while i < end_idx and (lines[i].startswith("  ") or not lines[i].strip()):
            sub = lines[i]
            if not sub.strip():
                i += 1
                continue
            stripped = sub.strip()
            if stripped.startswith("- "):
                if mode == "dict":
                    raise ValueError(f"{path}:{i + 1}: mixed list and map items under {key!r}")
                mode = "list"
                items.append(_parse_scalar(stripped[2:]))
            elif ":" in stripped:
                if mode == "list":
                    raise ValueError(f"{path}:{i + 1}: mixed list and map items under {key!r}")
                mode = "dict"
                sub_k, sub_v = stripped.split(":", 1)
                sub_k = sub_k.strip()
                if sub_k in mapping:
                    raise ValueError(f"{path}:{i + 1}: duplicate nested key {sub_k!r}")
                mapping[sub_k] = _parse_scalar(sub_v)
            else:
                raise ValueError(f"{path}:{i + 1}: invalid indented frontmatter line")
            i += 1
        meta[key] = items if mode == "list" else mapping
    body = "\n".join(lines[end_idx + 1 :]).strip()
    return meta, body


def _format_yaml_value(val) -> str:
    if val is None:
        return "null"
    if isinstance(val, bool):
        return "true" if val else "false"
    if isinstance(val, (int, float)):
        return repr(val)
    return json.dumps(val, ensure_ascii=False)


def dump_card(meta: dict, body: str) -> str:
    """Serialize track metadata and Markdown notes cleanly."""
    lines = ["---"]
    for key, val in meta.items():
        if isinstance(val, dict):
            if not val:
                lines.append(f"{key}: {{}}")
            else:
                lines.append(f"{key}:")
                for sub_k, sub_v in val.items():
                    lines.append(f"  {sub_k}: {_format_yaml_value(sub_v)}")
        else:
            lines.append(f"{key}: {_format_yaml_value(val)}")
    lines.append("---")
    if body.strip():
        lines.append("")
        lines.append(body.strip())
    return "\n".join(lines) + "\n"


def validate_meta(meta: dict, expected_id: str | None = None) -> list[str]:
    """Validate card frontmatter schema and enforce commercial-clearance rules."""
    errors: list[str] = []
    tid = meta.get("id")
    catid = meta.get("ucs_catid")
    if not isinstance(tid, str) or not TRACK_ID_RE.match(tid) or len(tid) > 96:
        errors.append("id must be alphanumeric/underscore/hyphen slug <= 96 chars")
    if expected_id is not None and tid != expected_id:
        errors.append(f"id {tid!r} does not match card filename {expected_id!r}")
    if not isinstance(catid, str) or not UCS_CATID_RE.match(catid):
        errors.append("ucs_catid must be a UCS prefix like MUSLofi")
    elif isinstance(tid, str) and not tid.startswith(f"{catid}_"):
        errors.append(f"id {tid!r} must start with UCS prefix '{catid}_'")

    title = meta.get("title")
    if not isinstance(title, str) or not (1 <= len(title.strip()) <= 140):
        errors.append("title must be 1 to 140 chars")
    genre = meta.get("genre")
    if not isinstance(genre, str) or not SLUG_RE.match(genre):
        errors.append("genre must be lowercase slug")
    subgenre = meta.get("subgenre")
    if subgenre is not None and (not isinstance(subgenre, str) or not SLUG_RE.match(subgenre)):
        errors.append("subgenre must be lowercase slug or null")

    for field, required in (("moods", True), ("instruments", True), ("tags", False), ("recommended_uses", True)):
        arr = meta.get(field)
        if not isinstance(arr, list) or (required and not arr) or not all(isinstance(x, str) and SLUG_RE.match(x) for x in arr):
            errors.append(f"{field} must be a {'non-empty ' if required else ''}list of lowercase slugs")

    bpm = meta.get("bpm")
    if isinstance(bpm, bool) or not isinstance(bpm, (int, float)) or not math.isfinite(bpm) or not (30 <= bpm <= 240):
        errors.append("bpm must sit in [30, 240]")
    key = meta.get("key")
    if not isinstance(key, str) or not KEY_RE.match(key):
        errors.append("key must match e.g. 'G major' or 'A minor'")
    ts = meta.get("time_signature")
    if not isinstance(ts, str) or not TIMESIG_RE.match(ts):
        errors.append("time_signature must match e.g. '4/4'")
    dur = meta.get("duration_s")
    if isinstance(dur, bool) or not isinstance(dur, (int, float)) or not math.isfinite(dur) or dur <= 0:
        errors.append("duration_s must be > 0")

    loopable = meta.get("loopable")
    ls = meta.get("loop_start_s")
    le = meta.get("loop_end_s")
    if not isinstance(loopable, bool):
        errors.append("loopable must be boolean")
    elif loopable:
        if (
            isinstance(ls, bool) or isinstance(le, bool)
            or not isinstance(ls, (int, float)) or not isinstance(le, (int, float))
            or ls < 0 or le <= ls or (isinstance(dur, (int, float)) and le > dur + 0.002)
        ):
            errors.append("loop_start_s and loop_end_s must form a valid range inside duration_s")

    files = meta.get("files")
    if not isinstance(files, dict) or not any(k in files for k in FILE_KEYS):
        errors.append("files must map at least one format in flac/wav/m4a/mp3")
    stems = meta.get("stems")
    if not isinstance(stems, dict):
        errors.append("stems must be an object mapping role to relative path")

    lic = meta.get("license")
    cleared = meta.get("commercial_use_cleared")
    attrib = meta.get("attribution")
    if lic not in ALLOWED_LICENSES:
        errors.append(f"license {lic!r} is not supported")
    if not isinstance(cleared, bool):
        errors.append("commercial_use_cleared must be boolean")
    elif cleared and lic in UNCLEARED_LICENSES:
        errors.append(f"commercial_use_cleared cannot be true when license is {lic!r}")
    if lic == "CC-BY-4.0" and (not isinstance(attrib, str) or not attrib.strip()):
        errors.append("CC-BY-4.0 requires non-empty attribution")

    sha = meta.get("sha256")
    if not isinstance(sha, str) or not SHA256_RE.match(sha):
        errors.append("sha256 must be 64 lowercase hex characters")
    if not isinstance(meta.get("generator_engine"), str) or not meta["generator_engine"].strip():
        errors.append("generator_engine is required")
    if not isinstance(meta.get("generator_prompt_or_recipe"), str) or not meta["generator_prompt_or_recipe"].strip():
        errors.append("generator_prompt_or_recipe is required")
    return errors


def _primary_relpath(files: dict) -> str:
    for key in FILE_KEYS:
        if key in files and files[key]:
            return files[key]
    raise ValueError("track has no master audio file")


def _load_cards(lib_root: Path) -> list[tuple[Path, dict]]:
    cards_dir = lib_root / "cards"
    if not cards_dir.exists():
        return []
    audio_qa.ensure_not_symlink(cards_dir, stop_at=lib_root)
    loaded: list[tuple[Path, dict]] = []
    for path in sorted(cards_dir.glob("*.md")):
        audio_qa.ensure_not_symlink(path, stop_at=lib_root)
        meta, _ = parse_card(path)
        errs = validate_meta(meta, expected_id=path.stem)
        if errs:
            raise ValueError(f"{path.name}: {'; '.join(errs)}")
        loaded.append((path, meta))
    return loaded


def _write_credits(lib_root: Path, cards: list[tuple[Path, dict]]) -> None:
    lines = [
        "# Audio Library Credits and Licenses",
        "",
        "Generated from validated track cards in `cards/`.",
        "",
        "| ID | Title | License | Cleared | Attribution | Engine |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for _, m in cards:
        attrib = m.get("attribution") or "None required"
        cleared = "yes" if m.get("commercial_use_cleared") else "no"
        lines.append(f"| `{m['id']}` | {m['title']} | `{m['license']}` | {cleared} | {attrib} | `{m['generator_engine']}` |")
    _atomic_write_text(lib_root / "CREDITS.md", "\n".join(lines) + "\n", stop_at=lib_root)


def _build_vorbis_tags(meta: dict) -> list[str]:
    tags = {
        "TITLE": meta["title"],
        "GENRE": meta["genre"],
        "BPM": str(meta["bpm"]),
        "INITIALKEY": meta["key"],
        "MOOD": ",".join(meta["moods"]),
        "LICENSE": meta["license"],
        "UCS_CATID": meta["ucs_catid"],
        "LOOP_START": str(meta.get("loop_start_s") if meta.get("loop_start_s") is not None else ""),
        "LOOP_END": str(meta.get("loop_end_s") if meta.get("loop_end_s") is not None else ""),
        "COMMENT": f"id={meta['id']}; cleared={meta['commercial_use_cleared']}",
    }
    if meta.get("attribution"):
        tags["COPYRIGHT"] = str(meta["attribution"])
    args: list[str] = []
    for k, v in tags.items():
        if v:
            args.extend(["-metadata", f"{k}={v}"])
    return args


def _encode_flac(src: Path, dst: Path, tags: list[str]) -> None:
    if shutil.which("ffmpeg") is None:
        raise RuntimeError("ffmpeg is required to encode FLAC masters")
    audio_qa.ensure_not_symlink(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_name(f".{dst.stem}.tmp.flac")
    if tmp.exists():
        tmp.unlink()
    cmd = [
        "ffmpeg", "-v", "error", "-nostdin", "-protocol_whitelist", "file",
        "-i", str(src), "-map", "0:a:0", "-c:a", "flac", "-sample_fmt", "s32",
        "-compression_level", "8", *tags, "-y", str(tmp),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=180, check=False)
    if res.returncode != 0 or not tmp.is_file():
        if tmp.exists():
            tmp.unlink()
        raise RuntimeError(res.stderr[-400:].strip() or "ffmpeg flac encode failed")
    os.replace(tmp, dst)


def _encode_m4a(src: Path, dst: Path) -> None:
    audio_qa.ensure_not_symlink(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_name(f".{dst.stem}.tmp.m4a")
    if tmp.exists():
        tmp.unlink()
    cmd = [
        "ffmpeg", "-v", "error", "-nostdin", "-protocol_whitelist", "file",
        "-i", str(src), "-map", "0:a:0", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-y", str(tmp),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=180, check=False)
    if res.returncode != 0 or not tmp.is_file():
        if tmp.exists():
            tmp.unlink()
        raise RuntimeError(res.stderr[-400:].strip() or "ffmpeg m4a encode failed")
    os.replace(tmp, dst)


def _split_csv(items: list[str] | None) -> list[str]:
    out: list[str] = []
    for raw in items or []:
        for part in raw.split(","):
            s = part.strip().lower()
            if s and s not in out:
                out.append(s)
    return out
