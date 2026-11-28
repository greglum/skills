#!/usr/bin/env python3
"""Measure decoded frame dynamism, unplanned holds, cuts, and luminance flips via ffmpeg.

Reads resized luma frames (default 160x90 at 24 fps) in pure Python stdlib
and gates against unplanned still-frame freezes or holds. Exit 0: PASS, 1: FAIL,
2: UNAVAILABLE.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

DEFAULT_W = 160
DEFAULT_H = 90
DEFAULT_FPS = 24
STILL_PIXEL_DELTA = 18
STILL_AREA_SHARE = 0.015


def parse_hold_windows(specs: list[str]) -> list[tuple[float, float]]:
    windows: list[tuple[float, float]] = []
    for raw in specs:
        if ":" not in raw:
            raise ValueError(f"hold window must be START:END in seconds, got {raw!r}")
        a_str, b_str = raw.split(":", 1)
        start, end = float(a_str), float(b_str)
        if start < 0 or end <= start:
            raise ValueError(f"invalid hold window {raw!r}: require 0 <= START < END")
        windows.append((start, end))
    return windows


def _in_windows(t_sec: float, windows: list[tuple[float, float]]) -> bool:
    return any(start <= t_sec <= end for start, end in windows)


def decode_gray_metrics(
    media: Path,
    *,
    fps: int = DEFAULT_FPS,
    width: int = DEFAULT_W,
    height: int = DEFAULT_H,
    t0: float = 0.0,
    t1: float | None = None,
) -> list[dict]:
    if not shutil.which("ffmpeg"):
        raise FileNotFoundError("ffmpeg is not installed")
    cmd = ["ffmpeg", "-v", "error", "-protocol_whitelist", "file"]
    if t0 > 0:
        cmd.extend(["-ss", str(t0)])
    if t1 is not None:
        cmd.extend(["-t", str(t1 - t0)])
    cmd.extend([
        "-i", str(media),
        "-vf", f"fps={fps},scale={width}:{height}",
        "-f", "rawvideo", "-pix_fmt", "gray", "-",
    ])
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdout is not None and proc.stderr is not None
    frame_bytes = width * height
    prev: bytes | None = None
    prev_mean = 0.0
    rows: list[dict] = []
    try:
        while True:
            buf = proc.stdout.read(frame_bytes)
            if len(buf) < frame_bytes:
                break
            cur_mean = sum(buf) / frame_bytes
            if prev is not None:
                changed = sum(1 for a, b in zip(buf, prev) if abs(a - b) > STILL_PIXEL_DELTA)
                rows.append({
                    "t": round(t0 + (len(rows) + 0.5) / fps, 4),
                    "area": changed / frame_bytes,
                    "luma": cur_mean,
                    "dl": abs(cur_mean - prev_mean),
                })
            prev = buf
            prev_mean = cur_mean
    finally:
        proc.stdout.close()
        err = proc.stderr.read().decode("utf-8", errors="replace").strip()
        proc.stderr.close()
        rc = proc.wait()
    if rc != 0:
        raise RuntimeError(err or f"ffmpeg exited {rc}")
    return rows


def analyze_rows(
    rows: list[dict],
    *,
    fps: int = DEFAULT_FPS,
    max_still_share: float = 0.40,
    max_hold: float = 0.60,
    min_hold_report: float = 0.30,
    allow_holds: list[tuple[float, float]] | None = None,
) -> dict:
    if not rows:
        raise ValueError("no frame pairs decoded from input video")
    windows = allow_holds or []
    unallowed_flags: list[bool] = []
    all_still_count = 0
    unallowed_still_count = 0
    cuts = 0
    flips = 0
    high_motion = 0

    for row in rows:
        is_still = row["area"] < STILL_AREA_SHARE
        allowed = _in_windows(row["t"], windows)
        if is_still:
            all_still_count += 1
            if not allowed:
                unallowed_still_count += 1
        unallowed_flags.append(is_still and not allowed)
        if row["area"] > 0.45 and (row["dl"] > 18.0 or row["area"] > 0.60):
            cuts += 1
        if row["dl"] > 40.0:
            flips += 1
        if row["area"] > 0.12:
            high_motion += 1

    holds: list[dict] = []
    run_start: int | None = None
    for idx, flag in enumerate([*unallowed_flags, False]):
        if flag and run_start is None:
            run_start = idx
        elif not flag and run_start is not None:
            dur = (idx - run_start) / fps
            if dur >= min_hold_report:
                mean_chg = sum(r["area"] for r in rows[run_start:idx]) / (idx - run_start)
                holds.append({
                    "start_s": round(rows[run_start]["t"] - 0.5 / fps, 3),
                    "duration_s": round(dur, 3),
                    "mean_change": round(mean_chg, 5),
                })
            run_start = None

    longest_hold = max((h["duration_s"] for h in holds), default=0.0)
    if not holds:
        cur = 0
        best = 0
        for flag in unallowed_flags:
            cur = cur + 1 if flag else 0
            best = max(best, cur)
        longest_hold = round(best / fps, 3)

    n = len(rows)
    seconds = round(n / fps, 3)
    overall_still = round(all_still_count / n, 4)
    unallowed_still = round(unallowed_still_count / n, 4)
    failures: list[str] = []
    if unallowed_still > max_still_share:
        failures.append(f"unallowed still_share {unallowed_still:.3f} > max {max_still_share:.3f}")
    if longest_hold > max_hold:
        failures.append(f"longest unallowed hold {longest_hold:.3f}s > max {max_hold:.3f}s")

    return {
        "status": "FAIL" if failures else "PASS",
        "seconds": seconds,
        "pairs": n,
        "mean_changed_area": round(sum(r["area"] for r in rows) / n, 4),
        "overall_still_share": overall_still,
        "unallowed_still_share": unallowed_still,
        "longest_hold_s": longest_hold,
        "holds": holds,
        "cuts": cuts,
        "flips": flips,
        "high_motion_share": round(high_motion / n, 4),
        "failures": failures,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("media", type=Path, help="Input encoded video file")
    parser.add_argument("--t0", type=float, default=0.0, help="Start time in seconds (default 0.0)")
    parser.add_argument("--t1", type=float, default=None, help="End time in seconds (default: full duration)")
    parser.add_argument("--fps", type=int, default=DEFAULT_FPS, help="Sampling rate fps (default 24)")
    parser.add_argument("--max-still-share", type=float, default=0.40, help="Maximum allowed still share (default 0.40)")
    parser.add_argument("--max-hold", type=float, default=0.60, help="Maximum unallowed hold seconds (default 0.60)")
    parser.add_argument("--allow-hold", action="append", default=[], help="Allowed hold START:END seconds (repeatable)")
    parser.add_argument("--json-out", type=Path, default=None, help="Optional path to write full JSON summary")
    parser.add_argument("--force", action="store_true", help="Overwrite --json-out if it exists")
    args = parser.parse_args(argv)

    try:
        if args.fps <= 0 or args.t0 < 0 or (args.t1 is not None and args.t1 <= args.t0):
            raise ValueError("invalid time window or fps")
        media = args.media.resolve(strict=True)
        windows = parse_hold_windows(args.allow_hold)
        if args.json_out is not None and args.json_out.resolve().exists() and not args.force:
            raise FileExistsError(f"refusing to overwrite {args.json_out} (pass --force)")
        rows = decode_gray_metrics(media, fps=args.fps, t0=args.t0, t1=args.t1)
        report = analyze_rows(rows, fps=args.fps, max_still_share=args.max_still_share, max_hold=args.max_hold, allow_holds=windows)
        report["media"] = str(media)
        if args.json_out is not None:
            out_p = args.json_out.resolve()
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(json.dumps(report, indent=2))
        return 0 if report["status"] == "PASS" else 1
    except (FileExistsError, ValueError) as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}))
        return 1 if isinstance(exc, FileExistsError) else 2
    except (OSError, RuntimeError, FileNotFoundError) as exc:
        print(json.dumps({"status": "UNAVAILABLE", "error": str(exc)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
