"""Frozen schema 1 contract tests for dump_scene_contract.py (offline helpers plus live Blender)."""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest

SCRIPTS = Path(__file__).resolve().parent
SCRIPT = SCRIPTS / "dump_scene_contract.py"
sys.path.insert(0, str(SCRIPTS))
import dump_scene_contract as dsc
from test_blender_runtime import _probe_blender

TOP_KEYS = ["schema", "frame", "up", "safe_zones", "limits", "cameras", "subjects"]


class OfflineContractTests(unittest.TestCase):
    def test_frame_sampling_and_times(self):
        self.assertEqual(dsc.frame_block(1920, 1080, 50, 30000, 1001.0), {"width": 960, "height": 540, "fps": 29.97003})
        self.assertEqual(dsc.frame_block(1920, 1080, 100, 24, 1.0)["fps"], 24)
        self.assertEqual(dsc.sample_frames(1, 25, 10, None), [1, 11, 21, 25])
        self.assertEqual(dsc.sample_frames(1, 25, 1, [13, 1, 13]), [1, 13])
        self.assertEqual(dsc.frame_time(13, 1, 24.0), 0.5)
        self.assertEqual(dsc.parse_subject("Hero"), ("Hero", "support", None))
        self.assertEqual(dsc.parse_subject("Hero:hero:Cam"), ("Hero", "hero", "Cam"))
        with self.assertRaises(ValueError):
            dsc.sample_frames(5, 25, 1, [1, 5])
        for bad in ("", "Hero::Cam", "a:b:c:d", "Hero:villain"):
            with self.assertRaises(ValueError):
                dsc.parse_subject(bad)

    def test_optional_keys_appear_only_when_declared(self):
        frame = {"width": 960, "height": 540, "fps": 24}
        bare = dsc.build_contract(frame, [], [], None, None)
        self.assertEqual(list(bare), ["schema", "frame", "up", "cameras", "subjects"])
        limits = dsc.build_limits(focal_mm=(24.0, 85.0), max_screen_speed=0.5)
        self.assertEqual(limits, {"focal_mm": [24, 85], "max_screen_speed": 0.5})
        full = dsc.build_contract(frame, [], [], {"action": 0.9}, limits)
        self.assertEqual(list(full), TOP_KEYS)
        with self.assertRaises(ValueError):
            dsc.build_limits(pitch_deg=(10.0, -10.0))

    def test_cli_outside_blender_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            res = subprocess.run(
                [sys.executable, "-B", "-I", str(SCRIPT), "--out", str(Path(tmp) / "c.json")],
                capture_output=True, text=True, check=False,
            )
        self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
        self.assertIn("inside Blender", json.loads(res.stdout)["error"])

    def test_concurrent_write_json_without_force_only_allows_one_writer(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "contract.json"
            barrier = threading.Barrier(2)
            results: list[str] = []

            def worker():
                barrier.wait()
                try:
                    dsc.write_json(out, {"schema": 1}, force=False)
                    results.append("ok")
                except ValueError:
                    results.append("refused")

            threads = [threading.Thread(target=worker), threading.Thread(target=worker)]
            for t in threads:
                t.start()
            for t in threads:
                t.join()
            self.assertEqual(sorted(results), ["ok", "refused"])


FIXTURE = """import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 1920, 1080, 50
scene.render.fps, scene.render.fps_base = 24, 1.0
scene.frame_start, scene.frame_end = 1, 25

def cube(name, size, loc, parent=None):
    me = bpy.data.meshes.new(name)
    h = size / 2
    verts = [(x, y, z) for x in (-h, h) for y in (-h, h) for z in (-h, h)]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me.from_pydata(verts, [], faces)
    obj = bpy.data.objects.new(name, me)
    scene.collection.objects.link(obj)
    obj.parent = parent
    obj.location = loc
    return obj

hero = cube("Hero", 2.0, (0, 0, 1))
cube("HeroHat", 1.0, (0, 0, 1.5), parent=hero)
hero.keyframe_insert("location", frame=1)
hero.location = (0, 0, 2)
hero.keyframe_insert("location", frame=25)

aim = bpy.data.objects.new("Aim", None)
scene.collection.objects.link(aim)

cam_data = bpy.data.cameras.new("Cam")
cam_data.lens, cam_data.sensor_width, cam_data.sensor_fit = 50.0, 36.0, "AUTO"
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
cam.location = (0, -10, 1)
cam.keyframe_insert("location", frame=1)
cam.location = (10, -10, 1)
cam.keyframe_insert("location", frame=25)
track = cam.constraints.new("TRACK_TO")
track.target, track.track_axis, track.up_axis = aim, "TRACK_NEGATIVE_Z", "UP_Y"
scene.camera = cam

wide_data = bpy.data.cameras.new("Wide")
wide_data.lens, wide_data.sensor_height, wide_data.sensor_fit = 24.0, 24.0, "VERTICAL"
wide_data.dof.focus_distance = 5.0
wide = bpy.data.objects.new("Wide", wide_data)
scene.collection.objects.link(wide)
wide.location = (0, -5, 0)
wide.rotation_euler = (1.5707963267948966, 0, 0)
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
"""


class LiveBlenderContractTests(unittest.TestCase):
    def test_dump_matches_planted_scene(self):
        blender, reason = _probe_blender()
        if blender is None:
            if os.environ.get("REQUIRE_LIVE_BLENDER") == "1":
                raise AssertionError(f"REQUIRE_LIVE_BLENDER=1 set but probe failed: {reason}")
            self.skipTest(reason)
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        with tempfile.TemporaryDirectory(prefix="contract_live_") as name:
            tmp = Path(name)
            blend = tmp / "shot.blend"
            build = tmp / "build.py"
            build.write_text(f"BLEND = {str(blend)!r}\n" + FIXTURE, encoding="utf-8")
            setup = subprocess.run(
                [blender, "-b", "--factory-startup", "--python-exit-code", "1", "-P", str(build)],
                capture_output=True, text=True, timeout=120, env=env, check=False,
            )
            self.assertEqual(setup.returncode, 0, setup.stdout + setup.stderr)
            out = tmp / "contract.json"
            cmd = [
                blender, "-b", "--factory-startup", str(blend), "--python-exit-code", "1", "-P", str(SCRIPT), "--",
                "--out", str(out), "--subject", "Hero:hero", "--step", "12",
                "--action-safe", "0.9", "--title-safe", "0.8", "--pitch-deg", "-15", "15",
                "--max-screen-speed", "0.5",
            ]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=240, env=env, check=False)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            contract = json.loads(out.read_text(encoding="utf-8"))

            self.assertEqual(list(contract), TOP_KEYS)
            self.assertEqual(contract["frame"], {"width": 960, "height": 540, "fps": 24})
            self.assertEqual(contract["up"], "Z")
            self.assertEqual(contract["safe_zones"], {"action": 0.9, "title": 0.8})
            self.assertEqual(contract["limits"], {"pitch_deg": [-15, 15], "max_screen_speed": 0.5})

            cams = {c["name"]: c for c in contract["cameras"]}
            self.assertEqual(sorted(cams), ["Cam", "Wide"])
            cam = cams["Cam"]
            self.assertEqual(list(cam), ["name", "focal_mm", "sensor_mm", "sensor_fit", "keys"])
            self.assertEqual((cam["focal_mm"], cam["sensor_mm"], cam["sensor_fit"]), (50, 36, "AUTO"))
            self.assertEqual([k["t"] for k in cam["keys"]], [0, 0.5, 1])
            self.assertEqual(cam["keys"][0]["position"], [0, -10, 1])
            self.assertEqual(cam["keys"][-1]["position"], [10, -10, 1])
            for key in (cam["keys"][0], cam["keys"][-1]):
                for got in key["target"]:
                    self.assertAlmostEqual(got, 0.0, places=4)
            wide = cams["Wide"]
            self.assertEqual((wide["focal_mm"], wide["sensor_mm"], wide["sensor_fit"]), (24, 24, "VERTICAL"))
            for got, want in zip(wide["keys"][0]["target"], (0, 0, 0)):
                self.assertAlmostEqual(got, want, places=4)

            (subject,) = contract["subjects"]
            self.assertEqual(list(subject), ["name", "role", "camera", "keys"])
            self.assertEqual((subject["name"], subject["role"], subject["camera"]), ("Hero", "hero", "Cam"))
            self.assertEqual(list(subject["keys"][0]), ["t", "bbox_min", "bbox_max"])
            self.assertEqual(subject["keys"][0]["bbox_min"], [-1, -1, 0])
            self.assertEqual(subject["keys"][0]["bbox_max"], [1, 1, 3])
            self.assertEqual(subject["keys"][-1]["bbox_max"], [1, 1, 4])

            again = subprocess.run(cmd, capture_output=True, text=True, timeout=240, env=env, check=False)
            self.assertEqual(again.returncode, 2, again.stdout + again.stderr)
            self.assertIn("refusing to overwrite", again.stdout)

            dup_cam = subprocess.run(
                [
                    blender, "-b", "--factory-startup", str(blend), "--python-exit-code", "1", "-P", str(SCRIPT),
                    "--", "--out", str(tmp / "dup_cam.json"), "--cameras", "Cam", "Cam",
                ],
                capture_output=True, text=True, timeout=120, env=env, check=False,
            )
            self.assertEqual(dup_cam.returncode, 2, dup_cam.stdout + dup_cam.stderr)
            self.assertIn("duplicate camera", dup_cam.stdout)

            dup_subj = subprocess.run(
                [
                    blender, "-b", "--factory-startup", str(blend), "--python-exit-code", "1", "-P", str(SCRIPT),
                    "--", "--out", str(tmp / "dup_subj.json"), "--subject", "Hero:hero", "--subject", "Hero:support",
                ],
                capture_output=True, text=True, timeout=120, env=env, check=False,
            )
            self.assertEqual(dup_subj.returncode, 2, dup_subj.stdout + dup_subj.stderr)
            self.assertIn("duplicate subject", dup_subj.stdout)

            bad_blend = tmp / "unsupported.blend"
            bad_build = tmp / "bad_build.py"
            bad_build.write_text(
                f"""import math
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
me = bpy.data.meshes.new("C")
me.from_pydata([(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)], [], [(0,1,2,3),(4,5,6,7),(0,1,5,4),(2,3,7,6),(0,3,7,4),(1,2,6,5)])
ob = bpy.data.objects.new("Cube", me)
sc.collection.objects.link(ob)
cd = bpy.data.cameras.new("Cam")
cd.dof.focus_distance = 0.0
cam = bpy.data.objects.new("Cam", cd)
cam.location = (0, -10, 0)
cam.rotation_euler = (math.pi / 2, math.pi / 2, 0)
sc.collection.objects.link(cam)
sc.camera = cam
bpy.ops.wm.save_as_mainfile(filepath={str(bad_blend)!r})
""",
                encoding="utf-8",
            )
            setup_bad = subprocess.run(
                [blender, "-b", "--factory-startup", "--python-exit-code", "1", "-P", str(bad_build)],
                capture_output=True, text=True, timeout=120, env=env, check=False,
            )
            self.assertEqual(setup_bad.returncode, 0, setup_bad.stdout + setup_bad.stderr)
            rolled = subprocess.run(
                [blender, "-b", "--factory-startup", str(bad_blend), "--python-exit-code", "1", "-P", str(SCRIPT), "--", "--out", str(tmp / "rolled.json")],
                capture_output=True, text=True, timeout=120, env=env, check=False,
            )
            self.assertEqual(rolled.returncode, 2, rolled.stdout + rolled.stderr)
            self.assertIn("non-zero roll", rolled.stdout)

            edge_blend = tmp / "zero_focus.blend"
            edge_build = tmp / "edge_build.py"
            edge_build.write_text(
                f"""import math
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
me = bpy.data.meshes.new("C")
me.from_pydata([(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)], [], [(0,1,2,3),(4,5,6,7),(0,1,5,4),(2,3,7,6),(0,3,7,4),(1,2,6,5)])
sc.collection.objects.link(bpy.data.objects.new("Cube", me))
cd = bpy.data.cameras.new("Cam")
cd.dof.focus_distance = 0.0
cam = bpy.data.objects.new("Cam", cd)
cam.location = (0, -10, 0)
cam.rotation_euler = (math.pi / 2, 0, 0)
sc.collection.objects.link(cam)
sc.camera = cam
bpy.ops.wm.save_as_mainfile(filepath={str(edge_blend)!r})
""",
                encoding="utf-8",
            )
            self.assertEqual(
                subprocess.run([blender, "-b", "--factory-startup", "--python-exit-code", "1", "-P", str(edge_build)], capture_output=True, text=True, timeout=120, env=env).returncode,
                0,
            )
            zf = subprocess.run(
                [blender, "-b", "--factory-startup", str(edge_blend), "--python-exit-code", "1", "-P", str(SCRIPT), "--", "--out", str(tmp / "zf.json"), "--frames", "1"],
                capture_output=True, text=True, timeout=120, env=env, check=False,
            )
            self.assertEqual(zf.returncode, 0, zf.stdout + zf.stderr)
            zkey = json.loads((tmp / "zf.json").read_text(encoding="utf-8"))["cameras"][0]["keys"][0]
            self.assertNotEqual(zkey["position"], zkey["target"])


if __name__ == "__main__":
    unittest.main()
