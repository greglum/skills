#!/usr/bin/env python3
"""Build a wipe-transition comparison showreel from rendered graded MP4 files.

Pure-stdlib + ffmpeg/ffprobe. Never overwrites existing --out without --force.
Exit 0: PASS, 1: FAIL, 2: invalid invocation or UNAVAILABLE.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from lut_engine import load_looks


def _probe_video(media: Path) -> tuple[int, int, str]:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-select_streams",
        "v:0",
        "-show_entries",
        "stream=width,height,avg_frame_rate",
        "-of",
        "json",
        str(media),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=30, check=False)
    if res.returncode != 0:
        raise ValueError(f"ffprobe failed on {media}: {res.stderr.strip()}")
    streams = json.loads(res.stdout).get("streams", [])
    if not streams:
        raise ValueError(f"no video stream in {media}")
    s = streams[0]
    return int(s["width"]), int(s["height"]), s.get("avg_frame_rate") or "24/1"


def build_reel(
    clips: list[Path],
    out_path: Path,
    seg_sec: float = 2.5,
    wipe_sec: float = 0.5,
    music: Path | None = None,
    size: tuple[int, int] | None = None,
    fps: int = 24,
) -> dict:
    if not clips:
        raise ValueError("no rendered clips found for showreel")
    if wipe_sec >= seg_sec:
        raise ValueError("wipe duration must be shorter than segment duration")
    w, h, _ = _probe_video(clips[0])
    if size is not None:
        w, h = size
    w -= w % 2
    h -= h % 2

    inputs: list[str] = []
    filters: list[str] = []
    for idx, clip in enumerate(clips):
        inputs.extend(["-stream_loop", "-1", "-t", f"{seg_sec:.3f}", "-i", str(clip)])
        filters.append(
            f"[{idx}:v]scale={w}:{h}:force_original_aspect_ratio=decrease,"
            f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,fps={fps},settb=AVTB,format=yuv420p[v{idx}]"
        )

    if len(clips) == 1:
        total_sec = seg_sec
        filters.append(
            "[v0]setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv[vout]"
        )
    else:
        step = seg_sec - wipe_sec
        prev = "v0"
        for idx in range(1, len(clips)):
            offset = idx * step
            out_tag = "vmix" if idx == len(clips) - 1 else f"x{idx}"
            filters.append(
                f"[{prev}][v{idx}]xfade=transition=wipeleft:duration={wipe_sec:.3f}:offset={offset:.3f}[{out_tag}]"
            )
            prev = out_tag
        total_sec = len(clips) * seg_sec - (len(clips) - 1) * wipe_sec
        filters.append(
            "[vmix]setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv[vout]"
        )

    audio_args = ["-an"]
    if music is not None:
        m_idx = len(clips)
        inputs.extend(["-stream_loop", "-1", "-i", str(music)])
        filters.append(
            f"[{m_idx}:a]atrim=0:{total_sec:.3f},asetpts=PTS-STARTPTS,"
            f"loudnorm=I=-18:TP=-1.5:LRA=11[aout]"
        )
        audio_args = ["-map", "[aout]", "-c:a", "aac", "-b:a", "192k"]

    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-nostdin",
        "-y",
        *inputs,
        "-filter_complex",
        ";".join(filters),
        "-map",
        "[vout]",
        *audio_args,
        "-c:v",
        "libx264",
        "-crf",
        "18",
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
        str(out_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=300, check=False)
    if res.returncode != 0 or not out_path.is_file():
        raise RuntimeError(f"ffmpeg showreel failed: {res.stderr.strip()}")
    return {
        "status": "PASS",
        "out": str(out_path),
        "clips": [c.name for c in clips],
        "duration_s": round(total_sec, 3),
        "width": w,
        "height": h,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--renders", required=True, type=Path, help="Directory with rendered <key>.mp4 files")
    parser.add_argument("--looks", required=True, type=Path, help="Path to looks.json")
    parser.add_argument("--out", required=True, type=Path, help="Output showreel MP4 path")
    parser.add_argument("--order", default="", help="Comma-separated look keys order")
    parser.add_argument("--seg", type=float, default=2.5, help="Segment length per look in seconds")
    parser.add_argument("--wipe", type=float, default=0.5, help="Wipe transition duration in seconds")
    parser.add_argument("--fps", type=int, default=24, help="Showreel frame rate")
    parser.add_argument("--size", default="", help="Optional WxH override (e.g. 1920x1080)")
    parser.add_argument("--music", type=Path, default=None, help="Optional audio bed normalized to -18 LUFS")
    parser.add_argument("--force", action="store_true", help="Overwrite existing --out")
    args = parser.parse_args(argv)

    if args.out.exists() and not args.force:
        print(json.dumps({"status": "UNAVAILABLE", "error": f"refusing to overwrite {args.out} (pass --force)"}))
        return 2
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        print(json.dumps({"status": "UNAVAILABLE", "error": "ffmpeg and ffprobe are required"}))
        return 2

    try:
        looks, _ = load_looks(args.looks)
        keys = [k.strip() for k in args.order.split(",") if k.strip()] if args.order else list(looks.keys())
        renders = args.renders.resolve(strict=True)
        clips = [renders / f"{k}.mp4" for k in keys if (renders / f"{k}.mp4").is_file()]
        music = args.music.resolve(strict=True) if args.music else None
        size = tuple(int(v) for v in args.size.lower().split("x")) if args.size else None
        report = build_reel(clips, args.out.resolve(), seg_sec=args.seg, wipe_sec=args.wipe, music=music, size=size, fps=args.fps)
        print(json.dumps(report, indent=2))
        return 0
    except (OSError, ValueError, RuntimeError) as exc:
        print(json.dumps({"status": "UNAVAILABLE", "error": str(exc)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
