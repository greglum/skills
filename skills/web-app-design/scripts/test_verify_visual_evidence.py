"""Pure-Python stdlib tests for web-app-design visual-evidence verifier."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest
import zlib

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import verify_visual_evidence as vve


def _png_bytes(width: int = 32, height: int = 32, fill: bytes = b"\x00\x00\x00\xff") -> bytes:
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    raw = b"".join(b"\x00" + (fill * width) for _ in range(height))
    idat = zlib.compress(raw)

    def chunk(ctype: bytes, body: bytes) -> bytes:
        return struct.pack(">I", len(body)) + ctype + body + struct.pack(">I", zlib.crc32(ctype + body) & 0xFFFFFFFF)

    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")


def _jpeg_bytes(width: int = 40, height: int = 24) -> bytes:
    app0 = b"JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00"
    sof0 = struct.pack(">BHHB", 8, height, width, 3) + b"\x01\x11\x00\x02\x11\x01\x03\x11\x01"
    return (
        b"\xff\xd8"
        + b"\xff\xe0" + struct.pack(">H", len(app0) + 2) + app0
        + b"\xff\xc0" + struct.pack(">H", len(sof0) + 2) + sof0
        + b"\xff\xd9"
    )


def _webp_vp8x_bytes(width: int = 64, height: int = 48) -> bytes:
    payload = b"\x00\x00\x00\x00" + (width - 1).to_bytes(3, "little") + (height - 1).to_bytes(3, "little")
    riff_body = b"WEBP" + b"VP8X" + struct.pack("<I", len(payload)) + payload
    return b"RIFF" + struct.pack("<I", len(riff_body)) + riff_body


class VisualEvidenceVerifierTests(unittest.TestCase):
    def test_clean_manifest_passes_with_png_jpeg_and_webp(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            src = t / "app.tsx"
            src.write_bytes(b"export const View = () => <main>ok</main>;\n")
            src_sha = hashlib.sha256(src.read_bytes()).hexdigest()

            (t / "base.png").write_bytes(_png_bytes(32, 32, b"\x11\x22\x33\xff"))
            (t / "after.jpg").write_bytes(_jpeg_bytes(40, 24))
            (t / "state.webp").write_bytes(_webp_vp8x_bytes(64, 48))

            manifest = t / "evidence.json"
            manifest.write_text(json.dumps({
                "version": 1,
                "surface_kind": "web",
                "source_files": [{"path": "app.tsx", "sha256": src_sha}],
                "captures": [
                    {"id": "before", "role": "baseline", "image": "base.png", "capture_tool": "playwright"},
                    {"id": "after", "role": "after", "image": "after.jpg", "capture_tool": "playwright"},
                    {"id": "empty", "role": "state", "image": "state.webp", "capture_tool": "playwright"},
                ],
            }), encoding="utf-8")

            self.assertEqual(vve.main([str(manifest), "--repo-root", str(t)]), 0)

    def test_rejects_stale_hash_fake_media_placeholder_reuse_and_native_browser(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            src = t / "app.tsx"
            src.write_bytes(b"export const a = 1;\n")
            old_sha = hashlib.sha256(src.read_bytes()).hexdigest()
            src.write_bytes(b"export const a = 2;\n")

            same_png = _png_bytes(32, 32, b"\x10\x20\x30\xff")
            (t / "base.png").write_bytes(same_png)
            (t / "after.png").write_bytes(same_png)
            (t / "fake.png").write_bytes(b"NOT_AN_IMAGE_AT_ALL_000000")
            (t / "tiny.png").write_bytes(_png_bytes(4, 4, b"\xff\xff\xff\xff"))

            manifest = t / "bad.json"
            manifest.write_text(json.dumps({
                "version": 1,
                "surface_kind": "ios",
                "source_files": [{"path": "app.tsx", "sha256": old_sha}],
                "captures": [
                    {"id": "b", "role": "baseline", "image": "base.png", "capture_tool": "simctl"},
                    {"id": "a", "role": "after", "image": "after.png", "capture_tool": "playwright"},
                    {"id": "f", "role": "state", "image": "fake.png", "capture_tool": "simctl"},
                    {"id": "t", "role": "state", "image": "tiny.png", "capture_tool": "simctl"},
                ],
            }), encoding="utf-8")

            rep = vve.verify_manifest(manifest, repo_root=t)
            self.assertEqual(rep["status"], "FAIL")
            kinds = {item["kind"] for item in rep["findings"]}
            self.assertEqual(
                kinds,
                {
                    "stale_source_hash",
                    "browser_for_native_claim",
                    "reused_or_unchanged_capture",
                    "invalid_media",
                    "placeholder_dimensions",
                },
            )

    def test_expect_unchanged_allows_intentional_parity_and_blocks_traversal_and_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            same = _png_bytes(24, 24, b"\x01\x02\x03\xff")
            (t / "a.png").write_bytes(same)
            (t / "b.png").write_bytes(same)
            manifest = t / "ok.json"
            manifest.write_text(json.dumps({
                "version": 1,
                "surface_kind": "web",
                "captures": [
                    {"id": "base", "role": "baseline", "image": "a.png", "capture_tool": "playwright"},
                    {"id": "parity", "role": "after", "image": "b.png", "capture_tool": "playwright", "expect_unchanged": True},
                ],
            }), encoding="utf-8")

            out_report = t / "report.json"
            self.assertEqual(vve.main([str(manifest), "--out", str(out_report)]), 0)
            self.assertEqual(vve.main([str(manifest), "--out", str(out_report)]), 1)

            manifest.write_text(json.dumps({
                "version": 1,
                "surface_kind": "web",
                "captures": [
                    {"id": "esc", "role": "baseline", "image": "../outside.png", "capture_tool": "playwright"},
                ],
            }), encoding="utf-8")
            self.assertEqual(vve.main([str(manifest)]), 2)


if __name__ == "__main__":
    unittest.main()
