#!/usr/bin/env python3
"""Mix voice, ducked music, and peak-aligned Foley cues with two-pass EBU R128 mastering."""

from __future__ import annotations

import argparse
from array import array
import hashlib
import json
import math
import os
from pathlib import Path
import select
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import wave

SCRIPT_DIR = str(Path(__file__).resolve().parent)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from check_motion import parse_ebur128

SAMPLE_RATE = 48000
CHANNELS = 2
MIN_DURATION_MS = 400.0
MAX_DURATION_MS = 1_800_000.0
MAX_MANIFEST_BYTES = 1024 * 1024
MAX_MEDIA_BYTES = 256 * 1024 * 1024
MAX_TOTAL_DECODED_SAMPLES = SAMPLE_RATE * CHANNELS * 1800 * 3
BLOCK_FRAMES = 480
DECODE_TIMEOUT_SEC = 120.0


class MixError(Exception):
    """Structured error carrying an explicit machine reason code."""

    def __init__(self, reason_code: str, message: str) -> None:
        super().__init__(message)
        self.reason_code = reason_code
        self.message = message


def _is_real_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def _open_regular_bytes(path: Path, label: str, max_bytes: int = MAX_MEDIA_BYTES) -> bytes:
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    fd = -1
    try:
        fd = os.open(path, flags)
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise MixError("UNSAFE_INPUT", f"{label} must be a regular file, not a FIFO, symlink, or directory")
        if st.st_size > max_bytes:
            raise MixError("INPUT_TOO_LARGE", f"{label} exceeds maximum size of {max_bytes} bytes")
        chunks: list[bytes] = []
        remaining = max_bytes + 1
        while remaining > 0:
            chunk = os.read(fd, min(65536, remaining))
            if not chunk:
                break
            chunks.append(chunk)
            remaining -= len(chunk)
        raw = b"".join(chunks)
        if len(raw) > max_bytes:
            raise MixError("INPUT_TOO_LARGE", f"{label} exceeds maximum size of {max_bytes} bytes")
        return raw
    except MixError:
        raise
    except FileNotFoundError as exc:
        raise MixError("STEM_NOT_FOUND", f"{label} does not exist: {path}") from exc
    except OSError as exc:
        raise MixError("UNSAFE_INPUT", f"cannot open {label} safely: {exc}") from exc
    finally:
        if fd >= 0:
            os.close(fd)


def _snapshot_file(src_path: Path, snap_dir: Path, name: str, label: str) -> tuple[Path, str]:
    raw = _open_regular_bytes(src_path, label)
    digest = hashlib.sha256(raw).hexdigest()
    snap_path = snap_dir / name
    snap_path.write_bytes(raw)
    return snap_path, digest


def _resolve_rel(base_dir: Path, raw_rel: object, label: str) -> Path:
    if not isinstance(raw_rel, str) or not raw_rel.strip():
        raise MixError("INVALID_SCHEMA", f"{label} path must be a non-empty string")
    candidate = Path(raw_rel)
    return candidate if candidate.is_absolute() else (base_dir / candidate)


def _parse_stem_spec(raw: object, base_dir: Path, label: str, duration_ms: float) -> dict | None:
    if raw is None:
        return None
    if isinstance(raw, str):
        path = _resolve_rel(base_dir, raw, label)
        return {"path": path, "offset_ms": 0.0, "gain_db": 0.0}
    if not isinstance(raw, dict):
        raise MixError("INVALID_SCHEMA", f"{label} must be a path string or stem object")
    allowed = {"path", "offset_ms", "gain_db"}
    extra = set(raw.keys()) - allowed
    if extra or "path" not in raw:
        raise MixError("INVALID_SCHEMA", f"{label} has invalid fields (unexpected={sorted(extra)})")
    offset_ms = raw.get("offset_ms", 0.0)
    gain_db = raw.get("gain_db", 0.0)
    if not _is_real_number(offset_ms) or float(offset_ms) < 0.0 or float(offset_ms) >= duration_ms:
        raise MixError("INVALID_PLACEMENT", f"{label}.offset_ms must be finite in [0, duration_ms)")
    if not _is_real_number(gain_db) or not (-60.0 <= float(gain_db) <= 12.0):
        raise MixError("INVALID_GAIN", f"{label}.gain_db must be finite in [-60, 12]")
    return {
        "path": _resolve_rel(base_dir, raw["path"], label),
        "offset_ms": float(offset_ms),
        "gain_db": float(gain_db),
    }


