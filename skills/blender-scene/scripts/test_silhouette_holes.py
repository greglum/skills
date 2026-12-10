"""Planted-hole tests for silhouette_holes.py: stdlib PNG decoding, hole facts, and declared limits."""

from __future__ import annotations

import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

SCRIPTS = Path(__file__).resolve().parent
SCRIPT = SCRIPTS / "silhouette_holes.py"
sys.path.insert(0, str(SCRIPTS))
import silhouette_holes
from test_blender_runtime import _probe_blender


def _chunk(ctype: bytes, body: bytes) -> bytes:
    return struct.pack(">I", len(body)) + ctype + body + struct.pack(">I", zlib.crc32(ctype + body) & 0xFFFFFFFF)


def _filter_line(kind: int, line: bytes, prev: bytes, bpp: int) -> bytes:
    out = bytearray(len(line))
    for i, value in enumerate(line):
        a = line[i - bpp] if i >= bpp else 0
        b = prev[i]
        c = prev[i - bpp] if i >= bpp else 0
        if kind == 0:
            pred = 0
        elif kind == 1:
            pred = a
        elif kind == 2:
            pred = b
        elif kind == 3:
            pred = (a + b) >> 1
        else:
            p = a + b - c
            pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
            pred = a if pa <= pb and pa <= pc else (b if pb <= pc else c)
        out[i] = (value - pred) & 0xFF
    return bytes(out)


