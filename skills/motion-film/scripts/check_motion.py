#!/usr/bin/env python3
"""Check an encoded local film for unintended freezes, loop-seam duplication, cut-frame blinks, and post-encode audio true peak.

Uses installed ffmpeg/ffprobe without modifying media.
Exit 0: PASS, 1: FAIL, 2: invalid invocation or UNAVAILABLE.
"""

from __future__ import annotations

import argparse
import io
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys

SCRIPT_DIR = str(Path(__file__).resolve().parent)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from cut_blinks import detect_cut_blinks, parse_signalstats_yavg, run_cut_blinks

FREEZE_START_RE = re.compile(r"freeze_start:\s*([0-9]+(?:\.[0-9]+)?)")
FREEZE_END_RE = re.compile(r"freeze_end:\s*([0-9]+(?:\.[0-9]+)?)")
FREEZE_DUR_RE = re.compile(r"freeze_duration:\s*([0-9]+(?:\.[0-9]+)?)")
INTEGRATED_RE = re.compile(r"I:\s*(-?[0-9]+(?:\.[0-9]+)?|-inf)\s*LUFS", re.IGNORECASE)
LRA_RE = re.compile(r"LRA:\s*(-?[0-9]+(?:\.[0-9]+)?)\s*LU\b", re.IGNORECASE)
TRUE_PEAK_RE = re.compile(r"Peak:\s*(-?[0-9]+(?:\.[0-9]+)?|-inf)\s*dBFS", re.IGNORECASE)
SILENCE_START_RE = re.compile(r"silence_start:\s*(-?[0-9]+(?:\.[0-9]+)?)")
SILENCE_END_RE = re.compile(r"silence_end:\s*(-?[0-9]+(?:\.[0-9]+)?)\s*\|\s*silence_duration:\s*([0-9]+(?:\.[0-9]+)?)")
NOISE_RE = re.compile(r"^-?[0-9]+(?:\.[0-9]+)?(?:dB)?$")


def parse_hold_windows(raw_windows: list[str]) -> list[tuple[float, float]]:
    windows: list[tuple[float, float]] = []
    for item in raw_windows:
        if ":" not in item:
            raise ValueError(f"invalid --allow-hold value {item!r}; use START:END in seconds")
        left, right = item.split(":", 1)
        start, end = float(left), float(right)
        if start < 0 or end <= start:
            raise ValueError(f"--allow-hold requires 0 <= START < END, got {item!r}")
        windows.append((start, end))
    return windows


def parse_freezedetect(stderr: str) -> list[dict]:
    intervals: list[dict] = []
    current_start: float | None = None
    pending_dur: float | None = None
    for line in stderr.splitlines():
        m_start = FREEZE_START_RE.search(line)
        if m_start:
            current_start = float(m_start.group(1))
            pending_dur = None
            continue
        m_dur = FREEZE_DUR_RE.search(line)
        if m_dur:
            pending_dur = float(m_dur.group(1))
        m_end = FREEZE_END_RE.search(line)
        if m_end:
            end_val = float(m_end.group(1))
            dur_val = pending_dur if pending_dur is not None else (
                round(end_val - current_start, 6) if current_start is not None else None
            )
            intervals.append({
                "start": current_start,
                "end": end_val,
                "duration": dur_val,
            })
            current_start = None
            pending_dur = None
    if current_start is not None:
        intervals.append({"start": current_start, "end": None, "duration": pending_dur})
    return intervals


def is_allowed_hold(
    interval: dict,
    allowed: list[tuple[float, float]],
    tolerance: float = 0.05,
    media_duration: float | None = None,
) -> bool:
    start = interval.get("start")
    end = interval.get("end")
    if start is None:
        return False
    effective_end = end if end is not None else media_duration
    if effective_end is None:
        return False
    return any(
        a_start - tolerance <= start and effective_end <= a_end + tolerance
        for a_start, a_end in allowed
    )


