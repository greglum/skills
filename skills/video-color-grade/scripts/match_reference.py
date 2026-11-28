#!/usr/bin/env python3
"""Measure CIE Lab color mean and spread between a source clip/still and a reference image.

Pure-stdlib + ffmpeg/ffprobe. Produces JSON stats consumed by lut_engine.op_match.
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

from lut_engine import rgb_to_lab

SAMPLE_W = 160
SAMPLE_H = 90


def _decode_rgb_frames(media: Path, crop: str | None = None, max_frames: int = 24) -> list[bytes]:
    vf = []
    if crop:
        vf.append(f"crop={crop}")
    vf.append(f"scale={SAMPLE_W}:{SAMPLE_H}:flags=area")
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-nostdin",
        "-protocol_whitelist",
        "file",
        "-i",
        str(media),
        "-an",
        "-vf",
        ",".join(vf),
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "pipe:1",
    ]
    res = subprocess.run(cmd, capture_output=True, timeout=120, check=False)
    if res.returncode != 0:
        raise ValueError(f"ffmpeg decode failed for {media}: {res.stderr.decode(errors='replace').strip()}")
    frame_bytes = SAMPLE_W * SAMPLE_H * 3
    raw = res.stdout
    count = len(raw) // frame_bytes
    if count == 0:
        raise ValueError(f"no video frames decoded from {media}")
    step = max(1, count // max_frames)
    return [raw[i * frame_bytes : (i + 1) * frame_bytes] for i in range(0, count, step)][:max_frames]


def lab_stats(frames: list[bytes]) -> tuple[list[float], list[float]]:
    """Compute per-channel CIE Lab mean and standard deviation across RGB24 frames."""
    sums = [0.0, 0.0, 0.0]
    sq_sums = [0.0, 0.0, 0.0]
    n = 0
    for frame in frames:
        for i in range(0, len(frame), 3):
            l_val, a_val, b_val = rgb_to_lab((frame[i] / 255.0, frame[i + 1] / 255.0, frame[i + 2] / 255.0))
            sums[0] += l_val
            sums[1] += a_val
            sums[2] += b_val
            sq_sums[0] += l_val * l_val
            sq_sums[1] += a_val * a_val
            sq_sums[2] += b_val * b_val
            n += 1
    if n == 0:
        raise ValueError("no pixels available to measure")
    means = [s / n for s in sums]
    stds = [math.sqrt(max(0.0, sq_sums[i] / n - means[i] * means[i])) for i in range(3)]
    return means, stds


def measure_pair(source: Path, reference: Path, crop: str | None = None) -> dict:
    src_frames = _decode_rgb_frames(source, max_frames=24)
    ref_frames = _decode_rgb_frames(reference, crop=crop, max_frames=1)
    src_mean, src_std = lab_stats(src_frames)
    ref_mean, ref_std = lab_stats(ref_frames)
    return {
        "reference": reference.name,
        "source": source.name,
        "src_mean": [round(x, 4) for x in src_mean],
        "src_std": [round(x, 4) for x in src_std],
        "ref_mean": [round(x, 4) for x in ref_mean],
        "ref_std": [round(x, 4) for x in ref_std],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Source video or image")
    parser.add_argument("reference", type=Path, help="Reference style image")
    parser.add_argument("out", type=Path, help="Output stats JSON path")
    parser.add_argument("--crop", default=None, help="Optional ffmpeg crop w:h:x:y for reference")
    parser.add_argument("--force", action="store_true", help="Overwrite existing stats file")
    args = parser.parse_args(argv)

    if args.out.exists() and not args.force:
        print(json.dumps({"status": "UNAVAILABLE", "error": f"refusing to overwrite {args.out} (pass --force)"}))
        return 2
    if not shutil.which("ffmpeg"):
        print(json.dumps({"status": "UNAVAILABLE", "error": "ffmpeg is not installed"}))
        return 2

    try:
        src = args.source.resolve(strict=True)
        ref = args.reference.resolve(strict=True)
        if not src.is_file() or not ref.is_file():
            raise ValueError("source and reference must be regular local files")
        report = measure_pair(src, ref, crop=args.crop)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"status": "PASS", "out": str(args.out.resolve()), **report}, indent=2))
        return 0
    except (OSError, ValueError) as exc:
        print(json.dumps({"status": "UNAVAILABLE", "error": str(exc)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
