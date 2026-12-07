"""Pure-Python, headless Chromium, and ffmpeg tests for text-overlay scripts."""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import composite_overlay
import render_overlay
import template_strict


def _minimal_rgba_png(width: int = 8, height: int = 8) -> bytes:
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    raw = b"".join(b"\x00" + (b"\x00\x00\x00\x00" * width) for _ in range(height))
    idat = zlib.compress(raw)

    def chunk(ctype: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + ctype + data + struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)

    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")


def _probe_live_browser() -> tuple[str | None, str]:
    try:
        browser = render_overlay.find_browser()
    except ValueError as exc:
        return None, str(exc)
    if not browser:
        return None, "no Playwright chrome-headless-shell or Chromium found"
    try:
        proc = subprocess.run(
            [browser, "--headless=new", "--disable-gpu", "--dump-dom", "about:blank"],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
    except (subprocess.TimeoutExpired, OSError) as exc:
        return None, f"headless Chromium probe failed ({exc.__class__.__name__})"
    if proc.returncode != 0:
        return None, f"headless Chromium blocked (exit {proc.returncode})"
    return browser, ""


class TextOverlayPureTests(unittest.TestCase):
    def test_help_runs_in_isolated_python(self):
        with tempfile.TemporaryDirectory() as cwd:
            result = subprocess.run([sys.executable, "-B", "-I", str(SCRIPTS / "render_overlay.py"), "--help"],
                                    cwd=cwd, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--payload", result.stdout)

    def test_strict_mustache_escaping_sections_and_missing_var(self):
        tpl = "<h1>{{title}}</h1><div>{{{raw}}}</div><ul>{{#items}}<li>{{name}}</li>{{/items}}</ul>{{^items}}<p>none</p>{{/items}}"
        out = template_strict.render_strict(
            tpl,
            {"title": "A & B <1>", "raw": "<b>ok</b>", "items": [{"name": "x"}, {"name": "y"}]},
        )
        self.assertIn("<h1>A &amp; B &lt;1&gt;</h1>", out)
        self.assertIn("<div><b>ok</b></div>", out)
        self.assertIn("<ul><li>x</li><li>y</li></ul>", out)
        self.assertNotIn("<p>none</p>", out)

        with self.assertRaises(template_strict.MissingVariableError):
            template_strict.render_strict("Hello {{missing_key}}", {"other": "1"})

        with self.assertRaises(ValueError):
            template_strict.variables_to_dict([{"key": "dup", "value": "1"}, {"key": "dup", "value": "2"}])

    def test_payload_validation_rejects_defects(self):
        base = {
            "text_template": "{{headline}}",
            "variables": [{"key": "headline", "value": "Launch"}],
            "canvas_width": 640,
            "canvas_height": 360,
            "font_family": "Helvetica Neue",
            "size": 48,
            "color": "#FFFFFF",
            "bbox": [{"x": 20, "y": 20, "w": 600, "h": 100}],
        }
        kind, normalized = render_overlay.validate_payload(base)
        self.assertEqual(kind, "text")
        self.assertEqual(normalized["overflow"], "wrap")

        for mut in (
            {"html_template": "<p>both</p>"},
            {"bbox": [{"x": 600, "y": 20, "w": 100, "h": 100}]},
            {"color": "red"},
            {"font_weight": 450},
            {"text_template": "\ud800"},
        ):
            bad = dict(base)
            bad.update(mut)
            with self.subTest(mut=mut), self.assertRaises(ValueError):
                render_overlay.validate_payload(bad)

    def test_png_text_chunk_round_trip_and_corruption_detection(self):
        payload = {"text_template": "Hi", "variables": [], "canvas_width": 8, "canvas_height": 8}
        tagged = render_overlay.embed_payload(_minimal_rgba_png(8, 8), payload)
        self.assertEqual(render_overlay.extract_payload(tagged), payload)

        with self.assertRaises(ValueError):
            render_overlay.extract_payload(tagged.replace(b'"Hi"', b'"Ho"'))
        with self.assertRaises(ValueError):
            render_overlay.embed_payload(b"NOTAPNG0000000000000000000", payload)

    def test_google_chrome_is_explicitly_rejected(self):
        for bad in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "google-chrome", "google-chrome-stable"):
            with self.subTest(browser=bad), self.assertRaises(ValueError) as ctx:
                render_overlay.find_browser(bad)
            self.assertIn("577651758", str(ctx.exception))

    def test_html_only_and_non_overwrite_guard(self):
        with tempfile.TemporaryDirectory(prefix="overlay_html_") as tmp:
            t = Path(tmp)
            payload_path = t / "card.json"
            payload_path.write_text(
                json.dumps({
                    "html_template": "<div class='tag'>{{msg}}</div>",
                    "css": ".tag { color: #ff5500; font-size: 32px; }",
                    "variables": [{"key": "msg", "value": "READY"}],
                    "canvas_width": 320,
                    "canvas_height": 180,
                }),
                encoding="utf-8",
            )
            html_out = t / "card.html"
            self.assertEqual(render_overlay.main(["--payload", str(payload_path), "--out", str(html_out), "--html-only"]), 0)
            self.assertIn("READY", html_out.read_text(encoding="utf-8"))
            self.assertEqual(render_overlay.main(["--payload", str(payload_path), "--out", str(html_out), "--html-only"]), 1)

    def test_ffmpeg_composite_and_dimension_guard(self):
        if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
            if os.environ.get("REQUIRE_FFMPEG") == "1":
                self.fail("ffmpeg and ffprobe are required")
            self.skipTest("ffmpeg and ffprobe not on PATH")
        with tempfile.TemporaryDirectory(prefix="overlay_ff_") as tmp:
            t = Path(tmp)
            base_mp4 = t / "base.mp4"
            subprocess.run(
                [
                    "ffmpeg", "-v", "error", "-y",
                    "-f", "lavfi", "-i", "color=c=#112233:size=320x180:rate=12:duration=1",
                    "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=1",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(base_mp4),
                ],
                check=True,
            )
            wrong_ov = t / "wrong.png"
            wrong_ov.write_bytes(_minimal_rgba_png(160, 90))
            with self.assertRaises(ValueError):
                composite_overlay.composite(base_mp4, wrong_ov, t / "bad.mp4")

            good_ov = t / "good.png"
            good_ov.write_bytes(_minimal_rgba_png(320, 180))
            out_mp4 = t / "out.mp4"
            res = composite_overlay.composite(base_mp4, good_ov, out_mp4, start=0.2, end=0.8)
            self.assertEqual(res["status"], "PASS")
            self.assertTrue(res["has_audio"])

            probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(out_mp4)], text=True))
            v_streams = [s for s in probe["streams"] if s["codec_type"] == "video"]
            a_streams = [s for s in probe["streams"] if s["codec_type"] == "audio"]
            self.assertEqual((len(v_streams), len(a_streams)), (1, 1))
            self.assertEqual(v_streams[0].get("color_primaries"), "bt709")

            with self.assertRaises(FileExistsError):
                composite_overlay.composite(base_mp4, good_ov, out_mp4)


