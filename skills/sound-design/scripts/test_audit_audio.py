#!/usr/bin/env python3
"""Tests for sound-design audit_audio stdlib WAV analyzer and FFmpeg parsers."""

from __future__ import annotations

import json
import math
from pathlib import Path
import shutil
import struct
import sys
import tempfile
import unittest
import wave

SCRIPT_DIR = str(Path(__file__).resolve().parent)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import audit_audio


def write_pcm16_wav(path: Path, samples: list[float], sample_rate: int = 16000) -> None:
    clamped = [max(-1.0, min(1.0, s)) for s in samples]
    frames = b"".join(struct.pack("<h", int(round(s * 32767.0))) for s in clamped)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(frames)


class AuditAudioTests(unittest.TestCase):
    def test_detects_edge_pop_dc_offset_clipping_and_silence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sr = 16000

            clean_samples = []
            for i in range(int(0.2 * sr)):
                env = min(1.0, i / 160.0) * min(1.0, (int(0.2 * sr) - 1 - i) / 160.0)
                clean_samples.append(0.35 * env * math.sin(2.0 * math.pi * 440.0 * i / sr))
            clean_wav = root / "clean.wav"
            write_pcm16_wav(clean_wav, clean_samples, sr)
            clean_res = audit_audio.analyze_wav_stdlib(clean_wav)
            self.assertFalse(clean_res["edge_pop_risk"])
            self.assertFalse(clean_res["silent_track"])
            self.assertLess(clean_res["dc_offset"], 0.005)
            self.assertEqual(clean_res["clipped_samples"], 0)
            self.assertEqual(len(clean_res["cues"]), 1)
            self.assertLess(clean_res["cues"][0]["onset_ms"], 20.0)

            bad_samples = [0.6 + 0.5 * math.cos(2.0 * math.pi * 440.0 * i / sr) for i in range(int(0.1 * sr))]
            bad_wav = root / "bad.wav"
            write_pcm16_wav(bad_wav, bad_samples, sr)
            bad_res = audit_audio.analyze_wav_stdlib(bad_wav)
            self.assertTrue(bad_res["edge_pop_risk"])
            self.assertGreater(bad_res["dc_offset"], 0.5)
            self.assertGreater(bad_res["clipped_samples"], 0)

            silent_wav = root / "silent.wav"
            write_pcm16_wav(silent_wav, [0.0] * int(0.1 * sr), sr)
            rc_silent = audit_audio.main([str(silent_wav), "--fail-on-silent"])
            self.assertEqual(rc_silent, 1)

            rc_bad = audit_audio.main([str(bad_wav), "--fail-on-edge-pop"])
            self.assertEqual(rc_bad, 1)

    def test_parses_ebur128_summary_and_silencedetect(self) -> None:
        sample_stderr = """
[Parsed_ebur128_0 @ 0x1] t: 0.5 M: -23.1 S: -23.1 I: -20.0 LUFS LRA: 1.0 LU
[Parsed_ebur128_0 @ 0x1] Summary:

  Integrated loudness:
    I:         -16.4 LUFS
    Threshold: -26.8 LUFS

  Loudness range:
    LRA:         5.2 LU
    Threshold: -37.0 LUFS
    LRA low:   -19.2 LUFS
    LRA high:  -14.0 LUFS

  True peak:
    Peak:       -1.8 dBFS
"""
        parsed = audit_audio.parse_ebur128_summary(sample_stderr)
        self.assertEqual(parsed["integrated_lufs"], -16.4)
        self.assertEqual(parsed["lra_lu"], 5.2)
        self.assertEqual(parsed["true_peak_dbtp"], -1.8)
        self.assertFalse(parsed["silent_track"])

        silence_log = (
            "[silencedetect @ 0x2] silence_start: 0.0\n"
            "[silencedetect @ 0x2] silence_end: 0.75 | silence_duration: 0.75\n"
        )
        intervals = audit_audio.parse_silencedetect(silence_log)
        self.assertEqual(intervals, [{"start_sec": 0.0, "end_sec": 0.75, "duration_sec": 0.75}])

    def test_live_ffmpeg_loudness_and_sheet_when_available(self) -> None:
        if not shutil.which("ffmpeg"):
            self.skipTest("ffmpeg unavailable")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sr = 48000
            samples = [
                0.25 * min(1.0, i / 480.0) * math.sin(2.0 * math.pi * 440.0 * i / sr)
                for i in range(sr)
            ]
            wav_path = root / "tone.wav"
            sheet_path = root / "sheet.png"
            write_pcm16_wav(wav_path, samples, sr)

            rc = audit_audio.main([
                str(wav_path),
                "--min-lufs", "-25.0",
                "--max-lufs", "-5.0",
                "--max-lra", "12.0",
                "--check-silence",
                "--sheet", str(sheet_path),
            ])
            self.assertEqual(rc, 0)
            self.assertTrue(sheet_path.is_file())
            self.assertGreater(sheet_path.stat().st_size, 1000)

            rc_fail = audit_audio.main([str(wav_path), "--min-lufs", "-6.0"])
            self.assertEqual(rc_fail, 1)


if __name__ == "__main__":
    unittest.main()
