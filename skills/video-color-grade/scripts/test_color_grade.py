"""Planted-defect pure-Python and live ffmpeg tests for video-color-grade scripts."""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parent
ASSETS = SCRIPTS.parent / "assets"
sys.path.insert(0, str(SCRIPTS))
import lut_engine


class ColorGradePureTests(unittest.TestCase):
    def test_identity_lut_preserves_corners_and_midpoints(self):
        for rgb in ((0.0, 0.0, 0.0), (1.0, 1.0, 1.0), (0.5, 0.25, 0.75)):
            out = lut_engine.apply_ops(rgb, [])
            for a, b in zip(rgb, out):
                self.assertAlmostEqual(a, b, places=6)

    def test_unknown_op_raises_value_error(self):
        with self.assertRaises(ValueError):
            lut_engine.apply_ops((0.5, 0.5, 0.5), [{"op": "nonexistent_op"}])

    def test_lab_round_trip_and_reinhard_match_shift(self):
        sample = (0.32, 0.54, 0.71)
        rt = lut_engine.lab_to_rgb(lut_engine.rgb_to_lab(sample))
        for a, b in zip(sample, rt):
            self.assertAlmostEqual(a, b, places=3)

        with tempfile.TemporaryDirectory() as tmp:
            stats_path = Path(tmp) / "stats.json"
            stats_path.write_text(
                json.dumps({
                    "src_mean": [50.0, 0.0, 0.0],
                    "src_std": [10.0, 10.0, 10.0],
                    "ref_mean": [70.0, 20.0, -15.0],
                    "ref_std": [10.0, 10.0, 10.0],
                }),
                encoding="utf-8",
            )
            neutral_lab = lut_engine.rgb_to_lab((0.466, 0.466, 0.466))
            shifted = lut_engine.apply_ops(
                (0.466, 0.466, 0.466),
                [{"op": "match", "stats": "stats.json"}],
                base_dir=Path(tmp),
            )
            shifted_lab = lut_engine.rgb_to_lab(shifted)
            self.assertGreater(shifted_lab[0], neutral_lab[0])
            self.assertGreater(shifted_lab[1], neutral_lab[1])
            self.assertLess(shifted_lab[2], neutral_lab[2])

    def test_write_cube_format_and_non_overwrite_guard(self):
        with tempfile.TemporaryDirectory() as tmp:
            cube = Path(tmp) / "look.cube"
            lut_engine.write_cube(
                cube,
                {"name": "Brand Pop", "ops": [{"op": "contrast", "amount": 0.2}]},
                size=5,
            )
            lines = cube.read_text(encoding="utf-8").splitlines()
            self.assertEqual(lines[0], 'TITLE "Brand Pop"')
            self.assertEqual(lines[1], "LUT_3D_SIZE 5")
            self.assertEqual(len(lines), 2 + 5**3)

            with self.assertRaises(FileExistsError):
                lut_engine.write_cube(cube, {"name": "New", "ops": []}, size=5, force=False)

    def test_starter_library_validates_except_external_stats(self):
        looks, base_dir = lut_engine.load_looks(ASSETS / "looks_library.json")
        self.assertGreaterEqual(len(looks), 10)
        for key, look in looks.items():
            with self.subTest(look=key):
                out = lut_engine.apply_ops((0.25, 0.5, 0.75), look.get("ops", []), base_dir=base_dir)
                self.assertTrue(all(0.0 <= c <= 1.0 for c in out))


