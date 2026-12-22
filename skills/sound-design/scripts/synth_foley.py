#!/usr/bin/env python3
"""Synthesize deterministic mono 48 kHz PCM16 Foley WAV kits and kit.lock.json."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import random
import re
import shutil
import stat
import struct
import sys
import tempfile
import wave

SCRIPT_DIR = str(Path(__file__).resolve().parent)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import audit_audio

SAMPLE_RATE = 48000
CHANNELS = 1
MAX_CUES = 64
MAX_TOTAL_SAMPLES = SAMPLE_RATE * 120
MAX_INPUT_BYTES = 1024 * 1024
SUPPORTED_KINDS = ("tap", "click", "confirm", "whoosh", "impact", "room_tone")
SAFE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")


class FoleyError(Exception):
    """Structured error carrying an explicit machine reason code."""

    def __init__(self, reason_code: str, message: str) -> None:
        super().__init__(message)
        self.reason_code = reason_code
        self.message = message


def _open_regular_bytes(path: Path, label: str, max_bytes: int = MAX_INPUT_BYTES) -> bytes:
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    fd = -1
    try:
        fd = os.open(path, flags)
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise FoleyError("UNSAFE_INPUT", f"{label} must be a regular file, not a FIFO, symlink, or directory")
        if st.st_size > max_bytes:
            raise FoleyError("INPUT_TOO_LARGE", f"{label} exceeds maximum size of {max_bytes} bytes")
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
            raise FoleyError("INPUT_TOO_LARGE", f"{label} exceeds maximum size of {max_bytes} bytes")
        return raw
    except FoleyError:
        raise
    except FileNotFoundError as exc:
        raise FoleyError("INPUT_NOT_FOUND", f"{label} does not exist: {path}") from exc
    except OSError as exc:
        raise FoleyError("UNSAFE_INPUT", f"cannot open {label} safely: {exc}") from exc
    finally:
        if fd >= 0:
            os.close(fd)


def _is_real_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def _validate_manifest(raw: bytes) -> list[dict]:
    try:
        data = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise FoleyError("INVALID_JSON", f"invalid kit manifest JSON: {exc}") from exc

    if not isinstance(data, dict):
        raise FoleyError("INVALID_SCHEMA", "kit manifest root must be a JSON object")
    expected_root = {"schema", "cues"}
    if set(data.keys()) != expected_root:
        extra = sorted(set(data.keys()) - expected_root)
        missing = sorted(expected_root - set(data.keys()))
        raise FoleyError("INVALID_SCHEMA", f"kit manifest keys mismatch (missing={missing}, extra={extra})")
    if type(data["schema"]) is not int or data["schema"] != 1:
        raise FoleyError("INVALID_SCHEMA", "kit manifest schema must be integer 1")

    cues = data["cues"]
    if not isinstance(cues, list) or not (1 <= len(cues) <= MAX_CUES):
        raise FoleyError("INVALID_SCHEMA", f"cues must be a list of 1 to {MAX_CUES} cue objects")

    validated: list[dict] = []
    seen_ids: set[str] = set()
    seen_ids_lower: set[str] = set()
    total_samples = 0
    expected_cue = {"id", "kind", "duration_ms", "gain_db"}

    for idx, entry in enumerate(cues):
        if not isinstance(entry, dict) or set(entry.keys()) != expected_cue:
            raise FoleyError("INVALID_SCHEMA", f"cues[{idx}] must contain exact keys {sorted(expected_cue)}")
        cue_id = entry["id"]
        if not isinstance(cue_id, str) or cue_id in (".", "..") or not SAFE_ID_RE.fullmatch(cue_id):
            raise FoleyError("UNSAFE_CUE_ID", f"cues[{idx}].id {cue_id!r} is not a safe identifier")
        cue_lower = cue_id.lower()
        if cue_id in seen_ids or cue_lower in seen_ids_lower:
            raise FoleyError("DUPLICATE_CUE_ID", f"duplicate cue id {cue_id!r} (case-insensitive collision)")
        seen_ids.add(cue_id)
        seen_ids_lower.add(cue_lower)

        kind = entry["kind"]
        if not isinstance(kind, str) or kind not in SUPPORTED_KINDS:
            raise FoleyError("UNKNOWN_CUE_KIND", f"cues[{idx}].kind {kind!r} is unsupported")

        dur = entry["duration_ms"]
        if not _is_real_number(dur) or not (20.0 <= float(dur) <= 15000.0):
            raise FoleyError("INVALID_DURATION", f"cues[{idx}].duration_ms must be finite in [20, 15000]")

        gain = entry["gain_db"]
        if not _is_real_number(gain) or not (-60.0 <= float(gain) <= -1.0):
            raise FoleyError("INVALID_GAIN", f"cues[{idx}].gain_db must be finite in [-60.0, -1.0]")

        frame_count = max(1, int(round(float(dur) * SAMPLE_RATE / 1000.0)))
        total_samples += frame_count
        if total_samples > MAX_TOTAL_SAMPLES:
            raise FoleyError("SAMPLE_BUDGET_EXCEEDED", "total cue samples exceed 120 seconds at 48 kHz")

        validated.append({
            "id": cue_id,
            "kind": kind,
            "duration_ms": float(dur),
            "gain_db": float(gain),
            "frame_count": frame_count,
        })

    return validated


def _biquad_coeffs(kind: str, cutoff_hz: float, q: float = 0.707) -> tuple[float, float, float, float, float]:
    freq = max(20.0, min(cutoff_hz, SAMPLE_RATE * 0.45))
    w0 = 2.0 * math.pi * freq / SAMPLE_RATE
    cos_w = math.cos(w0)
    sin_w = math.sin(w0)
    alpha = sin_w / (2.0 * max(0.1, q))
    if kind == "lowpass":
        b0 = (1.0 - cos_w) * 0.5
        b1 = 1.0 - cos_w
        b2 = (1.0 - cos_w) * 0.5
    elif kind == "highpass":
        b0 = (1.0 + cos_w) * 0.5
        b1 = -(1.0 + cos_w)
        b2 = (1.0 + cos_w) * 0.5
    else:
        b0 = alpha
        b1 = 0.0
        b2 = -alpha
    a0 = 1.0 + alpha
    return b0 / a0, b1 / a0, b2 / a0, (-2.0 * cos_w) / a0, (1.0 - alpha) / a0


def _apply_biquad(samples: list[float], kind: str, cutoff_hz: float, q: float = 0.707) -> list[float]:
    b0, b1, b2, a1, a2 = _biquad_coeffs(kind, cutoff_hz, q)
    x1 = x2 = y1 = y2 = 0.0
    out: list[float] = []
    for x0 in samples:
        y0 = b0 * x0 + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
        x2, x1 = x1, x0
        y2, y1 = y1, y0
        out.append(y0)
    return out


def _synth_samples(kind: str, frame_count: int, seed: int, cue_id: str, gain_db: float) -> list[float]:
    seed_digest = hashlib.sha256(f"{seed}:{cue_id}:{kind}".encode("utf-8")).digest()
    rng = random.Random(int.from_bytes(seed_digest[:8], "little"))
    jitter = 1.0 + (rng.random() - 0.5) * 0.04
    raw: list[float] = [0.0] * frame_count
    dur_s = frame_count / SAMPLE_RATE

    if kind == "tap":
        phase = 0.0
        noise = [rng.uniform(-1.0, 1.0) for _ in range(frame_count)]
        hp_noise = _apply_biquad(noise, "highpass", 1100.0, 0.8)
        for i in range(frame_count):
            t = i / SAMPLE_RATE
            f_inst = (145.0 + 260.0 * math.exp(-t * 95.0)) * jitter
            phase += 2.0 * math.pi * f_inst / SAMPLE_RATE
            body = math.sin(phase) * math.exp(-t * 48.0)
            wood = math.sin(2.0 * math.pi * 640.0 * jitter * t) * math.exp(-t * 80.0) * 0.45
            burst = hp_noise[i] * math.exp(-t * 220.0) * 0.35
            raw[i] = body + wood + burst
    elif kind == "click":
        noise = [rng.uniform(-1.0, 1.0) for _ in range(frame_count)]
        bp_noise = _apply_biquad(noise, "bandpass", 2600.0 * jitter, 1.6)
        for i in range(frame_count):
            t = i / SAMPLE_RATE
            tone = (
                0.6 * math.sin(2.0 * math.pi * 1750.0 * jitter * t)
                + 0.4 * math.sin(2.0 * math.pi * 3200.0 * jitter * t)
            ) * math.exp(-t * 145.0)
            raw[i] = tone + bp_noise[i] * math.exp(-t * 180.0) * 0.75
    elif kind == "confirm":
        f1 = 523.25 * jitter
        f2 = 783.99 * jitter
        f3 = 1046.50 * jitter
        for i in range(frame_count):
            t = i / SAMPLE_RATE
            decay = math.exp(-t * max(6.0, 4.2 / max(0.05, dur_s)))
            s1 = math.sin(2.0 * math.pi * f1 * t) * 0.55
            s2 = math.sin(2.0 * math.pi * f2 * t) * 0.32 * min(1.0, t / 0.015)
            s3 = math.sin(2.0 * math.pi * f3 * t) * 0.15 * math.exp(-t * 14.0)
            raw[i] = (s1 + s2 + s3) * decay
    elif kind == "whoosh":
        noise = [rng.uniform(-1.0, 1.0) for _ in range(frame_count)]
        low_band = _apply_biquad(noise, "bandpass", 420.0 * jitter, 1.4)
        high_band = _apply_biquad(noise, "bandpass", 1750.0 * jitter, 1.3)
        for i in range(frame_count):
            u = i / max(1, frame_count - 1)
            bell = math.sin(math.pi * u) ** 1.65
            sweep = math.sin(math.pi * u)
            raw[i] = ((1.0 - 0.65 * sweep) * low_band[i] + (0.2 + 0.8 * sweep) * high_band[i]) * bell
    elif kind == "impact":
        phase = 0.0
        noise = [rng.uniform(-1.0, 1.0) for _ in range(frame_count)]
        lp_noise = _apply_biquad(noise, "lowpass", 2800.0, 0.8)
        for i in range(frame_count):
            t = i / SAMPLE_RATE
            f_inst = (44.0 + 135.0 * math.exp(-t * 24.0)) * jitter
            phase += 2.0 * math.pi * f_inst / SAMPLE_RATE
            sub = math.sin(phase) * math.exp(-t * max(5.5, 2.8 / max(0.05, dur_s)))
            snap = lp_noise[i] * math.exp(-t * 110.0) * 0.45
            raw[i] = math.tanh((sub + snap) * 1.35)
    else:
        noise = [rng.uniform(-1.0, 1.0) for _ in range(frame_count)]
        warm = _apply_biquad(noise, "lowpass", 480.0 * jitter, 0.65)
        raw = _apply_biquad(warm, "highpass", 65.0, 0.707)

    mean_val = sum(raw) / frame_count
    centered = [x - mean_val for x in raw]

    ramp_ms = 10.0 if kind == "room_tone" else 5.0
    ramp_n = max(int(0.003 * SAMPLE_RATE), min(int(0.010 * SAMPLE_RATE), int(round(ramp_ms * SAMPLE_RATE / 1000.0))))
    ramp_n = min(ramp_n, frame_count // 3)
    if ramp_n > 1:
        for i in range(ramp_n):
            fade = 0.5 * (1.0 - math.cos(math.pi * i / ramp_n))
            centered[i] *= fade
            centered[frame_count - 1 - i] *= fade

    centered[0] = 0.0
    centered[-1] = 0.0

    peak = max(abs(x) for x in centered)
    if peak <= 1e-12:
        raise FoleyError("SYNTHESIS_ERROR", f"cue {cue_id!r} produced zero energy")
    target_amp = min(10.0 ** (-1.0 / 20.0), 10.0 ** (gain_db / 20.0))
    scale = target_amp / peak
    return [x * scale for x in centered]


def _write_pcm16_mono(path: Path, samples: list[float]) -> str:
    pcm = [max(-32767, min(32767, int(round(s * 32767.0)))) for s in samples]
    pcm[0] = 0
    pcm[-1] = 0
    payload = struct.pack(f"<{len(pcm)}h", *pcm)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(payload)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _measure_cue(wav_path: Path, cue: dict) -> dict:
    threshold = min(-30.0, cue["gain_db"] - 16.0)
    analysis = audit_audio.analyze_wav_stdlib(wav_path, cue_threshold_db=threshold, cue_merge_ms=40.0)
    if analysis["edge_pop_risk"] or analysis["silent_track"]:
        raise FoleyError("SYNTHESIS_QA_FAILED", f"generated cue {cue['id']!r} failed boundary or silence audit")

    cues = analysis["cues"]
    if cues:
        loudest = max(cues, key=lambda c: c["peak_dbfs"] if c["peak_dbfs"] is not None else -999.0)
        onset_ms = float(cues[0]["onset_ms"])
        peak_ms = float(loudest["peak_ms"])
        end_ms = float(cues[-1]["end_ms"])
    else:
        onset_ms = 0.0
        end_ms = round(analysis["duration_sec"] * 1000.0, 2)
        with wave.open(str(wav_path), "rb") as wf:
            raw = wf.readframes(wf.getnframes())
        ints = struct.unpack(f"<{len(raw) // 2}h", raw)
        peak_idx = max(range(len(ints)), key=lambda idx: abs(ints[idx])) if ints else 0
        peak_ms = round(peak_idx * 1000.0 / SAMPLE_RATE, 2)

    return {
        "onset_ms": onset_ms,
        "peak_ms": peak_ms,
        "end_ms": end_ms,
        "duration_ms": round(analysis["duration_sec"] * 1000.0, 2),
        "peak_dbfs": analysis["sample_peak_dbfs"],
    }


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
    parser.add_argument("kit_manifest", type=Path, help="Input kit JSON manifest (schema: 1)")
    parser.add_argument("--out", required=True, type=Path, help="New output directory path")
    parser.add_argument("--seed", type=int, default=0, help="Deterministic synthesis seed (default 0)")
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        code = int(exc.code) if isinstance(exc.code, int) else 2
        if code == 0:
            return 0
        return _emit(_error_payload("INVALID_ARGUMENTS", "invalid CLI arguments"), 2)

    if os.path.lexists(args.out):
        msg = f"output path already exists: {args.out}"
        print(msg, file=sys.stderr)
        return _emit(_error_payload("OUTPUT_EXISTS", msg), 2)

    parent_dir = args.out.parent
    if not parent_dir.exists() or not parent_dir.is_dir():
        msg = f"output parent directory does not exist: {parent_dir}"
        print(msg, file=sys.stderr)
        return _emit(_error_payload("INVALID_OUTPUT_PARENT", msg), 2)

    try:
        raw_manifest = _open_regular_bytes(args.kit_manifest, "kit_manifest")
        cues = _validate_manifest(raw_manifest)
        lock_cues: list[dict] = []
        created_dir = False

        with tempfile.TemporaryDirectory(prefix=".synth-foley-", dir=parent_dir) as tmp_str:
            stage_dir = Path(tmp_str)
            for cue in cues:
                samples = _synth_samples(cue["kind"], cue["frame_count"], args.seed, cue["id"], cue["gain_db"])
                fname = f"{cue['id']}.wav"
                wav_path = stage_dir / fname
                digest = _write_pcm16_mono(wav_path, samples)
                measured = _measure_cue(wav_path, cue)
                lock_cues.append({
                    "id": cue["id"],
                    "kind": cue["kind"],
                    "file": fname,
                    "sha256": digest,
                    "duration_ms": measured["duration_ms"],
                    "onset_ms": measured["onset_ms"],
                    "peak_ms": measured["peak_ms"],
                    "end_ms": measured["end_ms"],
                    "peak_dbfs": measured["peak_dbfs"],
                })

            lock_doc = {
                "schema": 1,
                "seed": args.seed,
                "sample_rate": SAMPLE_RATE,
                "channels": CHANNELS,
                "cues": lock_cues,
            }
            lock_path = stage_dir / "kit.lock.json"
            lock_path.write_text(json.dumps(lock_doc, indent=2) + "\n", encoding="utf-8")

            try:
                args.out.mkdir(parents=False, exist_ok=False)
                created_dir = True
                for item in stage_dir.iterdir():
                    os.replace(item, args.out / item.name)
            except FileExistsError as exc:
                raise FoleyError("OUTPUT_EXISTS", f"output path already exists: {args.out}") from exc
            except OSError as exc:
                if created_dir:
                    shutil.rmtree(args.out, ignore_errors=True)
                raise FoleyError("PUBLISH_FAILED", f"failed to publish kit directory: {exc}") from exc

        resolved_out = args.out.resolve()
        artifacts = [str(resolved_out / "kit.lock.json")] + [
            str(resolved_out / entry["file"]) for entry in lock_cues
        ]
        return _emit(
            {
                "schema": 1,
                "status": "PASS",
                "artifacts": artifacts,
                "metrics": {
                    "seed": args.seed,
                    "sample_rate": SAMPLE_RATE,
                    "channels": CHANNELS,
                    "cue_count": len(lock_cues),
                    "cues": lock_cues,
                },
                "findings": [],
            },
            0,
        )
    except FoleyError as exc:
        print(exc.message, file=sys.stderr)
        return _emit(_error_payload(exc.reason_code, exc.message), 2)
    except Exception as exc:
        msg = f"unexpected synthesis failure: {exc}"
        print(msg, file=sys.stderr)
        return _emit(_error_payload("INTERNAL_ERROR", msg), 2)


if __name__ == "__main__":
    raise SystemExit(run_cli())
