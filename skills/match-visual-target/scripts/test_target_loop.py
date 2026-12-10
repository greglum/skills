"""Planted-defect unit tests for match-visual-target/scripts/target_loop.py."""

from __future__ import annotations

import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

SCRIPT = Path(__file__).with_name("target_loop.py")
sys.path.insert(0, str(SCRIPT.parent))
import target_loop


def write_png(path: Path, rgb: tuple[int, int, int]) -> Path:
    r, g, b = rgb
    raw = b"".join(b"\x00" + bytes([r, g, b, 255]) * 4 for _ in range(4))

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", 4, 4, 8, 6, 0, 0, 0)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
    return path


def make_rubric() -> dict:
    return {
        "criteria": [
            {"id": "composition", "max": 2.0},
            {"id": "lighting", "max": 2.0},
            {"id": "materials", "max": 2.0},
            {"id": "detail", "max": 2.0},
        ],
        "scale_to": 10.0,
        "bar": 8.0,
        "step": 0.5,
        "noise": 0.5,
        "stall_rounds": 2,
        "max_rounds": 6,
    }


def make_judges(j1_scores: dict, j2_scores: dict, fault_region: str = "front wall") -> list[dict]:
    fault = [{"view": "hero", "region": fault_region, "problem": "too dark", "concrete_fix": "add fill"}]
    return [
        {"judge_id": "j1", "model": "m1", "family": "famA", "independent": True, "scores": j1_scores, "faults": fault, "total": 999},
        {"judge_id": "j2", "model": "m2", "family": "famB", "independent": True, "scores": j2_scores, "faults": fault, "total": 999},
    ]


class TargetLoopTests(unittest.TestCase):
    def test_recomputes_normalized_totals_enforces_min_and_detects_pivot_then_stall(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = write_png(root / "target.png", (10, 20, 30))
            cap1 = write_png(root / "r1.png", (40, 50, 60))
            cap2 = write_png(root / "r2.png", (45, 55, 65))
            cap3 = write_png(root / "r3.png", (50, 60, 70))
            state_path = root / "state.json"

            ctx = {"viewport": {"width": 1280, "height": 720}, "theme": "dark", "state": "idle"}
            target_loop.lock_state(state_path, {"hero": target}, make_rubric(), context_data=ctx)

            s_half = {"composition": 1.0, "lighting": 1.0, "materials": 1.0, "detail": 1.0}
            s_good = {"composition": 1.5, "lighting": 1.5, "materials": 1.5, "detail": 1.5}
            s_flat = {"composition": 1.5, "lighting": 1.5, "materials": 1.5, "detail": 1.0}

            d1 = target_loop.record_round(state_path, 1, {"context": ctx, "views": {"hero": str(cap1)}}, make_judges(s_good, s_half, "roof"))
            self.assertEqual(d1["round_score"], 5.0)
            self.assertEqual(d1["action"], "keep")
            self.assertTrue(d1["independent_panel"])

            d2 = target_loop.record_round(state_path, 2, {"context": ctx, "views": {"hero": str(cap2)}}, make_judges(s_good, s_flat, "window"))
            self.assertEqual(d2["round_score"], 6.875)
            self.assertEqual(d2["action"], "keep")

            d3 = target_loop.record_round(state_path, 3, {"context": ctx, "views": {"hero": str(cap3)}}, make_judges(s_flat, s_flat, "window"))
            self.assertEqual(d3["action"], "pivot")

            d4 = target_loop.record_round(state_path, 4, {"context": ctx, "views": {"hero": str(cap3)}}, make_judges(s_flat, s_flat, "window"), pivot_applied=True)
            self.assertEqual(d4["action"], "stalled-ask-user")

    def test_no_round_up_near_bar_and_triggers_pair_needed_on_noisy_spread(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = write_png(root / "target.png", (10, 20, 30))
            cap1 = write_png(root / "r1.png", (40, 50, 60))
            cap2 = write_png(root / "r2.png", (41, 51, 61))
            state_path = root / "state.json"

            rubric = make_rubric()
            target_loop.lock_state(state_path, {"hero": target}, rubric)
            s_7_5 = {"composition": 1.5, "lighting": 1.5, "materials": 1.5, "detail": 1.5}
            s_7_9 = {"composition": 1.6, "lighting": 1.6, "materials": 1.6, "detail": 1.52}
            s_9_0 = {"composition": 1.8, "lighting": 1.8, "materials": 1.8, "detail": 1.8}

            d1 = target_loop.record_round(state_path, 1, {"views": {"hero": str(cap1)}}, make_judges(s_7_5, s_7_5))
            self.assertEqual(d1["round_score"], 7.5)
            self.assertEqual(d1["action"], "keep")

            d2 = target_loop.record_round(state_path, 2, {"views": {"hero": str(cap2)}}, make_judges(s_9_0, s_7_9))
            self.assertLess(d2["round_score"], 8.0)
            self.assertEqual(d2["action"], "pair-needed")

    def test_pair_key_outside_packet_dir_and_board_overwrite_and_context_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            left = write_png(root / "left.png", (10, 20, 30))
            right = write_png(root / "right.png", (70, 80, 90))
            pkt = root / "packet"

            with self.assertRaises(ValueError):
                target_loop.pair_images(left, right, pkt, pkt / "key.json", seed=42)

            key = root / "key.json"
            res = target_loop.pair_images(left, right, pkt, key, seed=42)
            self.assertTrue(Path(res["packets"]["X"]).is_file())
            self.assertTrue(Path(res["packets"]["Y"]).is_file())
            revealed = target_loop.unpair_winner(key, "X")
            self.assertIn(revealed["side"], ("left", "right"))

            state_path = root / "state.json"
            ctx = {"viewport": {"width": 100, "height": 100}, "theme": "light", "state": "open"}
            target_loop.lock_state(state_path, {"hero": left}, make_rubric(), context_data=ctx)
            with self.assertRaises(ValueError):
                target_loop.record_round(
                    state_path,
                    1,
                    {"context": {"viewport": {"width": 200, "height": 100}, "theme": "light", "state": "open"}, "views": {"hero": str(right)}},
                    make_judges({"composition": 2, "lighting": 2, "materials": 2, "detail": 2}, {"composition": 2, "lighting": 2, "materials": 2, "detail": 2}),
                )

            target_loop.record_round(
                state_path,
                1,
                {"context": ctx, "views": {"hero": str(right)}},
                make_judges({"composition": 2, "lighting": 2, "materials": 2, "detail": 2}, {"composition": 2, "lighting": 2, "materials": 2, "detail": 2}),
            )
            board = root / "board.html"
            out = target_loop.build_board(state_path, board)
            self.assertEqual(out["status"], "PASS")
            self.assertIn("data:image/png;base64,", board.read_text(encoding="utf-8"))
            with self.assertRaises(FileExistsError):
                target_loop.build_board(state_path, board)

            cli = subprocess.run(
                [sys.executable, "-B", str(SCRIPT), "decide", "--state", str(state_path)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(cli.returncode, 0, cli.stderr)
            self.assertEqual(json.loads(cli.stdout)["action"], "done")


if __name__ == "__main__":
    unittest.main()
