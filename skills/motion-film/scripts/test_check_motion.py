"""Planted-defect unit tests for motion-film/scripts/check_motion.py."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name("check_motion.py")
sys.path.insert(0, str(SCRIPT.parent))
import check_motion


def make_pam(width: int, height: int, pixels: bytes) -> bytes:
    header = (
        f"P7\nWIDTH {width}\nHEIGHT {height}\nDEPTH 3\nMAXVAL 255\nTUPLTYPE RGB\nENDHDR\n"
    ).encode("ascii")
    return header + pixels


class CheckMotionUnitTests(unittest.TestCase):
    def test_parse_freezedetect_uses_duration_line_and_supports_eof_hold(self):
        sample = (
            "[freezedetect @ 0x1] lavfi.freezedetect.freeze_start: 1.000\n"
            "[freezedetect @ 0x1] lavfi.freezedetect.freeze_duration: 1.500\n"
            "[freezedetect @ 0x1] lavfi.freezedetect.freeze_end: 2.500\n"
            "[freezedetect @ 0x1] lavfi.freezedetect.freeze_start: 8.000\n"
        )
        parsed = check_motion.parse_freezedetect(sample)
        self.assertEqual(len(parsed), 2)
        self.assertEqual(parsed[0]["duration"], 1.5)
        self.assertIsNone(parsed[1]["end"])
        holds = check_motion.parse_hold_windows(["1.0:2.5", "8.0:10.0"])
        self.assertTrue(check_motion.is_allowed_hold(parsed[1], holds, media_duration=10.0))
        self.assertFalse(check_motion.is_allowed_hold(parsed[1], holds, media_duration=None))

    def test_parse_ebur128_detects_clipping_and_handles_digital_silence(self):
        clipped = (
            "[Parsed_ebur128_0 @ 0x1] Summary:\n"
            "  Integrated loudness:\n    I:         -14.2 LUFS\n"
            "  True peak:\n    Peak:        0.3 dBFS\n"
        )
        metrics = check_motion.parse_ebur128(clipped)
        self.assertEqual(metrics["integrated_lufs"], -14.2)
        self.assertEqual(metrics["true_peak_dbtp"], 0.3)
        self.assertFalse(metrics["silent_track"])

        silent = (
            "[Parsed_ebur128_0 @ 0x1] Summary:\n"
            "  Integrated loudness:\n    I:         -inf LUFS\n"
            "  True peak:\n    Peak:      -inf dBFS\n"
        )
        silent_metrics = check_motion.parse_ebur128(silent)
        self.assertTrue(silent_metrics["silent_track"])
        self.assertIsNone(silent_metrics["true_peak_dbtp"])

    def test_pam_parser_survives_embedded_p7_bytes_in_pixel_payload(self):
        frame_a = make_pam(2, 2, b"P7\n" + bytes([10, 20, 30, 40, 50, 60, 70, 80, 90]))
        frame_b = make_pam(2, 2, bytes([1, 2, 3]) + b"P7\n" + bytes([4, 5, 6, 7, 8, 9]))
        width, height, pixels = check_motion.parse_last_pam_frame(frame_a + frame_b)
        self.assertEqual((width, height), (2, 2))
        self.assertEqual(pixels, bytes([1, 2, 3]) + b"P7\n" + bytes([4, 5, 6, 7, 8, 9]))

    def test_compare_rgb_frames_flags_exact_and_lossy_duplicate_endpoints(self):
        frame_a = (2, 2, bytes([10, 20, 30] * 4))
        frame_b = (2, 2, bytes([10, 20, 30] * 4))
        frame_lossy = (2, 2, bytes([11, 20, 30] * 4))
        frame_c = (2, 2, bytes([25, 20, 30] * 4))
        dup = check_motion.compare_rgb_frames(frame_a, frame_b)
        self.assertTrue(dup["identical_endpoints"])
        self.assertTrue(dup["duplicate_endpoints"])
        lossy = check_motion.compare_rgb_frames(frame_a, frame_lossy, max_mean_delta=1.0)
        self.assertFalse(lossy["identical_endpoints"])
        self.assertTrue(lossy["duplicate_endpoints"])
        moved = check_motion.compare_rgb_frames(frame_a, frame_c, max_mean_delta=1.0)
        self.assertFalse(moved["duplicate_endpoints"])

    def test_invalid_hold_window_and_noise_rejected(self):
        with self.assertRaises(ValueError):
            check_motion.parse_hold_windows(["5.0:2.0"])
        res = subprocess.run(
            [sys.executable, str(SCRIPT), str(SCRIPT), "--noise", "-60dB,scale=10:10"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 2)

    @unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg required for live synthetic video check")
    def test_live_ffmpeg_catches_frozen_and_lossy_duplicate_loop_and_passes_moving(self):
        with tempfile.TemporaryDirectory() as tmp:
            frozen = Path(tmp) / "frozen.mp4"
            moving = Path(tmp) / "moving.mp4"
            dup_loop = Path(tmp) / "dup_loop.mp4"
            subprocess.run(
                [
                    "ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=c=blue:s=64x64:d=1.5:r=10",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", str(frozen),
                ],
                check=True,
            )
            res_frozen = subprocess.run(
                [sys.executable, str(SCRIPT), str(frozen), "--min-freeze", "0.5", "--check-loop-seam"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_frozen.returncode, 1, res_frozen.stdout + res_frozen.stderr)
            payload = json.loads(res_frozen.stdout)
            self.assertEqual(payload["checks"]["freezes"]["status"], "FAIL")
            self.assertEqual(payload["checks"]["loop_seam"]["status"], "FAIL")

            subprocess.run(
                [
                    "ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=64x64:d=1.5:r=10",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", str(moving),
                ],
                check=True,
            )
            res_moving = subprocess.run(
                [sys.executable, str(SCRIPT), str(moving), "--min-freeze", "0.5", "--check-loop-seam"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_moving.returncode, 0, res_moving.stdout + res_moving.stderr)
            payload_m = json.loads(res_moving.stdout)
            self.assertEqual(payload_m["checks"]["freezes"]["status"], "PASS")
            self.assertEqual(payload_m["checks"]["loop_seam"]["status"], "PASS")

            subprocess.run(
                [
                    "ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=128x128:d=1.5:r=10",
                    "-filter_complex",
                    "[0:v]split[a][b];[b]trim=start_frame=0:end_frame=1,setpts=PTS-STARTPTS[f0];[a][f0]concat=n=2:v=1:a=0[v]",
                    "-map", "[v]", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(dup_loop),
                ],
                check=True,
            )
            res_dup = subprocess.run(
                [sys.executable, str(SCRIPT), str(dup_loop), "--skip-freezes", "--check-loop-seam"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_dup.returncode, 1, res_dup.stdout + res_dup.stderr)
            payload_d = json.loads(res_dup.stdout)
            self.assertEqual(payload_d["checks"]["loop_seam"]["status"], "FAIL")
            self.assertTrue(payload_d["checks"]["loop_seam"]["duplicate_endpoints"])

    def test_detect_cut_blinks_distinguishes_clean_cuts_from_transient_blinks(self):
        yavgs = [
            30, 30, 30, 30,
            210, 210, 210, 20, 210, 210, 210,
            10,
            40, 40, 40, 235, 235, 40, 40, 40,
        ]
        raw = "".join(
            f"frame:{idx} pts:{idx} pts_time:{idx * 0.1:.1f}\nlavfi.signalstats.YAVG={val}\n"
            for idx, val in enumerate(yavgs)
        )
        samples = check_motion.parse_signalstats_yavg(raw)
        self.assertEqual(len(samples), len(yavgs))
        blinks = check_motion.detect_cut_blinks(samples, threshold=20.0, max_blink_frames=2)
        self.assertEqual(len(blinks), 3)
        self.assertEqual((blinks[0]["start_frame"], blinks[0]["frame_count"], blinks[0]["kind"]), (7, 1, "dark_dip"))
        self.assertEqual((blinks[1]["start_frame"], blinks[1]["frame_count"], blinks[1]["kind"]), (11, 1, "dark_dip"))
        self.assertEqual((blinks[2]["start_frame"], blinks[2]["end_frame"], blinks[2]["frame_count"], blinks[2]["kind"]), (15, 16, 2, "bright_flash"))

    @unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg required for live cut-blink check")
    def test_live_ffmpeg_catches_cut_blink_and_passes_clean_hard_cut(self):
        with tempfile.TemporaryDirectory() as tmp:
            clean_cut = Path(tmp) / "clean_cut.mp4"
            blink_cut = Path(tmp) / "blink_cut.mp4"
            subprocess.run(
                [
                    "ffmpeg", "-v", "error",
                    "-f", "lavfi", "-i", "color=c=0x202020:s=64x64:d=0.5:r=10",
                    "-f", "lavfi", "-i", "color=c=0xd0d0d0:s=64x64:d=0.5:r=10",
                    "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0[v]",
                    "-map", "[v]", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(clean_cut),
                ],
                check=True,
            )
            res_clean = subprocess.run(
                [sys.executable, str(SCRIPT), str(clean_cut), "--skip-freezes", "--check-cut-blinks"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_clean.returncode, 0, res_clean.stdout + res_clean.stderr)
            self.assertEqual(json.loads(res_clean.stdout)["checks"]["cut_blinks"]["status"], "PASS")

            subprocess.run(
                [
                    "ffmpeg", "-v", "error",
                    "-f", "lavfi", "-i", "color=c=0x505050:s=64x64:d=0.5:r=10",
                    "-f", "lavfi", "-i", "color=c=0x000000:s=64x64:d=0.1:r=10",
                    "-f", "lavfi", "-i", "color=c=0xd0d0d0:s=64x64:d=0.5:r=10",
                    "-filter_complex", "[0:v][1:v][2:v]concat=n=3:v=1:a=0[v]",
                    "-map", "[v]", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(blink_cut),
                ],
                check=True,
            )
            res_blink = subprocess.run(
                [sys.executable, str(SCRIPT), str(blink_cut), "--skip-freezes", "--check-cut-blinks"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_blink.returncode, 1, res_blink.stdout + res_blink.stderr)
            payload_b = json.loads(res_blink.stdout)
            self.assertEqual(payload_b["checks"]["cut_blinks"]["status"], "FAIL")
            self.assertEqual(payload_b["checks"]["cut_blinks"]["blinks"][0]["kind"], "dark_dip")

    def test_cut_blink_edge_cases_and_cli_validation(self):
        neg_nopts = (
            "frame:0 pts:-2 pts_time:-0.2\nlavfi.signalstats.YAVG=100\n"
            "frame:1 pts:NOPTS pts_time:NOPTS\nlavfi.signalstats.YAVG=10\n"
            "frame:2 pts:2 pts_time:0.2\nlavfi.signalstats.YAVG=100\n"
        )
        parsed = check_motion.parse_signalstats_yavg(neg_nopts)
        self.assertEqual(len(parsed), 3)
        self.assertEqual(parsed[0]["time"], -0.2)
        self.assertIsNone(parsed[1]["time"])
        blinks_neg = check_motion.detect_cut_blinks(parsed)
        self.assertEqual(len(blinks_neg), 1)
        self.assertEqual(blinks_neg[0]["kind"], "dark_dip")

        spaced = [{"frame": i, "time": i * 0.1, "yavg": v} for i, v in enumerate([100, 10, 100, 10, 100])]
        blinks_spaced = check_motion.detect_cut_blinks(spaced)
        self.assertEqual([(b["start_frame"], b["kind"]) for b in blinks_spaced], [(1, "dark_dip"), (3, "dark_dip")])

        asym_a = [{"frame": i, "time": i * 0.1, "yavg": v} for i, v in enumerate([100, 10, 45, 100])]
        asym_b = [{"frame": i, "time": i * 0.1, "yavg": v} for i, v in enumerate([100, 45, 10, 100])]
        res_a = check_motion.detect_cut_blinks(asym_a)
        res_b = check_motion.detect_cut_blinks(asym_b)
        self.assertEqual((len(res_a), res_a[0]["frame_count"]), (1, 2))
        self.assertEqual((len(res_b), res_b[0]["frame_count"]), (1, 2))

        three_frame_shot = [{"frame": i, "time": i * 0.1, "yavg": v} for i, v in enumerate([100, 10, 10, 10, 100])]
        self.assertEqual(check_motion.detect_cut_blinks(three_frame_shot, max_blink_frames=2), [])

        for bad_args in (
            ["--skip-freezes", "--check-cut-blinks", "--blink-threshold", "0"],
            ["--skip-freezes", "--check-cut-blinks", "--blink-threshold", "nan"],
            ["--skip-freezes", "--check-cut-blinks", "--blink-threshold", "inf"],
            ["--skip-freezes", "--check-cut-blinks", "--blink-max-frames", "0"],
            ["--min-freeze", "nan"],
        ):
            res = subprocess.run(
                [sys.executable, str(SCRIPT), str(SCRIPT), *bad_args],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 2, bad_args)

    @unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg required for live 10-bit and short-clip checks")
    def test_live_ffmpeg_10bit_normalization_and_short_clip_unavailable(self):
        with tempfile.TemporaryDirectory() as tmp:
            ten_bit = Path(tmp) / "ten_bit.mp4"
            short_clip = Path(tmp) / "short.mp4"
            subprocess.run(
                [
                    "ffmpeg", "-v", "error",
                    "-f", "lavfi", "-i", "color=c=0x505050:s=64x64:d=0.4:r=10",
                    "-f", "lavfi", "-i", "color=c=0x585858:s=64x64:d=0.1:r=10",
                    "-f", "lavfi", "-i", "color=c=0x505050:s=64x64:d=0.4:r=10",
                    "-filter_complex", "[0:v][1:v][2:v]concat=n=3:v=1:a=0,format=yuv420p10le[v]",
                    "-map", "[v]", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p10le", str(ten_bit),
                ],
                check=True,
            )
            res_10 = subprocess.run(
                [sys.executable, str(SCRIPT), str(ten_bit), "--skip-freezes", "--check-cut-blinks"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_10.returncode, 0, res_10.stdout + res_10.stderr)

            subprocess.run(
                [
                    "ffmpeg", "-v", "error",
                    "-f", "lavfi", "-i", "color=c=0x505050:s=64x64:d=0.2:r=10",
                    "-frames:v", "2", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(short_clip),
                ],
                check=True,
            )
            res_short = subprocess.run(
                [sys.executable, str(SCRIPT), str(short_clip), "--skip-freezes", "--check-cut-blinks"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_short.returncode, 2, res_short.stdout + res_short.stderr)
            self.assertEqual(json.loads(res_short.stdout)["checks"]["cut_blinks"]["status"], "UNAVAILABLE")

    def test_audio_ebur128_lra_and_silencedetect_parsers_and_validation(self):
        lra_stderr = (
            "[Parsed_ebur128_0 @ 0x1] Summary:\n"
            "  Integrated loudness:\n    I:         -16.5 LUFS\n"
            "  Loudness range:\n    LRA:         6.4 LU\n"
            "  True peak:\n    Peak:       -1.5 dBFS\n"
        )
        metrics = check_motion.parse_ebur128(lra_stderr)
        self.assertEqual(metrics["lra_lu"], 6.4)
        self.assertEqual(metrics["integrated_lufs"], -16.5)

        silence_stderr = (
            "[silencedetect @ 0x1] silence_start: 1.0\n"
            "[silencedetect @ 0x1] silence_end: 3.0 | silence_duration: 2.0\n"
        )
        silences = check_motion.parse_silencedetect(silence_stderr)
        self.assertEqual(silences, [{"start": 1.0, "end": 3.0, "duration": 2.0}])

        for bad_args in (
            ["--min-lufs", "-10", "--max-lufs", "-20"],
            ["--max-lra", "-1"],
            ["--min-silence-sec", "0"],
            ["--max-lufs", "nan"],
        ):
            res = subprocess.run(
                [sys.executable, str(SCRIPT), str(SCRIPT), *bad_args],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 2, bad_args)

    @unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg required for live audio loudness and silence checks")
    def test_live_ffmpeg_audio_silent_fail_lufs_lra_and_silence_hold(self):
        with tempfile.TemporaryDirectory() as tmp:
            silent_mp4 = Path(tmp) / "silent.mp4"
            tone_mp4 = Path(tmp) / "tone_gap.mp4"
            subprocess.run(
                [
                    "ffmpeg", "-v", "error",
                    "-f", "lavfi", "-i", "testsrc2=s=64x64:d=1.0:r=10",
                    "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono",
                    "-t", "1.0", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(silent_mp4),
                ],
                check=True,
            )
            res_default = subprocess.run(
                [sys.executable, str(SCRIPT), str(silent_mp4), "--skip-freezes", "--check-audio-peak"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res_default.returncode, 0, res_default.stdout + res_default.stderr)

            res_strict = subprocess.run(
                [sys.executable, str(SCRIPT), str(silent_mp4), "--skip-freezes", "--fail-on-silent"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res_strict.returncode, 1, res_strict.stdout + res_strict.stderr)
            self.assertEqual(json.loads(res_strict.stdout)["checks"]["audio_peak"]["status"], "FAIL")

            subprocess.run(
                [
                    "ffmpeg", "-v", "error",
                    "-f", "lavfi", "-i", "testsrc2=s=64x64:d=3.0:r=10",
                    "-f", "lavfi", "-i", "sine=f=440:r=48000:d=1.0",
                    "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono:d=1.2",
                    "-f", "lavfi", "-i", "sine=f=440:r=48000:d=0.8",
                    "-filter_complex", "[1:a]volume=2.0[a1];[3:a]volume=2.0[a3];[a1][2:a][a3]concat=n=3:v=0:a=1[a]",
                    "-map", "0:v", "-map", "[a]", "-t", "3.0",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(tone_mp4),
                ],
                check=True,
            )
            res_silence_fail = subprocess.run(
                [
                    sys.executable, str(SCRIPT), str(tone_mp4), "--skip-freezes",
                    "--min-lufs", "-28.0", "--max-lufs", "-6.0", "--max-lra", "25.0",
                    "--check-silence", "--min-silence-sec", "0.8",
                ],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res_silence_fail.returncode, 1, res_silence_fail.stdout + res_silence_fail.stderr)
            self.assertEqual(json.loads(res_silence_fail.stdout)["checks"]["audio_silence"]["status"], "FAIL")

            res_silence_hold = subprocess.run(
                [
                    sys.executable, str(SCRIPT), str(tone_mp4), "--skip-freezes",
                    "--min-lufs", "-28.0", "--max-lufs", "-6.0", "--max-lra", "25.0",
                    "--check-silence", "--min-silence-sec", "0.8", "--allow-hold", "0.9:2.3",
                ],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res_silence_hold.returncode, 0, res_silence_hold.stdout + res_silence_hold.stderr)

            res_lufs_fail = subprocess.run(
                [
                    sys.executable, str(SCRIPT), str(tone_mp4), "--skip-freezes",
                    "--min-lufs", "-8.0", "--max-lufs", "-4.0",
                ],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res_lufs_fail.returncode, 1, res_lufs_fail.stdout + res_lufs_fail.stderr)
            self.assertEqual(json.loads(res_lufs_fail.stdout)["checks"]["audio_peak"]["status"], "FAIL")


if __name__ == "__main__":
    unittest.main()
