#!/usr/bin/env python3
"""Count enclosed transparent holes in alpha-channel silhouette PNGs. Facts only.

A hole is a 4-connected region of transparent pixels that does not touch the image border and is
therefore enclosed by 8-connected opaque foreground. Without --max-holes the report carries no
verdict; a declared limit is the only source of pass or fail.

Standalone (Python 3.10+, stdlib only):
    python3 -B -I silhouette_holes.py render.png [more.png] [--alpha-cutoff 0.5] [--max-holes N]

Inside Blender (renders flat Workbench alpha from the scene camera, then measures it):
    blender -b --factory-startup --python-exit-code 1 scene.blend -P silhouette_holes.py -- \
        --dump-alpha review/alpha [--objects Hero] [--camera Cam] [--frames 1,24] [--resolution 960 540]

Exit 0: facts reported and any declared limit met; 1: a declared limit failed; 2: invalid input.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import struct
import sys
import zlib

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
LISTED_HOLES = 10


class PngError(ValueError):
    """Unreadable PNG, or a PNG that carries no alpha to measure."""


def _chunks(data: bytes):
    if data[:8] != PNG_SIGNATURE:
        raise PngError("not a PNG file")
    pos = 8
    while pos + 12 <= len(data):
        (length,) = struct.unpack(">I", data[pos : pos + 4])
        end = pos + 12 + length
        if end > len(data):
            raise PngError("truncated chunk")
        ctype = data[pos + 4 : pos + 8]
        body = data[pos + 8 : pos + 8 + length]
        (crc,) = struct.unpack(">I", data[end - 4 : end])
        if zlib.crc32(ctype + body) & 0xFFFFFFFF != crc:
            raise PngError(f"CRC mismatch in {ctype.decode('latin-1')} chunk")
        yield ctype, body
        if ctype == b"IEND":
            return
        pos = end
    raise PngError("missing IEND chunk")


def _unfilter(kind: int, line: bytearray, prev: bytearray, bpp: int) -> None:
    n = len(line)
    if kind == 0:
        return
    if kind == 1:
        for i in range(bpp, n):
            line[i] = (line[i] + line[i - bpp]) & 0xFF
    elif kind == 2:
        for i in range(n):
            line[i] = (line[i] + prev[i]) & 0xFF
    elif kind == 3:
        for i in range(n):
            left = line[i - bpp] if i >= bpp else 0
            line[i] = (line[i] + ((left + prev[i]) >> 1)) & 0xFF
    elif kind == 4:
        for i in range(n):
            a = line[i - bpp] if i >= bpp else 0
            b = prev[i]
            c = prev[i - bpp] if i >= bpp else 0
            p = a + b - c
            pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
            pred = a if pa <= pb and pa <= pc else (b if pb <= pc else c)
            line[i] = (line[i] + pred) & 0xFF
    else:
        raise PngError(f"unknown PNG filter type {kind}")


def _min_opaque_alpha(cutoff: float, max_alpha: int) -> int:
    value = max(0, min(max_alpha + 1, math.ceil(cutoff * max_alpha)))
    while value > 0 and (value - 1) / max_alpha >= cutoff:
        value -= 1
    while value <= max_alpha and value / max_alpha < cutoff:
        value += 1
    return value


def read_opaque_mask(path: Path, cutoff: float) -> tuple[int, int, bytearray]:
    """Return (width, height, mask) where mask[i] is 1 when alpha / max_alpha >= cutoff."""
    header = None
    trns = None
    idat: list[bytes] = []
    for ctype, body in _chunks(Path(path).read_bytes()):
        if ctype == b"IHDR":
            if len(body) != 13:
                raise PngError(f"invalid IHDR chunk length {len(body)}")
            header = struct.unpack(">IIBBBBB", body)
        elif ctype == b"tRNS":
            trns = body
        elif ctype == b"IDAT":
            idat.append(body)
    if header is None or not idat:
        raise PngError("missing IHDR or IDAT chunk")
    width, height, depth, color, comp, filt, interlace = header
    if width == 0 or height == 0:
        raise PngError(f"invalid PNG dimensions {width}x{height}")
    if comp != 0 or filt != 0:
        raise PngError(f"unsupported PNG compression={comp} or filter_method={filt}")
    if interlace:
        raise PngError("interlaced PNG is unsupported; save it non-interlaced")
    if color in (4, 6) and depth in (8, 16):
        channels = 2 if color == 4 else 4
    elif color == 3 and depth in (1, 2, 4, 8) and trns is not None:
        channels = 1
    else:
        raise PngError(
            f"PNG color type {color} at {depth}-bit has no alpha channel; render with a transparent film"
        )
    bits = channels * depth
    bpp = max(1, bits // 8)
    stride = (width * bits + 7) // 8
    try:
        raw = zlib.decompress(b"".join(idat))
    except zlib.error as exc:
        raise PngError(f"corrupt image data: {exc}") from exc
    if len(raw) != height * (stride + 1):
        raise PngError("image data size does not match IHDR dimensions")

    if color == 3:
        alphas = list(trns or b"") + [255] * 256
    else:
        alphas = list(range(256))
    min8 = _min_opaque_alpha(cutoff, 255)
    min16 = _min_opaque_alpha(cutoff, 65535)
    table = bytes(1 if alphas[i] >= min8 else 0 for i in range(256))

    mask = bytearray()
    prev = bytearray(stride)
    for y in range(height):
        start = y * (stride + 1)
        line = bytearray(raw[start + 1 : start + 1 + stride])
        _unfilter(raw[start], line, prev, bpp)
        prev = line
        if color == 3 and depth < 8:
            per_byte = 8 // depth
            low = (1 << depth) - 1
            idx = bytes(
                (line[x // per_byte] >> (8 - depth * (x % per_byte + 1))) & low for x in range(width)
            )
            mask += idx.translate(table)
        elif depth == 8:
            mask += bytes(line[channels - 1 :: channels]).translate(table)
        else:
            step = channels * 2
            hi = line[step - 2 :: step]
            lo = line[step - 1 :: step]
            mask += bytes(1 if (h << 8 | l) >= min16 else 0 for h, l in zip(hi, lo))
    return width, height, mask


def measure_holes(width: int, height: int, mask: bytearray) -> dict:
    """Label transparent regions (4-connected) and opaque islands (8-connected)."""
    total = width * height
    seen = bytearray(total)
    holes: list[dict] = []
    islands = 0
    last_x, last_y = width - 1, height - 1
    for start in range(total):
        if seen[start]:
            continue
        opaque = mask[start]
        seen[start] = 1
        stack = [start]
        area = 0
        border = False
        x0, y0, x1, y1 = width, height, -1, -1
        while stack:
            p = stack.pop()
            area += 1
            y, x = divmod(p, width)
            if not opaque:
                if x < x0:
                    x0 = x
                if x > x1:
                    x1 = x
                if y < y0:
                    y0 = y
                if y > y1:
                    y1 = y
            if x == 0 or y == 0 or x == last_x or y == last_y:
                border = True
            if opaque:
                neighbors = [
                    p + dy * width + dx
                    for dy in (-1, 0, 1)
                    for dx in (-1, 0, 1)
                    if (dx or dy) and 0 <= x + dx <= last_x and 0 <= y + dy <= last_y
                ]
            else:
                neighbors = []
                if x > 0:
                    neighbors.append(p - 1)
                if x < last_x:
                    neighbors.append(p + 1)
                if y > 0:
                    neighbors.append(p - width)
                if y < last_y:
                    neighbors.append(p + width)
            for q in neighbors:
                if not seen[q] and mask[q] == opaque:
                    seen[q] = 1
                    stack.append(q)
        if opaque:
            islands += 1
        elif not border:
            holes.append({"area_px": area, "bbox": [x0, y0, x1, y1]})
    holes.sort(key=lambda h: (-h["area_px"], h["bbox"]))
    areas = [h["area_px"] for h in holes]
    return {
        "width": width,
        "height": height,
        "opaque_pixels": sum(mask),
        "foreground_components": islands,
        "holes": len(holes),
        "hole_pixels": sum(areas),
        "largest_hole_px": areas[0] if areas else 0,
        "hole_areas_px": areas,
        "largest_holes": holes[:LISTED_HOLES],
    }


def analyze(paths: list[Path], cutoff: float, max_holes: int | None) -> dict:
    images = []
    for path in paths:
        width, height, mask = read_opaque_mask(path, cutoff)
        record = {"file": str(path), **measure_holes(width, height, mask)}
        if max_holes is not None:
            record["pass"] = record["holes"] <= max_holes
        images.append(record)
    report: dict = {
        "schema": 1,
        "alpha_cutoff": cutoff,
        "connectivity": {"foreground": 8, "background": 4},
        "images": images,
    }
    if max_holes is not None:
        report["max_holes"] = max_holes
        report["pass"] = all(img["pass"] for img in images)
    return report


def _parse_frames(spec: str) -> list[int]:
    try:
        frames = [int(part) for part in spec.split(",") if part.strip()]
    except ValueError as exc:
        raise ValueError(f"--frames expects comma-separated integers, got {spec!r}") from exc
    if not frames:
        raise ValueError("--frames is empty")
    return frames


def dump_alpha(args) -> tuple[list[Path], dict]:
    """Render flat Workbench alpha stills inside Blender, restoring every touched setting.

    Settings restore in apply order: media_type before file_format, then color mode and depth,
    so a scene left on video output accepts its original format again.
    """
    import bpy

    scene = bpy.context.scene
    camera = bpy.data.objects.get(args.camera) if args.camera else scene.camera
    if camera is None or camera.type != "CAMERA":
        raise ValueError(f"camera not found: {args.camera or 'scene has no active camera'}")
    keep = None
    if args.objects:
        missing = [name for name in args.objects if bpy.data.objects.get(name) is None]
        if missing:
            raise ValueError(f"objects not found: {', '.join(missing)}")
        keep = set(args.objects)
    frames = _parse_frames(args.frames) if args.frames else [scene.frame_current]
    out_dir = Path(args.dump_alpha).resolve()
    targets = [out_dir / f"alpha_{frame:04d}.png" for frame in frames]
    clashes = [str(t) for t in targets if t.exists()]
    if clashes and not args.force:
        raise ValueError(f"refusing to overwrite existing files (pass --force): {', '.join(clashes)}")
    out_dir.mkdir(parents=True, exist_ok=True)

    render = scene.render
    shading = scene.display.shading
    settings = [
        (scene, "camera", camera),
        (render, "engine", "BLENDER_WORKBENCH"),
        (render, "film_transparent", True),
        (render.image_settings, "file_format", "PNG"),
        (render.image_settings, "color_mode", "RGBA"),
        (render.image_settings, "color_depth", "8"),
        (shading, "light", "FLAT"),
        (shading, "color_type", "SINGLE"),
        (shading, "single_color", (0.0, 0.0, 0.0)),
        (shading, "show_backface_culling", False),
    ]
    if hasattr(render.image_settings, "media_type"):
        settings.insert(3, (render.image_settings, "media_type", "IMAGE"))
    if hasattr(scene.display, "render_aa"):
        settings.append((scene.display, "render_aa", "OFF"))
    if args.resolution:
        settings += [
            (render, "resolution_x", args.resolution[0]),
            (render, "resolution_y", args.resolution[1]),
            (render, "resolution_percentage", 100),
        ]
    settings.append((render, "filepath", render.filepath))
    saved = []
    for owner, attr, _ in settings:
        value = getattr(owner, attr)
        if hasattr(value, "__len__") and not isinstance(value, str):
            value = tuple(value)
        saved.append((owner, attr, value))
    hidden = []
    saved_markers = [(marker, marker.camera) for marker in scene.timeline_markers if marker.camera is not None]
    original_frame = scene.frame_current
    try:
        for owner, attr, value in settings:
            setattr(owner, attr, value)
        for marker, _ in saved_markers:
            marker.camera = None
        if keep is not None:
            for obj in scene.objects:
                if obj.name not in keep and obj.type != "CAMERA" and not obj.hide_render:
                    obj.hide_render = True
                    hidden.append(obj)
        for frame, target in zip(frames, targets):
            scene.frame_set(frame)
            scene.camera = camera
            render.filepath = str(target)
            bpy.ops.render.render(write_still=True)
            if not target.is_file():
                raise RuntimeError(f"render did not write {target}")
        size = [
            render.resolution_x * render.resolution_percentage // 100,
            render.resolution_y * render.resolution_percentage // 100,
        ]
    finally:
        for marker, orig_cam in saved_markers:
            marker.camera = orig_cam
        for obj in hidden:
            obj.hide_render = False
        for owner, attr, value in saved:
            setattr(owner, attr, value)
        scene.frame_set(original_frame)
    info = {
        "camera": camera.name,
        "frames": frames,
        "resolution": size,
        "objects": sorted(keep) if keep is not None else None,
        "blender": bpy.app.version_string,
    }
    return targets, info


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("images", nargs="*", type=Path, help="RGBA or palette+tRNS PNG silhouettes")
    parser.add_argument(
        "--alpha-cutoff",
        type=float,
        default=0.5,
        help="a pixel is opaque when alpha / max_alpha >= this value, in (0, 1] (default 0.5)",
    )
    parser.add_argument("--max-holes", type=int, help="declared limit; without it no verdict is made")
    parser.add_argument("--json", type=Path, help="also write the report to this path")
    blender = parser.add_argument_group("Blender render mode (run inside blender -b ... -P)")
    blender.add_argument("--dump-alpha", metavar="DIR", help="render alpha stills into DIR, then measure them")
    blender.add_argument("--objects", nargs="+", help="render only these objects (others hidden, then restored)")
    blender.add_argument("--camera", help="camera object name (default: scene camera)")
    blender.add_argument("--frames", help="comma-separated frames (default: current frame)")
    blender.add_argument("--resolution", nargs=2, type=int, metavar=("W", "H"), help="override render size")
    blender.add_argument("--force", action="store_true", help="allow overwriting alpha_<frame>.png files")
    return parser


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if not 0.0 < args.alpha_cutoff <= 1.0:
            raise ValueError("--alpha-cutoff must be in (0, 1]")
        if args.max_holes is not None and args.max_holes < 0:
            raise ValueError("--max-holes must be >= 0")
        paths = list(args.images)
        json_out = args.json.resolve() if args.json else None
        if json_out is not None:
            if json_out.is_dir():
                raise ValueError(f"--json path is a directory: {json_out}")
            if json_out in {p.resolve() for p in paths}:
                raise ValueError(f"--json output cannot match an input image: {json_out}")
        render_info = None
        if args.dump_alpha:
            try:
                import bpy  # noqa: F401
            except ImportError as exc:
                raise ValueError("--dump-alpha must run inside Blender (blender -b ... -P silhouette_holes.py --)") from exc
            try:
                rendered, render_info = dump_alpha(args)
            except (TypeError, AttributeError, KeyError) as exc:
                raise RuntimeError(f"Blender render setup failed: {exc}") from exc
            paths += rendered
        if not paths:
            raise ValueError("pass at least one PNG or --dump-alpha DIR")
        if json_out is not None and json_out in {p.resolve() for p in paths}:
            raise ValueError(f"--json output cannot overwrite a measured image: {json_out}")
        report = analyze(paths, args.alpha_cutoff, args.max_holes)
        if render_info is not None:
            report["render"] = render_info
        text = json.dumps(report, indent=2, allow_nan=False)
        if json_out is not None:
            json_out.parent.mkdir(parents=True, exist_ok=True)
            json_out.write_text(text + "\n", encoding="utf-8")
    except (OSError, ValueError, RuntimeError) as exc:
        print(json.dumps({"schema": 1, "error": str(exc)}, indent=2))
        return 2
    print(text)
    return 1 if report.get("pass") is False else 0


if __name__ == "__main__":
    raise SystemExit(main())