class TextOverlayLiveBrowserTests(unittest.TestCase):
    browser: str | None = None

    @classmethod
    def setUpClass(cls):
        cls.browser, reason = _probe_live_browser()
        if not cls.browser:
            if os.environ.get("REQUIRE_LIVE_BROWSER") == "1":
                raise RuntimeError(f"REQUIRE_LIVE_BROWSER=1 set but headless Chromium unavailable: {reason}")
            raise unittest.SkipTest(reason)

    def test_live_browser_render_shrink_and_png_inspect(self):
        with tempfile.TemporaryDirectory(prefix="overlay_live_") as tmp:
            t = Path(tmp)
            payload_path = t / "lower_third.json"
            payload = {
                "text_template": "{{headline}}\n{{sub}}",
                "variables": [
                    {"key": "headline", "value": "LOCAL CREATIVE PIPELINE"},
                    {"key": "sub", "value": "Deterministic PNG & BT.709 composite"},
                ],
                "canvas_width": 320,
                "canvas_height": 180,
                "font_family": "Helvetica Neue",
                "system_font": True,
                "font_weight": 700,
                "size": 48,
                "color": "#FFFFFF",
                "align": "left",
                "bbox": [{"x": 16, "y": 110, "w": 288, "h": 54}],
                "overflow": "shrink",
            }
            payload_path.write_text(json.dumps(payload), encoding="utf-8")
            overlay_png = t / "overlay.png"
            rc = render_overlay.main([
                "--payload", str(payload_path),
                "--out", str(overlay_png),
                "--browser", str(self.browser),
                "--no-google-fonts",
            ])
            self.assertEqual(rc, 0)
            self.assertEqual(render_overlay.extract_payload(overlay_png.read_bytes()), payload)


if __name__ == "__main__":
    unittest.main()