def parse_ebur128(stderr: str) -> dict:
    summary_idx = stderr.rfind("Summary:")
    section = stderr[summary_idx:] if summary_idx != -1 else stderr
    integrated_matches = INTEGRATED_RE.findall(section)
    lra_matches = LRA_RE.findall(section)
    peak_matches = TRUE_PEAK_RE.findall(section)
    integrated_raw = integrated_matches[-1].lower() if integrated_matches else None
    lra_raw = lra_matches[-1] if lra_matches else None
    peak_raw = peak_matches[-1].lower() if peak_matches else None
    integrated = None if (integrated_raw is None or integrated_raw == "-inf") else float(integrated_raw)
    lra_lu = float(lra_raw) if lra_raw is not None else None
    silent = peak_raw == "-inf"
    true_peak = None if (peak_raw is None or silent) else float(peak_raw)
    return {
        "integrated_lufs": integrated,
        "lra_lu": lra_lu,
        "true_peak_dbtp": true_peak,
        "silent_track": silent,
    }


def parse_silencedetect(stderr: str) -> list[dict]:
    intervals: list[dict] = []
    current_start: float | None = None
    for line in stderr.splitlines():
        m_start = SILENCE_START_RE.search(line)
        if m_start:
            current_start = float(m_start.group(1))
            continue
        m_end = SILENCE_END_RE.search(line)
        if m_end:
            intervals.append(
                {
                    "start": current_start,
                    "end": float(m_end.group(1)),
                    "duration": float(m_end.group(2)),
                }
            )
            current_start = None
    if current_start is not None:
        intervals.append({"start": current_start, "end": None, "duration": None})
    return intervals


def read_exact(stream: io.BufferedIOBase, size: int) -> bytes:
    chunks: list[bytes] = []
    remaining = size
    while remaining > 0:
        chunk = stream.read(remaining)
        if not chunk:
            raise ValueError(f"truncated PAM pixel payload: expected {size} bytes")
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


def read_pam_frame_from_stream(stream: io.BufferedIOBase) -> tuple[int, int, bytes] | None:
    magic = stream.readline()
    if not magic:
        return None
    if magic != b"P7\n":
        raise ValueError(f"unexpected PAM header magic: {magic!r}")
    fields: dict[bytes, bytes] = {}
    while True:
        line = stream.readline()
        if not line:
            raise ValueError("truncated PAM header before ENDHDR")
        if line == b"ENDHDR\n":
            break
        if line.startswith(b"#") or not line.strip():
            continue
        parts = line.split(maxsplit=1)
        if len(parts) == 2:
            fields[parts[0]] = parts[1].strip()
    try:
        width = int(fields[b"WIDTH"])
        height = int(fields[b"HEIGHT"])
        depth = int(fields[b"DEPTH"])
    except (KeyError, ValueError) as exc:
        raise ValueError("missing or invalid PAM header dimensions") from exc
    if width <= 0 or height <= 0 or depth != 3:
        raise ValueError("unexpected decoded RGB24 PAM frame dimensions")
    pixels = read_exact(stream, width * height * depth)
    return width, height, pixels


def parse_last_pam_frame(raw: bytes) -> tuple[int, int, bytes]:
    buf = io.BytesIO(raw)
    last_frame: tuple[int, int, bytes] | None = None
    while True:
        frame = read_pam_frame_from_stream(buf)
        if frame is None:
            break
        last_frame = frame
    if last_frame is None:
        raise ValueError("no decoded frame returned by ffmpeg")
    return last_frame


def compare_rgb_frames(
    first: tuple[int, int, bytes],
    last: tuple[int, int, bytes],
    max_mean_delta: float = 2.0,
) -> dict:
    w1, h1, p1 = first
    w2, h2, p2 = last
    if (w1, h1) != (w2, h2):
        raise ValueError("first and last frame dimensions differ")
    total_channels = len(p1)
    diff_sum = sum(abs(a - b) for a, b in zip(p1, p2))
    max_delta = max((abs(a - b) for a, b in zip(p1, p2)), default=0)
    mean_delta = diff_sum / total_channels if total_channels else 0.0
    duplicate = max_delta == 0 or mean_delta <= max_mean_delta
    return {
        "dimensions": [w1, h1],
        "mean_channel_delta": round(mean_delta, 4),
        "max_channel_delta": max_delta,
        "max_mean_delta_threshold": max_mean_delta,
        "identical_endpoints": max_delta == 0,
        "duplicate_endpoints": duplicate,
    }