class ColorGradeCliTests(unittest.TestCase):
    def test_invalid_cli_arguments_do_not_create_output(self):
        with tempfile.TemporaryDirectory() as cwd:
            out = Path(cwd) / "out"
            result = subprocess.run(
                [sys.executable, "-B", "-I", str(SCRIPTS / "render_grade.py"), "clip.mp4",
                 "--looks", "looks.json", "--out", str(out), "--size", "invalid"],
                cwd=cwd, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            self.assertIn("--size", result.stderr)
            self.assertFalse(out.exists())

    def test_missing_input_does_not_create_output(self):
        if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
            if os.environ.get("REQUIRE_FFMPEG") == "1":
                self.fail("ffmpeg and ffprobe are required")
            self.skipTest("ffmpeg and ffprobe not on PATH")
        with tempfile.TemporaryDirectory() as cwd:
            out = Path(cwd) / "out"
            result = subprocess.run(
                [sys.executable, "-B", "-I", str(SCRIPTS / "render_grade.py"), "missing.mp4",
                 "--looks", "looks.json", "--out", str(out)],
                cwd=cwd, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["status"], "UNAVAILABLE")
            self.assertIn("missing.mp4", report["error"])
            self.assertFalse(out.exists())


class ColorGradeFfmpegTests(unittest.TestCase):
    def setUp(self):
        if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
            if os.environ.get("REQUIRE_FFMPEG") == "1":
                self.fail("ffmpeg and ffprobe are required for live color-grade tests")
            self.skipTest("ffmpeg and ffprobe not on PATH")
        self.tmp_ctx = tempfile.TemporaryDirectory(prefix="color_grade_test_")
        self.tmp = Path(self.tmp_ctx.name)
        self.clip = self.tmp / "clip.mp4"
        self.ref = self.tmp / "ref.png"
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-f",
                "lavfi",
                "-i",
                "testsrc2=size=160x90:rate=12:duration=1",
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                str(self.clip),
            ],
            check=True,
        )
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-f",
                "lavfi",
                "-i",
                "color=c=#D9822B:size=160x90:d=1",
                "-frames:v",
                "1",
                str(self.ref),
            ],
            check=True,
        )

    def tearDown(self):
        self.tmp_ctx.cleanup()

    def test_match_render_stills_video_and_showreel_pipeline(self):
        stats_json = self.tmp / "match.json"
        res_match = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "match_reference.py"), str(self.clip), str(self.ref), str(stats_json)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res_match.returncode, 0, res_match.stdout + res_match.stderr)
        self.assertTrue(stats_json.is_file())

        looks_json = self.tmp / "looks.json"
        looks_json.write_text(
            json.dumps({
                "00_ungraded": {"name": "Ungraded", "settings": "raw", "ops": []},
                "01_matched": {"name": "Matched", "settings": "warm ref", "ops": [{"op": "match", "stats": "match.json"}]},
                "02_noir": {"name": "Noir", "settings": "mono", "ops": [{"op": "mono"}], "vignette": "PI/5"},
            }),
            encoding="utf-8",
        )

        stills_out = self.tmp / "stills_out"
        res_stills = subprocess.run(
            [
                sys.executable,
                "-B",
                str(SCRIPTS / "render_grade.py"),
                str(self.clip),
                "--looks",
                str(looks_json),
                "--out",
                str(stills_out),
                "--frame",
                "0",
                "--size",
                "9",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res_stills.returncode, 0, res_stills.stdout + res_stills.stderr)
        self.assertTrue((stills_out / "grid.png").is_file())
        self.assertTrue((stills_out / "stills" / "01_matched.png").is_file())

        video_out = self.tmp / "video_out"
        res_video = subprocess.run(
            [
                sys.executable,
                "-B",
                str(SCRIPTS / "render_grade.py"),
                str(self.clip),
                "--looks",
                str(looks_json),
                "--out",
                str(video_out),
                "--video",
                "--size",
                "9",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res_video.returncode, 0, res_video.stdout + res_video.stderr)
        video_report = json.loads(res_video.stdout)
        self.assertEqual(video_report["status"], "PASS")
        self.assertTrue(video_report["outputs"]["01_matched"]["frame_parity"])

        output = Path(video_report["outputs"]["01_matched"]["mp4"])
        original = output.read_bytes()
        res_refuse = subprocess.run(
            [
                sys.executable,
                "-B",
                "-I",
                str(SCRIPTS / "render_grade.py"),
                str(self.clip),
                "--looks",
                str(looks_json),
                "--out",
                str(video_out),
                "--video",
                "--size",
                "9",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res_refuse.returncode, 2)
        self.assertIn("refusing to overwrite", res_refuse.stdout)
        self.assertEqual(output.read_bytes(), original)

        reel_mp4 = self.tmp / "showreel.mp4"
        res_reel = subprocess.run(
            [
                sys.executable,
                "-B",
                str(SCRIPTS / "build_showreel.py"),
                "--renders",
                str(video_out),
                "--looks",
                str(looks_json),
                "--out",
                str(reel_mp4),
                "--seg",
                "1.0",
                "--wipe",
                "0.25",
                "--fps",
                "12",
                "--size",
                "160x90",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res_reel.returncode, 0, res_reel.stdout + res_reel.stderr)
        self.assertTrue(reel_mp4.is_file())


if __name__ == "__main__":
    unittest.main()
