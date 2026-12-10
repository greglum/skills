"""Planted-defect offline and live headless Blender tests for blender-scene runtime tools."""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import audit_mesh
import export_engine
import review_sheet


class OfflineBlenderToolsTests(unittest.TestCase):
    def test_verdict_flags_planted_topology_defects(self):
        clean = {
            "ngons": 0,
            "quads_pct": 100.0,
            "valence_6plus": 0,
            "non_manifold_edges": 0,
            "loose_verts": 0,
            "loose_edges": 0,
            "zero_area_faces": 0,
            "duplicate_verts": 0,
            "flipped_faces": 0,
            "self_intersections": 0,
            "fidelity_max_pct_of_size": 0.2,
        }
        self.assertEqual(audit_mesh.verdict(clean), [])

        broken = {
            "ngons": 3,
            "quads_pct": 88.5,
            "valence_6plus": 2,
            "non_manifold_edges": 1,
            "loose_verts": 0,
            "loose_edges": 2,
            "zero_area_faces": 1,
            "duplicate_verts": 4,
            "flipped_faces": 1,
            "self_intersections": 5,
            "fidelity_max_pct_of_size": 2.4,
        }
        problems = audit_mesh.verdict(broken, deforming=True)
        joined = " | ".join(problems)
        for token in ("3 n-gons", "88.5% quads", "2 vertices with 6+ edges", "non manifold edges", "self-intersecting", "2.4%"):
            self.assertIn(token, joined)

    def test_evaluate_gate_record_applies_profile_severities(self):
        findings = [
            ("unapplied_scale", ["Crate"], "Crate: unapplied scale [2.0, 2.0, 2.0]"),
            ("open_boundary", ["Crate"], "Crate: 1 open border (4 edges)"),
            ("tri_budget", ["Crate"], "Crate: 25000 triangles, over the 20000 per-mesh limit"),
        ]
        game = audit_mesh.evaluate_gate_record("game", findings)
        self.assertFalse(game["pass"])
        self.assertEqual(len(game["errors"]), 1)
        self.assertEqual(game["warnings"], [])

        render = audit_mesh.evaluate_gate_record("render", findings)
        self.assertTrue(render["pass"])
        self.assertEqual(len(render["warnings"]), 1)

        print_prof = audit_mesh.evaluate_gate_record("print", findings)
        self.assertFalse(print_prof["pass"])
        self.assertIn("open border", " ".join(print_prof["errors"]))

        roblox = audit_mesh.evaluate_gate_record("roblox", findings)
        self.assertFalse(roblox["pass"])
        self.assertEqual(len(roblox["errors"]), 3)

    def test_compare_inspections_catches_round_trip_regressions(self):
        before = {
            "objects": {
                "Body": {
                    "type": "MESH",
                    "size": [1.0, 2.0, 0.5],
                    "tris": 120,
                    "shape_keys": ["Blink", "Smile"],
                    "maps": {"HeroMat": ["Base Color", "Roughness"]},
                },
                "Rig": {"type": "ARMATURE", "bones": 10, "deform_bones": 8, "roots": ["Root"], "scale": [1.0, 1.0, 1.0]},
            },
            "actions": ["Walk", "Idle"],
        }
        after_ok = {
            "objects": {
                "Body": {
                    "type": "MESH",
                    "size": [1.0, 2.0, 0.5],
                    "tris": 120,
                    "shape_keys": ["Blink", "Smile"],
                    "maps": {"HeroMat": ["Base Color", "Roughness"]},
                },
                "Rig": {"type": "ARMATURE", "bones": 8, "roots": ["Root"], "scale": [1.0, 1.0, 1.0]},
            },
            "actions": ["Rig|Walk", "Rig|Idle"],
        }
        self.assertEqual(export_engine.compare_inspections(before, after_ok, deform_only=True), [])

        after_bad = {
            "objects": {
                "Body": {
                    "type": "MESH",
                    "size": [1.0, 2.5, 0.5],
                    "tris": 116,
                    "shape_keys": ["Blink"],
                    "maps": {"HeroMat": ["Base Color"]},
                },
                "Rig": {"type": "ARMATURE", "bones": 6, "roots": ["Root", "Extra"], "scale": [1.0, 1.0, 2.0]},
            },
            "actions": ["Rig|Walk"],
        }
        diffs = export_engine.compare_inspections(
            before,
            after_bad,
            carries={"armature", "actions", "shape_keys", "maps"},
            deform_only=True,
        )
        joined = " | ".join(diffs)
        for token in ("size", "120 triangles became 116", "Smile", "Roughness", "8 bones became 6", "2 root bones", "armature scale", "actions lost"):
            self.assertIn(token, joined)

    def test_compare_inspections_stl_millimeter_scale(self):
        before = {"objects": {"Cube": {"type": "MESH", "size": [0.6, 0.7, 1.0], "tris": 12, "shape_keys": [], "maps": {}}}, "actions": []}
        after = {"objects": {"cube_file": {"type": "MESH", "size": [600.0, 700.0, 1000.0], "tris": 12, "shape_keys": [], "maps": {}}}, "actions": []}
        self.assertEqual(export_engine.compare_inspections(before, after, carries=set(), scale=1000.0), [])

    def test_cli_without_bpy_or_overwrite_refusal(self):
        with tempfile.TemporaryDirectory() as tmp:
            existing = Path(tmp) / "report.json"
            existing.write_text("{}\n", encoding="utf-8")
            cases = [
                (SCRIPTS / "audit_mesh.py", ["--deliverable", "--json", str(existing)]),
                (SCRIPTS / "review_sheet.py", ["--objects", "Cube", "--out", str(Path(tmp) / "out"), "--json", str(existing)]),
                (SCRIPTS / "export_engine.py", ["--preset", "godot", "--out", str(Path(tmp) / "a.glb"), "--json", str(existing)]),
            ]
            for script, args in cases:
                with self.subTest(script=script.name):
                    res = subprocess.run(
                        [sys.executable, "-B", str(script), *args],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    self.assertEqual(res.returncode, 2)
                    self.assertIn("refusing to overwrite", res.stdout)

    def test_export_asset_cancelled_with_force_preserves_existing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            existing = Path(tmp) / "hero.glb"
            existing.write_bytes(b"ORIGINAL_GLB")

            class FakeObj:
                def __init__(self, name):
                    self.name = name
                    self.hide_viewport = False
                    self.hide_select = False
                    self.hide_render = False
                    self._hidden = False
                    self._selected = False

                def hide_get(self):
                    return self._hidden

                def hide_set(self, val):
                    self._hidden = bool(val)

                def select_get(self):
                    return self._selected

                def select_set(self, val):
                    self._selected = bool(val)

            hero = FakeObj("Hero")

            class FakeViewLayer:
                objects = type("ViewObjs", (), {"__iter__": lambda s: iter([hero]), "active": None})()

                def update(self):
                    return None

            fake_bpy = types.SimpleNamespace(
                app=types.SimpleNamespace(version_string="5.2.3"),
                context=types.SimpleNamespace(view_layer=FakeViewLayer()),
            )
            fake_op = types.SimpleNamespace(
                get_rna_type=lambda: types.SimpleNamespace(
                    properties={"filepath": None, "export_format": None, "use_selection": None, "export_yup": None, "export_apply": None}
                )
            )

            def cancelled_op(**kwargs):
                return {"CANCELLED"}

            fake_op.__call__ = cancelled_op
            caller = lambda **kwargs: {"CANCELLED"}
            caller.get_rna_type = fake_op.get_rna_type

            with (
                patch.object(export_engine, "bpy", fake_bpy),
                patch.object(export_engine.ep, "resolve_objects", return_value=[hero]),
                patch.object(export_engine, "_op", return_value=caller),
            ):
                with self.assertRaises(RuntimeError) as ctx:
                    export_engine.export_asset(existing, "godot", objects=["Hero"], force=True)
            self.assertIn("cancelled", str(ctx.exception).lower())
            self.assertEqual(existing.read_bytes(), b"ORIGINAL_GLB")

    def test_review_sheet_setup_scene_guards_missing_media_type(self):
        class ImgSettings4x:
            file_format = "PNG"

        class ImgSettings5x:
            file_format = "PNG"
            media_type = "VIDEO"

        for settings, expect_attr in ((ImgSettings4x(), False), (ImgSettings5x(), True)):
            with self.subTest(expect_attr=expect_attr):
                fake_scene = types.SimpleNamespace(
                    collection=types.SimpleNamespace(objects=types.SimpleNamespace(link=lambda o: None)),
                    render=types.SimpleNamespace(engine="", resolution_x=0, resolution_y=0, resolution_percentage=0, image_settings=settings),
                    view_settings=types.SimpleNamespace(view_transform=""),
                    display=types.SimpleNamespace(shading=types.SimpleNamespace(show_cavity=True)),
                    world=None,
                    camera=None,
                )
                fake_bpy = types.SimpleNamespace(
                    data=types.SimpleNamespace(
                        scenes=types.SimpleNamespace(new=lambda n: fake_scene),
                        worlds=types.SimpleNamespace(new=lambda n: types.SimpleNamespace()),
                        cameras=types.SimpleNamespace(new=lambda n: object()),
                        objects=types.SimpleNamespace(new=lambda n, d: object()),
                    )
                )
                with patch.object(review_sheet, "bpy", fake_bpy):
                    review_sheet._setup_scene([], 256)
                self.assertEqual(hasattr(settings, "media_type"), expect_attr)
                if expect_attr:
                    self.assertEqual(settings.media_type, "IMAGE")

    def test_evaluate_gate_record_new_material_skin_and_uv_rows(self):
        findings = [
            ("data_map_srgb", ["Hero"], "Hero: Roughness uses sRGB"),
            ("skin_unweighted", ["Hero"], "Hero: 2 verts unweighted"),
            ("uv_oob", ["Hero"], "Hero: 10% UVs out of bounds"),
            ("uv_zero_area", ["Hero"], "Hero: 1 zero-area UV face"),
        ]
        roblox = audit_mesh.evaluate_gate_record("roblox", findings)
        self.assertFalse(roblox["pass"])
        self.assertEqual(len(roblox["errors"]), 3)
        self.assertEqual(len(roblox["warnings"]), 1)

        render = audit_mesh.evaluate_gate_record("render", findings)
        self.assertFalse(render["pass"])
        self.assertEqual(len(render["errors"]), 1)
        self.assertEqual(render["warnings"], [])

        print_prof = audit_mesh.evaluate_gate_record("print", findings)
        self.assertTrue(print_prof["pass"])
        self.assertEqual(print_prof["warnings"], [])


def _probe_blender() -> tuple[str | None, str]:
    blender = shutil.which("blender")
    if not blender:
        return None, "blender binary not found on PATH"
    res = subprocess.run(
        [blender, "-b", "--factory-startup", "--python-expr", "import bpy; print('BLENDER_PROBE_OK')"],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    if res.returncode == 0 and "BLENDER_PROBE_OK" in res.stdout:
        return blender, ""
    return None, f"headless blender probe failed (exit {res.returncode}): {res.stderr.strip() or res.stdout.strip()}"


class LiveBlenderTests(unittest.TestCase):
    blender_bin: str | None = None
    tmp_dir: tempfile.TemporaryDirectory | None = None
    blend_file: Path | None = None

    @classmethod
    def setUpClass(cls):
        blender, reason = _probe_blender()
        if blender is None:
            if os.environ.get("REQUIRE_LIVE_BLENDER") == "1":
                raise AssertionError(f"REQUIRE_LIVE_BLENDER=1 set but probe failed: {reason}")
            raise unittest.SkipTest(reason)
        cls.blender_bin = blender
        cls.tmp_dir = tempfile.TemporaryDirectory(prefix="blender_scene_live_")
        tmp = Path(cls.tmp_dir.name)
        cls.blend_file = tmp / "fixtures.blend"
        setup_script = tmp / "build_fixtures.py"
        setup_script.write_text(
            f"""import bmesh
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
mat = bpy.data.materials.new("Mat")
mat.use_nodes = True

def make_cube(name, loc=(0.0, 0.0, 0.5), scale=(1.0, 1.0, 1.0), invert=False, hidden=False):
    me = bpy.data.meshes.new(name + "_Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.loops.layers.uv.verify()
    if invert:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = loc
    obj.scale = scale
    obj.data.materials.append(mat)
    if hidden:
        obj.hide_set(True)
        obj.hide_viewport = True
        obj.hide_select = True
    return obj

make_cube("CleanCube", loc=(0.0, 0.0, 0.5))
make_cube("FloatingCube", loc=(5.0, 0.0, 0.5))
make_cube("NegScaleCube", loc=(0.0, 0.0, 0.5), scale=(-1.0, 1.0, 1.0))
make_cube("InvertedCube", loc=(0.0, 0.0, 0.5), invert=True)
make_cube("HiddenCube", loc=(0.0, 0.0, 0.5), hidden=True)
bpy.ops.wm.save_as_mainfile(filepath={str(cls.blend_file)!r})
""",
            encoding="utf-8",
        )
        res = subprocess.run(
            [blender, "-b", "--factory-startup", "--python-exit-code", "1", "-P", str(setup_script)],
            capture_output=True,
            text=True,
            timeout=120,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
            check=False,
        )
        if res.returncode != 0:
            raise AssertionError(f"fixture setup failed:\n{res.stdout}\n{res.stderr}")

    @classmethod
    def tearDownClass(cls):
        if cls.tmp_dir is not None:
            cls.tmp_dir.cleanup()

    def _run_blender(self, script: Path, args: list[str], blend: Path | None = None) -> subprocess.CompletedProcess:
        assert self.blender_bin is not None
        cmd = [self.blender_bin, "-b", "--factory-startup"]
        if blend is not None:
            cmd.append(str(blend))
        cmd.extend(["--python-exit-code", "1", "-P", str(script), "--", *args])
        return subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=240,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
            check=False,
        )

    def test_deliverable_gate_passes_clean_and_catches_defects(self):
        tmp = Path(self.tmp_dir.name)
        clean_json = tmp / "clean_gate.json"
        res_clean = self._run_blender(
            SCRIPTS / "audit_mesh.py",
            ["--deliverable", "--objects", "CleanCube", "--profile", "game", "--ground", "0.0", "--json", str(clean_json)],
            blend=self.blend_file,
        )
        self.assertEqual(res_clean.returncode, 0, res_clean.stdout + res_clean.stderr)
        clean_report = json.loads(clean_json.read_text(encoding="utf-8"))
        self.assertTrue(clean_report["pass"], clean_report)

        res_bad = self._run_blender(
            SCRIPTS / "audit_mesh.py",
            ["--deliverable", "--objects", "CleanCube", "FloatingCube", "NegScaleCube", "InvertedCube", "--profile", "game"],
            blend=self.blend_file,
        )
        self.assertEqual(res_bad.returncode, 1, res_bad.stdout + res_bad.stderr)
        bad_text = res_bad.stdout
        self.assertIn("floating", bad_text)
        self.assertIn("negative scale", bad_text)
        self.assertIn("normals pointing inward", bad_text)

    def test_review_sheet_renders_and_refuses_overwrite(self):
        out_dir = Path(self.tmp_dir.name) / "review_out"
        res = self._run_blender(
            SCRIPTS / "review_sheet.py",
            [
                "--objects",
                "CleanCube",
                "--out",
                str(out_dir),
                "--views",
                "front,threequarter",
                "--modes",
                "silhouette,matcap,wire,random,material",
                "--res",
                "128",
                "--culling",
            ],
            blend=self.blend_file,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertTrue((out_dir / "review_sheet.png").is_file())
        self.assertTrue((out_dir / "review_sheet_legend.txt").is_file())
        self.assertTrue((out_dir / "matcap_front.png").is_file())
        self.assertTrue((out_dir / "random_front.png").is_file())
        self.assertTrue((out_dir / "material_front.png").is_file())

        res_overwrite = self._run_blender(
            SCRIPTS / "review_sheet.py",
            ["--objects", "CleanCube", "--out", str(out_dir), "--views", "front", "--modes", "matcap", "--res", "128"],
            blend=self.blend_file,
        )
        self.assertEqual(res_overwrite.returncode, 2)
        self.assertIn("refusing to overwrite", res_overwrite.stdout)

    def test_export_engine_round_trip_and_non_overwrite(self):
        out_glb = Path(self.tmp_dir.name) / "clean_godot.glb"
        out_json = Path(self.tmp_dir.name) / "export_report.json"
        res = self._run_blender(
            SCRIPTS / "export_engine.py",
            [
                "--preset",
                "godot",
                "--objects",
                "CleanCube",
                "--out",
                str(out_glb),
                "--ground-height",
                "1.0",
                "--lods",
                "0.5",
                "--collision",
                "godot:convex",
                "--round-trip",
                "--json",
                str(out_json),
            ],
            blend=self.blend_file,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertTrue(out_glb.is_file())
        report = json.loads(out_json.read_text(encoding="utf-8"))
        self.assertTrue(report["pass"], report)
        self.assertTrue(report["round_trip"]["pass"], report["round_trip"])

        res_overwrite = self._run_blender(
            SCRIPTS / "export_engine.py",
            ["--preset", "godot", "--objects", "CleanCube", "--out", str(out_glb)],
            blend=self.blend_file,
        )
        self.assertEqual(res_overwrite.returncode, 2)
        self.assertIn("refusing to overwrite", res_overwrite.stdout)

        hidden_glb = Path(self.tmp_dir.name) / "hidden_godot.glb"
        hidden_json = Path(self.tmp_dir.name) / "hidden_report.json"
        res_hidden = self._run_blender(
            SCRIPTS / "export_engine.py",
            ["--preset", "godot", "--objects", "HiddenCube", "--out", str(hidden_glb), "--round-trip", "--json", str(hidden_json)],
            blend=self.blend_file,
        )
        self.assertEqual(res_hidden.returncode, 0, res_hidden.stdout + res_hidden.stderr)
        hidden_report = json.loads(hidden_json.read_text(encoding="utf-8"))
        self.assertTrue(hidden_report["pass"], hidden_report)
        self.assertEqual(hidden_report["export"]["objects"], ["HiddenCube"])
        self.assertTrue(hidden_report["round_trip"]["pass"], hidden_report["round_trip"])


if __name__ == "__main__":
    unittest.main()