def _validate_timeline(raw: bytes, manifest_dir: Path) -> dict:
    try:
        data = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise MixError("INVALID_JSON", f"invalid timeline manifest JSON: {exc}") from exc

    if not isinstance(data, dict):
        raise MixError("INVALID_SCHEMA", "timeline root must be a JSON object")
    allowed_root = {"schema", "duration_ms", "voice", "music", "kit", "events"}
    extra_root = set(data.keys()) - allowed_root
    if extra_root:
        raise MixError("INVALID_SCHEMA", f"unexpected timeline keys: {sorted(extra_root)}")
    if type(data.get("schema")) is not int or data["schema"] != 1:
        raise MixError("INVALID_SCHEMA", "timeline schema must be integer 1")
    duration_ms = data.get("duration_ms")
    if not _is_real_number(duration_ms) or not (MIN_DURATION_MS <= float(duration_ms) <= MAX_DURATION_MS):
        raise MixError("INVALID_DURATION", "duration_ms must be finite in [400, 1800000]")
    dur = float(duration_ms)

    voice = _parse_stem_spec(data.get("voice"), manifest_dir, "voice", dur)
    music = _parse_stem_spec(data.get("music"), manifest_dir, "music", dur)
    raw_kit = data.get("kit")
    kit_path = _resolve_rel(manifest_dir, raw_kit, "kit") if raw_kit is not None else None

    raw_events = data.get("events", [])
    if not isinstance(raw_events, list):
        raise MixError("INVALID_SCHEMA", "events must be a list")
    if raw_events and kit_path is None:
        raise MixError("MISSING_KIT", "timeline declares events without a kit lock path")

    events: list[dict] = []
    allowed_ev = {"cue", "at_ms", "gain_db"}
    for idx, ev in enumerate(raw_events):
        if not isinstance(ev, dict):
            raise MixError("INVALID_SCHEMA", f"events[{idx}] must be an object")
        extra_ev = set(ev.keys()) - allowed_ev
        if extra_ev or "cue" not in ev or "at_ms" not in ev:
            raise MixError("INVALID_SCHEMA", f"events[{idx}] must include cue and at_ms only")
        cue_id = ev["cue"]
        if not isinstance(cue_id, str) or not cue_id.strip():
            raise MixError("INVALID_SCHEMA", f"events[{idx}].cue must be a non-empty string")
        at_ms = ev["at_ms"]
        if not _is_real_number(at_ms) or float(at_ms) < 0.0:
            raise MixError("NEGATIVE_PLACEMENT", f"events[{idx}].at_ms must be finite >= 0")
        gain_db = ev.get("gain_db", 0.0)
        if not _is_real_number(gain_db) or not (-60.0 <= float(gain_db) <= 12.0):
            raise MixError("INVALID_GAIN", f"events[{idx}].gain_db must be finite in [-60, 12]")
        events.append({"cue": cue_id, "at_ms": float(at_ms), "gain_db": float(gain_db)})

    return {
        "duration_ms": dur,
        "voice": voice,
        "music": music,
        "kit_path": kit_path,
        "events": events,
    }


def _load_kit_lock(kit_path: Path, snap_dir: Path) -> tuple[dict[str, dict], Path]:
    raw = _open_regular_bytes(kit_path, "kit", MAX_MANIFEST_BYTES)
    try:
        doc = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise MixError("INVALID_KIT_LOCK", f"invalid kit.lock.json: {exc}") from exc
    if not isinstance(doc, dict) or doc.get("schema") != 1 or not isinstance(doc.get("cues"), list):
        raise MixError("INVALID_KIT_LOCK", "kit.lock.json must define schema=1 and cues[]")

    cues_map: dict[str, dict] = {}
    for entry in doc["cues"]:
        if not isinstance(entry, dict) or not isinstance(entry.get("id"), str):
            raise MixError("INVALID_KIT_LOCK", "kit.lock.json cue entry missing id")
        cid = entry["id"]
        if cid in cues_map:
            raise MixError("INVALID_KIT_LOCK", f"duplicate cue {cid!r} in kit.lock.json")
        if not isinstance(entry.get("file"), str) or not isinstance(entry.get("sha256"), str):
            raise MixError("INVALID_KIT_LOCK", f"kit cue {cid!r} missing file or sha256")
        if not _is_real_number(entry.get("peak_ms")) or not _is_real_number(entry.get("duration_ms")):
            raise MixError("INVALID_KIT_LOCK", f"kit cue {cid!r} missing numeric peak_ms or duration_ms")
        cues_map[cid] = entry
    return cues_map, snap_dir


