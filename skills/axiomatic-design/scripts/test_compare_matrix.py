"""Tests for before/after comparison mode (--compare) in analyze_matrix.py."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from test_analyze_matrix import SCRIPT, _make_doc


class CompareMatrixTests(unittest.TestCase):
    """Verify --compare deltas, cheat guards, and Markdown comparison sections."""

    def _cell(self, fr_id: str, dp_id: str, status: str = "verified", effect: str = "") -> dict[str, str]:
        cell = {"fr": fr_id, "dp": dp_id, "status": status, "evidence": f"{fr_id.lower()}.py:1"}
        if effect:
            cell["observable_effect"] = effect
        return cell

    def _run_compare(self, before_doc: object, after_doc: object, *extra_args: str) -> tuple[int, str, str]:
        with tempfile.TemporaryDirectory() as tmp:
            b_path = Path(tmp) / "before.json"
            a_path = Path(tmp) / "after.json"
            b_path.write_text(json.dumps(before_doc), encoding="utf-8")
            a_path.write_text(json.dumps(after_doc), encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, "-B", "-I", str(SCRIPT), str(a_path), "--compare", str(b_path), *extra_args],
                capture_output=True,
                text=True,
                check=False,
            )
            return proc.returncode, proc.stdout, proc.stderr

    def test_compare_coupled_to_lower_triangular_returns_zero(self) -> None:
        c = self._cell
        before = _make_doc(3, 3, [c("FR1", "DP1"), c("FR1", "DP2", effect="DP2->FR1"), c("FR2", "DP1", effect="DP1->FR2"), c("FR2", "DP2"), c("FR3", "DP2"), c("FR3", "DP3")])
        after = _make_doc(3, 3, [c("FR1", "DP1"), c("FR2", "DP1"), c("FR2", "DP2"), c("FR3", "DP2"), c("FR3", "DP3")])
        code, out, err = self._run_compare(before, after)
        self.assertEqual(code, 0, err)
        comp = json.loads(out)["comparison"]
        self.assertEqual((comp["before_classification"], comp["after_classification"]), ("coupled", "lower_triangular"))
        self.assertTrue(comp["fr_set_preserved"] and comp["improved"])
        self.assertEqual(comp["eliminated_above_diagonal"], [{"fr": "FR1", "dp": "DP2", "kind": "irreducible_cycle"}])
        self.assertEqual((comp["introduced_above_diagonal"], comp["scc_delta"], comp["findings"]), ([], -2, []))

    def test_compare_rejects_removed_fr_cheat(self) -> None:
        c = self._cell
        before = _make_doc(3, 3, [c("FR1", "DP1"), c("FR1", "DP3", effect="DP3->FR1"), c("FR2", "DP2"), c("FR3", "DP1", effect="DP1->FR3"), c("FR3", "DP3")])
        after = _make_doc(2, 2, [c("FR1", "DP1"), c("FR2", "DP2")])
        code, out, err = self._run_compare(before, after)
        self.assertEqual(code, 1, err)
        comp = json.loads(out)["comparison"]
        self.assertFalse(comp["fr_set_preserved"] or comp["improved"])
        self.assertEqual(comp["removed_frs"], ["FR3"])
        self.assertIn("fr_removed", {f["code"] for f in comp["findings"]})

    def test_compare_rejects_introduced_above_diagonal_cell(self) -> None:
        c = self._cell
        before = _make_doc(3, 3, [c("FR1", "DP1"), c("FR2", "DP2"), c("FR3", "DP3")])
        after = _make_doc(3, 3, [c("FR1", "DP1"), c("FR1", "DP3", effect="DP3->FR1"), c("FR2", "DP2"), c("FR3", "DP3")])
        code, out, err = self._run_compare(before, after)
        self.assertEqual(code, 1, err)
        comp = json.loads(out)["comparison"]
        self.assertEqual(comp["introduced_above_diagonal"], [{"fr": "FR1", "dp": "DP3", "kind": "order_only"}])
        self.assertIn("introduced_above_diagonal", {f["code"] for f in comp["findings"]})

    def test_compare_rejects_verified_to_uncertain_downgrade(self) -> None:
        c = self._cell
        before = _make_doc(2, 2, [c("FR1", "DP1"), c("FR1", "DP2", effect="DP2->FR1"), c("FR2", "DP1", effect="DP1->FR2"), c("FR2", "DP2")])
        after = _make_doc(2, 2, [c("FR1", "DP1"), c("FR1", "DP2", "uncertain", "DP2->FR1"), c("FR2", "DP1"), c("FR2", "DP2")])
        code, out, err = self._run_compare(before, after)
        self.assertEqual(code, 1, err)
        comp = json.loads(out)["comparison"]
        self.assertEqual((comp["uncertain_delta"], comp["downgraded_to_uncertain"]), (1, [{"fr": "FR1", "dp": "DP2"}]))
        self.assertIn("uncertain_increased", {f["code"] for f in comp["findings"]})

    def test_compare_rejects_uncertain_swap_and_coupled_redundant_dps(self) -> None:
        c = self._cell
        b_swap = _make_doc(2, 2, [c("FR1", "DP1"), c("FR1", "DP2", "uncertain", "U"), c("FR2", "DP2")])
        a_swap = _make_doc(2, 2, [c("FR1", "DP1"), c("FR2", "DP1", "uncertain", "Swapped"), c("FR2", "DP2")])
        code, out, _ = self._run_compare(b_swap, a_swap)
        self.assertEqual(code, 1)
        self.assertIn("uncertain_increased", {f["code"] for f in json.loads(out)["comparison"]["findings"]})

        b_coup = _make_doc(2, 2, [c("FR1", "DP1"), c("FR1", "DP2", effect="x"), c("FR2", "DP1", effect="y"), c("FR2", "DP2")])
        a_red = _make_doc(2, 3, [c("FR1", "DP1"), c("FR1", "DP2", effect="x"), c("FR2", "DP1", effect="y"), c("FR2", "DP2")])
        code_r, out_r, _ = self._run_compare(b_coup, a_red, "--format", "markdown")
        self.assertEqual(code_r, 1)
        self.assertIn("### Before vs After Comparison", out_r)
        self.assertIn("**Improved Without Regression:** no", out_r)
        self.assertIn("still_coupled", out_r)
        code_j, out_j, _ = self._run_compare(b_coup, a_red)
        self.assertEqual(code_j, 1)
        self.assertFalse(json.loads(out_j)["comparison"]["improved"])


if __name__ == "__main__":
    unittest.main()