def write_png(path: Path, grid: list[str], depth: int = 8, color: int = 6, interlace: int = 0) -> None:
    """Encode '#' as opaque and '.' as transparent, cycling all five filter types by row."""
    height, width = len(grid), len(grid[0])
    channels = {0: 1, 2: 3, 4: 2, 6: 4}[color]
    full = (1 << depth) - 1
    bpp = channels * depth // 8
    rows, prev = [], bytes(width * bpp)
    for y, text in enumerate(grid):
        line = bytearray()
        for ch in text:
            alpha = full if ch == "#" else 0
            px = [full - alpha] * (channels - 1) + ([alpha] if color in (4, 6) else [alpha])
            for value in px:
                line += value.to_bytes(depth // 8, "big")
        kind = y % 5
        rows.append(bytes([kind]) + _filter_line(kind, bytes(line), prev, bpp))
        prev = bytes(line)
    ihdr = struct.pack(">IIBBBBB", width, height, depth, color, 0, 0, interlace)
    path.write_bytes(
        silhouette_holes.PNG_SIGNATURE
        + _chunk(b"IHDR", ihdr)
        + _chunk(b"IDAT", zlib.compress(b"".join(rows)))
        + _chunk(b"IEND", b"")
    )


RING_AND_POCKETS = [
    "..........",
    ".######...",
    ".#....#...",
    ".#.##.#.##",
    ".#....#.#.",
    ".######.#.",
    "...#.#..##",
    "....#.....",
    "..........",
]


class SilhouetteHoleTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def _run(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, "-B", "-I", str(SCRIPT), *args], capture_output=True, text=True, check=False
        )

    def test_planted_holes_measured_across_bit_depths_and_filters(self):
        """The ring encloses a 10 px hole around a 2 px island; the row 6 pocket is closed only by
        diagonal opaque steps, so 4-connected background makes it a 1 px hole; the right bracket
        opens onto the border and is not a hole."""
        for depth, color in ((8, 6), (16, 6), (8, 4), (16, 4)):
            with self.subTest(depth=depth, color=color):
                png = self.tmp / f"ring_{depth}_{color}.png"
                write_png(png, RING_AND_POCKETS, depth=depth, color=color)
                width, height, mask = silhouette_holes.read_opaque_mask(png, 0.5)
                facts = silhouette_holes.measure_holes(width, height, mask)
                self.assertEqual((facts["width"], facts["height"]), (10, 9))
                self.assertEqual(facts["holes"], 2)
                self.assertEqual(facts["hole_areas_px"], [10, 1])
                self.assertEqual(facts["largest_holes"][0]["bbox"], [2, 2, 5, 4])
                self.assertEqual(facts["foreground_components"], 3)

    def test_no_limit_means_no_verdict_and_declared_limit_decides_exit(self):
        png = self.tmp / "ring.png"
        write_png(png, RING_AND_POCKETS)
        res = self._run(str(png))
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        report = json.loads(res.stdout)
        self.assertNotIn("pass", report)
        self.assertNotIn("max_holes", report)
        self.assertNotIn("pass", report["images"][0])
        self.assertEqual(report["images"][0]["holes"], 2)

        failed = self._run(str(png), "--max-holes", "1")
        self.assertEqual(failed.returncode, 1, failed.stdout)
        self.assertFalse(json.loads(failed.stdout)["pass"])
        met = self._run(str(png), "--max-holes", "2")
        self.assertEqual(met.returncode, 0, met.stdout)
        self.assertTrue(json.loads(met.stdout)["pass"])

    def test_inputs_without_measurable_alpha_are_errors_not_zero_holes(self):
        cases = {
            "rgb.png": lambda p: write_png(p, ["##", "##"], color=2),
            "interlaced.png": lambda p: write_png(p, ["##", "##"], interlace=1),
            "not_png.png": lambda p: p.write_bytes(b"GIF89a"),
        }
        for name, make in cases.items():
            with self.subTest(name=name):
                path = self.tmp / name
                make(path)
                res = self._run(str(path))
                self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
                self.assertIn("error", json.loads(res.stdout))
        res = self._run("--dump-alpha", str(self.tmp / "out"))
        self.assertEqual(res.returncode, 2)
        self.assertIn("inside Blender", json.loads(res.stdout)["error"])

    def test_corrupt_ihdr_cutoff_boundary_and_json_safety(self):
        short_ihdr = self.tmp / "short_ihdr.png"
        short_ihdr.write_bytes(
            silhouette_holes.PNG_SIGNATURE
            + _chunk(b"IHDR", b"\x00" * 12)
            + _chunk(b"IDAT", zlib.compress(b"\x00\x00\x00\x00\x00"))
            + _chunk(b"IEND", b"")
        )
        zero_w = self.tmp / "zero_w.png"
        zero_w.write_bytes(
            silhouette_holes.PNG_SIGNATURE
            + _chunk(b"IHDR", struct.pack(">IIBBBBB", 0, 2, 8, 6, 0, 0, 0))
            + _chunk(b"IDAT", zlib.compress(b"\x00\x00"))
            + _chunk(b"IEND", b"")
        )
        bad_comp = self.tmp / "bad_comp.png"
        bad_comp.write_bytes(
            silhouette_holes.PNG_SIGNATURE
            + _chunk(b"IHDR", struct.pack(">IIBBBBB", 2, 2, 8, 6, 1, 0, 0))
            + _chunk(b"IDAT", zlib.compress(b"\x00" * 18))
            + _chunk(b"IEND", b"")
        )
        for bad in (short_ihdr, zero_w, bad_comp):
            res = self._run(str(bad))
            self.assertEqual(res.returncode, 2, bad.name + ": " + res.stdout + res.stderr)
            self.assertIn("error", json.loads(res.stdout))

        cutoff = 251.5 / 255.0
        boundary_png = self.tmp / "boundary.png"
        raw_rows = bytearray()
        for y in range(3):
            raw_rows.append(0)
            for x in range(3):
                alpha = 251 if (x, y) == (1, 1) else 255
                raw_rows.extend((0, 0, 0, alpha))
        boundary_png.write_bytes(
            silhouette_holes.PNG_SIGNATURE
            + _chunk(b"IHDR", struct.pack(">IIBBBBB", 3, 3, 8, 6, 0, 0, 0))
            + _chunk(b"IDAT", zlib.compress(bytes(raw_rows)))
            + _chunk(b"IEND", b"")
        )
        b_res = self._run(str(boundary_png), "--alpha-cutoff", repr(cutoff))
        self.assertEqual(b_res.returncode, 0, b_res.stdout + b_res.stderr)
        self.assertEqual(json.loads(b_res.stdout)["images"][0]["holes"], 1)

        before = boundary_png.read_bytes()
        self_json = self._run(str(boundary_png), "--json", str(boundary_png))
        self.assertEqual(self_json.returncode, 2, self_json.stdout + self_json.stderr)
        self.assertEqual(boundary_png.read_bytes(), before)

        dir_json = self._run(str(boundary_png), "--json", str(self.tmp))
        self.assertEqual(dir_json.returncode, 2, dir_json.stdout + dir_json.stderr)
        self.assertIn("error", json.loads(dir_json.stdout))


