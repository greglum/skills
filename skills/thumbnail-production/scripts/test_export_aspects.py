"""Hermetic tests for export_aspects.py crop plans and header parsing."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import stat
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import export_aspects as ea

SCRIPT = SCRIPTS / "export_aspects.py"


def _chunk(tag: bytes, body: bytes) -> bytes:
    return struct.pack(">I", len(body)) + tag + body + struct.pack(">I", zlib.crc32(tag + body) & 0xFFFFFFFF)


def _png(width: int, height: int) -> bytes:
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)
    raw = b"".join(b"\x00" + (b"\x00" * width) for _ in range(height))
    return b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", zlib.compress(raw)) + _chunk(b"IEND", b"")


def _jpeg(width: int, height: int) -> bytes:
    app0 = b"JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00"
    sof0 = struct.pack(">BHHB", 8, height, width, 3) + b"\x01\x11\x00\x02\x11\x01\x03\x11\x01"
    return (
        b"\xff\xd8"
        + b"\xff\xe0" + struct.pack(">H", len(app0) + 2) + app0
        + b"\xff\xc0" + struct.pack(">H", len(sof0) + 2) + sof0
        + b"\xff\xd9"
    )


def _webp(width: int, height: int) -> bytes:
    payload = b"\x00\x00\x00\x00" + (width - 1).to_bytes(3, "little") + (height - 1).to_bytes(3, "little")
    riff_body = b"WEBP" + b"VP8X" + struct.pack("<I", len(payload)) + payload
    return b"RIFF" + struct.pack("<I", len(riff_body)) + riff_body


class ExportAspectsTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-B", "-I", str(SCRIPT), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_png_jpeg_and_webp_dimensions(self):
        self.assertEqual(ea.parse_image_bytes(_png(17, 29)), ("png", 17, 29))
        self.assertEqual(ea.parse_image_bytes(_jpeg(40, 24)), ("jpeg", 40, 24))
        self.assertEqual(ea.parse_image_bytes(_webp(64, 48)), ("webp", 64, 48))

    def test_dry_run_square_wide_portrait_crop_math(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            master = root / "master.png"
            master.write_bytes(_png(1920, 1080))
            out = root / "exports"
            res = self.run_cli(
                "--input", str(master),
                "--output-dir", str(out),
                "--presets", "square,wide,portrait",
                "--dry-run",
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertFalse(out.exists())
            data = json.loads(res.stdout)
        self.assertTrue(data["dry_run"])
        self.assertEqual(data["source"]["width"], 1920)
        self.assertEqual(data["source"]["height"], 1080)
        exports = {item["name"]: item for item in data["exports"]}
        self.assertEqual(set(exports), {"square", "wide", "portrait"})
        self.assertEqual(exports["square"]["target"], {"width": 1080, "height": 1080})
        self.assertEqual(exports["square"]["crop"], {"x": 420, "y": 0, "width": 1080, "height": 1080})
        self.assertFalse(exports["square"]["upscaled"])
        self.assertEqual(exports["wide"]["target"], {"width": 1280, "height": 720})
        self.assertEqual(exports["wide"]["crop"], {"x": 0, "y": 0, "width": 1920, "height": 1080})
        self.assertFalse(exports["wide"]["upscaled"])
        self.assertEqual(exports["portrait"]["target"], {"width": 1080, "height": 1920})
        self.assertEqual(exports["portrait"]["crop"], {"x": 658, "y": 4, "width": 603, "height": 1072})
        self.assertTrue(exports["portrait"]["upscaled"])

    def test_small_master_marks_upscaled(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            master = root / "small.png"
            master.write_bytes(_png(64, 64))
            res = self.run_cli(
                "--input", str(master),
                "--output-dir", str(root / "out"),
                "--presets", "square,wide,portrait",
                "--dry-run",
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            data = json.loads(res.stdout)
        exports = {item["name"]: item for item in data["exports"]}
        self.assertEqual(exports["square"]["crop"], {"x": 0, "y": 0, "width": 64, "height": 64})
        self.assertEqual(exports["wide"]["crop"], {"x": 0, "y": 14, "width": 64, "height": 36})
        self.assertEqual(exports["portrait"]["crop"], {"x": 14, "y": 0, "width": 36, "height": 64})
        self.assertTrue(all(item["upscaled"] for item in exports.values()))

    def test_out_of_bounds_crop_exits_2(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            master = root / "master.png"
            master.write_bytes(_png(8, 8))
            plan = root / "plan.json"
            plan.write_text(json.dumps({
                "exports": [{
                    "name": "bad",
                    "width": 10,
                    "height": 10,
                    "crop": {"x": 0, "y": 0, "width": 50, "height": 50},
                }],
            }), encoding="utf-8")
            res = self.run_cli(
                "--input", str(master),
                "--output-dir", str(root / "out"),
                "--plan", str(plan),
            )
        self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
        self.assertIn("bounds", res.stderr)

    def test_nonempty_output_dir_exits_2(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            master = root / "master.png"
            master.write_bytes(_png(32, 32))
            out = root / "out"
            out.mkdir()
            (out / "existing.txt").write_text("keep", encoding="utf-8")
            res = self.run_cli(
                "--input", str(master),
                "--output-dir", str(out),
                "--presets", "square",
            )
            self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
            self.assertIn("non-empty", res.stderr)
            self.assertEqual((out / "existing.txt").read_text(encoding="utf-8"), "keep")

    def test_live_magick_writes_manifest_without_system_binary(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            master = root / "master.png"
            master.write_bytes(_png(32, 32))
            rendered = root / "rendered.png"
            rendered.write_bytes(_png(16, 16))
            plan = root / "plan.json"
            plan.write_text(
                json.dumps({"exports": [{"name": "square", "width": 16, "height": 16}]}),
                encoding="utf-8",
            )
            log = root / "magick.log"
            bin_dir = root / "bin"
            bin_dir.mkdir()
            fake = bin_dir / "magick"
            fake.write_text(
                "#!/usr/bin/env python3\n"
                "import pathlib, sys\n"
                f"pathlib.Path(sys.argv[-1]).write_bytes(pathlib.Path({str(rendered)!r}).read_bytes())\n"
                f"pathlib.Path({str(log)!r}).write_text('\\n'.join(sys.argv[1:]))\n",
                encoding="utf-8",
            )
            fake.chmod(fake.stat().st_mode | stat.S_IXUSR)
            out = root / "out"
            env = os.environ.copy()
            env["PATH"] = f"{bin_dir}{os.pathsep}{env.get('PATH', '')}"
            res = subprocess.run(
                [
                    sys.executable, "-B", "-I", str(SCRIPT),
                    "--input", str(master),
                    "--output-dir", str(out),
                    "--plan", str(plan),
                    "--backend", "magick",
                ],
                capture_output=True,
                text=True,
                check=False,
                env=env,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            argv = log.read_text(encoding="utf-8").splitlines()
            self.assertIn("-crop", argv)
            self.assertIn("32x32+0+0", argv)
            self.assertIn("+repage", argv)
            self.assertIn("-resize", argv)
            self.assertIn("16x16!", argv)
            self.assertIn("-strip", argv)
            manifest_path = out / "manifest.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(json.loads(res.stdout), manifest)
            self.assertEqual(manifest["source"]["sha256"], hashlib.sha256(master.read_bytes()).hexdigest())
            self.assertEqual(manifest["backend"], "magick")
            exported = manifest["exports"][0]
            self.assertEqual(exported["crop"], {"x": 0, "y": 0, "width": 32, "height": 32})
            self.assertFalse(exported["upscaled"])
            self.assertEqual(exported["target"], {"width": 16, "height": 16})
            self.assertEqual(exported["actual"]["width"], 16)
            self.assertEqual(exported["actual"]["height"], 16)
            self.assertEqual(exported["bytes"], rendered.stat().st_size)
            self.assertEqual(exported["sha256"], hashlib.sha256(rendered.read_bytes()).hexdigest())
            self.assertEqual(exported["path"], str(out / "square.png"))

    def test_dimension_mismatch_case_collision_and_ffmpeg_exact_crop(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            master = root / "master.png"
            master.write_bytes(_png(32, 32))

            collide_plan = root / "collide.json"
            collide_plan.write_text(
                json.dumps({
                    "exports": [
                        {"name": "Feed", "width": 16, "height": 16},
                        {"name": "feed", "width": 16, "height": 16},
                    ]
                }),
                encoding="utf-8",
            )
            collide = self.run_cli(
                "--input", str(master),
                "--output-dir", str(root / "out-collide"),
                "--plan", str(collide_plan),
                "--dry-run",
            )
            self.assertEqual(collide.returncode, 2, collide.stderr)
            self.assertIn("colliding", collide.stderr)

            cmd = ea._command("ffmpeg", master, root / "out.png", {"x": 1, "y": 2, "width": 15, "height": 17}, 16, 16)
            self.assertIn("crop=15:17:1:2:exact=1,scale=16:16", cmd)

            wrong = root / "wrong.png"
            wrong.write_bytes(_png(4, 4))
            bin_dir = root / "bin"
            bin_dir.mkdir()
            fake = bin_dir / "magick"
            fake.write_text(
                "#!/usr/bin/env python3\n"
                "import pathlib, sys\n"
                f"pathlib.Path(sys.argv[-1]).write_bytes(pathlib.Path({str(wrong)!r}).read_bytes())\n",
                encoding="utf-8",
            )
            fake.chmod(fake.stat().st_mode | stat.S_IXUSR)
            out = root / "out-mismatch"
            env = os.environ.copy()
            env["PATH"] = f"{bin_dir}{os.pathsep}{env.get('PATH', '')}"
            res = subprocess.run(
                [
                    sys.executable, "-B", "-I", str(SCRIPT),
                    "--input", str(master),
                    "--output-dir", str(out),
                    "--presets", "square",
                    "--backend", "magick",
                ],
                capture_output=True,
                text=True,
                check=False,
                env=env,
            )
            self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
            self.assertIn("expected 1080x1080", res.stderr)
            self.assertFalse((out / "manifest.json").exists())

    def test_leading_dash_master_and_second_crop_failure_leaves_zero_partial_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            master = root / "-master.png"
            master.write_bytes(_png(32, 32))
            rendered = root / "rendered.png"
            rendered.write_bytes(_png(16, 16))
            plan = root / "plan.json"
            plan.write_text(
                json.dumps({
                    "exports": [
                        {"name": "first", "width": 16, "height": 16},
                        {"name": "second", "width": 16, "height": 16},
                    ]
                }),
                encoding="utf-8",
            )
            bin_dir = root / "bin"
            bin_dir.mkdir()
            fake = bin_dir / "magick"
            fake.write_text(
                "#!/usr/bin/env python3\n"
                "import pathlib, sys\n"
                "src, dst = sys.argv[1], pathlib.Path(sys.argv[-1])\n"
                "assert not src.startswith('-'), f'unsafe arg: {src}'\n"
                "if dst.name.startswith('second'):\n"
                "    sys.stderr.write('second failed\\n')\n"
                "    raise SystemExit(1)\n"
                f"dst.write_bytes(pathlib.Path({str(rendered)!r}).read_bytes())\n",
                encoding="utf-8",
            )
            fake.chmod(fake.stat().st_mode | stat.S_IXUSR)
            env = os.environ.copy()
            env["PATH"] = f"{bin_dir}{os.pathsep}{env.get('PATH', '')}"

            out = root / "out-fail"
            res = subprocess.run(
                [
                    sys.executable, "-B", "-I", str(SCRIPT),
                    "--input=-master.png",
                    "--output-dir", str(out),
                    "--plan", str(plan),
                    "--backend", "magick",
                ],
                cwd=root,
                capture_output=True,
                text=True,
                check=False,
                env=env,
            )
            self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
            self.assertFalse(out.exists())

            empty_out = root / "empty-out"
            empty_out.mkdir()
            res2 = subprocess.run(
                [
                    sys.executable, "-B", "-I", str(SCRIPT),
                    "--input", str(master),
                    "--output-dir", str(empty_out),
                    "--plan", str(plan),
                    "--backend", "magick",
                ],
                capture_output=True,
                text=True,
                check=False,
                env=env,
            )
            self.assertEqual(res2.returncode, 1, res2.stdout + res2.stderr)
            self.assertEqual(list(empty_out.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