def _decode_stereo_f32(
    snap_path: Path,
    max_frames: int,
    *,
    allow_truncate: bool = True,
    remaining_samples: int = MAX_TOTAL_DECODED_SAMPLES,
) -> array:
    if max_frames <= 0:
        return array("f")
    if remaining_samples < CHANNELS:
        raise MixError("INPUT_TOO_LARGE", "decoded sample budget exceeded")

    decode_frames = max_frames + BLOCK_FRAMES
    budget_bytes = remaining_samples * 4
    stream_cap_frames = decode_frames + (SAMPLE_RATE if allow_truncate else 0)
    stream_cap_bytes = stream_cap_frames * CHANNELS * 4
    hard_cap_bytes = min(budget_bytes, stream_cap_bytes)
    cmd = [
        "ffmpeg", "-v", "error", "-nostdin", "-protocol_whitelist", "file",
        "-i", str(snap_path),
        "-t", f"{decode_frames / SAMPLE_RATE:.6f}",
        "-ar", str(SAMPLE_RATE), "-ac", str(CHANNELS),
        "-f", "f32le", "pipe:1",
    ]
    chunks: list[bytes] = []
    total_bytes = 0
    err_text = ""
    deadline = time.monotonic() + DECODE_TIMEOUT_SEC
    try:
        with tempfile.TemporaryFile() as err_file:
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=err_file, bufsize=0)
            assert proc.stdout is not None
            has_fd = hasattr(proc.stdout, "fileno")
            try:
                while True:
                    if has_fd:
                        remaining = deadline - time.monotonic()
                        if remaining <= 0.0:
                            proc.kill()
                            proc.wait(timeout=10)
                            raise MixError("FFMPEG_FAILED", "ffmpeg decode timed out")
                        ready, _, _ = select.select([proc.stdout], [], [], remaining)
                        if not ready:
                            proc.kill()
                            proc.wait(timeout=10)
                            raise MixError("FFMPEG_FAILED", "ffmpeg decode timed out")
                    chunk = proc.stdout.read(65536)
                    if not chunk:
                        break
                    total_bytes += len(chunk)
                    if total_bytes > hard_cap_bytes:
                        proc.kill()
                        proc.wait(timeout=10)
                        if total_bytes > budget_bytes:
                            raise MixError("INPUT_TOO_LARGE", "decoded audio exceeds decoded sample budget")
                        if not allow_truncate:
                            raise MixError("OVERRUN_PLACEMENT", "cue stream exceeds timeline duration")
                        raise MixError("INPUT_TOO_LARGE", "decoded audio stream exceeded timeline frame limit")
                    chunks.append(chunk)
            finally:
                proc.stdout.close()
            rc = proc.wait(timeout=max(1.0, deadline - time.monotonic()))
            err_file.seek(0)
            err_text = err_file.read().decode("utf-8", errors="replace")[-400:].strip()
    except MixError:
        raise
    except subprocess.TimeoutExpired as exc:
        if proc.poll() is None:
            proc.kill()
            proc.wait(timeout=10)
        raise MixError("FFMPEG_FAILED", "ffmpeg decode timed out") from exc
    except OSError as exc:
        raise MixError("FFMPEG_FAILED", f"ffmpeg decode failed: {exc}") from exc
    if rc != 0:
        raise MixError("FFMPEG_FAILED", f"ffmpeg decode exited {rc}: {err_text}")

    raw = b"".join(chunks)
    usable = len(raw) - (len(raw) % (CHANNELS * 4))
    buf = array("f")
    buf.frombytes(raw[:usable])
    if sys.byteorder != "little":
        buf.byteswap()
    decoded_frames = len(buf) // CHANNELS
    if decoded_frames > max_frames:
        if not allow_truncate:
            raise MixError("OVERRUN_PLACEMENT", "cue stream exceeds timeline duration")
        del buf[max_frames * CHANNELS :]
    if len(buf) > remaining_samples:
        raise MixError("INPUT_TOO_LARGE", "decoded audio exceeds decoded sample budget")
    return buf


