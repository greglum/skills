#!/usr/bin/env python3
"""Tests and planted-defect checks for sound-design synth_foley.py."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import wave

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import audit_audio
import synth_foley


def _run_cli(manifest_path: Path, out_dir: Path, extra_args: list[str] | None = None) -> tuple[int, dict, str]:
    cmd = [sys.executable, "-B", "-I", str(SCRIPT_DIR / "synth_foley.py"), str(manifest_path), "--out", str(out_dir)]
    if extra_args:
        cmd.extend(extra_args)
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    payload = json.loads(res.stdout)
    return res.returncode, payload, res.stderr


class SynthFoleyTests(unittest.TestCase):
    def test_repeatable_synthesis_endpoints_and_audit_parity(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = root / "kit.json"
            manifest.write_text(
                json.dumps(
                    {
                        "schema": 1,
                        "cues": [
                            {"id": "ui_tap", "kind": "tap", "duration_ms": 80, "gain_db": -12.0},
                            {"id": "ui_click", "kind": "click", "duration_ms": 50, "gain_db": -14.0},
                            {"id": "ok", "kind": "confirm", "duration_ms": 220, "gain_db": -10.0},
                            {"id": "sweep", "kind": "whoosh", "duration_ms": 340, "gain_db": -15.0},
                            {"id": "thud", "kind": "impact", "duration_ms": 300, "gain_db": -6.0},
                            {"id": "amb", "kind": "room_tone", "duration_ms": 500, "gain_db": -28.0},
                        ],
                    }
                ),
                encoding="utf-8",
            )

            out_a = root / "kit_a"
            out_b = root / "kit_b"
            out_c = root / "kit_c"
            rc_a, pay_a, _ = _run_cli(manifest, out_a, ["--seed", "42"])
            rc_b, pay_b, _ = _run_cli(manifest, out_b, ["--seed", "42"])
            rc_c, pay_c, _ = _run_cli(manifest, out_c, ["--seed", "99"])

            self.assertEqual(rc_a, 0)
            self.assertEqual(rc_b, 0)
            self.assertEqual(rc_c, 0)
            self.assertEqual(pay_a["status"], "PASS")

            lock_a = json.loads((out_a / "kit.lock.json").read_text(encoding="utf-8"))
            lock_b = json.loads((out_b / "kit.lock.json").read_text(encoding="utf-8"))
            lock_c = json.loads((out_c / "kit.lock.json").read_text(encoding="utf-8"))
            self.assertEqual(lock_a, lock_b)
            self.assertNotEqual(
                [c["sha256"] for c in lock_a["cues"]],
                [c["sha256"] for c in lock_c["cues"]],
            )

            cues_by_id = {c["id"]: c for c in json.loads(manifest.read_text(encoding="utf-8"))["cues"]}
            for entry in lock_a["cues"]:
                wav_path = out_a / entry["file"]
                self.assertEqual(entry["sha256"], hashlib.sha256(wav_path.read_bytes()).hexdigest())
                with wave.open(str(wav_path), "rb") as wf:
                    self.assertEqual(wf.getframerate(), 48000)
                    self.assertEqual(wf.getnchannels(), 1)
                    self.assertEqual(wf.getsampwidth(), 2)
                    pcm = struct.unpack(f"<{wf.getnframes()}h", wf.readframes(wf.getnframes()))
                self.assertEqual(pcm[0], 0)
                self.assertEqual(pcm[-1], 0)
                self.assertLess(abs(pcm[-2]) / 32767.0, 0.002, f"{entry['id']} ending discontinuity at [-2]={pcm[-2]}")
                if entry["kind"] in ("tap", "room_tone") and len(pcm) >= 600:
                    tail_slice = pcm[-12:]
                    mid_slice = pcm[-120:-108]
                    pre_slice = pcm[-260:-248]
                    rms_tail = sum(s * s for s in tail_slice) / len(tail_slice)
                    rms_mid = sum(s * s for s in mid_slice) / len(mid_slice)
                    rms_pre = sum(s * s for s in pre_slice) / len(pre_slice)
                    self.assertLess(rms_tail, rms_mid)
                    self.assertLess(rms_mid, rms_pre)

                threshold = min(-30.0, cues_by_id[entry["id"]]["gain_db"] - 16.0)
                audit = audit_audio.analyze_wav_stdlib(wav_path, cue_threshold_db=threshold, cue_merge_ms=40.0)
                self.assertFalse(audit["edge_pop_risk"])
                self.assertFalse(audit["silent_track"])
                self.assertEqual(audit["clipped_samples"], 0)
                self.assertEqual(entry["peak_dbfs"], audit["sample_peak_dbfs"])
                if audit["cues"]:
                    loudest = max(audit["cues"], key=lambda c: c["peak_dbfs"] or -999.0)
                    self.assertEqual(entry["peak_ms"], loudest["peak_ms"])
                    self.assertEqual(entry["onset_ms"], audit["cues"][0]["onset_ms"])
                    self.assertEqual(entry["end_ms"], audit["cues"][-1]["end_ms"])

    def test_rejects_planted_manifest_defects_and_unsafe_inputs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cases = [
                ("UNKNOWN_CUE_KIND", {"schema": 1, "cues": [{"id": "a", "kind": "laser", "duration_ms": 100, "gain_db": -12}]}),
                (
                    "DUPLICATE_CUE_ID",
                    {
                        "schema": 1,
                        "cues": [
                            {"id": "dup", "kind": "tap", "duration_ms": 100, "gain_db": -12},
                            {"id": "dup", "kind": "click", "duration_ms": 80, "gain_db": -12},
                        ],
                    },
                ),
                (
                    "DUPLICATE_CUE_ID",
                    {
                        "schema": 1,
                        "cues": [
                            {"id": "Tap", "kind": "tap", "duration_ms": 100, "gain_db": -12},
                            {"id": "tap", "kind": "click", "duration_ms": 80, "gain_db": -12},
                        ],
                    },
                ),
                ("UNSAFE_CUE_ID", {"schema": 1, "cues": [{"id": "../escape", "kind": "tap", "duration_ms": 100, "gain_db": -12}]}),
                ("INVALID_GAIN", {"schema": 1, "cues": [{"id": "hot", "kind": "tap", "duration_ms": 100, "gain_db": 0.5}]}),
                ("INVALID_DURATION", {"schema": 1, "cues": [{"id": "tiny", "kind": "tap", "duration_ms": 5, "gain_db": -12}]}),
            ]
            for idx, (expected_code, doc) in enumerate(cases):
                m_path = root / f"bad_{idx}.json"
                m_path.write_text(json.dumps(doc), encoding="utf-8")
                rc, payload, _ = _run_cli(m_path, root / f"out_{idx}")
                self.assertEqual(rc, 2)
                self.assertEqual(payload["status"], "ERROR")
                self.assertEqual(payload["reason_code"], expected_code)
                self.assertFalse((root / f"out_{idx}").exists())

            nan_manifest = root / "nan.json"
            nan_manifest.write_text('{"schema":1,"cues":[{"id":"a","kind":"tap","duration_ms":100,"gain_db":NaN}]}', encoding="utf-8")
            rc_nan, pay_nan, _ = _run_cli(nan_manifest, root / "out_nan")
            self.assertEqual(rc_nan, 2)
            self.assertEqual(pay_nan["reason_code"], "INVALID_GAIN")

            good = root / "good.json"
            good.write_text(json.dumps({"schema": 1, "cues": [{"id": "a", "kind": "tap", "duration_ms": 80, "gain_db": -12}]}), encoding="utf-8")
            sym = root / "sym.json"
            sym.symlink_to(good)
            rc_sym, pay_sym, _ = _run_cli(sym, root / "out_sym")
            self.assertEqual(rc_sym, 2)
            self.assertEqual(pay_sym["reason_code"], "UNSAFE_INPUT")

            fifo = root / "fifo.json"
            os.mkfifo(fifo)
            rc_fifo, pay_fifo, _ = _run_cli(fifo, root / "out_fifo")
            self.assertEqual(rc_fifo, 2)
            self.assertEqual(pay_fifo["reason_code"], "UNSAFE_INPUT")

    def test_preserves_existing_output_directory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = root / "kit.json"
            manifest.write_text(
                json.dumps({"schema": 1, "cues": [{"id": "a", "kind": "tap", "duration_ms": 80, "gain_db": -12}]}),
                encoding="utf-8",
            )
            existing = root / "existing_kit"
            existing.mkdir()
            sentinel = existing / "keep.txt"
            sentinel.write_text("preserve-me", encoding="utf-8")

            rc, payload, _ = _run_cli(manifest, existing)
            self.assertEqual(rc, 2)
            self.assertEqual(payload["reason_code"], "OUTPUT_EXISTS")
            self.assertEqual(sentinel.read_text(encoding="utf-8"), "preserve-me")


if __name__ == "__main__":
    unittest.main()
