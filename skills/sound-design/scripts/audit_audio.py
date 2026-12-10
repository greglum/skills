#!/usr/bin/env python3
"""Audit WAV and encoded audio files for clipping, DC offset, edge pops, loudness, silence, and cue timing."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
import wave

SUMMARY_I_RE = re.compile(r"^\s*I:\s*(-?[0-9]+(?:\.[0-9]+)?|-inf)\s*LUFS", re.IGNORECASE | re.MULTILINE)
SUMMARY_LRA_RE = re.compile(r"^\s*LRA:\s*(-?[0-9]+(?:\.[0-9]+)?)\s*LU", re.IGNORECASE | re.MULTILINE)
SUMMARY_PEAK_RE = re.compile(r"^\s*Peak:\s*(-?[0-9]+(?:\.[0-9]+)?|-inf)\s*dBFS", re.IGNORECASE | re.MULTILINE)
SILENCE_START_RE = re.compile(r"silence_start:\s*(-?[0-9]+(?:\.[0-9]+)?)")
SILENCE_END_RE = re.compile(r"silence_end:\s*(-?[0-9]+(?:\.[0-9]+)?)\s*\|\s*silence_duration:\s*([0-9]+(?:\.[0-9]+)?)")


def _decode_pcm_frames(raw: bytes, sampwidth: int, channels: int) -> list[list[float]]:
    frame_bytes = sampwidth * channels
    total_frames = len(raw) // frame_bytes
    per_channel: list[list[float]] = [[] for _ in range(channels)]
    scale = float(1 << (8 * sampwidth - 1)) if sampwidth > 1 else 128.0
    offset = 0
    for _ in range(total_frames):
        for ch in range(channels):
            chunk = raw[offset : offset + sampwidth]
            offset += sampwidth
            if sampwidth == 1:
                val = (chunk[0] - 128) / 128.0
            else:
                val = int.from_bytes(chunk, "little", signed=True) / scale
            per_channel[ch].append(val)
    return per_channel


def analyze_wav_stdlib(path: Path, cue_threshold_db: float = -30.0, cue_merge_ms: float = 40.0) -> dict:
    with wave.open(str(path), "rb") as wf:
        channels = wf.getnchannels()
        sampwidth = wf.getsampwidth()
        sample_rate = wf.getframerate()
        nframes = wf.getnframes()
        comptype = wf.getcomptype()
        if comptype != "NONE":
            raise ValueError(f"unsupported compressed WAV type {comptype!r}")
        if sampwidth not in (1, 2, 3, 4):
            raise ValueError(f"unsupported WAV sample width {sampwidth} bytes")

        duration_sec = round(nframes / sample_rate, 6) if sample_rate > 0 else 0.0
        if nframes == 0:
            return {
                "format": "wav",
                "channels": channels,
                "sample_rate": sample_rate,
                "sampwidth_bytes": sampwidth,
                "frame_count": 0,
                "duration_sec": 0.0,
                "sample_peak_dbfs": None,
                "rms_dbfs": None,
                "dc_offset": 0.0,
                "clipped_samples": 0,
                "start_boundary_amp": 0.0,
                "end_boundary_amp": 0.0,
                "edge_pop_risk": False,
                "silent_track": True,
                "cues": [],
            }

        hop_frames = max(1, sample_rate // 100)
        window_ms = (hop_frames / sample_rate) * 1000.0
        channel_sums = [0.0] * channels
        total_sq = 0.0
        total_samples = 0
        max_abs = 0.0
        clipped_samples = 0
        start_boundary_amp = 0.0
        end_boundary_amp = 0.0
        first_frame_seen = False

        win_sq = 0.0
        win_count = 0
        win_peak_abs = -1.0
        win_peak_frame = 0
        win_index = 0
        frame_cursor = 0
        windows: list[tuple[int, float, float, int]] = []

        chunk_frames = hop_frames * 20
        while True:
            raw = wf.readframes(chunk_frames)
            if not raw:
                break
            per_ch = _decode_pcm_frames(raw, sampwidth, channels)
            frames_read = len(per_ch[0]) if channels > 0 else 0
            for i in range(frames_read):
                frame_peak = 0.0
                frame_sq = 0.0
                for ch in range(channels):
                    s = per_ch[ch][i]
                    a = abs(s)
                    channel_sums[ch] += s
                    total_sq += s * s
                    frame_sq += s * s
                    total_samples += 1
                    if a > max_abs:
                        max_abs = a
                    if a > frame_peak:
                        frame_peak = a
                    if a >= 0.999:
                        clipped_samples += 1
                if not first_frame_seen:
                    start_boundary_amp = frame_peak
                    first_frame_seen = True
                end_boundary_amp = frame_peak

                win_sq += frame_sq
                win_count += channels
                if frame_peak > win_peak_abs:
                    win_peak_abs = frame_peak
                    win_peak_frame = frame_cursor
                frame_cursor += 1
                if frame_cursor % hop_frames == 0:
                    win_rms = math.sqrt(win_sq / max(1, win_count))
                    win_db = 20.0 * math.log10(win_rms) if win_rms > 0 else -120.0
                    windows.append((win_index, win_db, win_peak_abs, win_peak_frame))
                    win_index += 1
                    win_sq = 0.0
                    win_count = 0
                    win_peak_abs = -1.0

        if win_count > 0:
            win_rms = math.sqrt(win_sq / win_count)
            win_db = 20.0 * math.log10(win_rms) if win_rms > 0 else -120.0
            windows.append((win_index, win_db, win_peak_abs, win_peak_frame))

        dc_offset = max(abs(s / nframes) for s in channel_sums)
        rms = math.sqrt(total_sq / max(1, total_samples))
        silent = max_abs == 0.0
        sample_peak_dbfs = round(20.0 * math.log10(max_abs), 3) if max_abs > 0 else None
        rms_dbfs = round(20.0 * math.log10(rms), 3) if rms > 0 else None
        edge_pop_risk = start_boundary_amp > 0.02 or end_boundary_amp > 0.02

        cues = _extract_cues(windows, window_ms, sample_rate, cue_threshold_db, cue_merge_ms)
        return {
            "format": "wav",
            "channels": channels,
            "sample_rate": sample_rate,
            "sampwidth_bytes": sampwidth,
            "frame_count": nframes,
            "duration_sec": duration_sec,
            "sample_peak_dbfs": sample_peak_dbfs,
            "rms_dbfs": rms_dbfs,
            "dc_offset": round(dc_offset, 6),
            "clipped_samples": clipped_samples,
            "start_boundary_amp": round(start_boundary_amp, 5),
            "end_boundary_amp": round(end_boundary_amp, 5),
            "edge_pop_risk": edge_pop_risk,
            "silent_track": silent,
            "cues": cues,
        }


def _extract_cues(
    windows: list[tuple[int, float, float, int]],
    window_ms: float,
    sample_rate: int,
    threshold_db: float,
    merge_gap_ms: float,
) -> list[dict]:
    active = [w for w in windows if w[1] >= threshold_db]
    if not active:
        return []
    groups: list[list[tuple[int, float, float, int]]] = [[active[0]]]
    max_gap_windows = merge_gap_ms / max(0.1, window_ms)
    for item in active[1:]:
        prev_idx = groups[-1][-1][0]
        if (item[0] - prev_idx) - 1 <= max_gap_windows:
            groups[-1].append(item)
        else:
            groups.append([item])

    cues: list[dict] = []
    for idx, grp in enumerate(groups, start=1):
        onset_ms = round(grp[0][0] * window_ms, 2)
        end_ms = round((grp[-1][0] + 1) * window_ms, 2)
        peak_win = max(grp, key=lambda w: w[2])
        peak_ms = round((peak_win[3] / max(1, sample_rate)) * 1000.0, 2)
        peak_db = round(20.0 * math.log10(peak_win[2]), 3) if peak_win[2] > 0 else None
        cues.append(
            {
                "index": idx,
                "onset_ms": onset_ms,
                "peak_ms": peak_ms,
                "end_ms": end_ms,
                "duration_ms": round(end_ms - onset_ms, 2),
                "peak_dbfs": peak_db,
            }
        )
    return cues


def parse_ebur128_summary(stderr: str) -> dict:
    summary_idx = stderr.rfind("Summary:")
    section = stderr[summary_idx:] if summary_idx != -1 else stderr
    i_matches = SUMMARY_I_RE.findall(section)
    lra_matches = SUMMARY_LRA_RE.findall(section)
    peak_matches = SUMMARY_PEAK_RE.findall(section)

    i_raw = i_matches[-1].lower() if i_matches else None
    lra_raw = lra_matches[-1] if lra_matches else None
    peak_raw = peak_matches[-1].lower() if peak_matches else None

    integrated_lufs = None if (i_raw is None or i_raw == "-inf") else float(i_raw)
    lra_lu = float(lra_raw) if lra_raw is not None else None
    silent = peak_raw == "-inf"
    true_peak_dbtp = None if (peak_raw is None or silent) else float(peak_raw)
    return {
        "integrated_lufs": integrated_lufs,
        "lra_lu": lra_lu,
        "true_peak_dbtp": true_peak_dbtp,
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
                    "start_sec": current_start,
                    "end_sec": float(m_end.group(1)),
                    "duration_sec": float(m_end.group(2)),
                }
            )
            current_start = None
    if current_start is not None:
        intervals.append({"start_sec": current_start, "end_sec": None, "duration_sec": None})
    return intervals


def run_ffmpeg_ebur128(media: Path) -> tuple[bool, dict]:
    cmd = [
        "ffmpeg", "-v", "info", "-nostdin", "-protocol_whitelist", "file",
        "-i", str(media), "-map", "0:a:0",
        "-af", "ebur128=peak=true",
        "-f", "null", "-",
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=180, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, {"error": f"ffmpeg ebur128 failed: {exc}"}
    if res.returncode != 0:
        return False, {"error": res.stderr[-500:].strip() or "ffmpeg ebur128 exited non-zero"}
    parsed = parse_ebur128_summary(res.stderr)
    if parsed["true_peak_dbtp"] is None and not parsed["silent_track"]:
        return False, {"error": "could not parse ebur128 summary", **parsed}
    return True, parsed


def run_ffmpeg_silencedetect(media: Path, noise_db: float, min_sec: float) -> tuple[bool, dict]:
    cmd = [
        "ffmpeg", "-v", "info", "-nostdin", "-protocol_whitelist", "file",
        "-i", str(media), "-map", "0:a:0",
        "-af", f"silencedetect=n={noise_db}dB:d={min_sec}",
        "-f", "null", "-",
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=180, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, {"error": f"ffmpeg silencedetect failed: {exc}"}
    if res.returncode != 0:
        return False, {"error": res.stderr[-500:].strip() or "ffmpeg silencedetect exited non-zero"}
    return True, {"silence_intervals": parse_silencedetect(res.stderr)}


def render_sheet(media: Path, out_path: Path) -> tuple[bool, str | None]:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    filter_expr = (
        "[0:a:0]asplit=2[a1][a2];"
        "[a1]showwavespic=s=1200x260:colors=#38bdf8,format=rgb24[wave];"
        "[a2]showspectrumpic=s=1200x440:mode=combined:legend=1,scale=1200:-2,format=rgb24[spec];"
        "[wave][spec]vstack=inputs=2[v]"
    )
    cmd = [
        "ffmpeg", "-v", "error", "-nostdin", "-protocol_whitelist", "file",
        "-i", str(media),
        "-filter_complex", filter_expr,
        "-map", "[v]", "-frames:v", "1", "-y", str(out_path),
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=180, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, f"ffmpeg sheet render failed: {exc}"
    if res.returncode != 0 or not out_path.is_file() or out_path.stat().st_size == 0:
        return False, res.stderr[-500:].strip() or "sheet image was not written"
    return True, None


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("media", type=Path, help="Local WAV or encoded audio file")
    parser.add_argument("--max-true-peak", type=float, default=-1.0, help="Maximum allowed peak in dBFS/dBTP (default -1.0)")
    parser.add_argument("--min-lufs", type=float, default=None, help="Optional minimum integrated loudness in LUFS (requires ffmpeg)")
    parser.add_argument("--max-lufs", type=float, default=None, help="Optional maximum integrated loudness in LUFS (requires ffmpeg)")
    parser.add_argument("--max-lra", type=float, default=None, help="Optional maximum loudness range in LU (requires ffmpeg)")
    parser.add_argument("--max-dc-offset", type=float, default=0.02, help="Maximum normalized per-channel DC offset (default 0.02)")
    parser.add_argument("--fail-on-silent", action="store_true", help="Fail when the file is silent")
    parser.add_argument("--fail-on-edge-pop", action="store_true", help="Fail when WAV boundary frames jump above 0.02 full scale")
    parser.add_argument("--check-silence", action="store_true", help="Report silence intervals via ffmpeg silencedetect")
    parser.add_argument("--silence-db", type=float, default=-55.0, help="Silence noise floor in dB (default -55.0)")
    parser.add_argument("--min-silence-sec", type=float, default=0.5, help="Minimum silence interval seconds (default 0.5)")
    parser.add_argument("--detect-cues", action="store_true", help="Include 10ms envelope cue onset/peak/end windows for WAV input")
    parser.add_argument("--cue-threshold-db", type=float, default=-30.0, help="Envelope RMS threshold in dBFS for cue extraction (default -30.0)")
    parser.add_argument("--cue-merge-ms", type=float, default=40.0, help="Merge gap in ms between active windows in one cue (default 40.0)")
    parser.add_argument("--sheet", type=Path, default=None, help="Write combined waveform + spectrogram PNG via ffmpeg")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        for flag, val in (
            ("--max-true-peak", args.max_true_peak),
            ("--max-dc-offset", args.max_dc_offset),
            ("--silence-db", args.silence_db),
            ("--min-silence-sec", args.min_silence_sec),
            ("--cue-threshold-db", args.cue_threshold_db),
            ("--cue-merge-ms", args.cue_merge_ms),
        ):
            if not math.isfinite(val):
                raise ValueError(f"{flag} must be finite")
        if args.max_dc_offset < 0:
            raise ValueError("--max-dc-offset must be non-negative")
        if args.min_silence_sec <= 0:
            raise ValueError("--min-silence-sec must be positive")
        if args.cue_merge_ms < 0:
            raise ValueError("--cue-merge-ms must be non-negative")
        if args.min_lufs is not None and args.max_lufs is not None and args.min_lufs > args.max_lufs:
            raise ValueError("--min-lufs cannot exceed --max-lufs")
        media = args.media.resolve(strict=True)
        if not media.is_file():
            raise ValueError("media must be a local file")
    except (OSError, ValueError) as exc:
        print(json.dumps({"status": "UNAVAILABLE", "error": str(exc)}, indent=2))
        return 2

    is_wav = media.suffix.lower() == ".wav"
    needs_ffmpeg = (
        not is_wav
        or args.min_lufs is not None
        or args.max_lufs is not None
        or args.max_lra is not None
        or args.check_silence
        or args.sheet is not None
    )
    has_ffmpeg = shutil.which("ffmpeg") is not None

    if needs_ffmpeg and not has_ffmpeg:
        print(
            json.dumps(
                {
                    "status": "UNAVAILABLE",
                    "error": "ffmpeg is required for compressed input, loudness/silence analysis, or sheet rendering",
                    "media": str(media),
                },
                indent=2,
            )
        )
        return 2

    report: dict = {"media": str(media), "failures": []}
    failures: list[str] = report["failures"]

    if is_wav:
        try:
            wav_metrics = analyze_wav_stdlib(media, args.cue_threshold_db, args.cue_merge_ms)
        except (wave.Error, EOFError, ValueError) as exc:
            print(json.dumps({"status": "UNAVAILABLE", "error": f"WAV parse failed: {exc}", "media": str(media)}, indent=2))
            return 2
        if not args.detect_cues:
            wav_metrics.pop("cues", None)
        report["wav"] = wav_metrics
        if wav_metrics["dc_offset"] > args.max_dc_offset:
            failures.append(f"dc_offset {wav_metrics['dc_offset']} exceeds {args.max_dc_offset}")
        if args.fail_on_edge_pop and wav_metrics["edge_pop_risk"]:
            failures.append(
                f"edge_pop_risk: boundary amplitudes start={wav_metrics['start_boundary_amp']} end={wav_metrics['end_boundary_amp']}"
            )
        peak_val = wav_metrics["sample_peak_dbfs"]
        if peak_val is not None and peak_val > args.max_true_peak:
            failures.append(f"sample_peak_dbfs {peak_val} exceeds {args.max_true_peak}")
        if args.fail_on_silent and wav_metrics["silent_track"]:
            failures.append("silent track")

    if not is_wav or args.min_lufs is not None or args.max_lufs is not None or args.max_lra is not None:
        ok, lufs_data = run_ffmpeg_ebur128(media)
        if not ok:
            print(json.dumps({"status": "UNAVAILABLE", **lufs_data, "media": str(media)}, indent=2))
            return 2
        report["ebur128"] = lufs_data
        tp = lufs_data["true_peak_dbtp"]
        lufs = lufs_data["integrated_lufs"]
        lra = lufs_data["lra_lu"]
        if lufs_data["silent_track"]:
            if args.fail_on_silent:
                failures.append("silent track")
        else:
            if tp is not None and tp > args.max_true_peak:
                failures.append(f"true_peak_dbtp {tp} exceeds {args.max_true_peak}")
            if args.min_lufs is not None and (lufs is None or lufs < args.min_lufs):
                failures.append(f"integrated_lufs {lufs} below {args.min_lufs}")
            if args.max_lufs is not None and (lufs is None or lufs > args.max_lufs):
                failures.append(f"integrated_lufs {lufs} exceeds {args.max_lufs}")
            if args.max_lra is not None and (lra is None or lra > args.max_lra):
                failures.append(f"lra_lu {lra} exceeds {args.max_lra}")

    if args.check_silence:
        ok, silence_data = run_ffmpeg_silencedetect(media, args.silence_db, args.min_silence_sec)
        if not ok:
            print(json.dumps({"status": "UNAVAILABLE", **silence_data, "media": str(media)}, indent=2))
            return 2
        report["silencedetect"] = silence_data

    if args.sheet is not None:
        ok, err = render_sheet(media, args.sheet)
        if not ok:
            print(json.dumps({"status": "UNAVAILABLE", "error": err, "media": str(media)}, indent=2))
            return 2
        report["sheet"] = str(args.sheet.resolve())

    status = "FAIL" if failures else "PASS"
    report["status"] = status
    print(json.dumps(report, indent=2))
    return 1 if status == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
