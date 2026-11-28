#!/usr/bin/env python3
"""Composite a transparent overlay PNG onto a still image or video using local ffmpeg.

Enforces 1:1 canvas-dimension parity unless --allow-scale is passed, preserves
BT.709 color metadata on video exports, keeps existing audio without -shortest
truncation, and refuses to overwrite outputs without --force.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path

_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}


def probe_media(path: Path) -> dict:
    proc = subprocess.run(
        ["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-show_streams", "-of", "json", str(path)],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or f"ffprobe failed on {path}")
    data = json.loads(proc.stdout)
    streams = data.get("streams", [])
    videos = [s for s in streams if s.get("codec_type") == "video" and not s.get("disposition", {}).get("attached_pic")]
    if not videos:
        raise ValueError(f"no video/image stream found in {path}")
    audios = [s for s in streams if s.get("codec_type") == "audio"]
    v = videos[0]
    return {
        "width": int(v["width"]),
        "height": int(v["height"]),
        "has_audio": bool(audios),
        "is_still": path.suffix.lower() in _IMAGE_EXTS and int(v.get("nb_frames") or 1) <= 1,
    }


def composite(
    base: Path,
    overlay: Path,
    out: Path,
    *,
    x: int = 0,
    y: int = 0,
    start: float | None = None,
    end: float | None = None,
    opacity: float = 1.0,
    allow_scale: bool = False,
    crf: int = 18,
    force: bool = False,
) -> dict:
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError("ffmpeg and ffprobe are required")
    if opacity < 0.0 or opacity > 1.0:
        raise ValueError("opacity must be in [0.0, 1.0]")
    if (start is not None and start < 0) or (end is not None and end < 0):
        raise ValueError("start and end must be non-negative")
    if start is not None and end is not None and end <= start:
        raise ValueError("end must exceed start")

    out_path = out.resolve()
    if out_path.exists() and not force:
        raise FileExistsError(f"refusing to overwrite {out_path} (pass --force)")

    base_info = probe_media(base.resolve(strict=True))
    ov_info = probe_media(overlay.resolve(strict=True))
    bw, bh = base_info["width"], base_info["height"]
    ow, oh = ov_info["width"], ov_info["height"]

    if (bw != ow or bh != oh) and not allow_scale:
        raise ValueError(
            f"canvas mismatch: base is {bw}x{bh} vs overlay {ow}x{oh} "
            "(render overlay at target size or pass --allow-scale)"
        )

    ov_chain = ["format=rgba"]
    if allow_scale and (bw != ow or bh != oh):
        ov_chain.append(f"scale={bw}:{bh}:flags=lanczos")
    if opacity < 0.9999:
        ov_chain.append(f"colorchannelmixer=aa={opacity:.4f}")

    ov_opts = f"x={x}:y={y}:format=auto"
    if start is not None or end is not None:
        s_val = start if start is not None else 0.0
        if end is not None:
            ov_opts += f":enable='between(t,{s_val:.4f},{end:.4f})'"
        else:
            ov_opts += f":enable='gte(t,{s_val:.4f})'"

    is_image_out = out_path.suffix.lower() in _IMAGE_EXTS
    filter_parts = [f"[1:v]{','.join(ov_chain)}[ov]"]
    if is_image_out:
        filter_parts.append(f"[0:v][ov]overlay={ov_opts}[outv]")
    else:
        filter_parts.append(
            f"[0:v][ov]overlay={ov_opts},"
            "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709,"
            "format=yuv420p[outv]"
        )
    filter_complex = ";".join(filter_parts)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(base.resolve()), "-i", str(overlay.resolve()), "-filter_complex", filter_complex]
    if is_image_out:
        cmd.extend(["-map", "[outv]", "-frames:v", "1", str(out_path)])
    else:
        cmd.extend([
            "-map", "[outv]",
            "-map", "0:a?",
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", str(crf),
            "-pix_fmt", "yuv420p",
            "-colorspace", "bt709",
            "-color_primaries", "bt709",
            "-color_trc", "bt709",
            "-c:a", "copy",
            "-movflags", "+faststart",
            str(out_path),
        ])
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=300, check=False)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or f"ffmpeg exited {proc.returncode}")

    return {
        "status": "PASS",
        "out": str(out_path),
        "base_size": [bw, bh],
        "overlay_size": [ow, oh],
        "scaled": bool(allow_scale and (bw != ow or bh != oh)),
        "has_audio": base_info["has_audio"] and not is_image_out,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path, help="Base image or video file")
    parser.add_argument("overlay", type=Path, help="Transparent PNG overlay from render_overlay.py")
    parser.add_argument("out", type=Path, help="Output composited image or MP4 file")
    parser.add_argument("--x", type=int, default=0, help="Horizontal offset in pixels (default 0)")
    parser.add_argument("--y", type=int, default=0, help="Vertical offset in pixels (default 0)")
    parser.add_argument("--start", type=float, default=None, help="Overlay start time in seconds (video only)")
    parser.add_argument("--end", type=float, default=None, help="Overlay end time in seconds (video only)")
    parser.add_argument("--opacity", type=float, default=1.0, help="Overlay opacity [0.0..1.0] (default 1.0)")
    parser.add_argument("--allow-scale", action="store_true", help="Permit scaling mismatched overlay to base dimensions")
    parser.add_argument("--crf", type=int, default=18, help="libx264 CRF for video output (default 18)")
    parser.add_argument("--force", action="store_true", help="Overwrite existing output file")
    args = parser.parse_args(argv)

    try:
        report = composite(
            args.base,
            args.overlay,
            args.out,
            x=args.x,
            y=args.y,
            start=args.start,
            end=args.end,
            opacity=args.opacity,
            allow_scale=args.allow_scale,
            crf=args.crf,
            force=args.force,
        )
        print(json.dumps(report, indent=2))
        return 0
    except (FileExistsError, ValueError) as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}))
        return 1
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
        print(json.dumps({"status": "UNAVAILABLE", "error": str(exc)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