def probe_duration(media: Path) -> float | None:
    if not shutil.which("ffprobe"):
        return None
    cmd = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(media),
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=30, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if res.returncode != 0:
        return None
    try:
        val = float(res.stdout.strip())
        return val if math.isfinite(val) and val > 0 else None
    except ValueError:
        return None


def extract_boundary_frame(media: Path, *, last: bool) -> tuple[int, int, bytes]:
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-protocol_whitelist", "file"]
    if last:
        cmd += ["-sseof", "-1"]
    cmd += ["-i", str(media), "-map", "0:v:0"]
    if not last:
        cmd += ["-frames:v", "1"]
    cmd += ["-pix_fmt", "rgb24", "-c:v", "pam", "-f", "image2pipe", "pipe:1"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdout is not None and proc.stderr is not None
    selected: tuple[int, int, bytes] | None = None
    try:
        while True:
            frame = read_pam_frame_from_stream(proc.stdout)
            if frame is None:
                break
            selected = frame
            if not last:
                break
        proc.stdout.close()
        stderr_text = proc.stderr.read().decode(errors="replace")
        rc = proc.wait(timeout=60)
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        proc.kill()
        proc.wait()
        raise ValueError(f"ffmpeg boundary decode failed: {exc}") from exc
    if rc != 0:
        raise ValueError(f"ffmpeg boundary decode failed: {stderr_text[-600:]}")
    if selected is None:
        raise ValueError("no decoded frame returned by ffmpeg")
    return selected


def _run_ffmpeg_info(media: Path, stream_map: str, filter_flag: str, filter_expr: str, label: str) -> tuple[str | None, dict | None]:
    cmd = ["ffmpeg", "-v", "info", "-nostdin", "-protocol_whitelist", "file", "-i", str(media), "-map", stream_map, filter_flag, filter_expr, "-f", "null", "-"]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=180, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, {"status": "UNAVAILABLE", "error": f"{label} timed out or failed: {exc}"}
    if result.returncode != 0:
        return None, {"status": "UNAVAILABLE", "error": result.stderr[-600:].strip()}
    return result.stderr, None


def _filter_unplanned_intervals(media: Path, intervals: list[dict], allowed_holds: list[tuple[float, float]]) -> list[dict]:
    media_duration = probe_duration(media) if any(iv["end"] is None for iv in intervals) else None
    if media_duration is not None:
        for iv in intervals:
            if iv["end"] is None and iv["start"] is not None:
                iv["end"] = round(media_duration, 6)
                iv["duration"] = round(media_duration - iv["start"], 6)
    return [iv for iv in intervals if not is_allowed_hold(iv, allowed_holds, media_duration=media_duration)]


def run_freezes(media: Path, noise: str, min_duration: float, allowed_holds: list[tuple[float, float]]) -> dict:
    stderr, err = _run_ffmpeg_info(media, "0:v:0", "-vf", f"freezedetect=n={noise}:d={min_duration}", "freezedetect")
    if err is not None:
        return err
    intervals = parse_freezedetect(stderr or "")
    unplanned = _filter_unplanned_intervals(media, intervals, allowed_holds)
    return {
        "status": "FAIL" if unplanned else "PASS",
        "noise": noise,
        "min_duration": min_duration,
        "detected_freezes": intervals,
        "unplanned_freezes": unplanned,
    }


def run_audio_peak(
    media: Path,
    max_true_peak: float,
    *,
    fail_on_silent: bool = False,
    min_lufs: float | None = None,
    max_lufs: float | None = None,
    max_lra: float | None = None,
) -> dict:
    stderr, err = _run_ffmpeg_info(media, "0:a:0", "-af", "ebur128=peak=true", "ebur128")
    if err is not None:
        return err
    metrics = parse_ebur128(stderr or "")
    failures: list[str] = []
    if metrics["silent_track"]:
        if fail_on_silent:
            failures.append("silent track")
        if min_lufs is not None or max_lufs is not None:
            failures.append("integrated loudness unavailable on silent track")
        payload = {"status": "FAIL" if failures else "PASS", "max_true_peak_dbtp": max_true_peak, **metrics}
        if failures:
            payload["failures"] = failures
        return payload
    peak = metrics["true_peak_dbtp"]
    if peak is None:
        return {"status": "UNAVAILABLE", "error": "could not parse ebur128 true peak from ffmpeg output", **metrics}
    if peak > max_true_peak:
        failures.append(f"true_peak_dbtp {peak} exceeds {max_true_peak}")
    lufs, lra = metrics["integrated_lufs"], metrics["lra_lu"]
    if min_lufs is not None and (lufs is None or lufs < min_lufs):
        failures.append(f"integrated_lufs {lufs} below {min_lufs}")
    if max_lufs is not None and (lufs is None or lufs > max_lufs):
        failures.append(f"integrated_lufs {lufs} exceeds {max_lufs}")
    if max_lra is not None and (lra is None or lra > max_lra):
        failures.append(f"lra_lu {lra} exceeds {max_lra}")
    payload = {"status": "FAIL" if failures else "PASS", "max_true_peak_dbtp": max_true_peak, **metrics}
    if failures:
        payload["failures"] = failures
    return payload


def run_silence_check(media: Path, silence_db: float, min_sec: float, allowed_holds: list[tuple[float, float]]) -> dict:
    stderr, err = _run_ffmpeg_info(media, "0:a:0", "-af", f"silencedetect=n={silence_db}dB:d={min_sec}", "silencedetect")
    if err is not None:
        return err
    intervals = parse_silencedetect(stderr or "")
    unplanned = _filter_unplanned_intervals(media, intervals, allowed_holds)
    return {
        "status": "FAIL" if unplanned else "PASS",
        "noise_db": silence_db,
        "min_duration": min_sec,
        "detected_silences": intervals,
        "unplanned_silences": unplanned,
    }


def run_loop_seam(media: Path, max_mean_delta: float = 2.0) -> dict:
    try:
        first = extract_boundary_frame(media, last=False)
        last = extract_boundary_frame(media, last=True)
        stats = compare_rgb_frames(first, last, max_mean_delta=max_mean_delta)
    except ValueError as exc:
        return {"status": "UNAVAILABLE", "error": str(exc)}
    if stats["identical_endpoints"]:
        reason = "last frame identically duplicates frame 0 (frame-N loop stutter)"
    elif stats["duplicate_endpoints"]:
        reason = (
            f"last frame near-duplicates frame 0 within lossy tolerance "
            f"(mean_channel_delta={stats['mean_channel_delta']} <= {max_mean_delta})"
        )
    else:
        reason = "endpoints distinct; review motion continuity visually"
    return {
        "status": "FAIL" if stats["duplicate_endpoints"] else "PASS",
        "reason": reason,
        **stats,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("media", type=Path, help="Local encoded video file")
    parser.add_argument("--noise", default="-60dB", help="freezedetect noise floor (default -60dB)")
    parser.add_argument("--min-freeze", type=float, default=0.5, help="minimum freeze seconds (default 0.5)")
    parser.add_argument("--allow-hold", action="append", default=[], help="planned hold window START:END in seconds")
    parser.add_argument("--skip-freezes", action="store_true", help="skip video freeze detection")
    parser.add_argument("--check-loop-seam", action="store_true", help="check frame 0 vs last frame for duplicate-frame stutter")
    parser.add_argument("--loop-max-mean-delta", type=float, default=2.0, help="mean RGB delta threshold treating lossy endpoints as duplicate (default 2.0)")
    parser.add_argument("--check-audio-peak", action="store_true", help="measure post-encode integrated loudness and true peak via ebur128")
    parser.add_argument("--max-true-peak", type=float, default=-1.0, help="maximum allowed true peak in dBTP (default -1.0)")
    parser.add_argument("--fail-on-silent", action="store_true", help="fail when audio track is digitally silent")
    parser.add_argument("--min-lufs", type=float, default=None, help="optional minimum integrated loudness in LUFS")
    parser.add_argument("--max-lufs", type=float, default=None, help="optional maximum integrated loudness in LUFS")
    parser.add_argument("--max-lra", type=float, default=None, help="optional maximum loudness range in LU")
    parser.add_argument("--check-silence", action="store_true", help="detect unexpected silent audio spans outside --allow-hold")
    parser.add_argument("--silence-db", type=float, default=-55.0, help="silencedetect floor in dB (default -55.0)")
    parser.add_argument("--min-silence-sec", type=float, default=1.5, help="minimum silent audio stretch in seconds (default 1.5)")
    parser.add_argument("--check-cut-blinks", action="store_true", help="detect 1-2 frame transient luma dips or flashes via signalstats")
    parser.add_argument("--blink-threshold", type=float, default=20.0, help="minimum YAVG excursion beyond both neighbors to flag a blink (default 20.0)")
    parser.add_argument("--blink-max-frames", type=int, default=2, help="maximum consecutive frames treated as a transient blink (default 2)")
    args = parser.parse_args(argv)

    try:
        if not NOISE_RE.fullmatch(args.noise):
            raise ValueError(f"invalid --noise value {args.noise!r}; expected number with optional dB suffix")
        if not math.isfinite(args.min_freeze) or args.min_freeze <= 0:
            raise ValueError("--min-freeze must be a finite positive number")
        if not math.isfinite(args.loop_max_mean_delta) or args.loop_max_mean_delta < 0:
            raise ValueError("--loop-max-mean-delta must be finite and non-negative")
        if not math.isfinite(args.max_true_peak):
            raise ValueError("--max-true-peak must be finite")
        for flag, val in (("--min-lufs", args.min_lufs), ("--max-lufs", args.max_lufs), ("--max-lra", args.max_lra)):
            if val is not None and not math.isfinite(val):
                raise ValueError(f"{flag} must be finite")
        if args.min_lufs is not None and args.max_lufs is not None and args.min_lufs > args.max_lufs:
            raise ValueError("--min-lufs cannot exceed --max-lufs")
        if args.max_lra is not None and args.max_lra < 0:
            raise ValueError("--max-lra must be non-negative")
        if not math.isfinite(args.silence_db):
            raise ValueError("--silence-db must be finite")
        if not math.isfinite(args.min_silence_sec) or args.min_silence_sec <= 0:
            raise ValueError("--min-silence-sec must be positive")
        if not math.isfinite(args.blink_threshold) or args.blink_threshold <= 0:
            raise ValueError("--blink-threshold must be a finite positive number")
        if args.blink_max_frames < 1:
            raise ValueError("--blink-max-frames must be at least 1")
        allowed_holds = parse_hold_windows(args.allow_hold)
        media = args.media.resolve(strict=True)
        if not media.is_file():
            raise ValueError("media must be a local file")
        if not shutil.which("ffmpeg"):
            raise FileNotFoundError("ffmpeg is not installed")
    except (OSError, ValueError) as exc:
        print(json.dumps({"status": "UNAVAILABLE", "error": str(exc)}, indent=2))
        return 2

    checks: dict[str, dict] = {}
    if not args.skip_freezes:
        checks["freezes"] = run_freezes(media, args.noise, args.min_freeze, allowed_holds)
    if args.check_loop_seam:
        checks["loop_seam"] = run_loop_seam(media, max_mean_delta=args.loop_max_mean_delta)
    want_audio_peak = (
        args.check_audio_peak
        or args.fail_on_silent
        or args.min_lufs is not None
        or args.max_lufs is not None
        or args.max_lra is not None
    )
    if want_audio_peak:
        checks["audio_peak"] = run_audio_peak(
            media,
            args.max_true_peak,
            fail_on_silent=args.fail_on_silent,
            min_lufs=args.min_lufs,
            max_lufs=args.max_lufs,
            max_lra=args.max_lra,
        )
    if args.check_silence:
        checks["audio_silence"] = run_silence_check(media, args.silence_db, args.min_silence_sec, allowed_holds)
    if args.check_cut_blinks:
        checks["cut_blinks"] = run_cut_blinks(
            media,
            threshold=args.blink_threshold,
            max_blink_frames=args.blink_max_frames,
        )

    if not checks:
        print(json.dumps({"status": "UNAVAILABLE", "error": "no checks selected"}, indent=2))
        return 2

    statuses = {c["status"] for c in checks.values()}
    overall = "FAIL" if "FAIL" in statuses else ("UNAVAILABLE" if "UNAVAILABLE" in statuses else "PASS")
    report = {
        "status": overall,
        "scope": "automated motion, cut-blink, seam, and post-encode audio checks; does not replace human playback review",
        "media": str(media),
        "checks": checks,
    }
    print(json.dumps(report, indent=2))
    return {"PASS": 0, "FAIL": 1, "UNAVAILABLE": 2}[overall]


if __name__ == "__main__":
    raise SystemExit(main())
