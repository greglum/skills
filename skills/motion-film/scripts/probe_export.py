#!/usr/bin/env python3
"""Check one local encoded film against an explicit delivery contract using ffprobe.

Metadata checks only. Exit 0: PASS, 1: FAIL, 2: UNAVAILABLE.
"""

import argparse
from fractions import Fraction
import json
import math
import os
from pathlib import Path
import shutil
import struct
import subprocess


def positive(value):
    number = float(Fraction(str(value)))
    if not math.isfinite(number) or number <= 0:
        raise ValueError(f"expected a positive finite number, got {value!r}")
    return number


def measure(value):
    try:
        number = float(Fraction(str(value)))
        return number if math.isfinite(number) else None
    except (ValueError, ZeroDivisionError, TypeError):
        return None


def stream_duration(stream):
    duration = measure(stream.get("duration"))
    if duration is not None:
        return duration
    ticks = measure(stream.get("duration_ts"))
    base = measure(stream.get("time_base"))
    return ticks * base if ticks is not None and base is not None else None


def inspect(probe, *, width, height, fps, duration, require_audio=False,
            video_codec=None, pixel_format=None, require_bt709=False,
            color_range=None, tolerance=0.1):
    """Return checks without substituting container duration for missing streams."""
    checks = []

    def check(name, actual, expected, matches=None):
        status = "UNAVAILABLE" if actual is None else (
            "PASS" if (actual == expected if matches is None else matches) else "FAIL")
        checks.append(dict(check=name, status=status, actual=actual, expected=expected))

    streams = probe.get("streams", [])
    videos = [s for s in streams if s.get("codec_type") == "video"
              and not s.get("disposition", {}).get("attached_pic")]
    audios = [s for s in streams if s.get("codec_type") == "audio"]
    check("video_stream_count", len(videos), 1)
    if require_audio:
        check("required_audio", bool(audios), True)
    container = probe.get("format", {})
    container_duration = measure(container.get("duration"))
    check("container_duration", container_duration, duration,
          container_duration is not None and abs(container_duration - duration) <= tolerance)
    for index, stream in enumerate(videos + audios):
        label = f"{stream['codec_type']}[{index}]"
        length = stream_duration(stream)
        check(f"{label}.duration", length, duration,
              length is not None and abs(length - duration) <= tolerance)
        start = measure(stream.get("start_time"))
        check(f"{label}.start_time", start, 0,
              start is not None and abs(start) <= tolerance)
        if stream["codec_type"] != "video":
            continue
        check(f"{label}.width", stream.get("width"), width)
        check(f"{label}.height", stream.get("height"), height)
        rate = measure(stream.get("avg_frame_rate"))
        check(f"{label}.average_fps", rate, fps,
              rate is not None and abs(rate - fps) <= 0.001)
        if video_codec:
            check(f"{label}.codec", stream.get("codec_name"), video_codec)
        if pixel_format:
            check(f"{label}.pixel_format", stream.get("pix_fmt"), pixel_format)
        if require_bt709:
            for field in ("color_space", "color_primaries", "color_transfer"):
                check(f"{label}.{field}", stream.get(field), "bt709")
        if color_range:
            check(f"{label}.color_range", stream.get("color_range"), color_range)
    status = "FAIL" if any(c["status"] == "FAIL" for c in checks) else (
        "UNAVAILABLE" if any(c["status"] == "UNAVAILABLE" for c in checks) else "PASS")
    return dict(status=status, scope="metadata only", checks=checks)


def check_faststart(media: Path) -> dict:
    file_size = media.stat().st_size
    boxes: list[tuple[str, int]] = []
    offset = 0
    steps = 0
    try:
        with media.open("rb") as fh:
            while offset < file_size and steps < 10000:
                fh.seek(offset)
                header = fh.read(8)
                if len(header) < 8:
                    break
                size32, fourcc_bytes = struct.unpack(">I4s", header)
                fourcc = fourcc_bytes.decode("latin1", errors="replace")
                if size32 == 1:
                    ext = fh.read(8)
                    if len(ext) < 8:
                        return dict(check="container.faststart", status="UNAVAILABLE", actual="truncated_box", expected="moov before mdat")
                    box_size = struct.unpack(">Q", ext)[0]
                elif size32 == 0:
                    box_size = file_size - offset
                else:
                    box_size = size32
                if box_size < 8:
                    return dict(check="container.faststart", status="UNAVAILABLE", actual="invalid_box_size", expected="moov before mdat")
                boxes.append((fourcc, offset))
                offset += box_size
                steps += 1
    except OSError as exc:
        return dict(check="container.faststart", status="UNAVAILABLE", actual=str(exc), expected="moov before mdat")

    names = {name: pos for name, pos in boxes}
    if "ftyp" not in names and "moov" not in names and "mdat" not in names:
        return dict(check="container.faststart", status="UNAVAILABLE", actual="not_iso_bmff", expected="moov before mdat")
    moov_pos = next((pos for name, pos in boxes if name == "moov"), None)
    mdat_pos = next((pos for name, pos in boxes if name == "mdat"), None)
    if moov_pos is None:
        return dict(check="container.faststart", status="FAIL", actual="missing_moov", expected="moov before mdat")
    if mdat_pos is None:
        return dict(check="container.faststart", status="UNAVAILABLE", actual="missing_mdat", expected="moov before mdat")
    ok = moov_pos < mdat_pos
    return dict(
        check="container.faststart",
        status="PASS" if ok else "FAIL",
        actual=f"moov@{moov_pos},mdat@{mdat_pos}",
        expected="moov before mdat",
    )


