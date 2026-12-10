#!/usr/bin/env python3
"""Dump a Blender scene's camera and subject motion as a frozen schema 1 scene contract (JSON).

Run inside headless Blender 4.x/5.x:
    blender -b --factory-startup scene.blend --python-exit-code 1 -P dump_scene_contract.py -- \
        --out contract.json [--subject Hero:hero[:Cam]] [--cameras Cam] [--step 1 | --frames 1,24] \
        [--action-safe 0.9] [--title-safe 0.8] [--pitch-deg -15 15] [--focal-mm 24 85] \
        [--max-screen-speed 0.5] [--force]

Contract (Blender world space, Z-up, metres; t in seconds from scene frame_start):
    {schema: 1, frame: {width, height, fps}, up: "Z", [safe_zones: {action, title}],
     [limits: {pitch_deg: [min, max], focal_mm: [min, max], max_screen_speed}], cameras: [{name, focal_mm, sensor_mm, sensor_fit,
     keys: [{t, position, target}]}], subjects: [{name, role, camera, keys: [{t, bbox_min, bbox_max}]}]}

The dump records facts only; it makes no framing verdict. Optional keys appear only when passed.
Exit 0: contract written; 2: invalid input, unsupported camera, or Blender unavailable.
"""

from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
import sys
import tempfile

SCHEMA = 1
DIGITS = 6
ROLES = ("hero", "title", "support")
TRACK_CONSTRAINTS = {"TRACK_TO", "DAMPED_TRACK", "LOCKED_TRACK"}
GEOMETRY_TYPES = {"MESH", "CURVE", "SURFACE", "META", "FONT", "CURVES", "POINTCLOUD", "VOLUME"}


def num(value: float) -> float | int:
    """Round to a stable JSON number; integral values become ints."""
    rounded = round(float(value), DIGITS)
    if not math.isfinite(rounded):
        raise ValueError(f"non-finite value {value!r}")
    return int(rounded) if rounded == int(rounded) else rounded


def vec(values) -> list:
    return [num(v) for v in values]


def frame_block(res_x: int, res_y: int, percentage: int, fps: int, fps_base: float) -> dict:
    """Delivered frame size (Blender integer scaling) and effective frames per second."""
    return {
        "width": res_x * percentage // 100,
        "height": res_y * percentage // 100,
        "fps": num(fps / fps_base),
    }


def sample_frames(frame_start: int, frame_end: int, step: int, explicit: list[int] | None) -> list[int]:
    if explicit:
        if min(explicit) < frame_start:
            raise ValueError(f"--frames must not precede scene frame_start {frame_start} (t would be negative)")
        return sorted(set(explicit))
    if step < 1:
        raise ValueError("--step must be >= 1")
    if frame_end < frame_start:
        raise ValueError(f"scene frame_end {frame_end} is before frame_start {frame_start}")
    frames = list(range(frame_start, frame_end + 1, step))
    if frames[-1] != frame_end:
        frames.append(frame_end)
    return frames


def frame_time(frame: int, frame_start: int, fps: float) -> float | int:
    return num((frame - frame_start) / fps)


def parse_subject(spec: str) -> tuple[str, str, str | None]:
    """NAME[:ROLE[:CAMERA]] with role defaulting to 'support' and camera to the scene camera."""
    parts = spec.split(":")
    if not parts[0] or len(parts) > 3 or any(not p for p in parts[1:]):
        raise ValueError(f"--subject expects NAME[:ROLE[:CAMERA]], got {spec!r}")
    role = parts[1] if len(parts) > 1 else "support"
    if role not in ROLES:
        raise ValueError(f"--subject {parts[0]}: role must be one of {', '.join(ROLES)}, got {role!r}")
    return parts[0], role, parts[2] if len(parts) > 2 else None


