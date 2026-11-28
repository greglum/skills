#!/usr/bin/env python3
"""Verify SHA-256 visual-evidence receipt manifests in pure Python stdlib.

Checks source-file hash freshness, real PNG/JPEG/WebP image headers and minimum
dimensions, platform/capture-tool coherence, and non-reused after captures.
Exit 0: PASS, 1: FAIL, 2: UNAVAILABLE or invalid invocation.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys

MAX_MANIFEST_BYTES = 64 * 1024
MAX_IMAGE_BYTES = 16 * 1024 * 1024
ALLOWED_SURFACES = ("web", "ios", "macos", "android", "desktop")
NATIVE_SURFACES = {"ios", "macos", "android"}
BROWSER_TOOLS = {"playwright", "puppeteer", "chromium", "chrome", "preview", "selenium", "browser"}
ALLOWED_ROLES = ("baseline", "after", "state", "reference")


def _unique_object(pairs: list[tuple[str, object]]) -> dict:
    out: dict = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"duplicate JSON key: {k!r}")
        out[k] = v
    return out


def _safe_resolve(root: Path, rel: str, label: str) -> Path:
    if not isinstance(rel, str) or not rel.strip():
        raise ValueError(f"{label} must be a non-empty relative path")
    rel_path = Path(rel)
    if rel_path.is_absolute():
        raise ValueError(f"{label} must be relative, got {rel!r}")
    root_real = root.resolve()
    cur = root_real
    for part in rel_path.parts:
        cur = cur / part
        if cur.is_symlink():
            raise ValueError(f"{label} refuses symbolic link path segment: {rel!r}")
    resolved = (root_real / rel_path).resolve()
    if not resolved.is_relative_to(root_real):
        raise ValueError(f"{label} escapes root directory: {rel!r}")
    if not resolved.is_file():
        raise ValueError(f"{label} file not found: {rel!r}")
    return resolved


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def parse_image_header(data: bytes) -> tuple[str, int, int]:
    """Return (format, width, height) from PNG, JPEG, or WebP bytes without external libs."""
    if len(data) < 12:
        raise ValueError("media shorter than 12 bytes")
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        if len(data) < 24 or data[12:16] != b"IHDR":
            raise ValueError("PNG missing IHDR header")
        w, h = struct.unpack(">II", data[16:24])
        if w < 1 or h < 1:
            raise ValueError("PNG has non-positive dimensions")
        return "png", w, h

    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 4 <= len(data):
            while i < len(data) and data[i] == 0xFF:
                i += 1
            if i >= len(data):
                break
            marker = data[i]
            i += 1
            if marker in (0x01, 0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
                continue
            if i + 2 > len(data):
                break
            seg_len = struct.unpack(">H", data[i:i + 2])[0]
            if seg_len < 2 or i + seg_len > len(data):
                raise ValueError("malformed JPEG segment")
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB):
                if seg_len < 7:
                    raise ValueError("truncated JPEG SOF segment")
                h, w = struct.unpack(">HH", data[i + 3:i + 7])
                if w < 1 or h < 1:
                    raise ValueError("JPEG has non-positive dimensions")
                return "jpeg", w, h
            i += seg_len
        raise ValueError("JPEG missing SOF dimensions")

    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        if len(data) < 30:
            raise ValueError("truncated WebP header")
        chunk_id = data[12:16]
        if chunk_id == b"VP8X":
            w = 1 + int.from_bytes(data[24:27], "little")
            h = 1 + int.from_bytes(data[27:30], "little")
            return "webp", w, h
        if chunk_id == b"VP8L" and data[20] == 0x2F:
            b0, b1, b2, b3 = data[21:25]
            w = 1 + (b0 | ((b1 & 0x3F) << 8))
            h = 1 + (((b1 & 0xC0) >> 6) | (b2 << 2) | ((b3 & 0x0F) << 10))
            return "webp", w, h
        if chunk_id == b"VP8 " and data[23:26] == b"\x9d\x01\x2a":
            w = struct.unpack("<H", data[26:28])[0] & 0x3FFF
            h = struct.unpack("<H", data[28:30])[0] & 0x3FFF
            if w > 0 and h > 0:
                return "webp", w, h
        raise ValueError("unsupported or malformed WebP header")

    raise ValueError("unsupported or invalid media format (expected PNG, JPEG, or WebP)")


def verify_manifest(
    manifest_path: Path,
    *,
    repo_root: Path | None = None,
    min_width: int = 16,
    min_height: int = 16,
) -> dict:
    mpath = manifest_path.resolve(strict=True)
    raw = mpath.read_bytes()
    if len(raw) > MAX_MANIFEST_BYTES:
        raise ValueError("manifest exceeds 64 KiB limit")
    manifest = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object)
    if not isinstance(manifest, dict) or manifest.get("version") != 1:
        raise ValueError("manifest must be a JSON object with version: 1")
    surface_kind = manifest.get("surface_kind")
    if surface_kind not in ALLOWED_SURFACES:
        raise ValueError(f"surface_kind must be one of {ALLOWED_SURFACES}")
    captures = manifest.get("captures")
    if not isinstance(captures, list) or not 1 <= len(captures) <= 32:
        raise ValueError("captures must be a list of 1 to 32 entries")

    src_root = (repo_root or mpath.parent).resolve()
    img_root = mpath.parent.resolve()
    findings: list[dict] = []
    checked_sources: list[dict] = []

    for idx, src in enumerate(manifest.get("source_files", [])):
        if not isinstance(src, dict):
            raise ValueError(f"source_files[{idx}] must be an object")
        rel = src.get("path")
        expected_sha = src.get("sha256")
        if not isinstance(expected_sha, str) or len(expected_sha) != 64:
            raise ValueError(f"source_files[{idx}].sha256 must be a 64-hex string")
        resolved = _safe_resolve(src_root, rel, f"source_files[{idx}].path")
        actual_sha = _sha256(resolved)
        checked_sources.append({"path": rel, "expected_sha256": expected_sha, "actual_sha256": actual_sha})
        if actual_sha != expected_sha.lower():
            findings.append({
                "kind": "stale_source_hash",
                "target": rel,
                "expected": expected_sha.lower(),
                "actual": actual_sha,
            })

    verified_captures: list[dict] = []
    baseline_digests: list[tuple[str, str]] = []
    seen_ids: set[str] = set()
    by_role_digest: dict[tuple[str, str], str] = {}

    for idx, cap in enumerate(captures):
        if not isinstance(cap, dict):
            raise ValueError(f"captures[{idx}] must be an object")
        cid = cap.get("id")
        role = cap.get("role")
        tool = cap.get("capture_tool")
        img_rel = cap.get("image")
        expect_unchanged = bool(cap.get("expect_unchanged", False))
        if not isinstance(cid, str) or not cid.strip() or cid in seen_ids:
            raise ValueError(f"captures[{idx}].id must be a unique non-empty string")
        seen_ids.add(cid)
        if role not in ALLOWED_ROLES:
            raise ValueError(f"captures[{idx}].role must be one of {ALLOWED_ROLES}")
        if not isinstance(tool, str) or not tool.strip():
            raise ValueError(f"captures[{idx}].capture_tool must be non-empty string")

        img_path = _safe_resolve(img_root, img_rel, f"captures[{idx}].image")
        if surface_kind in NATIVE_SURFACES and tool.strip().lower() in BROWSER_TOOLS:
            findings.append({"kind": "browser_for_native_claim", "id": cid, "surface_kind": surface_kind, "capture_tool": tool})

        data = img_path.read_bytes()
        if len(data) > MAX_IMAGE_BYTES:
            findings.append({"kind": "invalid_media", "id": cid, "error": "image exceeds 16 MiB"})
            continue
        actual_sha = hashlib.sha256(data).hexdigest()
        declared_sha = cap.get("sha256")
        if declared_sha is not None and actual_sha != str(declared_sha).lower():
            findings.append({"kind": "capture_hash_mismatch", "id": cid, "expected": str(declared_sha).lower(), "actual": actual_sha})

        try:
            fmt, w, h = parse_image_header(data)
        except ValueError as exc:
            findings.append({"kind": "invalid_media", "id": cid, "error": str(exc)})
            continue

        if w < min_width or h < min_height:
            findings.append({"kind": "placeholder_dimensions", "id": cid, "width": w, "height": h, "min": [min_width, min_height]})

        if role in ("baseline", "reference"):
            baseline_digests.append((cid, actual_sha))
        elif role == "after" and not expect_unchanged:
            for base_id, base_sha in baseline_digests:
                if actual_sha == base_sha:
                    findings.append({"kind": "reused_or_unchanged_capture", "id": cid, "matches_id": base_id, "sha256": actual_sha})

        if not expect_unchanged:
            prior = by_role_digest.get((role, actual_sha))
            if prior is not None:
                findings.append({"kind": "duplicate_capture_bytes", "id": cid, "matches_id": prior, "role": role, "sha256": actual_sha})
            else:
                by_role_digest[(role, actual_sha)] = cid

        verified_captures.append({
            "id": cid, "role": role, "format": fmt, "width": w, "height": h,
            "sha256": actual_sha, "capture_tool": tool, "expect_unchanged": expect_unchanged,
        })

    return {
        "status": "FAIL" if findings else "PASS",
        "manifest": str(mpath),
        "surface_kind": surface_kind,
        "checked_sources": checked_sources,
        "verified_captures": verified_captures,
        "findings": findings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="Visual evidence manifest JSON file")
    parser.add_argument("--repo-root", type=Path, default=None, help="Root directory for relative source_files paths")
    parser.add_argument("--min-width", type=int, default=16, help="Minimum valid capture width in pixels")
    parser.add_argument("--min-height", type=int, default=16, help="Minimum valid capture height in pixels")
    parser.add_argument("--out", type=Path, default=None, help="Optional path to write verification report JSON")
    parser.add_argument("--force", action="store_true", help="Overwrite --out if it exists")
    args = parser.parse_args(argv)

    try:
        if args.out is not None and args.out.resolve().exists() and not args.force:
            raise FileExistsError(f"refusing to overwrite {args.out} (pass --force)")
        report = verify_manifest(
            args.manifest,
            repo_root=args.repo_root,
            min_width=args.min_width,
            min_height=args.min_height,
        )
        if args.out is not None:
            out_p = args.out.resolve()
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(json.dumps(report, indent=2))
        return 0 if report["status"] == "PASS" else 1
    except FileExistsError as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}))
        return 1
    except (OSError, ValueError) as exc:
        print(json.dumps({"status": "UNAVAILABLE", "error": str(exc)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
