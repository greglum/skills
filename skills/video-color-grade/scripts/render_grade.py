#!/usr/bin/env python3
"""Apply looks.json color grades to a local video or still via .cube LUTs and ffmpeg.

Supports still-frame grid tests (--frame N or --time S) and full H.264 BT.709 video
renders (--video) with output frame-count parity verification.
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

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from lut_engine import finish_filters, load_looks, write_cube


def _escape_filter_path(path: Path) -> str:
    return str(path.resolve()).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def probe_media(media: Path) -> dict:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-protocol_whitelist",
        "file",
        "-count_frames",
        "-show_streams",
        "-show_format",
        "-of",
        "json",
        str(media),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=60, check=False)
    if res.returncode != 0:
        raise ValueError(f"ffprobe failed on {media}: {res.stderr.strip()}")
    data = json.loads(res.stdout)
    streams = data.get("streams", [])
    videos = [s for s in streams if s.get("codec_type") == "video" and not s.get("disposition", {}).get("attached_pic")]
    audios = [s for s in streams if s.get("codec_type") == "audio"]
    if not videos:
        raise ValueError(f"no video stream found in {media}")
    v0 = videos[0]
    nb = v0.get("nb_read_frames") or v0.get("nb_frames")
    frames = int(nb) if nb and str(nb).isdigit() else 1
    return {
        "width": int(v0["width"]),
        "height": int(v0["height"]),
        "frames": frames,
        "has_audio": bool(audios),
    }


def _render_still(src: Path, lut_path: Path, look: dict, out_png: Path, frame: int | None, time_s: float | None) -> None:
    vf_parts = [f"lut3d=file='{_escape_filter_path(lut_path)}':interp=tetrahedral", *finish_filters(look)]
    if frame is not None and frame > 0:
        vf_parts.insert(0, f"select=eq(n\\,{frame})")
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-protocol_whitelist", "file"]
    if time_s is not None:
        cmd.extend(["-ss", str(time_s)])
    cmd.extend(["-i", str(src), "-vf", ",".join(vf_parts), "-frames:v", "1", "-y", str(out_png)])
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=120, check=False)
    if res.returncode != 0 or not out_png.is_file():
        raise RuntimeError(f"ffmpeg still render failed: {res.stderr.strip()}")


def _tile_grid(stills: list[Path], out_grid: Path, cols: int = 4, cell_w: int = 360) -> None:
    rows = max(1, math.ceil(len(stills) / cols))
    inputs = []
    filters = []
    for idx, img in enumerate(stills):
        inputs.extend(["-i", str(img)])
        filters.append(f"[{idx}:v]scale={cell_w}:-2:flags=lanczos[t{idx}]")
    concat_in = "".join(f"[t{i}]" for i in range(len(stills)))
    filters.append(f"{concat_in}concat=n={len(stills)}:v=1:a=0,tile={cols}x{rows}:margin=4:padding=4[grid]")
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-y", *inputs, "-filter_complex", ";".join(filters), "-map", "[grid]", str(out_grid)]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=120, check=False)
    if res.returncode != 0 or not out_grid.is_file():
        raise RuntimeError(f"ffmpeg grid render failed: {res.stderr.strip()}")


def _render_video(src: Path, lut_path: Path, look: dict, out_mp4: Path, has_audio: bool, crf: int) -> dict:
    vf_parts = [
        f"lut3d=file='{_escape_filter_path(lut_path)}':interp=tetrahedral",
        *finish_filters(look),
        "scale=out_color_matrix=bt709:out_range=tv",
        "format=yuv420p",
        "setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv",
    ]
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-nostdin",
        "-protocol_whitelist",
        "file",
        "-y",
        "-i",
        str(src),
        "-vf",
        ",".join(vf_parts),
        "-c:v",
        "libx264",
        "-crf",
        str(crf),
        "-preset",
        "medium",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_range",
        "tv",
        "-movflags",
        "+faststart",
    ]
    cmd.extend(["-c:a", "aac", "-b:a", "192k"] if has_audio else ["-an"])
    cmd.append(str(out_mp4))
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=300, check=False)
    if res.returncode != 0 or not out_mp4.is_file():
        raise RuntimeError(f"ffmpeg video render failed: {res.stderr.strip()}")
    return probe_media(out_mp4)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Input local video or image")
    parser.add_argument("--looks", required=True, type=Path, help="Path to looks.json")
    parser.add_argument("--out", required=True, type=Path, help="Output directory")
    parser.add_argument("--only", default="", help="Comma-separated look keys")
    parser.add_argument("--frame", type=int, default=None, help="Grade a single video frame index as a still test")
    parser.add_argument("--time", type=float, default=None, help="Grade a single video timestamp (seconds) as a still test")
    parser.add_argument("--video", action="store_true", help="Render full MP4 video per look")
    parser.add_argument("--size", type=int, default=33, help="3D LUT grid size (default 33)")
    parser.add_argument("--crf", type=int, default=18, help="x264 CRF quality (default 18)")
    parser.add_argument("--force", action="store_true", help="Overwrite existing outputs in --out")
    args = parser.parse_args(argv)

    if args.out.exists() and any(args.out.iterdir()) and not args.force:
        print(json.dumps({"status": "UNAVAILABLE", "error": f"refusing to overwrite non-empty {args.out} (pass --force)"}))
        return 2
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        print(json.dumps({"status": "UNAVAILABLE", "error": "ffmpeg and ffprobe are required"}))
        return 2
    if not args.video and args.frame is None and args.time is None:
        args.frame = 0

    try:
        src = args.input.resolve(strict=True)
        if not src.is_file():
            raise ValueError(f"input is not a file: {src}")
        looks, base_dir = load_looks(args.looks)
        if args.only:
            keep = {k.strip() for k in args.only.split(",") if k.strip()}
            looks = {k: v for k, v in looks.items() if k in keep}
        if not looks:
            raise ValueError("no matching looks selected")
        src_info = probe_media(src)
        out_dir = args.out.resolve()
        lut_dir = out_dir / "luts"
        out_dir.mkdir(parents=True, exist_ok=True)

        luts: dict[str, Path] = {}
        skipped: dict[str, str] = {}
        for key, look in looks.items():
            try:
                luts[key] = write_cube(lut_dir / f"{key}.cube", look, size=args.size, base_dir=base_dir, force=args.force)
            except FileNotFoundError as exc:
                skipped[key] = f"missing stats file {exc}"

        if not luts:
            raise ValueError("no looks could be rendered (missing stats?)")

        outputs: dict[str, dict] = {}
        frame_mismatch = False
        if args.video:
            for key, lut_path in luts.items():
                mp4 = out_dir / f"{key}.mp4"
                out_info = _render_video(src, lut_path, looks[key], mp4, src_info["has_audio"], args.crf)
                parity = out_info["frames"] == src_info["frames"]
                if not parity:
                    frame_mismatch = True
                outputs[key] = {
                    "mp4": str(mp4),
                    "lut": str(lut_path),
                    "frames": out_info["frames"],
                    "source_frames": src_info["frames"],
                    "frame_parity": parity,
                }
            status = "FAIL" if frame_mismatch else "PASS"
        else:
            stills_dir = out_dir / "stills"
            stills_dir.mkdir(parents=True, exist_ok=True)
            stills = []
            for key, lut_path in luts.items():
                png = stills_dir / f"{key}.png"
                _render_still(src, lut_path, looks[key], png, args.frame, args.time)
                stills.append(png)
                outputs[key] = {"png": str(png), "lut": str(lut_path)}
            grid_path = out_dir / "grid.png"
            _tile_grid(stills, grid_path)
            outputs["_grid"] = {"png": str(grid_path)}
            status = "PASS"

        report = {"status": status, "source": str(src), "outputs": outputs, "skipped": skipped}
        print(json.dumps(report, indent=2))
        return 0 if status == "PASS" else 1
    except (OSError, ValueError, RuntimeError) as exc:
        print(json.dumps({"status": "UNAVAILABLE", "error": str(exc)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