def inspect_cadence(frame_payload: dict, fps: float, tolerance: float = 0.35) -> dict:
    frames = frame_payload.get("frames", [])
    timestamps: list[float] = []
    for frame in frames:
        val = None
        for key in ("best_effort_timestamp_time", "pts_time", "pkt_dts_time"):
            candidate = measure(frame.get(key))
            if candidate is not None:
                val = candidate
                break
        if val is not None:
            timestamps.append(val)
    if len(timestamps) < 2:
        return dict(
            check="video[0].cadence",
            status="UNAVAILABLE",
            actual={"frame_count": len(timestamps)},
            expected=">= 2 decoded frame timestamps",
        )
    expected_step = 1.0 / fps
    max_dev = expected_step * tolerance
    non_monotonic = 0
    out_of_tolerance = 0
    deltas: list[float] = []
    for i in range(1, len(timestamps)):
        delta = timestamps[i] - timestamps[i - 1]
        deltas.append(delta)
        if delta <= 0:
            non_monotonic += 1
        elif abs(delta - expected_step) > max_dev:
            out_of_tolerance += 1
    ok = non_monotonic == 0 and out_of_tolerance == 0
    return dict(
        check="video[0].cadence",
        status="PASS" if ok else "FAIL",
        actual={
            "frame_count": len(timestamps),
            "min_delta": round(min(deltas), 6),
            "max_delta": round(max(deltas), 6),
            "non_monotonic": non_monotonic,
            "out_of_tolerance": out_of_tolerance,
        },
        expected=dict(frame_step_sec=round(expected_step, 6), tolerance_ratio=tolerance),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("media", type=Path)
    parser.add_argument("--width", type=int, required=True)
    parser.add_argument("--height", type=int, required=True)
    parser.add_argument("--fps", required=True, help="number or rational, e.g. 30000/1001")
    parser.add_argument("--duration", required=True, help="expected seconds")
    parser.add_argument("--require-audio", action="store_true")
    parser.add_argument("--video-codec")
    parser.add_argument("--pixel-format")
    parser.add_argument("--require-bt709", action="store_true")
    parser.add_argument("--color-range", choices=("tv", "pc", "mpeg", "jpeg"))
    parser.add_argument("--tolerance", default="0.1", help="duration/start tolerance in seconds")
    parser.add_argument("--check-cadence", action="store_true", help="inspect decoded video frame timestamp intervals for CFR jitter")
    parser.add_argument("--cadence-tolerance", type=float, default=0.35, help="allowed frame-step deviation ratio (default 0.35)")
    parser.add_argument("--require-faststart", action="store_true", help="require ISO BMFF moov atom before mdat for progressive streaming")
    args = parser.parse_args()
    try:
        fps, duration, tolerance = map(positive, (args.fps, args.duration, args.tolerance))
        if args.width <= 0 or args.height <= 0:
            raise ValueError("dimensions must be positive")
        if not math.isfinite(args.cadence_tolerance) or args.cadence_tolerance < 0:
            raise ValueError("cadence tolerance must be finite and non-negative")
    except (ValueError, ZeroDivisionError) as error:
        parser.error(str(error))
    try:
        media = args.media.resolve(strict=True)
        if not media.is_file():
            raise ValueError("media must be a local file")
        if not shutil.which("ffprobe"):
            raise FileNotFoundError("ffprobe is not installed")
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-show_streams",
             "-show_format", "-of", "json", str(media)],
            capture_output=True, text=True, timeout=60, check=False)
        if result.returncode:
            report = dict(status="FAIL", scope="probe", error=result.stderr.strip())
        else:
            report = inspect(json.loads(result.stdout), width=args.width, height=args.height,
                             fps=fps, duration=duration, require_audio=args.require_audio,
                             video_codec=args.video_codec, pixel_format=args.pixel_format,
                             require_bt709=args.require_bt709, color_range=args.color_range,
                             tolerance=tolerance)
            if args.check_cadence:
                cadence_res = subprocess.run(
                    ["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", "v:0",
                     "-show_entries", "frame=best_effort_timestamp_time,pts_time,pkt_dts_time",
                     "-of", "json", str(media)],
                    capture_output=True, text=True, timeout=120, check=False)
                if cadence_res.returncode:
                    report["checks"].append(dict(
                        check="video[0].cadence", status="UNAVAILABLE",
                        actual=cadence_res.stderr.strip(), expected="decoded frame timestamps",
                    ))
                else:
                    report["checks"].append(inspect_cadence(json.loads(cadence_res.stdout), fps, args.cadence_tolerance))
            if args.require_faststart:
                report["checks"].append(check_faststart(media))
            statuses = {c["status"] for c in report["checks"]}
            report["status"] = "FAIL" if "FAIL" in statuses else ("UNAVAILABLE" if "UNAVAILABLE" in statuses else "PASS")
            if args.check_cadence or args.require_faststart:
                modes = ["metadata"]
                if args.check_cadence:
                    modes.append("decoded cadence")
                if args.require_faststart:
                    modes.append("faststart atoms")
                report["scope"] = " + ".join(modes)
        report["media"] = str(media)
    except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as error:
        report = dict(status="UNAVAILABLE", scope="probe", error=str(error))
    print(json.dumps(report, indent=2, allow_nan=False))
    return {"PASS": 0, "FAIL": 1, "UNAVAILABLE": 2}[report["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
