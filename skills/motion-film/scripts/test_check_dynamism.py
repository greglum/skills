"""Synthetic ffmpeg tests for motion-film check_dynamism script."""

from __future__ import annotations

import json
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import check_dynamism


class CheckDynamismCliTests(unittest.TestCase):
    def test_missing_input_and_bad_allow_hold_fail_with_diagnostics(self):
        with tempfile.TemporaryDirectory() as cwd:
            missing = Path(cwd) / "missing.mp4"
            existing = Path(cwd) / "input.mp4"
            existing.touch()
            cases = (
                ([str(missing)], "UNAVAILABLE", missing.name),
                ([str(existing), "--allow-hold", "bad"], "FAIL", "hold window must be START:END"),
            )
            for args, status, diagnostic in cases:
                with self.subTest(args=args):
                    result = subprocess.run(
                        [sys.executable, "-B", "-I", str(SCRIPTS / "check_dynamism.py"), *args],
                        cwd=cwd, capture_output=True, text=True,
                    )
                    self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                    report = json.loads(result.stdout)
                    self.assertEqual(report["status"], status)
                    self.assertIn(diagnostic, report["error"])


class CheckDynamismTests(unittest.TestCase):
    def setUp(self):
        if not shutil.which("ffmpeg"):
            if os.environ.get("REQUIRE_FFMPEG") == "1":
                self.fail("ffmpeg is required")
            self.skipTest("ffmpeg not on PATH")
        self.tmp_ctx = tempfile.TemporaryDirectory(prefix="dyn_test_")
        self.tmp = Path(self.tmp_ctx.name)

    def tearDown(self):
        self.tmp_ctx.cleanup()

    def test_static_fails_dynamic_passes_and_allow_hold_exempts_beat(self):
        static_mp4 = self.tmp / "static.mp4"
        dynamic_mp4 = self.tmp / "dynamic.mp4"
        mixed_mp4 = self.tmp / "mixed.mp4"

        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=navy:size=160x90:rate=24:duration=1.5", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(static_mp4)],
            check=True,
        )
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=160x90:rate=24:duration=1.5", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(dynamic_mp4)],
            check=True,
        )
        subprocess.run(
            [
                "ffmpeg", "-v", "error", "-y",
                "-f", "lavfi", "-i", "testsrc2=size=160x90:rate=24:duration=0.6",
                "-f", "lavfi", "-i", "color=c=black:size=160x90:rate=24:duration=1.0",
                "-f", "lavfi", "-i", "testsrc2=size=160x90:rate=24:duration=0.6",
                "-filter_complex", "[0:v][1:v][2:v]concat=n=3:v=1:a=0[v]",
                "-map", "[v]", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(mixed_mp4),
            ],
            check=True,
        )

        self.assertEqual(check_dynamism.main([str(static_mp4)]), 1)
        self.assertEqual(check_dynamism.main([str(dynamic_mp4)]), 0)
        self.assertEqual(check_dynamism.main([str(mixed_mp4)]), 1)
        self.assertEqual(check_dynamism.main([str(mixed_mp4), "--allow-hold", "0.55:1.65"]), 0)


if __name__ == "__main__":
    unittest.main()
