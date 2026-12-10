#!/usr/bin/env python3
"""Engine-ready Blender export presets and re-import round-trip verification CLI.

Pure-Python preset tables and inspection comparison helpers import cleanly without bpy.
Mesh prep helpers live in engine_prep.py.
Exit 0: PASS, 1: FAIL, 2: invalid invocation or UNAVAILABLE.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import engine_prep as ep
from engine_prep import MAP_INPUTS

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None
    Vector = None

_FBX = {
    "use_selection": True,
    "apply_unit_scale": True,
    "use_mesh_modifiers": True,
    "mesh_smooth_type": "FACE",
    "add_leaf_bones": False,
    "use_triangles": True,
    "use_tspace": True,
    "path_mode": "COPY",
    "embed_textures": True,
    "axis_forward": "-Z",
    "axis_up": "Y",
}
_FBX_RIG = {
    "object_types": {"ARMATURE", "MESH"},
    "use_armature_deform_only": True,
    "bake_anim": True,
    "bake_anim_use_all_actions": True,
    "bake_anim_use_nla_strips": False,
}
_GLB = {
    "export_format": "GLB",
    "use_selection": True,
    "export_yup": True,
    "export_apply": True,
}

PRESETS = {
    "unity": (".fbx", "export_scene.fbx", dict(_FBX, apply_scale_options="FBX_SCALE_ALL", bake_space_transform=True, object_types={"MESH", "EMPTY"}, bake_anim=False)),
    "unity_skeletal": (".fbx", "export_scene.fbx", dict(**_FBX, **_FBX_RIG, apply_scale_options="FBX_SCALE_ALL")),
    "unreal": (".fbx", "export_scene.fbx", dict(_FBX, apply_scale_options="FBX_SCALE_NONE", object_types={"MESH", "EMPTY"}, bake_anim=False)),
    "unreal_skeletal": (".fbx", "export_scene.fbx", dict(**_FBX, **_FBX_RIG, apply_scale_options="FBX_SCALE_NONE")),
    "roblox": (".fbx", "export_scene.fbx", dict(_FBX, apply_scale_options="FBX_SCALE_UNITS", object_types={"ARMATURE", "MESH"}, use_armature_deform_only=True, bake_anim=False)),
    "godot": (".glb", "export_scene.gltf", dict(_GLB)),
    "gltf": (".glb", "export_scene.gltf", dict(_GLB)),
    "web": (".glb", "export_scene.gltf", dict(_GLB, export_image_format="WEBP", export_meshopt_compression_enable=True)),
    "usd": (".usdc", "wm.usd_export", {"selected_objects_only": True}),
    "usdz": (".usdz", "wm.usd_export", {"selected_objects_only": True, "usdz_downscale_size": "2048"}),
    "print": (".stl", "wm.stl_export", {"export_selected_objects": True, "apply_modifiers": True, "global_scale": 1000.0}),
}

CARRIES = {
    "unity": {"maps"},
    "unreal": {"maps"},
    "roblox": {"armature", "shape_keys", "maps"},
    "print": set(),
    "unity_skeletal": {"armature", "actions", "shape_keys", "maps"},
    "unreal_skeletal": {"armature", "actions", "shape_keys", "maps"},
    "godot": {"armature", "actions", "shape_keys", "maps"},
    "gltf": {"armature", "actions", "shape_keys", "maps"},
    "web": {"armature", "actions", "shape_keys", "maps"},
    "usd": {"shape_keys"},
    "usdz": {"shape_keys"},
}
SCALE = {"print": 1000.0}
OPTIONAL = {
    "export_meshopt_compression_enable",
    "export_image_add_compressed_images",
    "export_compressed_images_type",
    "export_compressed_images_fallback",
    "collection_center_mode",
    "use_tspace",
    "use_triangles",
}
IMPORTERS = {
    ".glb": "import_scene.gltf",
    ".gltf": "import_scene.gltf",
    ".fbx": "import_scene.fbx",
    ".obj": "wm.obj_import",
    ".stl": "wm.stl_import",
    ".ply": "wm.ply_import",
    ".usd": "wm.usd_import",
    ".usda": "wm.usd_import",
    ".usdc": "wm.usd_import",
    ".usdz": "wm.usd_import",
}


def compare_inspections(
    before: dict,
    after: dict,
    carries: set[str] | tuple[str, ...] = ("armature", "actions", "shape_keys"),
    tol: float = 0.001,
    scale: float = 1.0,
    deform_only: bool = False,
    clip_names: bool = True,
) -> list[str]:
    """Compare pre-export and post-import scene summaries, returning human-readable diffs."""
    diffs: list[str] = []
    ab = after.get("objects", {})
    for name, b in before.get("objects", {}).items():
        if b["type"] not in ("MESH", "ARMATURE") or (b["type"] == "ARMATURE" and "armature" not in carries):
            continue
        a = ab.get(name) or next(
            (v for k, v in ab.items() if k.split(".")[0] == name and v["type"] == b["type"]),
            None,
        )
        meshes = [v for v in ab.values() if v["type"] == "MESH"]
        if (
            a is None
            and b["type"] == "MESH"
            and len(meshes) == 1
            and sum(v["type"] == "MESH" for v in before.get("objects", {}).values()) == 1
        ):
            a = meshes[0]
        if a is None:
            diffs.append(f"{name}: missing after round trip")
            continue
        if b["type"] == "MESH":
            if any(abs(x * scale - y) > tol * scale for x, y in zip(sorted(b["size"]), sorted(a["size"]))):
                diffs.append(f"{name}: size {b['size']} became {a['size']}")
            if b["tris"] != a["tris"]:
                diffs.append(f"{name}: {b['tris']} triangles became {a['tris']}")
            if "shape_keys" in carries:
                lost_keys = sorted(set(b.get("shape_keys", [])) - set(a.get("shape_keys", [])))
                if lost_keys:
                    diffs.append(f"{name}: lost shape keys {lost_keys}")
            am = a.get("maps", {})
            if "maps" in carries:
                for mat, socks in b.get("maps", {}).items():
                    got = am.get(mat) or next((v for k, v in am.items() if k.split(".")[0] == mat), [])
                    lost = [k for k in socks if k not in got]
                    if lost:
                        diffs.append(f"{name}: material {mat} lost {', '.join(lost)}")
        else:
            want = b.get("deform_bones", b["bones"]) if deform_only else b["bones"]
            if a["bones"] != want:
                diffs.append(f"{name}: {want} bones became {a['bones']}")
            if len(a.get("roots", ())) > 1:
                diffs.append(f"{name}: {len(a['roots'])} root bones {a['roots']}, expected one")
            if any(abs(s - 1.0) > 1e-3 for s in a.get("scale", [])):
                diffs.append(f"{name}: armature scale {a['scale']} after round trip")
    if "actions" in carries and clip_names:
        lost = [n for n in before.get("actions", []) if not any(n in m for m in after.get("actions", []))]
        if lost:
            diffs.append(f"actions lost: {lost}")
    elif "actions" in carries and len(after.get("actions", [])) < len(before.get("actions", [])):
        diffs.append(f"actions: {len(before['actions'])} became {len(after['actions'])}")
    return diffs


def _op(path: str):
    module, name = path.split(".")
    return getattr(getattr(bpy.ops, module), name)


def _parse_set_override(raw: str) -> tuple[str, object]:
    if "=" not in raw:
        raise ValueError(f"--set expects KEY=VALUE, got {raw!r}")
    key, val = raw.split("=", 1)
    key = key.strip()
    if not key:
        raise ValueError(f"--set expects non-empty KEY, got {raw!r}")
    low = val.strip().lower()
    if low == "true":
        return key, True
    if low == "false":
        return key, False
    try:
        return key, int(val)
    except ValueError:
        pass
    try:
        return key, float(val)
    except ValueError:
        return key, val


@contextlib.contextmanager
def _revealed_objects(objs):
    saved = []
    try:
        for obj in objs:
            try:
                hidden = obj.hide_get()
            except RuntimeError:
                hidden = None
            saved.append((obj, hidden, obj.hide_viewport, obj.hide_select, obj.hide_render))
            obj.hide_viewport = False
            obj.hide_select = False
            obj.hide_render = False
            if hidden:
                obj.hide_set(False)
        yield
    finally:
        for obj, hidden, hv, hs, hr in reversed(saved):
            if hidden is not None:
                obj.hide_set(hidden)
            obj.hide_viewport = hv
            obj.hide_select = hs
            obj.hide_render = hr


def export_asset(path: str | Path, preset: str, objects=None, force: bool = False, **overrides) -> dict:
    """Export selected or visible objects using an engine preset."""
    out_path = Path(path).resolve()
    if out_path.exists() and not force:
        raise FileExistsError(f"refusing to overwrite {out_path} (pass --force)")
    ext, op, kw = PRESETS[preset]
    if not str(out_path).lower().endswith(ext):
        raise ValueError(f"preset {preset!r} writes {ext} files")
    explicit = objects is not None
    objs = ep.resolve_objects(objects)
    if explicit and not objs:
        raise ValueError("no matching objects to export")
    view = bpy.context.view_layer
    keep = ([o for o in view.objects if o.select_get()], view.objects.active)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    args = dict(kw, **overrides)
    known = set(_op(op).get_rna_type().properties.keys())
    unknown_overrides = sorted(k for k in overrides if k not in known)
    if unknown_overrides:
        raise ValueError(f"unsupported override(s) for {op}: {', '.join(unknown_overrides)}")
    skipped = sorted(k for k in kw if k in OPTIONAL and k not in known and k not in overrides)
    for k in skipped:
        del args[k]
    selected_objs = []
    with _revealed_objects(objs):
        view.update()
        view_set = set(view.objects)
        missing_in_view = [o.name for o in objs if o not in view_set]
        if explicit and missing_in_view:
            raise RuntimeError(f"object(s) not in active view layer: {', '.join(missing_in_view)}")
        for obj in view.objects:
            obj.select_set(obj in objs)
        selected_objs = [o for o in objs if o in view_set and o.select_get()]
        unselected = [o.name for o in objs if o in view_set and not o.select_get()]
        if explicit and unselected:
            raise RuntimeError(f"object(s) could not be selected for export: {', '.join(unselected)}")
        if not selected_objs:
            raise RuntimeError("no selectable objects to export")
        view.objects.active = selected_objs[0]
        embed = ext == ".fbx" and args.get("embed_textures")
        tmp = tempfile.TemporaryDirectory() if embed else None
        swaps, copies = ep.pack_unsaved_images(selected_objs, tmp.name) if embed else ([], {})
        named = ep.name_packed_images() if embed else []
        try:
            with tempfile.TemporaryDirectory(prefix=".export_", dir=str(out_path.parent)) as stage_dir:
                staged_path = Path(stage_dir) / out_path.name
                op_res = _op(op)(filepath=str(staged_path), **args)
                if not isinstance(op_res, (set, frozenset)) or "FINISHED" not in op_res:
                    raise RuntimeError(f"export operator {op} failed or cancelled: {op_res!r}")
                if not staged_path.is_file() or staged_path.stat().st_size <= 0:
                    raise RuntimeError(f"export operator {op} produced empty or missing output: {staged_path.name}")
                for sibling in sorted(Path(stage_dir).iterdir()):
                    if sibling == staged_path:
                        continue
                    dest = out_path.parent / sibling.name
                    if dest.exists():
                        if not force:
                            raise FileExistsError(f"refusing to overwrite {dest} (pass --force)")
                        if dest.is_dir() and not dest.is_symlink():
                            shutil.rmtree(dest)
                        else:
                            dest.unlink()
                    shutil.move(str(sibling), str(dest))
                os.replace(staged_path, out_path)
        finally:
            for img, old in named:
                img.filepath_raw = old
            for node, img in swaps:
                node.image = img
            for img, cp in copies.items():
                name = cp.name
                bpy.data.images.remove(cp)
                img.name = name
            if tmp:
                tmp.cleanup()
            for obj in view.objects:
                obj.select_set(obj in keep[0])
            view.objects.active = keep[1]
    return {
        "path": str(out_path),
        "preset": preset,
        "bytes": out_path.stat().st_size,
        "objects": [o.name for o in selected_objs],
        "packed_unsaved_images": sorted(img.name for img in copies),
        "skipped_settings": skipped,
        "blender": bpy.app.version_string,
    }


def inspect_scene(objects=None, all_actions: bool = False) -> dict:
    """Summarize scene meshes, armatures, image maps, shape keys, and actions."""
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    objs = ep.resolve_objects(objects)
    if objects is None:
        actions = {a.name for a in bpy.data.actions}
    else:
        actions = set()
        for obj in objs:
            for ad in (obj.animation_data, getattr(getattr(obj.data, "shape_keys", None), "animation_data", None)):
                if ad:
                    actions |= {ad.action.name} if ad.action else set()
                    actions |= {s.action.name for t in ad.nla_tracks for s in t.strips if s.action}
        if all_actions:
            ids = {"OB" + o.name for o in objs}
            ids |= {"KE" + o.data.shape_keys.name for o in objs if o.type == "MESH" and o.data.shape_keys}
            actions |= {a.name for a in bpy.data.actions if any(s.identifier in ids for s in getattr(a, "slots", ()))}
    out = {"objects": {}, "actions": sorted(actions)}
    for obj in objs:
        info = {"type": obj.type, "scale": [round(s, 4) for s in obj.matrix_world.to_scale()]}
        if obj.type == "MESH":
            pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
            info["size"] = [round(max(p[k] for p in pts) - min(p[k] for p in pts), 4) for k in range(3)]
            mesh = obj.evaluated_get(depsgraph).to_mesh()
            info["tris"] = sum(len(p.vertices) - 2 for p in mesh.polygons)
            obj.evaluated_get(depsgraph).to_mesh_clear()
            keys = obj.data.shape_keys
            info["shape_keys"] = [k.name for k in keys.key_blocks[1:]] if keys else []
            info["maps"] = ep.object_maps(obj)
        elif obj.type == "ARMATURE":
            info["bones"] = len(obj.data.bones)
            info["deform_bones"] = sum(b.use_deform for b in obj.data.bones)
            info["roots"] = [b.name for b in obj.data.bones if b.parent is None]
        out["objects"][obj.name] = info
    return out


def inspect_file(path: str | Path) -> dict:
    """Import an exported asset into an empty Blender scene and inspect it."""
    target = Path(path).resolve(strict=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _op(IMPORTERS[target.suffix.lower()])(filepath=str(target))
    report = inspect_scene()
    report["file"] = str(target)
    report["bytes"] = target.stat().st_size
    return report


def round_trip(path: str | Path, objects=None, preset: str | None = None, **overrides) -> dict:
    """Re-import an exported file in a background Blender and diff against source objects."""
    carries = set(CARRIES.get(preset, ("armature", "actions", "shape_keys")))
    if overrides.get("bake_anim"):
        carries.add("actions")
    args = dict(PRESETS[preset][2], **overrides) if preset else dict(overrides)
    all_actions = args.get("bake_anim_use_all_actions", True)
    before = inspect_scene(objects, all_actions=all_actions)
    with tempfile.TemporaryDirectory() as tmp:
        out_json = Path(tmp) / "inspect.json"
        run = subprocess.run(
            [
                bpy.app.binary_path,
                "-b",
                "--factory-startup",
                "--python-exit-code",
                "1",
                "-P",
                os.path.abspath(__file__),
                "--",
                "--inspect",
                str(path),
                "--json",
                str(out_json),
            ],
            capture_output=True,
            text=True,
            timeout=600,
            check=False,
        )
        if run.returncode != 0:
            raise RuntimeError(run.stdout[-2000:] + run.stderr[-2000:])
        after = json.loads(out_json.read_text(encoding="utf-8"))
    diffs = compare_inspections(
        before,
        after,
        carries,
        scale=SCALE.get(preset, 1.0),
        deform_only=args.get("use_armature_deform_only", False),
        clip_names=all_actions,
    )
    return {"pass": not diffs, "diffs": diffs, "before": before, "after": after}


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preset", choices=sorted(PRESETS))
    parser.add_argument("--out", type=Path, help="Output file path")
    parser.add_argument("--objects", nargs="+", help="Target object names")
    parser.add_argument("--ground-height", type=float, default=None)
    parser.add_argument("--ground-width", type=float, default=None)
    parser.add_argument("--lods", help="Comma-separated decimate ratios for first target object (e.g. 0.5,0.25)")
    parser.add_argument("--collision", help="Collision spec <engine> or <engine>:<shape> (e.g. unreal:convex)")
    parser.add_argument("--extra-maps-dir", type=Path, help="Export Metallic/Roughness PNG sidecars into dir")
    parser.add_argument("--set", dest="overrides", action="append", default=[], help="Override preset option KEY=VALUE")
    parser.add_argument("--round-trip", action="store_true", help="Re-import exported asset and verify parity")
    parser.add_argument("--inspect", type=Path, help="Inspect an existing asset file")
    parser.add_argument("--json", type=Path, help="Write JSON output to this path")
    parser.add_argument("--force", action="store_true", help="Overwrite existing output files")
    args = parser.parse_args(argv)

    if args.json and args.json.exists() and not args.force:
        print(json.dumps({"status": "UNAVAILABLE", "error": f"refusing to overwrite {args.json} (pass --force)"}))
        return 2
    if bpy is None:
        print(json.dumps({"status": "UNAVAILABLE", "error": "export_engine runtime checks require Blender bpy"}))
        return 2

    try:
        if args.inspect:
            result = inspect_file(args.inspect)
            result["pass"] = True
        else:
            if not args.preset or not args.out:
                parser.error("--preset and --out are required unless using --inspect")
            names = [part.strip() for item in (args.objects or []) for part in item.split(",") if part.strip()] or None
            result = {}
            if args.ground_height is not None or args.ground_width is not None:
                result["grounded"] = ep.ground_meshes(names, height=args.ground_height, width=args.ground_width)
            export_objs = list(names) if names else None
            collision_source = ep.resolve_objects(export_objs)[0] if (args.lods or args.collision) else None
            if args.lods:
                ratios = tuple(float(r) for r in args.lods.split(",") if r.strip())
                lod_res = ep.build_lods(collision_source, ratios=ratios)
                result["lods"] = lod_res
                if export_objs is not None:
                    export_objs = [lod_res["group"], *lod_res["tris"].keys()]
            if args.collision:
                engine, _, shape = args.collision.partition(":")
                col_res = ep.build_collision(collision_source, engine, shape=shape or "convex")
                result["collision"] = col_res
                if col_res and export_objs is not None:
                    export_objs.append(col_res["object"])
            if args.extra_maps_dir:
                engine_name = args.preset.split("_")[0]
                result["extra_maps"] = ep.export_extra_maps(export_objs or names, args.extra_maps_dir, engine=engine_name, force=args.force)
            overrides = dict(_parse_set_override(item) for item in args.overrides)
            result["export"] = export_asset(args.out, args.preset, objects=export_objs, force=args.force, **overrides)
            if args.round_trip:
                rt = round_trip(args.out, objects=export_objs, preset=args.preset, **overrides)
                result["round_trip"] = rt
                result["pass"] = rt["pass"]
            else:
                result["pass"] = True
    except (OSError, ValueError, RuntimeError) as exc:
        print(json.dumps({"status": "UNAVAILABLE", "error": str(exc)}))
        return 2

    payload = json.dumps(result, indent=2)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(payload + "\n", encoding="utf-8")
    print(payload)
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
