#!/usr/bin/env python3
"""Tests and planted-defect checks for motion-film mix_timeline_audio.py."""

from __future__ import annotations

from array import array
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import wave

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import mix_timeline_audio


def _write_pcm16_wav(path: Path, samples: list[float], channels: int = 1, sr: int = 48000) -> str:
    import struct

    ints = [max(-32767, min(32767, int(round(s * 32767.0)))) for s in samples]
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(struct.pack(f"<{len(ints)}h", *ints))
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _read_wav_stereo_f32(path: Path) -> array:
    import struct

    with wave.open(str(path), "rb") as wf:
        ch = wf.getnchannels()
        n = wf.getnframes()
        raw = wf.readframes(n)
    ints = struct.unpack(f"<{n * ch}h", raw)
    out = array("f")
    if ch == 1:
        for v in ints:
            f = v / 32767.0
            out.append(f)
            out.append(f)
    else:
        for v in ints:
            out.append(v / 32767.0)
    return out


def _make_fake_popen(*, stream_multiplier: int = 1, ignore_t: bool = False):
    class FakeStdout:
        def __init__(self, data: bytes, repeat_count: int = 1) -> None:
            self._data = data
            self._pos = 0
            self._repeat = repeat_count
            self._chunk_idx = 0

        def read(self, size: int = -1) -> bytes:
            if not self._data:
                return b""
            if self._chunk_idx >= self._repeat:
                return b""
            if size is None or size < 0:
                size = len(self._data)
            end = min(len(self._data), self._pos + size)
            out = self._data[self._pos:end]
            self._pos = end
            if self._pos >= len(self._data):
                self._pos = 0
                self._chunk_idx += 1
            return out

        def close(self) -> None:
            self._chunk_idx = self._repeat

    class FakeProc:
        def __init__(self, cmd, stdout=None, stderr=None, **kwargs) -> None:
            src = Path(cmd[cmd.index("-i") + 1])
            buf = _read_wav_stereo_f32(src)
            if not ignore_t and "-t" in cmd:
                t_sec = float(cmd[cmd.index("-t") + 1])
                cap = int(round(t_sec * 48000)) * 2
                if len(buf) > cap:
                    del buf[cap:]
            if sys.byteorder != "little":
                buf.byteswap()
            self.stdout = FakeStdout(buf.tobytes(), repeat_count=stream_multiplier)
            self._killed = False

        def kill(self) -> None:
            self._killed = True
            self.stdout.close()

        def wait(self, timeout=None) -> int:
            return -9 if self._killed else 0

    return FakeProc


def _make_fake_subprocess(*, pass1_stderr: str | None = None, pass2_stderr: str | None = None, fail_pass2: bool = False, ebur_stderr: str | None = None):
    def fake_run(cmd, **kwargs):
        af_val = cmd[cmd.index("-af") + 1] if "-af" in cmd else ""
        if "loudnorm=" in af_val and "linear=true" not in af_val:
            stderr = pass1_stderr if pass1_stderr is not None else json.dumps(
                {
                    "input_i": "-18.2",
                    "input_tp": "-3.5",
                    "input_lra": "4.0",
                    "input_thresh": "-28.4",
                    "normalization_type": "linear",
                    "target_offset": "0.2",
                }
            )
            return subprocess.CompletedProcess(cmd, 0, stdout="", stderr=f"[Parsed_loudnorm_0]\n{stderr}\n")

        if "loudnorm=" in af_val and "linear=true" in af_val:
            if fail_pass2:
                return subprocess.CompletedProcess(cmd, 1, stdout="", stderr="pass2 error")
            pre_path = Path(cmd[cmd.index("-i") + 1])
            out_path = Path(cmd[-1])
            out_path.write_bytes(pre_path.read_bytes())
            p2 = pass2_stderr if pass2_stderr is not None else '{"normalization_type":"linear","input_i":"-18.2","input_tp":"-3.5","input_lra":"4.0","input_thresh":"-28.4","target_offset":"0.2"}'
            return subprocess.CompletedProcess(cmd, 0, stdout="", stderr=p2)

        if "ebur128=" in af_val:
            default_ebur = "Summary:\n  I: -16.0 LUFS\n  LRA: 3.8 LU\n  Peak: -2.0 dBFS\n"
            return subprocess.CompletedProcess(cmd, 0, stdout="", stderr=ebur_stderr if ebur_stderr is not None else default_ebur)

        raise AssertionError(f"Unexpected subprocess command: {cmd}")

    return fake_run