def build_limits(pitch_deg=None, focal_mm=None, max_screen_speed=None) -> dict:
    """Only declared limits appear; ranges are [min, max]."""
    limits: dict = {}
    for name, pair in (("pitch_deg", pitch_deg), ("focal_mm", focal_mm)):
        if pair is not None:
            low, high = num(pair[0]), num(pair[1])
            if low > high:
                raise ValueError(f"--{name.replace('_', '-')} must be MIN MAX with MIN <= MAX")
            limits[name] = [low, high]
    if max_screen_speed is not None:
        if num(max_screen_speed) < 0:
            raise ValueError("--max-screen-speed must be >= 0")
        limits["max_screen_speed"] = num(max_screen_speed)
    return limits


def build_contract(frame: dict, cameras: list, subjects: list, safe_zones: dict | None, limits: dict | None) -> dict:
    contract: dict = {"schema": SCHEMA, "frame": frame, "up": "Z"}
    if safe_zones:
        contract["safe_zones"] = safe_zones
    if limits:
        contract["limits"] = limits
    contract["cameras"] = cameras
    contract["subjects"] = subjects
    return contract


def write_json(path: Path, data: dict, force: bool) -> None:
    if path.exists() and not force:
        raise ValueError(f"refusing to overwrite {path} (pass --force)")
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, indent=2, allow_nan=False) + "\n"
    fd, tmp = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
        if force:
            os.replace(tmp, path)
        else:
            try:
                os.link(tmp, path)
            except FileExistsError as exc:
                raise ValueError(f"refusing to overwrite {path} (pass --force)") from exc
    finally:
        Path(tmp).unlink(missing_ok=True)


def _camera_target(cam_eval, cam_obj, position, depsgraph):
    """Point on the optical axis (-Z) at the tracked or focused subject's distance.

    Distance comes from the first enabled full-influence track constraint target, else the
    depth-of-field focus object, else dof.focus_distance. The point stays on the real view axis
    even when a constraint tracks with an unusual axis.
    """
    forward = (cam_eval.matrix_world.to_3x3().col[2] * -1.0).normalized()
    anchor = None
    for con in cam_obj.constraints:
        if con.type in TRACK_CONSTRAINTS and con.enabled and con.influence >= 1.0 and con.target is not None:
            anchor = con.target
            break
    if anchor is None:
        anchor = cam_obj.data.dof.focus_object
    if anchor is not None:
        distance = (anchor.evaluated_get(depsgraph).matrix_world.translation - position).length
    else:
        distance = cam_obj.data.dof.focus_distance
    if distance <= 1e-6:
        distance = 10.0
    return position + forward * distance


def _validate_camera_frame(cam_eval, cam_name: str) -> tuple[str, float]:
    from mathutils import Vector

    cdata = cam_eval.data
    if abs(cdata.shift_x) > 1e-6 or abs(cdata.shift_y) > 1e-6:
        raise ValueError(
            f"camera {cam_name} has non-zero lens shift ({cdata.shift_x}, {cdata.shift_y}); "
            "schema 1 supports centered lenses only"
        )
    rot = cam_eval.matrix_world.to_3x3()
    cam_right = rot.col[0].normalized()
    forward = (rot.col[2] * -1.0).normalized()
    world_up = Vector((0.0, 0.0, 1.0))
    proj_right = forward.cross(world_up)
    if proj_right.length >= 1e-4:
        proj_right.normalize()
        proj_up = proj_right.cross(forward).normalized()
        roll_rad = math.atan2(cam_right.dot(proj_up), cam_right.dot(proj_right))
        if abs(roll_rad) > 1e-3:
            raise ValueError(
                f"camera {cam_name} has non-zero roll ({math.degrees(roll_rad):.3f} deg); "
                "schema 1 represents world-up cameras only"
            )
    sensor_fit = cdata.sensor_fit
    sensor_mm = round(cdata.sensor_height if sensor_fit == "VERTICAL" else cdata.sensor_width, DIGITS)
    return sensor_fit, sensor_mm


def _geometry_parts(obj) -> list:
    parts = [obj] if obj.type in GEOMETRY_TYPES else []
    for child in obj.children_recursive:
        if child.type in GEOMETRY_TYPES and not child.hide_render:
            parts.append(child)
    return parts


