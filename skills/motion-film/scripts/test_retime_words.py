#!/usr/bin/env python3
"""Tests for motion-film/scripts/retime_words.py monotone word-anchor retiming."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest

SCRIPT_DIR = str(Path(__file__).resolve().parent)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import retime_words


class RetimeWordsTests(unittest.TestCase):
    def test_remaps_cues_monotonically_with_minor_insertion(self) -> None:
        scratch = [
            {"word": "Click", "start": 0.0, "end": 0.3},
            {"word": "open", "start": 0.4, "end": 0.7},
            {"word": "settings", "start": 0.8, "end": 1.3},
            {"word": "now.", "start": 1.4, "end": 1.8},
        ]
        final = [
            {"word": "Click", "start": 0.2, "end": 0.5},
            {"word": "to", "start": 0.55, "end": 0.7},
            {"word": "open", "start": 0.8, "end": 1.2},
            {"word": "settings", "start": 1.4, "end": 2.0},
            {"word": "now", "start": 2.1, "end": 2.5},
        ]
        cues = [
            {"id": "reveal_panel", "time": 0.4},
            {"id": "highlight_row", "start": 0.8, "end": 1.6},
        ]
        res = retime_words.align_transcripts(scratch, final, cues_raw=cues)
        self.assertEqual(res["status"], "PASS")
        self.assertEqual(res["coverage_ratio"], 1.0)
        remapped = res["remapped_cues"]
        self.assertAlmostEqual(remapped[0]["time"], 0.8, places=4)
        self.assertAlmostEqual(remapped[1]["start"], 1.4, places=4)
        self.assertGreater(remapped[1]["end"], remapped[1]["start"])
        self.assertLessEqual(remapped[1]["end"], 2.5)

    def test_fails_on_long_unmatched_span_or_low_coverage(self) -> None:
        scratch = [
            {"word": "First", "start": 0.0, "end": 0.4},
            {"word": "rewrite", "start": 0.5, "end": 3.2},
            {"word": "end", "start": 3.3, "end": 3.6},
        ]
        final = [
            {"word": "First", "start": 0.0, "end": 0.4},
            {"word": "totally", "start": 0.5, "end": 1.6},
            {"word": "different", "start": 1.7, "end": 3.1},
            {"word": "end", "start": 3.2, "end": 3.5},
        ]
        res = retime_words.align_transcripts(scratch, final, min_coverage=0.8, max_unmatched_sec=2.0)
        self.assertEqual(res["status"], "FAIL")
        self.assertTrue(any("coverage" in f for f in res["failures"]))
        self.assertTrue(any("exceed" in f for f in res["failures"]))

    def test_cli_exits_zero_on_valid_alignment(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            s_path = root / "s.json"
            f_path = root / "f.json"
            c_path = root / "c.json"
            o_path = root / "out.json"
            s_path.write_text(json.dumps({"words": [{"word": "hello", "start": 0.0, "end": 0.5}, {"word": "world", "start": 0.6, "end": 1.0}]}))
            f_path.write_text(json.dumps({"words": [{"word": "hello", "start": 0.1, "end": 0.6}, {"word": "world", "start": 0.9, "end": 1.4}]}))
            c_path.write_text(json.dumps([{"id": "hit", "time": 0.3}]))
            rc = retime_words.main(["--scratch", str(s_path), "--final", str(f_path), "--cues", str(c_path), "--out", str(o_path)])
            self.assertEqual(rc, 0)
            written = json.loads(o_path.read_text())
            self.assertEqual(written["status"], "PASS")
            self.assertAlmostEqual(written["remapped_cues"][0]["time"], 0.5, places=4)


if __name__ == "__main__":
    unittest.main()