class MixTimelineAudioTests(unittest.TestCase):
    @unittest.skipUnless(os.name == "posix", "POSIX file modes")
    def test_copy_fallback_keeps_audio_private(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            staged = Path(directory) / "staged.wav"
            out = Path(directory) / "out.wav"
            staged.write_bytes(b"audio")
            with mock.patch.object(os, "link", side_effect=OSError("no hard links")):
                mix_timeline_audio._publish_staged_file(staged, out, False)
            self.assertEqual(out.read_bytes(), b"audio")
            self.assertEqual(out.stat().st_mode & 0o777, 0o600)

    def test_peak_alignment_overlap_and_voice_ducking_samples(self) -> None:
        sr = 48000
        total_frames = sr * 2
        cue_frames = int(0.1 * sr)
        cue_a = array("f", [0.0] * (cue_frames * 2))
        peak_frame_a = int(0.04 * sr)
        cue_a[peak_frame_a * 2] = 0.4
        cue_a[peak_frame_a * 2 + 1] = 0.4

        cue_b = array("f", [0.0] * (cue_frames * 2))
        cue_b[peak_frame_a * 2] = 0.25
        cue_b[peak_frame_a * 2 + 1] = 0.25

        voice = array("f", [0.0] * (total_frames * 2))
        for i in range(int(0.4 * sr), int(1.0 * sr)):
            v = 0.25 * math.sin(2.0 * math.pi * 220.0 * i / sr)
            voice[i * 2] = v
            voice[i * 2 + 1] = v

        music = array("f", [0.4] * (total_frames * 2))
        mixed, metrics = mix_timeline_audio.mix_timeline_samples(
            total_frames,
            voice_samples=voice,
            music_samples=music,
            placed_cues=[
                {"cue": "a", "at_ms": 1500.0, "start_ms": 1460.0, "peak_ms": 40.0, "start_frame": int(1.46 * sr), "gain": 1.0, "samples": cue_a},
                {"cue": "b", "at_ms": 1500.0, "start_ms": 1460.0, "peak_ms": 40.0, "start_frame": int(1.46 * sr), "gain": 1.0, "samples": cue_b},
            ],
            duck_db=-10.0,
        )

        self.assertLess(abs(mixed[int(0.1 * sr) * 2] - 0.4), 0.01)
        self.assertLess(metrics["ducking"]["min_music_gain"], 0.35)
        self.assertGreater(metrics["ducking"]["voice_active_ms"], 500)
        recovered = mixed[int(1.9 * sr) * 2]
        self.assertGreater(recovered, 0.38)
        target_idx = int(1.5 * sr) * 2
        self.assertAlmostEqual(mixed[target_idx] - recovered, 0.65, places=2)

    def test_non_overlapping_voice_and_music_preserves_unity_music_gain(self) -> None:
        sr = 48000
        total_frames = sr * 2
        voice = array("f", [0.0] * (int(0.4 * sr) * 2))
        for i in range(int(0.4 * sr)):
            v = 0.25 * math.sin(2.0 * math.pi * 220.0 * i / sr)
            voice[i * 2] = v
            voice[i * 2 + 1] = v
        music = array("f", [0.3] * (sr * 2))
        mixed, metrics = mix_timeline_audio.mix_timeline_samples(
            total_frames,
            voice_samples=voice,
            voice_offset_frames=int(1.2 * sr),
            music_samples=music,
            music_offset_frames=0,
            duck_db=-10.0,
        )
        self.assertGreaterEqual(metrics["ducking"]["min_music_gain"], 0.999)
        self.assertAlmostEqual(mixed[int(0.5 * sr) * 2], 0.3, places=4)

    def test_planted_validation_defects_and_preservation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            kit_dir = root / "kit"
            kit_dir.mkdir()
            cue_wav = kit_dir / "pop.wav"
            sha = _write_pcm16_wav(cue_wav, [0.0] * 480 + [0.4] + [0.0] * 4319)
            lock_path = kit_dir / "kit.lock.json"
            lock_path.write_text(
                json.dumps({"schema": 1, "cues": [{"id": "pop", "file": "pop.wav", "sha256": sha, "duration_ms": 100.0, "peak_ms": 10.0}]}),
                encoding="utf-8",
            )
            voice_wav = root / "voice.wav"
            _write_pcm16_wav(voice_wav, [0.2 * math.sin(2.0 * math.pi * 220.0 * i / 48000) for i in range(48000)])
            music_wav = root / "music.wav"
            _write_pcm16_wav(music_wav, [0.15 * math.sin(2.0 * math.pi * 110.0 * i / 48000) for i in range(48000)])

            def run_mocked(tl_path: Path, out_wav: Path, extra: list[str] | None = None, fake_kw: dict | None = None, popen_kw: dict | None = None) -> tuple[int, dict]:
                import io
                from contextlib import redirect_stdout

                argv = [str(tl_path), "--out", str(out_wav), *(extra or [])]
                buf = io.StringIO()
                with mock.patch("shutil.which", return_value="/usr/bin/ffmpeg"), mock.patch(
                    "subprocess.Popen", side_effect=_make_fake_popen(**(popen_kw or {}))
                ), mock.patch(
                    "subprocess.run", side_effect=_make_fake_subprocess(**(fake_kw or {}))
                ), redirect_stdout(buf):
                    rc = mix_timeline_audio.run_cli(argv)
                return rc, json.loads(buf.getvalue())

            cases = [
                ("INVALID_DURATION", {"schema": 1, "duration_ms": 250}),
                ("STEM_NOT_FOUND", {"schema": 1, "duration_ms": 1000, "voice": "missing.wav"}),
                ("UNKNOWN_CUE", {"schema": 1, "duration_ms": 1000, "kit": "kit/kit.lock.json", "events": [{"cue": "nope", "at_ms": 200}]}),
                ("NEGATIVE_PLACEMENT", {"schema": 1, "duration_ms": 1000, "kit": "kit/kit.lock.json", "events": [{"cue": "pop", "at_ms": 5}]}),
                ("OVERRUN_PLACEMENT", {"schema": 1, "duration_ms": 1000, "kit": "kit/kit.lock.json", "events": [{"cue": "pop", "at_ms": 980}]}),
            ]
            for idx, (code, doc) in enumerate(cases):
                tl = root / f"tl_{idx}.json"
                tl.write_text(json.dumps(doc), encoding="utf-8")
                rc, pay = run_mocked(tl, root / f"out_{idx}.wav")
                self.assertEqual(rc, 2)
                self.assertEqual(pay["reason_code"], code)

            good_tl = root / "good.json"
            good_tl.write_text(
                json.dumps({"schema": 1, "duration_ms": 1000, "voice": "voice.wav", "music": "music.wav", "kit": "kit/kit.lock.json", "events": [{"cue": "pop", "at_ms": 200}]}),
                encoding="utf-8",
            )
            rc_duck, pay_duck = run_mocked(good_tl, root / "duck.wav", ["--duck-db", "-20"])
            self.assertEqual(rc_duck, 2)
            self.assertEqual(pay_duck["reason_code"], "INVALID_ARGUMENTS")

            sym = root / "sym.json"
            sym.symlink_to(good_tl)
            rc_sym, pay_sym = run_mocked(sym, root / "sym.wav")
            self.assertEqual(rc_sym, 2)
            self.assertEqual(pay_sym["reason_code"], "UNSAFE_INPUT")

            fifo = root / "fifo.json"
            os.mkfifo(fifo)
            rc_fifo, pay_fifo = run_mocked(fifo, root / "fifo.wav")
            self.assertEqual(rc_fifo, 2)
            self.assertEqual(pay_fifo["reason_code"], "UNSAFE_INPUT")

            silent_tl = root / "silent.json"
            silent_tl.write_text(json.dumps({"schema": 1, "duration_ms": 1000}), encoding="utf-8")
            rc_sil, pay_sil = run_mocked(silent_tl, root / "silent.wav")
            self.assertEqual(rc_sil, 1)
            self.assertEqual(pay_sil["status"], "FAIL")

            rc_bad1, pay_bad1 = run_mocked(good_tl, root / "bad1.wav", fake_kw={"pass1_stderr": "{broken"})
            self.assertEqual(rc_bad1, 2)
            self.assertEqual(pay_bad1["reason_code"], "MALFORMED_LOUDNORM")

            rc_bool, pay_bool = run_mocked(
                good_tl,
                root / "bool1.wav",
                fake_kw={
                    "pass1_stderr": json.dumps(
                        {
                            "input_i": True,
                            "input_tp": "-3.5",
                            "input_lra": "4.0",
                            "input_thresh": "-28.4",
                            "normalization_type": "linear",
                            "target_offset": "0.2",
                        }
                    )
                },
            )
            self.assertEqual(rc_bool, 2)
            self.assertEqual(pay_bool["reason_code"], "MALFORMED_LOUDNORM")

            rc_bad2, pay_bad2 = run_mocked(good_tl, root / "bad2.wav", fake_kw={"pass2_stderr": "{broken"})
            self.assertEqual(rc_bad2, 2)
            self.assertEqual(pay_bad2["reason_code"], "MALFORMED_LOUDNORM")

            rc_peak_only, pay_peak_only = run_mocked(
                good_tl,
                root / "peakonly.wav",
                fake_kw={"ebur_stderr": "Summary:\n  Peak: -2.0 dBFS\n"},
            )
            self.assertEqual(rc_peak_only, 2)
            self.assertEqual(pay_peak_only["reason_code"], "UNAVAILABLE_METRICS")

            rc_over_stream, pay_over_stream = run_mocked(
                good_tl,
                root / "overstream.wav",
                popen_kw={"stream_multiplier": 5, "ignore_t": True},
            )
            self.assertEqual(rc_over_stream, 2)
            self.assertEqual(pay_over_stream["reason_code"], "INPUT_TOO_LARGE")

            with mock.patch.object(mix_timeline_audio, "MAX_TOTAL_DECODED_SAMPLES", 16000):
                rc_budget, pay_budget = run_mocked(good_tl, root / "budget.wav")
            self.assertEqual(rc_budget, 2)
            self.assertEqual(pay_budget["reason_code"], "INPUT_TOO_LARGE")

            rc_arr, pay_arr = run_mocked(
                good_tl,
                root / "arr1.wav",
                fake_kw={
                    "pass1_stderr": json.dumps(
                        [
                            {
                                "input_i": "-18.2",
                                "input_tp": "-3.5",
                                "input_lra": "4.0",
                                "input_thresh": "-28.4",
                                "normalization_type": "linear",
                                "target_offset": "0.2",
                            }
                        ]
                    )
                },
            )
            self.assertEqual(rc_arr, 2)
            self.assertEqual(pay_arr["reason_code"], "MALFORMED_LOUDNORM")

            rc_nested_arr, pay_nested_arr = run_mocked(
                good_tl,
                root / "arr2.wav",
                fake_kw={
                    "pass1_stderr": json.dumps(
                        [
                            [],
                            {
                                "input_i": "-18.2",
                                "input_tp": "-3.5",
                                "input_lra": "4.0",
                                "input_thresh": "-28.4",
                                "normalization_type": "linear",
                                "target_offset": "0.2",
                            },
                        ]
                    )
                },
            )
            self.assertEqual(rc_nested_arr, 2)
            self.assertEqual(pay_nested_arr["reason_code"], "MALFORMED_LOUDNORM")

            r_fd, w_fd = os.pipe()
            try:
                class StalledProc:
                    def __init__(self, *args, **kwargs) -> None:
                        self.stdout = os.fdopen(r_fd, "rb", buffering=0)
                        self.killed = False

                    def kill(self) -> None:
                        self.killed = True
                        os.close(w_fd)

                    def wait(self, timeout=None) -> int:
                        return -9

                import io
                from contextlib import redirect_stdout

                buf = io.StringIO()
                with mock.patch("shutil.which", return_value="/usr/bin/ffmpeg"), mock.patch(
                    "subprocess.Popen", side_effect=StalledProc
                ), mock.patch.object(mix_timeline_audio, "DECODE_TIMEOUT_SEC", 0.05), redirect_stdout(buf):
                    rc_stall = mix_timeline_audio.run_cli([str(good_tl), "--out", str(root / "stall.wav")])
                pay_stall = json.loads(buf.getvalue())
                self.assertEqual(rc_stall, 2)
                self.assertEqual(pay_stall["reason_code"], "FFMPEG_FAILED")
                self.assertIn("timed out", pay_stall["error"])
            finally:
                try:
                    os.fstat(w_fd)
                    os.close(w_fd)
                except OSError:
                    pass

            existing = root / "existing.wav"
            existing.write_bytes(b"KEEP_EXISTING_BYTES")
            rc_col, pay_col = run_mocked(good_tl, existing)
            self.assertEqual(rc_col, 2)
            self.assertEqual(pay_col["reason_code"], "OUTPUT_EXISTS")
            self.assertEqual(existing.read_bytes(), b"KEEP_EXISTING_BYTES")

            rc_p2, pay_p2 = run_mocked(good_tl, existing, ["--force"], fake_kw={"fail_pass2": True})
            self.assertEqual(rc_p2, 2)
            self.assertEqual(pay_p2["reason_code"], "FFMPEG_FAILED")
            self.assertEqual(existing.read_bytes(), b"KEEP_EXISTING_BYTES")

            rc_ebur_fail, _ = run_mocked(good_tl, existing, ["--force"], fake_kw={"ebur_stderr": "Summary:\n  I: -25.0 LUFS\n  LRA: 2.0 LU\n  Peak: -2.0 dBFS\n"})
            self.assertEqual(rc_ebur_fail, 1)
            self.assertEqual(existing.read_bytes(), b"KEEP_EXISTING_BYTES")

            cue_wav.write_bytes(b"tampered")
            rc_tamper, pay_tamper = run_mocked(good_tl, root / "tamper.wav")
            self.assertEqual(rc_tamper, 2)
            self.assertEqual(pay_tamper["reason_code"], "KIT_HASH_MISMATCH")

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg/ffprobe unavailable")
    def test_real_ffmpeg_two_pass_loudnorm_acceptance_and_preservation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sr = 48000
            kit_dir = root / "kit"
            kit_dir.mkdir()
            cue_wav = kit_dir / "whoosh.wav"
            cue_samples = [
                0.35 * (math.sin(math.pi * i / 14400.0) ** 1.5) * math.sin(2.0 * math.pi * 320.0 * i / sr)
                for i in range(14400)
            ]
            cue_samples[0] = 0.0
            cue_samples[-1] = 0.0
            sha = _write_pcm16_wav(cue_wav, cue_samples)
            (kit_dir / "kit.lock.json").write_text(
                json.dumps({"schema": 1, "cues": [{"id": "whoosh", "file": "whoosh.wav", "sha256": sha, "duration_ms": 300.0, "peak_ms": 150.0}]}),
                encoding="utf-8",
            )

            dur_frames = int(3.6 * sr)
            voice = [0.22 * math.sin(2.0 * math.pi * 240.0 * i / sr) if (int(0.8 * sr) <= i < int(2.4 * sr)) else 0.0 for i in range(dur_frames)]
            music = [0.16 * (math.sin(2.0 * math.pi * 130.81 * i / sr) + 0.5 * math.sin(2.0 * math.pi * 196.0 * i / sr)) for i in range(dur_frames)]
            _write_pcm16_wav(root / "voice.wav", voice)
            _write_pcm16_wav(root / "music.wav", music)

            tl_path = root / "timeline.json"
            tl_path.write_text(
                json.dumps({
                    "schema": 1,
                    "duration_ms": 3600,
                    "voice": "voice.wav",
                    "music": {"path": "music.wav", "offset_ms": 0, "gain_db": -3.0},
                    "kit": "kit/kit.lock.json",
                    "events": [{"cue": "whoosh", "at_ms": 500.0, "gain_db": -3.0}],
                }),
                encoding="utf-8",
            )

            out_wav = root / "master.wav"
            res = subprocess.run(
                [sys.executable, "-B", "-I", str(SCRIPT_DIR / "mix_timeline_audio.py"), str(tl_path), "--out", str(out_wav), "--target-lufs", "-16", "--true-peak", "-1.5", "--duck-db", "-10"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr + res.stdout)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["status"], "PASS")
            eb = payload["metrics"]["master_ebur128"]
            self.assertLessEqual(abs(eb["integrated_lufs"] - (-16.0)), 0.5)
            self.assertLessEqual(eb["true_peak_dbtp"], -1.5)
            self.assertLess(payload["metrics"]["ducking"]["min_music_gain"], 0.36)

            saved_bytes = out_wav.read_bytes()
            fail_res = subprocess.run(
                [sys.executable, "-B", "-I", str(SCRIPT_DIR / "mix_timeline_audio.py"), str(tl_path), "--out", str(out_wav), "--target-lufs", "-5.0", "--true-peak", "-9.0", "--force"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(fail_res.returncode, 1, fail_res.stderr + fail_res.stdout)
            self.assertEqual(out_wav.read_bytes(), saved_bytes)


if __name__ == "__main__":
    unittest.main()
