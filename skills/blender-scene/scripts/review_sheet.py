#!/usr/bin/env python3
"""Render headless multi-angle Blender Workbench review sheets without altering scene settings.

Supports silhouette, matcap, wire, and normal views plus back-face culling inspection.
Exit 0: PASS, 1: FAIL, 2: invalid invocation or UNAVAILABLE.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True

try:
    import bpy
    import numpy as np
    from mathutils import Matrix, Vector
except ImportError:
    bpy = None
    np = None
    Matrix = None
    Vector = None

MODES = ("silhouette", "matcap", "wire", "normals", "random", "material")
WIRE_FACE_LIMIT = 250000


def _view_dirs() -> dict:
    return {
        "front": Vector((0, -1, 0)),
        "back": Vector((0, 1, 0)),
        "right": Vector((1, 0, 0)),
        "left": Vector((-1, 0, 0)),
        "top": Vector((0, 0, 1)),
        "threequarter": Vector((-0.7, -1.0, 0.35)).normalized(),
        "low": Vector((0.8, -1.0, -0.45)).normalized(),
    }


PERSPECTIVE_VIEWS = {"threequarter", "low"}


def _world_bbox(objs):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    pts = []
    for obj in objs:
        eval_obj = obj.evaluated_get(depsgraph)
        pts.extend(eval_obj.matrix_world @ Vector(c) for c in eval_obj.bound_box)
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    return lo, hi


def _sample_points(objs, limit: int = 20000):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    pts = []
    for obj in objs:
        if obj.type != "MESH":
            continue
        eval_obj = obj.evaluated_get(depsgraph)
        mesh = eval_obj.to_mesh()
        total = len(mesh.vertices)
        step = max(1, total // max(1, limit // max(1, len(objs))))
        world = eval_obj.matrix_world
        pts.extend(world @ mesh.vertices[i].co for i in range(0, total, step))
        eval_obj.to_mesh_clear()
    return pts


def _look_at(cam, target, direction, dist: float) -> None:
    cam.location = target + direction * dist
    fwd = (target - cam.location).normalized()
    up = Vector((0, 0, 1)) if abs(fwd.z) < 0.99 else Vector((0, 1, 0))
    right = fwd.cross(up).normalized()
    up = right.cross(fwd)
    cam.rotation_euler = Matrix((right, up, -fwd)).transposed().to_euler()


def _extent(corners, center, direction):
    fwd = -direction
    up = Vector((0, 0, 1)) if abs(fwd.z) < 0.99 else Vector((0, 1, 0))
    right = fwd.cross(up).normalized()
    up = right.cross(fwd)
    rel = [c - center for c in corners]
    half = max(max(abs(r.dot(right)) for r in rel), max(abs(r.dot(up)) for r in rel))
    depth = max(abs(r.dot(fwd)) for r in rel)
    return max(half, 1e-4), depth


def _persp_distance(points, center, direction, tan_half: float) -> float:
    fwd = -direction
    up = Vector((0, 0, 1)) if abs(fwd.z) < 0.99 else Vector((0, 1, 0))
    right = fwd.cross(up).normalized()
    up = right.cross(fwd)
    need = 0.0
    for pt in points:
        rel = pt - center
        toward_cam = rel.dot(direction)
        need = max(
            need,
            abs(rel.dot(right)) / tan_half + toward_cam,
            abs(rel.dot(up)) / tan_half + toward_cam,
        )
    return max(need, 1e-3)


def _setup_scene(objs, res: int):
    scene = bpy.data.scenes.new("ReviewSheetTmp")
    for obj in objs:
        scene.collection.objects.link(obj)
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x = scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    if hasattr(scene.render.image_settings, "media_type"):
        scene.render.image_settings.media_type = "IMAGE"
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "Standard"
    scene.display.shading.show_cavity = False
    world = bpy.data.worlds.new("ReviewSheetWorld")
    scene.world = world
    cam_data = bpy.data.cameras.new("ReviewSheetCam")
    cam = bpy.data.objects.new("ReviewSheetCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return scene, cam, world


def _cleanup(scene, cam, world) -> None:
    cam_data = cam.data
    bpy.data.objects.remove(cam)
    if cam_data.users == 0:
        bpy.data.cameras.remove(cam_data)
    bpy.data.scenes.remove(scene)
    bpy.data.worlds.remove(world)


def _set_mode(scene, world, mode: str, objs, wires, culling: bool) -> None:
    shading = scene.display.shading
    shading.show_backface_culling = culling
    for wire in wires:
        wire.hide_render = mode != "wire"
    if mode == "silhouette":
        shading.light, shading.color_type = "FLAT", "SINGLE"
        shading.single_color = (0.0, 0.0, 0.0)
        world.color = (1.0, 1.0, 1.0)
    elif mode in ("matcap", "normals"):
        shading.light, shading.color_type = "MATCAP", "SINGLE"
        shading.studio_light = "clay_studio.exr" if mode == "matcap" else "check_normal+y.exr"
        shading.single_color = (0.8, 0.8, 0.8)
        world.color = (0.18, 0.18, 0.18)
    elif mode == "wire":
        shading.light, shading.color_type = "STUDIO", "OBJECT"
        shading.studio_light = "Default"
        for obj in objs:
            obj.color = (0.75, 0.75, 0.75, 1.0)
        for wire in wires:
            wire.color = (0.02, 0.02, 0.02, 1.0)
        world.color = (0.25, 0.25, 0.25)
    elif mode == "random":
        shading.light, shading.color_type = "STUDIO", "RANDOM"
        shading.studio_light = "Default"
        world.color = (0.18, 0.18, 0.18)
    elif mode == "material":
        shading.light, shading.color_type = "STUDIO", "MATERIAL"
        shading.studio_light = "Default"
        world.color = (0.18, 0.18, 0.18)
    if culling and mode != "silhouette":
        world.color = (1.0, 0.0, 1.0)


def _make_wires(scene, objs):
    wires = []
    for obj in objs:
        if obj.type != "MESH" or len(obj.data.polygons) > WIRE_FACE_LIMIT or not obj.data.edges:
            continue
        wire = bpy.data.objects.new(obj.name + "_ReviewWire", obj.data)
        wire.matrix_world = obj.matrix_world
        for mod in obj.modifiers:
            if mod.type in {"MIRROR", "ARMATURE", "SHRINKWRAP"}:
                new_mod = wire.modifiers.new(mod.name, mod.type)
                for prop in mod.bl_rna.properties:
                    if not prop.is_readonly and prop.identifier not in {"name", "type"}:
                        try:
                            setattr(new_mod, prop.identifier, getattr(mod, prop.identifier))
                        except Exception:
                            pass
        verts, edges = obj.data.vertices, obj.data.edges
        sample_n = min(len(edges), 5000)
        mean_edge = (
            sum((verts[e.vertices[0]].co - verts[e.vertices[1]].co).length for e in list(edges)[:sample_n])
            / sample_n
            * max(obj.matrix_world.to_scale())
        )
        wmod = wire.modifiers.new("ReviewWireMod", "WIREFRAME")
        wmod.thickness = mean_edge * 0.08
        wmod.use_replace = True
        wmod.use_even_offset = False
        scene.collection.objects.link(wire)
        wires.append(wire)
    return wires


def _tile_with_ffmpeg(paths: list[Path], rows: int, cols: int, out_path: Path) -> bool:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg or not paths:
        return False
    pattern = paths[0].parent / "_tile_%04d.png"
    staged = []
    try:
        for idx, src in enumerate(paths):
            dst = paths[0].parent / f"_tile_{idx:04d}.png"
            shutil.copyfile(src, dst)
            staged.append(dst)
        cmd = [
            ffmpeg,
            "-v",
            "error",
            "-y",
            "-i",
            str(pattern),
            "-vf",
            f"tile={cols}x{rows}",
            "-frames:v",
            "1",
            str(out_path),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60, check=False)
        return res.returncode == 0 and out_path.is_file()
    finally:
        for tmp in staged:
            tmp.unlink(missing_ok=True)


def _tile_with_blender(paths: list[Path], rows: int, cols: int, out_path: Path) -> None:
    imgs = []
    for p in paths:
        im = bpy.data.images.load(str(p), check_existing=False)
        w, h = im.size
        imgs.append(np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4))
        bpy.data.images.remove(im)
    h, w = imgs[0].shape[:2]
    sheet = np.ones((rows * h, cols * w, 4), dtype=np.float32)
    for idx, arr in enumerate(imgs):
        r, c = divmod(idx, cols)
        y0 = (rows - 1 - r) * h
        sheet[y0 : y0 + h, c * w : (c + 1) * w] = arr
    out_img = bpy.data.images.new("ReviewSheetOut", cols * w, rows * h, alpha=True)
    out_img.pixels = sheet.ravel()
    out_img.filepath_raw = str(out_path)
    out_img.file_format = "PNG"
    out_img.save()
    bpy.data.images.remove(out_img)


def review(
    objs,
    out_dir: str | Path,
    views: tuple[str, ...] = ("front", "right", "threequarter", "back"),
    modes: tuple[str, ...] = ("silhouette", "matcap", "wire"),
    res: int = 400,
    margin: float = 1.12,
    focus=None,
    culling: bool = False,
    force: bool = False,
) -> dict:
    """Render modes x views stills and tile them into review_sheet.png."""
    out_path = Path(out_dir).resolve()
    if out_path.exists() and any(out_path.iterdir()) and not force:
        raise FileExistsError(f"refusing to overwrite non-empty {out_path} (pass --force)")
    out_path.mkdir(parents=True, exist_ok=True)

    view_dirs = _view_dirs()
    for view in views:
        if view not in view_dirs:
            raise ValueError(f"unknown view {view!r}; choices: {sorted(view_dirs)}")
    for mode in modes:
        if mode not in MODES:
            raise ValueError(f"unknown mode {mode!r}; choices: {MODES}")

    resolved = [bpy.data.objects[o] if isinstance(o, str) else o for o in objs if o is not None]
    if not resolved:
        raise ValueError("no objects specified for review")

    scene, cam, world = _setup_scene(resolved, res)
    wires = _make_wires(scene, resolved) if "wire" in modes else []
    lo, hi = _world_bbox(resolved)
    center = (lo + hi) / 2
    corners = _sample_points(resolved) or [
        Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)
    ]
    if focus is not None:
        fc, fr = Vector(focus[0]), float(focus[1])
        center = fc
        corners = [
            fc + Vector(d) * fr
            for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
        ]

    stills: list[Path] = []
    labels: list[str] = []
    used_modes: list[str] = []
    try:
        for mode in modes:
            if mode == "wire" and not wires:
                continue
            used_modes.append(mode)
            _set_mode(scene, world, mode, resolved, wires, culling)
            for view in views:
                direction = view_dirs[view]
                half, depth = _extent(corners, center, direction)
                if view in PERSPECTIVE_VIEWS:
                    cam.data.type, cam.data.lens = "PERSP", 50
                    fov = 2 * math.atan(cam.data.sensor_width / (2 * cam.data.lens))
                    dist = _persp_distance(corners, center, direction, math.tan(fov / 2) / margin)
                else:
                    cam.data.type = "ORTHO"
                    cam.data.ortho_scale = 2 * half * margin
                    dist = depth * 4 + 1.0
                cam.data.clip_start, cam.data.clip_end = dist * 0.01, dist * 10
                _look_at(cam, center, direction, dist)
                still_file = out_path / f"{mode}_{view}.png"
                scene.render.filepath = str(still_file)
                bpy.ops.render.render(write_still=True, scene=scene.name)
                stills.append(still_file)
                labels.append(f"{mode} / {view}")
        if not stills:
            raise ValueError("no modes produced stills (wire skipped over face limit?)")
        rows = len(stills) // len(views)
        sheet_file = out_path / "review_sheet.png"
        if _tile_with_ffmpeg(stills, rows, len(views), sheet_file):
            tiler = "ffmpeg"
        else:
            _tile_with_blender(stills, rows, len(views), sheet_file)
            tiler = "blender"
        (out_path / "review_sheet_legend.txt").write_text(
            "rows x cols (top-left first):\n" + "\n".join(labels) + "\n",
            encoding="utf-8",
        )
    finally:
        for wire in wires:
            bpy.data.objects.remove(wire)
        _cleanup(scene, cam, world)

    return {
        "status": "PASS",
        "out_dir": str(out_path),
        "sheet_path": str(sheet_file),
        "tiler": tiler,
        "culling": culling,
        "views": list(views),
        "modes": used_modes,
        "stills": [str(p) for p in stills],
    }


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--objects", nargs="+", required=True, help="Object names (space or comma separated)")
    parser.add_argument("--out", required=True, type=Path, help="Output directory for stills and sheet")
    parser.add_argument("--views", default="front,right,threequarter,low")
    parser.add_argument("--modes", default="silhouette,matcap,wire")
    parser.add_argument("--res", type=int, default=400)
    parser.add_argument("--culling", action="store_true", help="Enable back-face culling on magenta background")
    parser.add_argument("--force", action="store_true", help="Overwrite existing output directory")
    parser.add_argument("--json", type=Path, help="Optional JSON receipt file")
    args = parser.parse_args(argv)

    if args.json and args.json.exists() and not args.force:
        print(json.dumps({"status": "UNAVAILABLE", "error": f"refusing to overwrite {args.json} (pass --force)"}))
        return 2
    if bpy is None:
        print(json.dumps({"status": "UNAVAILABLE", "error": "review_sheet runtime requires Blender bpy"}))
        return 2

    names = [part.strip() for item in args.objects for part in item.split(",") if part.strip()]
    views = tuple(v.strip() for v in args.views.split(",") if v.strip())
    modes = tuple(m.strip() for m in args.modes.split(",") if m.strip())

    try:
        missing = [n for n in names if n not in bpy.data.objects]
        if missing:
            raise ValueError(f"object(s) not found: {', '.join(missing)}")
        report = review(
            names,
            args.out,
            views=views,
            modes=modes,
            res=args.res,
            culling=args.culling,
            force=args.force,
        )
    except (OSError, ValueError, RuntimeError) as exc:
        print(json.dumps({"status": "UNAVAILABLE", "error": str(exc)}))
        return 2

    payload = json.dumps(report, indent=2)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(payload + "\n", encoding="utf-8")
    print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