def mix_timeline_samples(
    total_frames: int,
    *,
    voice_samples: array | None = None,
    voice_offset_frames: int = 0,
    voice_gain: float = 1.0,
    music_samples: array | None = None,
    music_offset_frames: int = 0,
    music_gain: float = 1.0,
    placed_cues: list[dict] | None = None,
    duck_db: float = -10.0,
) -> tuple[array, dict]:
    """Mix stereo voice, voice-ducked music, and peak-aligned SFX cues into an interleaved float buffer."""
    out = array("f", [0.0]) * (total_frames * CHANNELS)
    voice_buf = array("f", [0.0]) * (total_frames * CHANNELS)
    has_voice = voice_samples is not None and len(voice_samples) >= CHANNELS

    if has_voice:
        v_frames = min(len(voice_samples) // CHANNELS, max(0, total_frames - voice_offset_frames))
        for i in range(v_frames):
            si = i * 2
            di = (voice_offset_frames + i) * 2
            vl = voice_samples[si] * voice_gain
            vr = voice_samples[si + 1] * voice_gain
            voice_buf[di] = vl
            voice_buf[di + 1] = vr
            out[di] += vl
            out[di + 1] += vr

    duck_target = 10.0 ** (duck_db / 20.0)
    attack_alpha = 1.0 - math.exp(-0.010 / 0.015)
    release_alpha = 1.0 - math.exp(-0.010 / 0.080)
    voice_active_blocks = 0
    min_music_gain = 1.0

    if music_samples is not None and len(music_samples) >= CHANNELS:
        m_frames = min(len(music_samples) // CHANNELS, max(0, total_frames - music_offset_frames))
        num_blocks = math.ceil(total_frames / BLOCK_FRAMES)
        block_gains = [1.0] * (num_blocks + 1)
        cur_gain = 1.0
        for b in range(num_blocks):
            f0 = b * BLOCK_FRAMES
            f1 = min(total_frames, f0 + BLOCK_FRAMES)
            sq = 0.0
            cnt = 0
            if has_voice:
                for fi in range(f0, f1):
                    di = fi * 2
                    vl = voice_buf[di]
                    vr = voice_buf[di + 1]
                    sq += vl * vl + vr * vr
                    cnt += 2
            rms = math.sqrt(sq / max(1, cnt)) if cnt else 0.0
            active = rms >= 0.01
            if active:
                voice_active_blocks += 1
            desired = duck_target if active else 1.0
            alpha = attack_alpha if desired < cur_gain else release_alpha
            cur_gain += (desired - cur_gain) * alpha
            block_gains[b + 1] = cur_gain

        for i in range(m_frames):
            frame_idx = music_offset_frames + i
            b = frame_idx // BLOCK_FRAMES
            frac = (frame_idx - b * BLOCK_FRAMES) / BLOCK_FRAMES
            g = block_gains[b] + (block_gains[b + 1] - block_gains[b]) * frac
            if g < min_music_gain:
                min_music_gain = g
            si = i * 2
            di = frame_idx * 2
            out[di] += music_samples[si] * music_gain * g
            out[di + 1] += music_samples[si + 1] * music_gain * g

    placed_summary: list[dict] = []
    for item in placed_cues or []:
        c_samples = item["samples"]
        c_gain = item["gain"]
        start_f = item["start_frame"]
        c_frames = len(c_samples) // CHANNELS
        for i in range(c_frames):
            di = (start_f + i) * 2
            si = i * 2
            out[di] += c_samples[si] * c_gain
            out[di + 1] += c_samples[si + 1] * c_gain
        placed_summary.append({
            "cue": item["cue"],
            "at_ms": item["at_ms"],
            "start_ms": item["start_ms"],
            "peak_ms": item["peak_ms"],
        })

    max_abs = max((abs(v) for v in out), default=0.0)
    return out, {
        "max_abs": round(max_abs, 6),
        "silent_premix": max_abs == 0.0,
        "ducking": {
            "duck_db": duck_db,
            "min_music_gain": round(min_music_gain, 4),
            "voice_active_ms": voice_active_blocks * 10,
        },
        "placed_events": placed_summary,
    }


def _write_stereo_wav_f32_to_pcm24(path: Path, stereo_samples: array) -> None:
    max_abs = max((abs(v) for v in stereo_samples), default=0.0)
    scale = 0.98 / max_abs if max_abs > 0.98 else 1.0
    buf = bytearray(len(stereo_samples) * 3)
    pos = 0
    for val in stereo_samples:
        s = max(-1.0, min(1.0, val * scale))
        ival = max(-8388607, min(8388607, int(round(s * 8388607.0))))
        if ival < 0:
            ival += 16777216
        buf[pos] = ival & 0xFF
        buf[pos + 1] = (ival >> 8) & 0xFF
        buf[pos + 2] = (ival >> 16) & 0xFF
        pos += 3
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(3)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(bytes(buf))


def _parse_loudnorm_json(stderr: str) -> dict:
    last_brace = stderr.rfind("}")
    if last_brace == -1:
        raise MixError("MALFORMED_LOUDNORM", "loudnorm JSON output missing closing brace")
    first_brace = stderr.rfind("{", 0, last_brace)
    if first_brace == -1:
        raise MixError("MALFORMED_LOUDNORM", "loudnorm JSON output missing opening brace")
    pos = first_brace
    while True:
        arr_start = stderr.rfind("[", 0, pos)
        if arr_start == -1:
            break
        arr_end = stderr.find("]", last_brace + 1)
        while arr_end != -1:
            try:
                enclosing = json.loads(stderr[arr_start : arr_end + 1])
            except json.JSONDecodeError:
                enclosing = None
            if isinstance(enclosing, list):
                raise MixError("MALFORMED_LOUDNORM", "loudnorm JSON output must be an object, not an array")
            arr_end = stderr.find("]", arr_end + 1)
        pos = arr_start
    try:
        parsed = json.loads(stderr[first_brace : last_brace + 1])
    except json.JSONDecodeError as exc:
        raise MixError("MALFORMED_LOUDNORM", f"invalid loudnorm JSON: {exc}") from exc

    if not isinstance(parsed, dict):
        raise MixError("MALFORMED_LOUDNORM", "loudnorm JSON output must be an object")

    required = ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset")
    result: dict[str, object] = {}
    for key in required:
        if key not in parsed:
            raise MixError("MALFORMED_LOUDNORM", f"loudnorm JSON missing required field {key!r}")
        raw_val = parsed[key]
        if isinstance(raw_val, bool):
            raise MixError("MALFORMED_LOUDNORM", f"loudnorm field {key!r} cannot be boolean")
        try:
            val = float(raw_val)
        except (TypeError, ValueError) as exc:
            raise MixError("MALFORMED_LOUDNORM", f"loudnorm field {key!r} is not numeric") from exc
        if not math.isfinite(val):
            raise MixError("MALFORMED_LOUDNORM", f"loudnorm field {key!r} is nonfinite")
        result[key] = val
    result["normalization_type"] = str(parsed.get("normalization_type", "unknown"))
    return result


def _run_two_pass_loudnorm(
    pre_wav: Path,
    staged_wav: Path,
    target_lufs: float,
    true_peak: float,
    lra: float,
) -> tuple[dict, str]:
    pass1_filter = f"loudnorm=I={target_lufs}:TP={true_peak}:LRA={lra}:print_format=json"
    cmd1 = [
        "ffmpeg", "-v", "info", "-nostdin", "-protocol_whitelist", "file",
        "-i", str(pre_wav), "-af", pass1_filter, "-f", "null", "-",
    ]
    try:
        res1 = subprocess.run(cmd1, capture_output=True, text=True, timeout=180, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise MixError("FFMPEG_FAILED", f"loudnorm pass 1 failed: {exc}") from exc
    if res1.returncode != 0:
        raise MixError("FFMPEG_FAILED", f"loudnorm pass 1 exited {res1.returncode}")

    measured = _parse_loudnorm_json(res1.stderr)
    pass2_filter = (
        f"loudnorm=I={target_lufs}:TP={true_peak}:LRA={lra}:"
        f"measured_I={measured['input_i']}:measured_TP={measured['input_tp']}:"
        f"measured_LRA={measured['input_lra']}:measured_thresh={measured['input_thresh']}:"
        f"offset={measured['target_offset']}:linear=true:print_format=json"
    )
    cmd2 = [
        "ffmpeg", "-v", "info", "-nostdin", "-protocol_whitelist", "file",
        "-i", str(pre_wav), "-af", pass2_filter,
        "-ar", str(SAMPLE_RATE), "-ac", str(CHANNELS), "-c:a", "pcm_s24le",
        "-y", str(staged_wav),
    ]
    try:
        res2 = subprocess.run(cmd2, capture_output=True, text=True, timeout=180, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise MixError("FFMPEG_FAILED", f"loudnorm pass 2 failed: {exc}") from exc
    if res2.returncode != 0:
        raise MixError("FFMPEG_FAILED", f"loudnorm pass 2 exited {res2.returncode}")

    pass2_info = _parse_loudnorm_json(res2.stderr)
    norm_type = pass2_info.get("normalization_type")
    if norm_type not in ("linear", "dynamic"):
        raise MixError("MALFORMED_LOUDNORM", f"unexpected loudnorm pass 2 normalization_type {norm_type!r}")
    return measured, str(norm_type)


def _remeasure_master(staged_wav: Path) -> dict:
    cmd = [
        "ffmpeg", "-v", "info", "-nostdin", "-protocol_whitelist", "file",
        "-i", str(staged_wav), "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-",
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=180, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise MixError("FFMPEG_FAILED", f"ebur128 remeasure failed: {exc}") from exc
    if res.returncode != 0:
        raise MixError("FFMPEG_FAILED", f"ebur128 remeasure exited {res.returncode}")
    metrics = parse_ebur128(res.stderr)
    if not metrics["silent_track"] and (
        metrics["true_peak_dbtp"] is None
        or metrics["integrated_lufs"] is None
        or metrics["lra_lu"] is None
    ):
        raise MixError("UNAVAILABLE_METRICS", "incomplete ebur128 summary on mastered audio")
    return metrics


def _publish_staged_file(staged_wav: Path, out_path: Path, force: bool) -> None:
    staged_wav.chmod(0o600)
    if force:
        os.replace(staged_wav, out_path)
        return
    try:
        os.link(staged_wav, out_path)
    except FileExistsError as exc:
        raise MixError("OUTPUT_EXISTS", f"output path already exists: {out_path}") from exc
    except OSError:
        try:
            fd = os.open(out_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError as exc:
            raise MixError("OUTPUT_EXISTS", f"output path already exists: {out_path}") from exc
        with os.fdopen(fd, "wb") as dst:
            dst.write(staged_wav.read_bytes())


def _emit(payload: dict, exit_code: int) -> int:
    print(json.dumps(payload))
    return exit_code


def _error_payload(reason_code: str, message: str) -> dict:
    return {
        "schema": 1,
        "status": "ERROR",
        "error": message,
        "reason_code": reason_code,
        "artifacts": [],
        "metrics": {},
        "findings": [{"severity": "error", "code": reason_code, "message": message}],
    }


def run_cli(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("timeline", type=Path, help="Input timeline JSON manifest (schema: 1)")
    parser.add_argument("--out", required=True, type=Path, help="Output stereo 48 kHz PCM24 WAV path")
    parser.add_argument("--target-lufs", type=float, default=-16.0)
    parser.add_argument("--true-peak", type=float, default=-1.5)
    parser.add_argument("--lra", type=float, default=11.0)
    parser.add_argument("--duck-db", type=float, default=-10.0)
    parser.add_argument("--force", action="store_true", help="Atomically replace existing --out after acceptance")
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        code = int(exc.code) if isinstance(exc.code, int) else 2
        if code == 0:
            return 0
        return _emit(_error_payload("INVALID_ARGUMENTS", "invalid CLI arguments"), 2)

    try:
        if not _is_real_number(args.target_lufs) or not (-30.0 <= args.target_lufs <= -5.0):
            raise MixError("INVALID_ARGUMENTS", "--target-lufs must be finite in [-30, -5]")
        if not _is_real_number(args.true_peak) or not (-9.0 <= args.true_peak <= 0.0):
            raise MixError("INVALID_ARGUMENTS", "--true-peak must be finite in [-9, 0]")
        if not _is_real_number(args.lra) or not (1.0 <= args.lra <= 20.0):
            raise MixError("INVALID_ARGUMENTS", "--lra must be finite in [1, 20]")
        if not _is_real_number(args.duck_db) or not (-12.0 <= args.duck_db <= -9.0):
            raise MixError("INVALID_ARGUMENTS", "--duck-db must be finite in [-12, -9]")

        if os.path.lexists(args.out) and not args.force:
            raise MixError("OUTPUT_EXISTS", f"output path already exists without --force: {args.out}")
        out_parent = args.out.parent
        if not out_parent.exists() or not out_parent.is_dir():
            raise MixError("INVALID_OUTPUT_PARENT", f"output parent directory does not exist: {out_parent}")
        if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
            raise MixError("UNAVAILABLE", "ffmpeg and ffprobe are required on PATH")

        raw_timeline = _open_regular_bytes(args.timeline, "timeline", MAX_MANIFEST_BYTES)
        spec = _validate_timeline(raw_timeline, args.timeline.parent)

        with tempfile.TemporaryDirectory(prefix=".mix-timeline-", dir=out_parent) as tmp_str:
            stage_dir = Path(tmp_str)
            snap_dir = stage_dir / "inputs"
            snap_dir.mkdir()

            total_frames = max(1, int(round(spec["duration_ms"] * SAMPLE_RATE / 1000.0)))
            remaining_samples = MAX_TOTAL_DECODED_SAMPLES

            voice_samples = None
            voice_offset_frames = 0
            voice_gain = 1.0
            if spec["voice"] is not None:
                v_snap, _ = _snapshot_file(spec["voice"]["path"], snap_dir, "voice" + (spec["voice"]["path"].suffix or ".wav"), "voice")
                voice_offset_frames = int(round(spec["voice"]["offset_ms"] * SAMPLE_RATE / 1000.0))
                voice_needed = max(0, total_frames - voice_offset_frames)
                voice_samples = _decode_stereo_f32(
                    v_snap,
                    voice_needed,
                    allow_truncate=True,
                    remaining_samples=remaining_samples,
                )
                remaining_samples -= len(voice_samples)
                voice_gain = 10.0 ** (spec["voice"]["gain_db"] / 20.0)

            music_samples = None
            music_offset_frames = 0
            music_gain = 1.0
            if spec["music"] is not None:
                m_snap, _ = _snapshot_file(spec["music"]["path"], snap_dir, "music" + (spec["music"]["path"].suffix or ".wav"), "music")
                music_offset_frames = int(round(spec["music"]["offset_ms"] * SAMPLE_RATE / 1000.0))
                music_needed = max(0, total_frames - music_offset_frames)
                music_samples = _decode_stereo_f32(
                    m_snap,
                    music_needed,
                    allow_truncate=True,
                    remaining_samples=remaining_samples,
                )
                remaining_samples -= len(music_samples)
                music_gain = 10.0 ** (spec["music"]["gain_db"] / 20.0)

            placed_cues: list[dict] = []
            if spec["events"]:
                cues_map, _ = _load_kit_lock(spec["kit_path"], snap_dir)
                kit_dir = spec["kit_path"].parent
                decoded_cues: dict[str, tuple[dict, array]] = {}
                for ev in spec["events"]:
                    cid = ev["cue"]
                    if cid not in cues_map:
                        raise MixError("UNKNOWN_CUE", f"cue {cid!r} not found in kit.lock.json")
                    if cid not in decoded_cues:
                        entry = cues_map[cid]
                        c_snap, actual_sha = _snapshot_file(kit_dir / entry["file"], snap_dir, f"cue_{len(decoded_cues)}.wav", f"cue {cid}")
                        if actual_sha != entry["sha256"]:
                            raise MixError("KIT_HASH_MISMATCH", f"sha256 mismatch for kit cue {cid!r}")
                        c_samples = _decode_stereo_f32(
                            c_snap,
                            total_frames,
                            allow_truncate=False,
                            remaining_samples=remaining_samples,
                        )
                        remaining_samples -= len(c_samples)
                        decoded_cues[cid] = (entry, c_samples)

                    entry, c_samples = decoded_cues[cid]
                    peak_ms = float(entry["peak_ms"])
                    cue_dur_ms = (len(c_samples) // CHANNELS) * 1000.0 / SAMPLE_RATE
                    start_ms = ev["at_ms"] - peak_ms
                    if start_ms < -1e-6:
                        raise MixError("NEGATIVE_PLACEMENT", f"cue {cid!r} at {ev['at_ms']}ms starts before 0ms (peak_ms={peak_ms})")
                    if start_ms + cue_dur_ms > spec["duration_ms"] + 0.5:
                        raise MixError("OVERRUN_PLACEMENT", f"cue {cid!r} overruns timeline duration {spec['duration_ms']}ms")
                    start_frame = max(0, int(round(start_ms * SAMPLE_RATE / 1000.0)))
                    if start_frame + (len(c_samples) // CHANNELS) > total_frames:
                        raise MixError("OVERRUN_PLACEMENT", f"cue {cid!r} frames exceed timeline buffer")
                    placed_cues.append({
                        "cue": cid,
                        "at_ms": ev["at_ms"],
                        "start_ms": round(start_ms, 2),
                        "peak_ms": peak_ms,
                        "start_frame": start_frame,
                        "gain": 10.0 ** (ev["gain_db"] / 20.0),
                        "samples": c_samples,
                    })

            mixed_samples, mix_metrics = mix_timeline_samples(
                total_frames,
                voice_samples=voice_samples,
                voice_offset_frames=voice_offset_frames,
                voice_gain=voice_gain,
                music_samples=music_samples,
                music_offset_frames=music_offset_frames,
                music_gain=music_gain,
                placed_cues=placed_cues,
                duck_db=args.duck_db,
            )

            if mix_metrics["silent_premix"]:
                return _emit(
                    {
                        "schema": 1,
                        "status": "FAIL",
                        "artifacts": [],
                        "metrics": {**mix_metrics, "normalization_type": "none"},
                        "findings": [{"severity": "error", "code": "SILENT_MASTER", "message": "silent master"}],
                    },
                    1,
                )

            pre_wav = stage_dir / "pre_master.wav"
            staged_wav = stage_dir / "staged_master.wav"
            _write_stereo_wav_f32_to_pcm24(pre_wav, mixed_samples)
            pass1_info, norm_type = _run_two_pass_loudnorm(pre_wav, staged_wav, args.target_lufs, args.true_peak, args.lra)
            master_ebur = _remeasure_master(staged_wav)

            findings: list[dict] = []
            if master_ebur["silent_track"]:
                findings.append({"severity": "error", "code": "SILENT_MASTER", "message": "silent master"})
            else:
                tp = master_ebur["true_peak_dbtp"]
                lufs = master_ebur["integrated_lufs"]
                lra = master_ebur["lra_lu"]
                if tp is None or tp > args.true_peak:
                    findings.append({"severity": "error", "code": "TRUE_PEAK_EXCEEDED", "message": f"true_peak_dbtp {tp} exceeds {args.true_peak}"})
                if lra is None or lra > args.lra:
                    findings.append({"severity": "error", "code": "LRA_EXCEEDED", "message": f"lra_lu {lra} exceeds {args.lra}"})
                if lufs is None or abs(lufs - args.target_lufs) > 0.5:
                    findings.append({"severity": "error", "code": "LUFS_OUT_OF_RANGE", "message": f"integrated_lufs {lufs} outside {args.target_lufs} +/- 0.5"})

            metrics = {
                **mix_metrics,
                "normalization_type": norm_type,
                "measured_pass1": pass1_info,
                "master_ebur128": master_ebur,
            }
            if findings:
                return _emit({"schema": 1, "status": "FAIL", "artifacts": [], "metrics": metrics, "findings": findings}, 1)

            _publish_staged_file(staged_wav, args.out, args.force)
            return _emit(
                {
                    "schema": 1,
                    "status": "PASS",
                    "artifacts": [str(args.out.resolve())],
                    "metrics": metrics,
                    "findings": [],
                },
                0,
            )
    except MixError as exc:
        print(exc.message, file=sys.stderr)
        return _emit(_error_payload(exc.reason_code, exc.message), 2)
    except Exception as exc:
        msg = f"unexpected mix failure: {exc}"
        print(msg, file=sys.stderr)
        return _emit(_error_payload("INTERNAL_ERROR", msg), 2)


if __name__ == "__main__":
    raise SystemExit(run_cli())