def _world_bbox(parts, depsgraph):
    from mathutils import Vector

    lo = [math.inf] * 3
    hi = [-math.inf] * 3
    for part in parts:
        evaluated = part.evaluated_get(depsgraph)
        matrix = evaluated.matrix_world
        for corner in evaluated.bound_box:
            world = matrix @ Vector(corner)
            for axis in range(3):
                lo[axis] = min(lo[axis], world[axis])
                hi[axis] = max(hi[axis], world[axis])
    return lo, hi


def dump(args) -> dict:
    """Sample evaluated world matrices after scene.frame_set, never F-curves, so parenting,
    constraints, drivers, and slotted actions all resolve."""
    import bpy

    scene = bpy.context.scene
    render = scene.render
    if (
        not math.isfinite(render.pixel_aspect_x)
        or not math.isfinite(render.pixel_aspect_y)
        or render.pixel_aspect_x <= 0
        or render.pixel_aspect_y <= 0
        or abs(render.pixel_aspect_x - render.pixel_aspect_y) > 1e-6
    ):
        raise ValueError(
            f"non-square pixel aspect ({render.pixel_aspect_x}, {render.pixel_aspect_y}) is unsupported by schema 1"
        )
    fps = render.fps / render.fps_base
    frames = sample_frames(scene.frame_start, scene.frame_end, args.step, args.frames)

    if args.cameras:
        seen_cameras: set[str] = set()
        camera_objs = []
        for name in args.cameras:
            if name in seen_cameras:
                raise ValueError(f"duplicate camera name: {name}")
            seen_cameras.add(name)
            obj = bpy.data.objects.get(name)
            if obj is None or obj.type != "CAMERA":
                raise ValueError(f"camera not found: {name}")
            camera_objs.append(obj)
    else:
        camera_objs = sorted((o for o in scene.objects if o.type == "CAMERA"), key=lambda o: o.name)
    if not camera_objs:
        raise ValueError("scene has no camera objects")
    for cam in camera_objs:
        if cam.data.type != "PERSP":
            raise ValueError(f"camera {cam.name} is {cam.data.type}; schema 1 records perspective cameras only")

    if args.subject:
        specs = [parse_subject(s) for s in args.subject]
    else:
        specs = [
            (o.name, "support", None)
            for o in sorted(scene.objects, key=lambda o: o.name)
            if o.parent is None and not o.hide_render and _geometry_parts(o)
        ]
    seen_subjects: set[str] = set()
    subject_parts = []
    for name, _role, cam_name in specs:
        if name in seen_subjects:
            raise ValueError(f"duplicate subject name: {name}")
        seen_subjects.add(name)
        obj = bpy.data.objects.get(name)
        if obj is None:
            raise ValueError(f"subject not found: {name}")
        if cam_name is not None and (bpy.data.objects.get(cam_name) is None or bpy.data.objects[cam_name].type != "CAMERA"):
            raise ValueError(f"subject {name}: camera not found: {cam_name}")
        parts = _geometry_parts(obj)
        if not parts:
            raise ValueError(f"subject {name} has no renderable geometry in its hierarchy")
        subject_parts.append(parts)

    cam_keys = {cam.name: [] for cam in camera_objs}
    lenses = {cam.name: set() for cam in camera_objs}
    sensors = {cam.name: set() for cam in camera_objs}
    subj_keys = [[] for _ in specs]
    active_camera = None
    original_frame = scene.frame_current
    try:
        for index, frame in enumerate(frames):
            scene.frame_set(frame)
            if index == 0 and scene.camera is not None:
                active_camera = scene.camera.name
            depsgraph = bpy.context.evaluated_depsgraph_get()
            t = frame_time(frame, scene.frame_start, fps)
            for cam in camera_objs:
                cam_eval = cam.evaluated_get(depsgraph)
                sensors[cam.name].add(_validate_camera_frame(cam_eval, cam.name))
                position = cam_eval.matrix_world.translation.copy()
                target = _camera_target(cam_eval, cam, position, depsgraph)
                cam_keys[cam.name].append({"t": t, "position": vec(position), "target": vec(target)})
                lenses[cam.name].add(round(cam_eval.data.lens, DIGITS))
            for keys, parts in zip(subj_keys, subject_parts):
                lo, hi = _world_bbox(parts, depsgraph)
                keys.append({"t": t, "bbox_min": vec(lo), "bbox_max": vec(hi)})
    finally:
        scene.frame_set(original_frame)

    cameras = []
    for cam in camera_objs:
        if len(lenses[cam.name]) > 1:
            raise ValueError(f"camera {cam.name} focal length animates; schema 1 records one focal_mm per camera")
        if len(sensors[cam.name]) > 1:
            raise ValueError(f"camera {cam.name} sensor size or fit animates; schema 1 records static camera metrics")
        sensor_fit, sensor_mm = next(iter(sensors[cam.name]))
        cameras.append({
            "name": cam.name,
            "focal_mm": num(next(iter(lenses[cam.name]))),
            "sensor_mm": num(sensor_mm),
            "sensor_fit": sensor_fit,
            "keys": cam_keys[cam.name],
        })
    subjects = []
    for (name, role, cam_name), keys in zip(specs, subj_keys):
        camera = cam_name or active_camera
        if camera is None:
            raise ValueError(f"subject {name}: no camera given and the scene has no active camera")
        if camera not in cam_keys:
            raise ValueError(f"subject {name}: camera {camera} is not among the dumped cameras; add it to --cameras")
        subjects.append({"name": name, "role": role, "camera": camera, "keys": keys})

    safe = {}
    for key, value in (("action", args.action_safe), ("title", args.title_safe)):
        if value is not None:
            if not 0.0 < value <= 1.0:
                raise ValueError(f"--{key}-safe must be in (0, 1]")
            safe[key] = num(value)
    frame = frame_block(render.resolution_x, render.resolution_y, render.resolution_percentage, render.fps, render.fps_base)
    limits = build_limits(args.pitch_deg, args.focal_mm, args.max_screen_speed)
    return build_contract(frame, cameras, subjects, safe or None, limits or None)



