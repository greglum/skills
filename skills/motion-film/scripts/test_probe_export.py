"""Protect against a correct container hiding shortened or absent film streams."""

from copy import deepcopy
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest

from probe_export import check_faststart, inspect, inspect_cadence


def _atom(fourcc: str, payload: bytes) -> bytes:
    return struct.pack(">I4s", 8 + len(payload), fourcc.encode("ascii")) + payload


class DeliveryContractTests(unittest.TestCase):
    def setUp(self):
        self.contract = dict(width=1920, height=1080, fps=30000 / 1001,
                             duration=10, require_audio=True)
        self.probe = {"format": {"duration": "10.01"}, "streams": [
            {"codec_type": "video", "width": 1920, "height": 1080,
             "avg_frame_rate": "30000/1001", "duration": "10.01", "start_time": "0"},
            {"codec_type": "audio", "duration": "10", "start_time": "0"}]}

    def test_correct_container_does_not_hide_truncated_streams(self):
        self.assertEqual(inspect(self.probe, **self.contract)["status"], "PASS")
        for index in (0, 1):
            with self.subTest(stream=index):
                probe = deepcopy(self.probe)
                probe["streams"][index]["duration"] = "7"
                self.assertEqual(inspect(probe, **self.contract)["status"], "FAIL")

    def test_missing_required_audio_is_a_failure(self):
        self.probe["streams"].pop()
        self.assertEqual(inspect(self.probe, **self.contract)["status"], "FAIL")

    def test_unknown_stream_timing_is_not_a_pass(self):
        for value in (None, "N/A", "NaN", "Infinity"):
            with self.subTest(value=value):
                self.probe["streams"][0]["duration"] = value
                self.assertEqual(inspect(self.probe, **self.contract)["status"], "UNAVAILABLE")

    def test_timestamps_can_supply_duration_without_container_fallback(self):
        stream = self.probe["streams"][0]
        del stream["duration"]
        stream.update(duration_ts=300000, time_base="1/30000")
        self.assertEqual(inspect(self.probe, **self.contract)["status"], "PASS")

    def test_rate_change_and_audio_offset_are_not_valid_delivery(self):
        for index, field, value in ((0, "avg_frame_rate", "15/1"), (1, "start_time", "0.5")):
            with self.subTest(field=field):
                probe = deepcopy(self.probe)
                probe["streams"][index][field] = value
                self.assertEqual(inspect(probe, **self.contract)["status"], "FAIL")

    def test_require_bt709_and_color_range(self):
        probe = deepcopy(self.probe)
        self.assertEqual(inspect(probe, require_bt709=True, **self.contract)["status"], "UNAVAILABLE")
        probe["streams"][0].update(
            color_space="smpte170m", color_primaries="bt709", color_transfer="bt709", color_range="tv"
        )
        self.assertEqual(inspect(probe, require_bt709=True, color_range="tv", **self.contract)["status"], "FAIL")
        probe["streams"][0]["color_space"] = "bt709"
        self.assertEqual(inspect(probe, require_bt709=True, color_range="tv", **self.contract)["status"], "PASS")
        self.assertEqual(inspect(probe, require_bt709=True, color_range="pc", **self.contract)["status"], "FAIL")

    def test_inspect_cadence_and_faststart_atom_order(self):
        cfr_frames = {"frames": [{"best_effort_timestamp_time": str(i * 0.1)} for i in range(6)]}
        self.assertEqual(inspect_cadence(cfr_frames, fps=10.0)["status"], "PASS")

        vfr_frames = {
            "frames": [
                {"best_effort_timestamp_time": "0.0"},
                {"best_effort_timestamp_time": "0.1"},
                {"best_effort_timestamp_time": "0.28"},
            ]
        }
        self.assertEqual(inspect_cadence(vfr_frames, fps=10.0)["status"], "FAIL")

        non_mono = {
            "frames": [
                {"best_effort_timestamp_time": "0.0"},
                {"best_effort_timestamp_time": "0.2"},
                {"best_effort_timestamp_time": "0.1"},
            ]
        }
        self.assertEqual(inspect_cadence(non_mono, fps=10.0)["status"], "FAIL")
        self.assertEqual(inspect_cadence({"frames": [{"best_effort_timestamp_time": "0.0"}]}, fps=10.0)["status"], "UNAVAILABLE")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fast = root / "fast.mp4"
            slow = root / "slow.mp4"
            other = root / "blob.bin"
            fast.write_bytes(_atom("ftyp", b"isom") + _atom("moov", b"\x00" * 8) + _atom("mdat", b"\x00" * 16))
            slow.write_bytes(_atom("ftyp", b"isom") + _atom("mdat", b"\x00" * 16) + _atom("moov", b"\x00" * 8))
            other.write_bytes(b"\x1a\x45\xdf\xa3" + b"\x00" * 32)
            self.assertEqual(check_faststart(fast)["status"], "PASS")
            self.assertEqual(check_faststart(slow)["status"], "FAIL")
            self.assertEqual(check_faststart(other)["status"], "UNAVAILABLE")

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg and ffprobe required")
    def test_live_ffmpeg_faststart_and_cadence_cli(self):
        script = Path(__file__).with_name("probe_export.py")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fast_mp4 = root / "fast_cfr.mp4"
            slow_mp4 = root / "slow_cfr.mp4"
            subprocess.run(
                [
                    "ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=64x64:d=0.6:r=10",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(fast_mp4),
                ],
                check=True,
            )
            subprocess.run(
                [
                    "ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=64x64:d=0.6:r=10",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", str(slow_mp4),
                ],
                check=True,
            )
            res_pass = subprocess.run(
                [
                    sys.executable, str(script), str(fast_mp4),
                    "--width", "64", "--height", "64", "--fps", "10", "--duration", "0.6",
                    "--check-cadence", "--require-faststart",
                ],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res_pass.returncode, 0, res_pass.stdout + res_pass.stderr)

            res_fail = subprocess.run(
                [
                    sys.executable, str(script), str(slow_mp4),
                    "--width", "64", "--height", "64", "--fps", "10", "--duration", "0.6",
                    "--check-cadence", "--require-faststart",
                ],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res_fail.returncode, 1, res_fail.stdout + res_fail.stderr)


if __name__ == "__main__":
    unittest.main()
