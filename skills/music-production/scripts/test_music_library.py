"""Planted-defect tests for the music-production skill scripts."""

from __future__ import annotations

import contextlib
import io
import math
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import wave

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import audio_qa
import music_library


def _write_stereo_wav(
    path: Path,
    duration_s: float = 2.0,
    amp: float = 0.25,
    freq: float = 220.0,
    dc: float = 0.0,
    pop_ends: bool = False,
    seamless_cycles: int = 8,
    sample_rate: int = 48000,
) -> Path:
    nframes = int(round(duration_s * sample_rate))
    buf = bytearray()
    for i in range(nframes):
        phase = 2.0 * math.pi * (seamless_cycles if seamless_cycles else freq * duration_s) * i / nframes
        val = amp * math.sin(phase) + dc
        if pop_ends and i in (0, nframes - 1):
            val = 0.85
        val = max(-1.0, min(1.0, val))
        pcm = int(round(val * 32767.0))
        buf.extend(struct.pack("<hh", pcm, pcm))
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(buf))
    return path


def _run_cli(argv: list[str]) -> int:
    with contextlib.redirect_stdout(io.StringIO()):
        return music_library.main(argv)


class MusicProductionTests(unittest.TestCase):
    def test_isolated_help_writes_no_files(self):
        with tempfile.TemporaryDirectory() as cwd:
            for script in ("music_library.py", "audio_qa.py"):
                res = subprocess.run(
                    [sys.executable, "-B", "-I", str(SCRIPT_DIR / script), "--help"],
                    cwd=cwd,
                    capture_output=True,
                    text=True,
                    timeout=15,
                )
                self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertEqual(list(Path(cwd).iterdir()), [])

    def test_planted_audio_defects_fail_audit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            silent = _write_stereo_wav(root / "silent.wav", amp=0.0)
            clipped = _write_stereo_wav(root / "clip.wav", amp=1.0)
            dc_wav = _write_stereo_wav(root / "dc.wav", amp=0.1, dc=0.15)
            pop_wav = _write_stereo_wav(root / "pop.wav", amp=0.2, pop_ends=True)

            code, rep = audio_qa.audit_media(silent, fail_on_silent=True)
            self.assertEqual(code, 1)
            self.assertIn("silent track", rep["failures"])

            code, rep = audio_qa.audit_media(clipped, max_true_peak=-1.0)
            self.assertEqual(code, 1)
            self.assertTrue(any("clipped" in f or "peak" in f for f in rep["failures"]))

            code, rep = audio_qa.audit_media(dc_wav, max_dc_offset=0.02)
            self.assertEqual(code, 1)
            self.assertTrue(any("dc_offset" in f for f in rep["failures"]))

            code, rep = audio_qa.audit_media(pop_wav, fail_on_edge_pop=True, check_loop_seam=True)
            self.assertEqual(code, 1)
            self.assertTrue(any("edge_pop_risk" in f for f in rep["failures"]))

            sym = root / "sym.wav"
            sym.symlink_to(pop_wav)
            code, rep = audio_qa.audit_media(sym)
            self.assertEqual(code, 2)
            self.assertEqual(rep["status"], "UNAVAILABLE")

    def test_license_clearance_and_duplicate_keys_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            wav = _write_stereo_wav(root / "src.wav", amp=0.12)
            rc = _run_cli([
                "--library", str(root / "lib"),
                "register",
                "--id", "MUSLofi_BadLicense_GL_TEST01",
                "--ucs-catid", "MUSLofi",
                "--title", "NC Track Marked Cleared",
                "--wav", str(wav),
                "--genre", "lofi",
                "--mood", "chill",
                "--instrument", "rhodes",
                "--use", "study",
                "--bpm", "80",
                "--key", "G major",
                "--engine", "procedural-dsp",
                "--prompt-or-recipe", "unusual-prompt-token",
                "--license", "CC-BY-NC-4.0",
                "--commercial-cleared",
                "--keep-wav",
                "--skip-audit",
            ])
            self.assertEqual(rc, 2)

            dup = root / "dup.md"
            dup.write_text("---\nid: MUSLofi_A_GL_01\nid: MUSLofi_B_GL_01\n---\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                music_library.parse_card(dup)

    def test_register_search_scope_verify_tamper_and_export_guards(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            lib = root / "lib"
            wav = _write_stereo_wav(root / "loop.wav", duration_s=1.0, amp=0.18, seamless_cycles=12)
            stem = _write_stereo_wav(root / "drums.wav", duration_s=1.0, amp=0.10, seamless_cycles=6)

            code = _run_cli([
                "--library", str(lib),
                "register",
                "--id", "MUSLofi_SunnyTest_GL_KURO01",
                "--ucs-catid", "MUSLofi",
                "--title", "Sunny Test Island",
                "--wav", str(wav),
                "--stem", f"drums={stem}",
                "--genre", "lofi",
                "--subgenre", "island-reggae",
                "--mood", "happy,sunny",
                "--instrument", "ukulele,rhodes",
                "--use", "launch-video",
                "--bpm", "84",
                "--key", "G major",
                "--loopable",
                "--engine", "procedural-dsp",
                "--prompt-or-recipe", "secret-prompt-only-zebraword",
                "--license", "original-owned",
                "--commercial-cleared",
                "--keep-wav",
                "--skip-audit",
            ])
            self.assertEqual(code, 0)

            code, res_match = music_library.cmd_search(
                music_library.build_parser().parse_args(["--library", str(lib), "search", "--query", "island-reggae", "--mood", "happy"])
            )
            self.assertEqual(code, 0)
            self.assertEqual(res_match["status"], "match")
            self.assertEqual(res_match["matches"][0]["id"], "MUSLofi_SunnyTest_GL_KURO01")

            code, res_prompt = music_library.cmd_search(
                music_library.build_parser().parse_args(["--library", str(lib), "search", "--query", "zebraword"])
            )
            self.assertEqual(code, 0)
            self.assertEqual(res_prompt["status"], "no-match")

            rc_ver = _run_cli(["--library", str(lib), "verify", "--strict-hashes"])
            self.assertEqual(rc_ver, 0)

            master_wav = lib / "audio" / "MUSLofi" / "MUSLofi_SunnyTest_GL_KURO01" / "MUSLofi_SunnyTest_GL_KURO01.wav"
            with master_wav.open("r+b") as fh:
                fh.seek(-10, 2)
                fh.write(b"\x01\x02\x03\x04")
            rc_tamper = _run_cli(["--library", str(lib), "verify", "--strict-hashes"])
            self.assertEqual(rc_tamper, 1)

            out_clip = root / "out.wav"
            out_clip.write_bytes(b"existing")
            rc_overwrite = _run_cli([
                "--library", str(lib), "export-clip", "MUSLofi_SunnyTest_GL_KURO01", "--output", str(out_clip),
            ])
            self.assertEqual(rc_overwrite, 2)

            if shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None:
                flac_wav = _write_stereo_wav(root / "flac_src.wav", duration_s=1.0, amp=0.16, seamless_cycles=10)
                rc_flac = _run_cli([
                    "--library", str(lib),
                    "register",
                    "--id", "MUSLofi_FlacLoop_GL_KURO02",
                    "--ucs-catid", "MUSLofi",
                    "--title", "FLAC Loop Test",
                    "--wav", str(flac_wav),
                    "--genre", "lofi",
                    "--mood", "sunny",
                    "--instrument", "ukulele",
                    "--use", "launch-video",
                    "--bpm", "84",
                    "--key", "G major",
                    "--loopable",
                    "--engine", "procedural-dsp",
                    "--prompt-or-recipe", "test-recipe",
                    "--license", "original-owned",
                    "--commercial-cleared",
                ])
                self.assertEqual(rc_flac, 0)

                flac_master = lib / "audio" / "MUSLofi" / "MUSLofi_FlacLoop_GL_KURO02" / "MUSLofi_FlacLoop_GL_KURO02.flac"
                ok_p, pinfo = audio_qa.run_ffprobe_info(flac_master)
                self.assertTrue(ok_p)
                self.assertEqual(pinfo["tags"].get("BPM"), "84.0")
                self.assertEqual(pinfo["tags"].get("UCS_CATID"), "MUSLofi")

                rc_exp = _run_cli([
                    "--library", str(lib), "export-clip", "MUSLofi_FlacLoop_GL_KURO02",
                    "--output", str(out_clip), "--duration", "2.5", "--loop-crossfade", "0", "--force",
                ])
                self.assertEqual(rc_exp, 0)
                ok_e, einfo = audio_qa.run_ffprobe_info(out_clip)
                self.assertTrue(ok_e)
                self.assertGreaterEqual(einfo["duration_s"], 2.4)


if __name__ == "__main__":
    unittest.main()