def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, required=True, help="contract JSON path")
    parser.add_argument("--force", action="store_true", help="allow overwriting --out")
    parser.add_argument("--cameras", nargs="+", help="camera object names (default: every scene camera)")
    parser.add_argument(
        "--subject",
        action="append",
        metavar="NAME[:ROLE[:CAMERA]]",
        help="subject (bbox includes renderable descendants); ROLE is hero, title, or support (default "
        "support); default: every renderable root object as support",
    )
    sampling = parser.add_mutually_exclusive_group()
    sampling.add_argument("--step", type=int, default=1, help="sample every N frames, always including frame_end")
    sampling.add_argument("--frames", type=lambda s: [int(p) for p in s.split(",") if p.strip()], help="explicit frames")
    parser.add_argument("--action-safe", type=float, help="action-safe fraction of frame width and height")
    parser.add_argument("--title-safe", type=float, help="title-safe fraction of frame width and height")
    parser.add_argument("--pitch-deg", nargs=2, type=float, metavar=("MIN", "MAX"), help="declared camera pitch range")
    parser.add_argument("--focal-mm", nargs=2, type=float, metavar=("MIN", "MAX"), help="declared focal length range")
    parser.add_argument("--max-screen-speed", type=float, help="declared subject screen-speed limit")
    return parser


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    args = build_parser().parse_args(argv)
    try:
        try:
            import bpy  # noqa: F401
        except ImportError as exc:
            raise ValueError("dump_scene_contract.py must run inside Blender (blender -b scene.blend -P ... --)") from exc
        out = args.out.resolve()
        if out.exists() and not args.force:
            raise ValueError(f"refusing to overwrite {out} (pass --force)")
        contract = dump(args)
        write_json(out, contract, args.force)
    except (OSError, ValueError) as exc:
        print(json.dumps({"schema": SCHEMA, "error": str(exc)}, indent=2))
        return 2
    print(json.dumps({
        "out": str(out),
        "cameras": [c["name"] for c in contract["cameras"]],
        "subjects": [s["name"] for s in contract["subjects"]],
        "keys": len(contract["cameras"][0]["keys"]),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