class LiveBlenderSilhouetteTests(unittest.TestCase):
    def test_dump_alpha_renders_planted_window_frame(self):
        blender, reason = _probe_blender()
        if blender is None:
            if os.environ.get("REQUIRE_LIVE_BLENDER") == "1":
                raise AssertionError(f"REQUIRE_LIVE_BLENDER=1 set but probe failed: {reason}")
            self.skipTest(reason)
        with tempfile.TemporaryDirectory(prefix="silhouette_live_") as name:
            tmp = Path(name)
            blend = tmp / "frame.blend"
            build = tmp / "build.py"
            build.write_text(
                f"""import bmesh
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def slab(name, x0, x1, z0, z1):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    verts = [bm.verts.new(co) for co in ((x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1))]
    bm.faces.new(verts)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    scene.collection.objects.link(obj)
    return obj

for part in (("Top", -1, 1, 0.6, 1), ("Bottom", -1, 1, -1, -0.6), ("Left", -1, -0.6, -1, 1), ("Right", 0.6, 1, -1, 1)):
    slab("Frame" + part[0], *part[1:])
slab("Blocker", -0.2, 0.2, -0.2, 0.2)
cam_data = bpy.data.cameras.new("Cam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 4.0
cam = bpy.data.objects.new("Cam", cam_data)
cam.location = (0, -5, 0)
cam.rotation_euler = (1.5707963267948966, 0, 0)
scene.collection.objects.link(cam)
scene.camera = cam
scene.render.resolution_x = scene.render.resolution_y = 100
scene.render.resolution_percentage = 100
if hasattr(scene.render.image_settings, "media_type"):
    scene.render.image_settings.media_type = "VIDEO"
scene.render.image_settings.file_format = "FFMPEG"
bpy.ops.wm.save_as_mainfile(filepath={str(blend)!r})
""",
                encoding="utf-8",
            )
            env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
            setup = subprocess.run(
                [blender, "-b", "--factory-startup", "--python-exit-code", "1", "-P", str(build)],
                capture_output=True, text=True, timeout=120, env=env, check=False,
            )
            self.assertEqual(setup.returncode, 0, setup.stdout + setup.stderr)

            def dump(out: str, *extra: str) -> dict:
                res = subprocess.run(
                    [blender, "-b", "--factory-startup", str(blend), "--python-exit-code", "1", "-P", str(SCRIPT),
                     "--", "--dump-alpha", str(tmp / out), "--json", str(tmp / f"{out}.json"), *extra],
                    capture_output=True, text=True, timeout=240, env=env, check=False,
                )
                self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
                return json.loads((tmp / f"{out}.json").read_text(encoding="utf-8"))

            frame_only = dump("frame", "--objects", "FrameTop", "FrameBottom", "FrameLeft", "FrameRight")
            image = frame_only["images"][0]
            self.assertEqual((image["width"], image["height"]), (100, 100))
            self.assertEqual(image["holes"], 1)
            window_px = 1.2 / 4.0 * 100
            self.assertTrue((window_px - 2) ** 2 <= image["largest_hole_px"] <= (window_px + 2) ** 2, image)
            self.assertNotIn("pass", frame_only)

            with_blocker = dump("all")
            self.assertEqual(with_blocker["images"][0]["holes"], 1)
            self.assertLess(with_blocker["images"][0]["largest_hole_px"], image["largest_hole_px"])

            again = subprocess.run(
                [blender, "-b", "--factory-startup", str(blend), "--python-exit-code", "1", "-P", str(SCRIPT),
                 "--", "--dump-alpha", str(tmp / "frame")],
                capture_output=True, text=True, timeout=240, env=env, check=False,
            )
            self.assertNotEqual(again.returncode, 0, "existing alpha stills must not be overwritten without --force")

            marker_blend = tmp / "marker.blend"
            marker_build = tmp / "marker_build.py"
            marker_build.write_text(
                f"""import math
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
me = bpy.data.meshes.new("P")
me.from_pydata([(-2, 0, -2), (2, 0, -2), (2, 0, 2), (-2, 0, 2)], [], [(0, 1, 2, 3)])
sc.collection.objects.link(bpy.data.objects.new("Panel", me))
c_good = bpy.data.objects.new("GoodCam", bpy.data.cameras.new("GoodCam"))
c_good.location = (0, -5, 0)
c_good.rotation_euler = (math.pi / 2, 0, 0)
sc.collection.objects.link(c_good)
c_away = bpy.data.objects.new("AwayCam", bpy.data.cameras.new("AwayCam"))
c_away.location = (0, -5, 0)
c_away.rotation_euler = (math.pi / 2, 0, math.pi)
sc.collection.objects.link(c_away)
sc.camera = c_good
sc.render.resolution_x = sc.render.resolution_y = 64
sc.render.resolution_percentage = 100
marker = sc.timeline_markers.new("Switch", frame=2)
marker.camera = c_away
bpy.ops.wm.save_as_mainfile(filepath={str(marker_blend)!r})
""",
                encoding="utf-8",
            )
            self.assertEqual(
                subprocess.run([blender, "-b", "--factory-startup", "--python-exit-code", "1", "-P", str(marker_build)], capture_output=True, text=True, timeout=120, env=env).returncode,
                0,
            )
            m_res = subprocess.run(
                [blender, "-b", "--factory-startup", str(marker_blend), "--python-exit-code", "1", "-P", str(SCRIPT),
                 "--", "--dump-alpha", str(tmp / "marker_out"), "--json", str(tmp / "marker.json"), "--camera", "GoodCam", "--frames", "2"],
                capture_output=True, text=True, timeout=120, env=env, check=False,
            )
            self.assertEqual(m_res.returncode, 0, m_res.stdout + m_res.stderr)
            m_report = json.loads((tmp / "marker.json").read_text(encoding="utf-8"))
            self.assertGreater(m_report["images"][0]["opaque_pixels"], 1000)


if __name__ == "__main__":
    unittest.main()
