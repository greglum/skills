"""Detect 1-2 frame transient luma blinks in encoded local video via ffmpeg signalstats."""

from __future__ import annotations

from pathlib import Path
import re
import subprocess

FRAME_HEADER_RE = re.compile(r"frame:\s*([0-9]+).*?pts_time:\s*(-?[0-9]+(?:\.[0-9]+)?|NOPTS)")
YAVG_RE = re.compile(r"lavfi\.signalstats\.YAVG=([0-9]+(?:\.[0-9]+)?)")


def parse_signalstats_yavg(stdout: str) -> list[dict]:
    samples: list[dict] = []
    current_frame: int | None = None
    current_time: float | None = None
    for line in stdout.splitlines():
        m_header = FRAME_HEADER_RE.search(line)
        if m_header:
            current_frame = int(m_header.group(1))
            raw_time = m_header.group(2)
            current_time = None if raw_time == "NOPTS" else float(raw_time)
            continue
        m_yavg = YAVG_RE.search(line)
        if m_yavg and current_frame is not None:
            samples.append({
                "frame": current_frame,
                "time": current_time,
                "yavg": float(m_yavg.group(1)),
            })
            current_frame = None
            current_time = None
    return samples


def detect_cut_blinks(
    samples: list[dict],
    threshold: float = 20.0,
    max_blink_frames: int = 2,
) -> list[dict]:
    blinks: list[dict] = []
    count = len(samples)
    anchor_idx = 0
    idx = 1
    while idx < count - 1:
        matched: dict | None = None
        left = samples[anchor_idx]["yavg"]
        for width in range(max_blink_frames, 0, -1):
            if idx + width >= count:
                continue
            right = samples[idx + width]["yavg"]
            span = samples[idx:idx + width]
            high_bound = max(left, right) + threshold
            low_bound = min(left, right) - threshold
            if all(item["yavg"] > high_bound for item in span):
                kind = "bright_flash"
                extreme = max(item["yavg"] for item in span)
                delta = extreme - max(left, right)
            elif all(item["yavg"] < low_bound for item in span):
                kind = "dark_dip"
                extreme = min(item["yavg"] for item in span)
                delta = min(left, right) - extreme
            else:
                continue
            matched = {
                "start_frame": span[0]["frame"],
                "end_frame": span[-1]["frame"],
                "frame_count": width,
                "start_time": span[0]["time"],
                "end_time": span[-1]["time"],
                "kind": kind,
                "neighbor_yavg": [round(left, 2), round(right, 2)],
                "peak_yavg": round(extreme, 2),
                "delta": round(delta, 2),
            }
            break
        if matched is not None:
            blinks.append(matched)
            idx += matched["frame_count"]
        else:
            anchor_idx = idx
            idx += 1
    return blinks


def run_cut_blinks(media: Path, threshold: float = 20.0, max_blink_frames: int = 2) -> dict:
    cmd = [
        "ffmpeg", "-v", "error", "-nostdin", "-protocol_whitelist", "file",
        "-i", str(media), "-map", "0:v:0",
        "-vf", "scale=320:-2,format=yuv420p,signalstats,metadata=print:file=-",
        "-f", "null", "-",
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=180, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"status": "UNAVAILABLE", "error": f"signalstats timed out or failed: {exc}"}
    if result.returncode != 0:
        return {"status": "UNAVAILABLE", "error": result.stderr[-600:].strip()}
    samples = parse_signalstats_yavg(result.stdout)
    if len(samples) < 3:
        return {
            "status": "UNAVAILABLE",
            "error": "fewer than 3 decoded video frames for cut-blink analysis",
            "frame_count": len(samples),
        }
    blinks = detect_cut_blinks(samples, threshold=threshold, max_blink_frames=max_blink_frames)
    return {
        "status": "FAIL" if blinks else "PASS",
        "frame_count": len(samples),
        "threshold_yavg": threshold,
        "max_blink_frames": max_blink_frames,
        "blinks": blinks,
    }
