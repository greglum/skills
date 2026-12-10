#!/usr/bin/env python3
"""Music audio quality assurance for WAV and FLAC masters, stems, loudness, silence, and loop seams."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import wave

SUMMARY_I_RE = re.compile(r"^\s*I:\s*(-?[0-9]+(?:\.[0-9]+)?|-inf)\s*LUFS", re.IGNORECASE | re.MULTILINE)
SUMMARY_LRA_RE = re.compile(r"^\s*LRA:\s*(-?[0-9]+(?:\.[0-9]+)?)\s*LU", re.IGNORECASE | re.MULTILINE)
SUMMARY_PEAK_RE = re.compile(r"^\s*Peak:\s*(-?[0-9]+(?:\.[0-9]+)?|-inf)\s*dBFS", re.IGNORECASE | re.MULTILINE)
SILENCE_START_RE = re.compile(r"silence_start:\s*(-?[0-9]+(?:\.[0-9]+)?)")
SILENCE_END_RE = re.compile(r"silence_end:\s*(-?[0-9]+(?:\.[0-9]+)?)\s*\|\s*silence_duration:\s*([0-9]+(?:\.[0-9]+)?)")


def ensure_not_symlink(path: Path, stop_at: Path | None = None) -> None:
    """Reject symlinks on path itself and on any segment beneath stop_at."""
    if path.is_symlink():
        raise ValueError(f"symbolic link refused: {path}")
    if stop_at is None:
        return
    base = stop_at.resolve()
    cur = path
    while True:
        if cur.is_symlink():
            raise ValueError(f"symbolic link refused: {cur}")
        if cur == stop_at or cur == base or cur.parent == cur:
            break
        cur = cur.parent


def _decode_frames(raw: bytes, sampwidth: int, channels: int) -> list[list[float]]:
    frame_bytes = sampwidth * channels
    total = len(raw) // frame_bytes
    per_ch: list[list[float]] = [[] for _ in range(channels)]
    scale = float(1 << (8 * sampwidth - 1)) if sampwidth > 1 else 128.0
    pos = 0
    for _ in range(total):
        for ch in range(channels):
            chunk = raw[pos : pos + sampwidth]
            pos += sampwidth
            val = (chunk[0] - 128) / 128.0 if sampwidth == 1 else int.from_bytes(chunk, "little", signed=True) / scale
            per_ch[ch].append(val)
    return per_ch


def inspect_wav_pcm(path: Path, check_loop_seam: bool = False) -> dict:
    """Measure PCM sample stats, clipping, DC offset, boundary jumps, and optional wrap continuity."""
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
        duration_s = round(nframes / sample_rate, 6) if sample_rate > 0 else 0.0
        if nframes == 0:
            return {
                "channels": channels,
                "sample_rate": sample_rate,
                "sampwidth_bytes": sampwidth,
                "frame_count": 0,
                "duration_s": 0.0,
                "sample_peak_dbfs": None,
                "rms_dbfs": None,
                "dc_offset": 0.0,
                "clipped_samples": 0,
                "start_boundary_amp": 0.0,
                "end_boundary_amp": 0.0,
                "edge_pop_risk": False,
                "silent_track": True,
            }

        channel_sums = [0.0] * channels
        total_sq = 0.0
        total_samples = 0
        max_abs = 0.0
        clipped = 0
        head_tail_window = 64
        head_frames: list[list[float]] = [[] for _ in range(channels)]
        tail_frames: list[list[float]] = [[] for _ in range(channels)]
        interior_deltas: list[float] = []
        prev_sample = [0.0] * channels
        sample_index = 0

        while True:
            raw = wf.readframes(4096)
            if not raw:
                break
            per_ch = _decode_frames(raw, sampwidth, channels)
            count = len(per_ch[0]) if channels else 0
            for i in range(count):
                for ch in range(channels):
                    s = per_ch[ch][i]
                    a = abs(s)
                    channel_sums[ch] += s
                    total_sq += s * s
                    total_samples += 1
                    if a > max_abs:
                        max_abs = a
                    if a >= 0.999:
                        clipped += 1
                    if len(head_frames[ch]) < head_tail_window:
                        head_frames[ch].append(s)
                    tail_frames[ch].append(s)
                    if len(tail_frames[ch]) > head_tail_window:
                        tail_frames[ch].pop(0)
                    if check_loop_seam and sample_index > 0 and (sample_index % 17 == 0):
                        interior_deltas.append(abs(s - prev_sample[ch]))
                    prev_sample[ch] = s
                sample_index += 1

    dc_offset = max(abs(s / nframes) for s in channel_sums)
    rms = math.sqrt(total_sq / max(1, total_samples))
    start_amp = max((abs(head_frames[ch][0]) for ch in range(channels) if head_frames[ch]), default=0.0)
    end_amp = max((abs(tail_frames[ch][-1]) for ch in range(channels) if tail_frames[ch]), default=0.0)
    result = {
        "channels": channels,
        "sample_rate": sample_rate,
        "sampwidth_bytes": sampwidth,
        "frame_count": nframes,
        "duration_s": duration_s,
        "sample_peak_dbfs": round(20.0 * math.log10(max_abs), 3) if max_abs > 0 else None,
        "rms_dbfs": round(20.0 * math.log10(rms), 3) if rms > 0 else None,
        "dc_offset": round(dc_offset, 6),
        "clipped_samples": clipped,
        "start_boundary_amp": round(start_amp, 5),
        "end_boundary_amp": round(end_amp, 5),
        "edge_pop_risk": start_amp > 0.02 or end_amp > 0.02,
        "silent_track": max_abs == 0.0,
    }
    if check_loop_seam and channels > 0 and head_frames[0] and tail_frames[0]:
        wrap_delta = max(abs(head_frames[ch][0] - tail_frames[ch][-1]) for ch in range(channels))
        med_step = statistics.median(interior_deltas) if interior_deltas else 0.0
        seam_threshold = max(0.03, med_step * 12.0)
        result["loop_seam_delta"] = round(wrap_delta, 6)
        result["loop_interior_median_step"] = round(med_step, 6)
        result["loop_seam_ok"] = wrap_delta <= seam_threshold
    return result


def run_ffprobe_info(media: Path) -> tuple[bool, dict]:
    """Read stream metadata and embedded format tags via ffprobe."""
    cmd = [
        "ffprobe", "-v", "error", "-protocol_whitelist", "file",
        "-select_streams", "a:0",
        "-show_entries", "stream=codec_name,sample_rate,channels,bits_per_raw_sample,duration:format=format_name,duration:format_tags",
        "-of", "json", str(media),
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, {"error": f"ffprobe failed: {exc}"}
    if res.returncode != 0:
        return False, {"error": res.stderr[-400:].strip() or "ffprobe failed"}
    try:
        data = json.loads(res.stdout)
    except json.JSONDecodeError as exc:
        return False, {"error": f"invalid ffprobe JSON: {exc}"}
    streams = data.get("streams") or []
    fmt = data.get("format") or {}
    stream = streams[0] if streams else {}
    dur_raw = stream.get("duration") or fmt.get("duration")
    return True, {
        "codec_name": stream.get("codec_name"),
        "sample_rate": int(stream["sample_rate"]) if stream.get("sample_rate") else None,
        "channels": int(stream["channels"]) if stream.get("channels") is not None else None,
        "bits_per_raw_sample": int(stream["bits_per_raw_sample"]) if stream.get("bits_per_raw_sample") else None,
        "duration_s": round(float(dur_raw), 6) if dur_raw is not None else None,
        "tags": fmt.get("tags") or {},
    }


def run_ebur128(media: Path) -> tuple[bool, dict]:
    """Measure integrated LUFS, LRA, and true peak using ffmpeg ebur128."""
    cmd = [
        "ffmpeg", "-v", "info", "-nostdin", "-protocol_whitelist", "file",
        "-i", str(media), "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-",
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=180, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, {"error": f"ffmpeg ebur128 failed: {exc}"}
    if res.returncode != 0:
        return False, {"error": res.stderr[-400:].strip() or "ffmpeg ebur128 failed"}
    section = res.stderr[res.stderr.rfind("Summary:") :]
    i_m = SUMMARY_I_RE.findall(section)
    lra_m = SUMMARY_LRA_RE.findall(section)
    pk_m = SUMMARY_PEAK_RE.findall(section)
    i_raw = i_m[-1].lower() if i_m else None
    pk_raw = pk_m[-1].lower() if pk_m else None
    silent = pk_raw == "-inf"
    parsed = {
        "integrated_lufs": None if (i_raw is None or i_raw == "-inf") else float(i_raw),
        "lra_lu": float(lra_m[-1]) if lra_m else None,
        "true_peak_dbtp": None if (pk_raw is None or silent) else float(pk_raw),
        "silent_track": silent,
    }
    if parsed["true_peak_dbtp"] is None and not silent:
        return False, {"error": "could not parse ebur128 summary", **parsed}
    return True, parsed


def run_silencedetect(media: Path, noise_db: float, min_sec: float) -> tuple[bool, dict]:
    """Detect low-level or blank gaps inside an audio track."""
    cmd = [
        "ffmpeg", "-v", "info", "-nostdin", "-protocol_whitelist", "file",
        "-i", str(media), "-map", "0:a:0",
        "-af", f"silencedetect=n={noise_db}dB:d={min_sec}", "-f", "null", "-",
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=180, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, {"error": f"ffmpeg silencedetect failed: {exc}"}
    if res.returncode != 0:
        return False, {"error": res.stderr[-400:].strip() or "ffmpeg silencedetect failed"}
    intervals: list[dict] = []
    start: float | None = None
    for line in res.stderr.splitlines():
        m_s = SILENCE_START_RE.search(line)
        if m_s:
            start = float(m_s.group(1))
            continue
        m_e = SILENCE_END_RE.search(line)
        if m_e:
            intervals.append({"start_s": start, "end_s": float(m_e.group(1)), "duration_s": float(m_e.group(2))})
            start = None
    if start is not None:
        intervals.append({"start_s": start, "end_s": None, "duration_s": None})
    return True, {"silence_intervals": intervals}


def render_spectrogram_sheet(media: Path, out_path: Path) -> tuple[bool, str | None]:
    """Render combined waveform and spectrogram PNG for visual QA inspection."""
    ensure_not_symlink(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = out_path.with_name(f".{out_path.stem}.tmp{out_path.suffix}")
    if tmp_path.exists():
        tmp_path.unlink()
    filter_expr = (
        "[0:a:0]asplit=2[a1][a2];"
        "[a1]showwavespic=s=1200x260:colors=#0f766e,format=rgb24[wave];"
        "[a2]showspectrumpic=s=1200x440:mode=combined:legend=1:color=viridis,scale=1200:-2,format=rgb24[spec];"
        "[wave][spec]vstack=inputs=2[v]"
    )
    cmd = [
        "ffmpeg", "-v", "error", "-nostdin", "-protocol_whitelist", "file",
        "-i", str(media), "-filter_complex", filter_expr, "-map", "[v]", "-frames:v", "1", "-y", str(tmp_path),
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=180, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, f"sheet render failed: {exc}"
    if res.returncode != 0 or not tmp_path.is_file() or tmp_path.stat().st_size == 0:
        if tmp_path.exists():
            tmp_path.unlink()
        return False, res.stderr[-400:].strip() or "sheet image not written"
    tmp_path.replace(out_path)
    return True, None


def _analyze_encoded_pcm(media: Path, check_loop_seam: bool) -> dict | None:
    if shutil.which("ffmpeg") is None:
        return None
    with tempfile.TemporaryDirectory() as tmp:
        decoded = Path(tmp) / "decoded.wav"
        cmd = [
            "ffmpeg", "-v", "error", "-nostdin", "-protocol_whitelist", "file",
            "-i", str(media), "-map", "0:a:0", "-c:a", "pcm_s24le", "-y", str(decoded),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=180, check=False)
        if res.returncode != 0 or not decoded.is_file():
            return None
        return inspect_wav_pcm(decoded, check_loop_seam=check_loop_seam)


def audit_media(
    media: Path,
    *,
    max_true_peak: float = -1.0,
    min_lufs: float | None = None,
    max_lufs: float | None = None,
    max_lra: float | None = None,
    max_dc_offset: float = 0.02,
    fail_on_silent: bool = False,
    fail_on_edge_pop: bool = False,
    check_silence: bool = False,
    silence_db: float = -55.0,
    min_silence_sec: float = 0.5,
    check_loop_seam: bool = False,
    sheet: Path | None = None,
) -> tuple[int, dict]:
    """Run PCM, EBU R128 loudness, loop-seam, silence, and spectrogram QA checks."""
    try:
        ensure_not_symlink(media)
        resolved = media.resolve(strict=True)
        if not resolved.is_file():
            raise ValueError("media must be a regular file")
        for flag, val in (
            ("--max-true-peak", max_true_peak),
            ("--max-dc-offset", max_dc_offset),
            ("--silence-db", silence_db),
            ("--min-silence-sec", min_silence_sec),
        ):
            if not math.isfinite(val):
                raise ValueError(f"{flag} must be finite")
        if max_dc_offset < 0 or min_silence_sec <= 0:
            raise ValueError("dc offset must be >= 0 and min silence > 0")
        if min_lufs is not None and max_lufs is not None and min_lufs > max_lufs:
            raise ValueError("--min-lufs cannot exceed --max-lufs")
    except (OSError, ValueError) as exc:
        return 2, {"status": "UNAVAILABLE", "error": str(exc)}

    is_wav = resolved.suffix.lower() == ".wav"
    has_ffmpeg = shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None
    needs_ffmpeg = (
        not is_wav
        or min_lufs is not None
        or max_lufs is not None
        or max_lra is not None
        or check_silence
        or sheet is not None
    )
    if needs_ffmpeg and not has_ffmpeg:
        return 2, {
            "status": "UNAVAILABLE",
            "error": "ffmpeg and ffprobe are required for non-WAV input, loudness/silence checks, or sheets",
            "media": str(resolved),
        }

    report: dict = {"media": str(resolved), "failures": []}
    failures: list[str] = report["failures"]
    pcm_stats: dict | None = None

    if is_wav:
        try:
            pcm_stats = inspect_wav_pcm(resolved, check_loop_seam=check_loop_seam)
        except (wave.Error, EOFError, ValueError) as exc:
            return 2, {"status": "UNAVAILABLE", "error": f"WAV parse failed: {exc}", "media": str(resolved)}
    elif has_ffmpeg:
        pcm_stats = _analyze_encoded_pcm(resolved, check_loop_seam=check_loop_seam)

    if pcm_stats is not None:
        report["pcm"] = pcm_stats
        if pcm_stats["dc_offset"] > max_dc_offset:
            failures.append(f"dc_offset {pcm_stats['dc_offset']} exceeds {max_dc_offset}")
        if pcm_stats["clipped_samples"] > 0:
            failures.append(f"clipped_samples {pcm_stats['clipped_samples']} must be 0")
        if fail_on_edge_pop and pcm_stats["edge_pop_risk"]:
            failures.append(f"edge_pop_risk start={pcm_stats['start_boundary_amp']} end={pcm_stats['end_boundary_amp']}")
        if check_loop_seam and pcm_stats.get("loop_seam_ok") is False:
            failures.append(f"loop_seam_discontinuity delta={pcm_stats.get('loop_seam_delta')}")
        pk = pcm_stats["sample_peak_dbfs"]
        if is_wav and pk is not None and pk > max_true_peak:
            failures.append(f"sample_peak_dbfs {pk} exceeds {max_true_peak}")
        if fail_on_silent and pcm_stats["silent_track"]:
            failures.append("silent track")

    if has_ffmpeg and (not is_wav or min_lufs is not None or max_lufs is not None or max_lra is not None):
        ok_probe, probe_data = run_ffprobe_info(resolved)
        if not ok_probe:
            return 2, {"status": "UNAVAILABLE", **probe_data, "media": str(resolved)}
        report["stream"] = probe_data
        ok_lufs, lufs_data = run_ebur128(resolved)
        if not ok_lufs:
            return 2, {"status": "UNAVAILABLE", **lufs_data, "media": str(resolved)}
        report["ebur128"] = lufs_data
        if lufs_data["silent_track"]:
            if fail_on_silent and "silent track" not in failures:
                failures.append("silent track")
        else:
            tp = lufs_data["true_peak_dbtp"]
            lufs = lufs_data["integrated_lufs"]
            lra = lufs_data["lra_lu"]
            if tp is not None and tp > max_true_peak:
                failures.append(f"true_peak_dbtp {tp} exceeds {max_true_peak}")
            if min_lufs is not None and (lufs is None or lufs < min_lufs):
                failures.append(f"integrated_lufs {lufs} below {min_lufs}")
            if max_lufs is not None and (lufs is None or lufs > max_lufs):
                failures.append(f"integrated_lufs {lufs} exceeds {max_lufs}")
            if max_lra is not None and (lra is None or lra > max_lra):
                failures.append(f"lra_lu {lra} exceeds {max_lra}")

    if check_silence:
        ok_sil, sil_data = run_silencedetect(resolved, silence_db, min_silence_sec)
        if not ok_sil:
            return 2, {"status": "UNAVAILABLE", **sil_data, "media": str(resolved)}
        report["silencedetect"] = sil_data

    if sheet is not None:
        try:
            ok_sh, sh_err = render_spectrogram_sheet(resolved, sheet)
        except ValueError as exc:
            return 2, {"status": "UNAVAILABLE", "error": str(exc), "media": str(resolved)}
        if not ok_sh:
            return 2, {"status": "UNAVAILABLE", "error": sh_err, "media": str(resolved)}
        report["sheet"] = str(sheet.resolve())

    status = "FAIL" if failures else "PASS"
    report["status"] = status
    return (1 if failures else 0), report


def build_parser() -> argparse.ArgumentParser:
    """Create CLI parser for standalone music QA checks."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("media", type=Path, help="Local WAV, FLAC, M4A, or MP3 audio file")
    parser.add_argument("--max-true-peak", type=float, default=-1.0)
    parser.add_argument("--min-lufs", type=float, default=None)
    parser.add_argument("--max-lufs", type=float, default=None)
    parser.add_argument("--max-lra", type=float, default=None)
    parser.add_argument("--max-dc-offset", type=float, default=0.02)
    parser.add_argument("--fail-on-silent", action="store_true")
    parser.add_argument("--fail-on-edge-pop", action="store_true")
    parser.add_argument("--check-silence", action="store_true")
    parser.add_argument("--silence-db", type=float, default=-55.0)
    parser.add_argument("--min-silence-sec", type=float, default=0.5)
    parser.add_argument("--check-loop-seam", action="store_true")
    parser.add_argument("--sheet", type=Path, default=None)
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run standalone audio QA check and print JSON summary."""
    args = build_parser().parse_args(argv)
    code, report = audit_media(
        args.media,
        max_true_peak=args.max_true_peak,
        min_lufs=args.min_lufs,
        max_lufs=args.max_lufs,
        max_lra=args.max_lra,
        max_dc_offset=args.max_dc_offset,
        fail_on_silent=args.fail_on_silent,
        fail_on_edge_pop=args.fail_on_edge_pop,
        check_silence=args.check_silence,
        silence_db=args.silence_db,
        min_silence_sec=args.min_silence_sec,
        check_loop_seam=args.check_loop_seam,
        sheet=args.sheet,
    )
    print(json.dumps(report, indent=2))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
