"""Unit and planted-defect tests for analyze_matrix.py."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
SCRIPT = SCRIPTS_DIR / "analyze_matrix.py"
EXAMPLE_JSON = SCRIPTS_DIR.parent / "assets" / "example-matrix.json"


def _make_doc(
    fr_count: int,
    dp_count: int,
    cells: list[dict[str, str]],
    constraints: list[dict[str, str]] | None = None,
) -> dict[str, object]:
    doc: dict[str, object] = {
        "version": 1,
        "project": "test-fixture",
        "frs": [{"id": f"FR{i}", "name": f"Perform capability {i}", "source": f"mod_{i}.py:10"} for i in range(1, fr_count + 1)],
        "dps": [{"id": f"DP{j}", "name": f"Module{j}", "source": f"mod_{j}.py:10"} for j in range(1, dp_count + 1)],
        "cells": cells,
    }
    if constraints is not None:
        doc["constraints"] = constraints
    return doc


class AnalyzeMatrixTests(unittest.TestCase):
    """Verify matrix classification, canonical reordering, Hall/Tarjan witnesses, and CLI safety."""

    def _run_doc(self, doc: object, *extra_args: str) -> tuple[int, str, str]:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "matrix.json"
            if isinstance(doc, str):
                target.write_text(doc, encoding="utf-8")
            else:
                target.write_text(json.dumps(doc), encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, "-B", "-I", str(SCRIPT), str(target), *extra_args],
                capture_output=True,
                text=True,
                check=False,
            )
            return proc.returncode, proc.stdout, proc.stderr

    def test_clean_diagonal_returns_zero(self) -> None:
        doc = _make_doc(2, 2, [
            {"fr": "FR1", "dp": "DP1", "evidence": "a.py:1"},
            {"fr": "FR2", "dp": "DP2", "evidence": "b.py:1"},
        ])
        code, out, err = self._run_doc(doc)
        self.assertEqual(code, 0, err)
        report = json.loads(out)
        self.assertEqual(report["status"], "clean")
        self.assertEqual(report["canonical_classification"], "diagonal")
        self.assertFalse(report["reordering_needed"])
        self.assertEqual(report["submitted_above_diagonal"], [])

    def test_clean_lower_triangular_returns_zero(self) -> None:
        doc = _make_doc(3, 3, [
            {"fr": "FR1", "dp": "DP1", "evidence": "a.py:1"},
            {"fr": "FR2", "dp": "DP1", "evidence": "b.py:5"},
            {"fr": "FR2", "dp": "DP2", "evidence": "b.py:1"},
            {"fr": "FR3", "dp": "DP2", "evidence": "c.py:7"},
            {"fr": "FR3", "dp": "DP3", "evidence": "c.py:1"},
        ])
        code, out, err = self._run_doc(doc)
        self.assertEqual(code, 0, err)
        report = json.loads(out)
        self.assertEqual(report["status"], "clean")
        self.assertEqual(report["submitted_shape"], "lower_triangular")
        self.assertEqual(report["canonical_classification"], "lower_triangular")
        self.assertFalse(report["reordering_needed"])

    def test_upper_triangular_false_alarm_is_order_only(self) -> None:
        doc = _make_doc(2, 2, [
            {"fr": "FR1", "dp": "DP1", "evidence": "a.py:1"},
            {"fr": "FR1", "dp": "DP2", "evidence": "a.py:9", "observable_effect": "Changing DP2 changes FR1 formatting."},
            {"fr": "FR2", "dp": "DP2", "evidence": "b.py:1"},
        ])
        code, out, _ = self._run_doc(doc)
        self.assertEqual(code, 1)
        report = json.loads(out)
        self.assertEqual(report["status"], "findings")
        self.assertEqual(report["submitted_shape"], "upper_triangular")
        self.assertEqual(report["canonical_classification"], "lower_triangular")
        self.assertTrue(report["reordering_needed"])
        self.assertEqual(report["verified"]["canonical_fr_ids"], ["FR2", "FR1"])
        self.assertEqual(report["verified"]["canonical_dp_ids"], ["DP2", "DP1"])
        self.assertEqual(len(report["submitted_above_diagonal"]), 1)
        self.assertEqual(report["submitted_above_diagonal"][0]["kind"], "order_only")
        self.assertEqual(report["canonical_above_diagonal"], [])

    def test_swapped_diagonal_reorders_to_diagonal(self) -> None:
        doc = _make_doc(2, 2, [
            {"fr": "FR1", "dp": "DP2", "evidence": "a.py:1", "observable_effect": "DP2 owns FR1 output."},
            {"fr": "FR2", "dp": "DP1", "evidence": "b.py:1"},
        ])
        code, out, _ = self._run_doc(doc)
        self.assertEqual(code, 1)
        report = json.loads(out)
        self.assertEqual(report["submitted_shape"], "zero_diagonal")
        self.assertEqual(report["canonical_classification"], "diagonal")
        self.assertTrue(report["reordering_needed"])
        self.assertEqual(report["submitted_above_diagonal"][0]["kind"], "order_only")

    def test_two_by_two_coupled_cycle_reports_scc_and_witness(self) -> None:
        doc = _make_doc(2, 2, [
            {"fr": "FR1", "dp": "DP1", "evidence": "a.py:1"},
            {"fr": "FR1", "dp": "DP2", "evidence": "a.py:8", "observable_effect": "Changing DP2 breaks FR1."},
            {"fr": "FR2", "dp": "DP1", "evidence": "b.py:8", "observable_effect": "Changing DP1 breaks FR2."},
            {"fr": "FR2", "dp": "DP2", "evidence": "b.py:1"},
        ])
        code, out, _ = self._run_doc(doc)
        self.assertEqual(code, 1)
        report = json.loads(out)
        self.assertEqual(report["canonical_classification"], "coupled")
        blocks = report["verified"]["coupled_blocks"]
        self.assertEqual(len(blocks), 1)
        self.assertEqual(blocks[0]["frs"], ["FR1", "FR2"])
        above = report["canonical_above_diagonal"]
        self.assertEqual(len(above), 1)
        self.assertEqual(above[0]["kind"], "irreducible_cycle")
        self.assertEqual(len(above[0]["cycle_witness"]["edges"]), 2)

    def test_hidden_three_cycle_extracts_exact_three_edge_witness(self) -> None:
        doc = _make_doc(3, 3, [
            {"fr": "FR1", "dp": "DP1", "evidence": "a.py:1"},
            {"fr": "FR1", "dp": "DP2", "evidence": "a.py:4", "observable_effect": "DP2 mutates shared state read by FR1."},
            {"fr": "FR2", "dp": "DP2", "evidence": "b.py:1"},
            {"fr": "FR2", "dp": "DP3", "evidence": "b.py:4", "observable_effect": "DP3 overrides FR2 threshold."},
            {"fr": "FR3", "dp": "DP1", "evidence": "c.py:4", "observable_effect": "DP1 seeds FR3 lookup key."},
            {"fr": "FR3", "dp": "DP3", "evidence": "c.py:1"},
        ])
        code, out, _ = self._run_doc(doc)
        self.assertEqual(code, 1)
        report = json.loads(out)
        self.assertEqual(report["canonical_classification"], "coupled")
        blocks = report["verified"]["coupled_blocks"]
        self.assertEqual(len(blocks), 1)
        self.assertEqual(blocks[0]["frs"], ["FR1", "FR2", "FR3"])
        self.assertEqual(len(report["canonical_above_diagonal"]), 2)
        for entry in report["canonical_above_diagonal"]:
            self.assertEqual(entry["kind"], "irreducible_cycle")
            self.assertEqual(len(entry["cycle_witness"]["edges"]), 3)

    def test_example_matrix_json_and_markdown_output(self) -> None:
        proc_json = subprocess.run(
            [sys.executable, "-B", "-I", str(SCRIPT), str(EXAMPLE_JSON)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc_json.returncode, 1)
        report = json.loads(proc_json.stdout)
        self.assertEqual(report["canonical_classification"], "coupled")
        self.assertEqual(report["verified"]["canonical_pairs"][0], {"fr": "FR1", "dp": "DP1"})
        self.assertEqual(report["verified"]["canonical_pairs"][-1], {"fr": "FR4", "dp": "DP4"})
        self.assertEqual(report["verified"]["coupled_blocks"][0]["frs"], ["FR2", "FR3"])

        proc_md = subprocess.run(
            [sys.executable, "-B", "-I", str(SCRIPT), str(EXAMPLE_JSON), "--format", "markdown"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc_md.returncode, 1)
        self.assertNotIn("\u2014", proc_md.stdout)
        self.assertIn("Functional Requirements (FRs)", proc_md.stdout)
        self.assertIn("Design Parameters (DPs)", proc_md.stdout)
        self.assertIn("Above-Diagonal Coupling Ledger", proc_md.stdout)
        self.assertIn("DiscountEngine", proc_md.stdout)
        self.assertIn("`(FR2, DP3)`", proc_md.stdout)

    def test_under_parameterized_suh_theorem_one(self) -> None:
        doc = _make_doc(3, 2, [
            {"fr": "FR1", "dp": "DP1", "evidence": "a.py:1"},
            {"fr": "FR2", "dp": "DP1", "evidence": "a.py:20", "observable_effect": "DP1 handles both FR1 and FR2."},
            {"fr": "FR3", "dp": "DP2", "evidence": "b.py:1"},
        ])
        code, out, _ = self._run_doc(doc)
        self.assertEqual(code, 1)
        report = json.loads(out)
        self.assertEqual(report["status"], "findings")
        self.assertTrue(report["coverage_complete"])
        self.assertEqual(report["canonical_classification"], "coupled_under_parameterized")
        hw = report["verified"]["hall_witness"]
        self.assertIsNotNone(hw)
        self.assertLess(len(hw["dps"]), len(hw["frs"]))

    def test_square_hall_deficient_with_unused_dp(self) -> None:
        doc = _make_doc(3, 3, [
            {"fr": "FR1", "dp": "DP1", "evidence": "a.py:1"},
            {"fr": "FR2", "dp": "DP1", "evidence": "a.py:12", "observable_effect": "Shared DP1 collides FR1 and FR2."},
            {"fr": "FR3", "dp": "DP3", "evidence": "c.py:1"},
        ])
        code, out, _ = self._run_doc(doc)
        self.assertEqual(code, 1)
        report = json.loads(out)
        self.assertEqual(report["status"], "findings")
        self.assertTrue(report["coverage_complete"])
        self.assertEqual(report["canonical_classification"], "coupled_deficient")
        self.assertEqual(report["verified"]["unused_dps"], ["DP2"])
        self.assertEqual(report["verified"]["hall_witness"], {"frs": ["FR1", "FR2"], "dps": ["DP1"]})

    def test_redundant_dps_computes_reduced_classification(self) -> None:
        doc = _make_doc(2, 3, [
            {"fr": "FR1", "dp": "DP1", "evidence": "a.py:1"},
            {"fr": "FR2", "dp": "DP2", "evidence": "b.py:1"},
            {"fr": "FR2", "dp": "DP3", "evidence": "c.py:1", "observable_effect": "DP3 mirrors DP2 cache."},
        ])
        code, out, _ = self._run_doc(doc)
        self.assertEqual(code, 1)
        report = json.loads(out)
        self.assertEqual(report["canonical_classification"], "redundant_dps")
        self.assertEqual(report["verified"]["redundant_dps"], ["DP3"])
        self.assertEqual(report["verified"]["reduced_classification"], "diagonal")

    def test_unsatisfied_fr_flagged(self) -> None:
        doc = _make_doc(2, 2, [
            {"fr": "FR1", "dp": "DP1", "evidence": "a.py:1"},
            {"fr": "FR1", "dp": "DP2", "evidence": "a.py:8", "observable_effect": "Changing DP2 breaks FR1."},
        ])
        code, out, _ = self._run_doc(doc)
        self.assertEqual(code, 1)
        report = json.loads(out)
        self.assertEqual(report["verified"]["unsatisfied_frs"], ["FR2"])
        self.assertEqual(report["canonical_classification"], "coupled_deficient")

    def test_missing_observable_effect_marks_incomplete(self) -> None:
        doc = _make_doc(2, 2, [
            {"fr": "FR1", "dp": "DP1", "evidence": "a.py:1"},
            {"fr": "FR1", "dp": "DP2", "evidence": "a.py:8"},
            {"fr": "FR2", "dp": "DP1", "evidence": "b.py:8"},
            {"fr": "FR2", "dp": "DP2", "evidence": "b.py:1"},
        ])
        code, out, _ = self._run_doc(doc)
        self.assertEqual(code, 1)
        report = json.loads(out)
        self.assertEqual(report["status"], "incomplete")
        self.assertFalse(report["coverage_complete"])
        missing_pairs = {(item["fr"], item["dp"]) for item in report["missing_observable_effects"]}
        self.assertEqual(missing_pairs, {("FR1", "DP2"), ("FR2", "DP1")})

    def test_uncertain_cell_splits_verified_and_worst_case(self) -> None:
        doc = _make_doc(2, 2, [
            {"fr": "FR1", "dp": "DP1", "evidence": "a.py:1"},
            {"fr": "FR1", "dp": "DP2", "status": "uncertain", "evidence": "a.py:12 (dynamic hook)", "observable_effect": "Dynamic hook might couple FR1 to DP2."},
            {"fr": "FR2", "dp": "DP1", "evidence": "b.py:5"},
            {"fr": "FR2", "dp": "DP2", "evidence": "b.py:1"},
        ])
        code, out, _ = self._run_doc(doc)
        self.assertEqual(code, 1)
        report = json.loads(out)
        self.assertEqual(report["status"], "incomplete")
        self.assertFalse(report["coverage_complete"])
        self.assertEqual(report["verified"]["canonical_classification"], "lower_triangular")
        self.assertEqual(report["worst_case"]["canonical_classification"], "coupled")
        self.assertEqual(report["submitted_above_diagonal"][0]["kind"], "uncertain")
        code_md, md, _ = self._run_doc(doc, "--format", "markdown")
        self.assertEqual(code_md, 1)
        self.assertIn("**Worst-Case Classification (including '?' cells):** `coupled`", md)
        self.assertIn("`uncertain`", md)
        self.assertIn("`(FR2, DP1)`", md)

    def test_invalid_inputs_and_fifo_return_exit_2_json(self) -> None:
        bad_payloads = [
            '{"version": 1, "version": 1, "frs": [], "dps": [], "cells": []}',
            _make_doc(1, 1, [{"fr": "FR9", "dp": "DP1", "evidence": "a.py:1"}]),
            _make_doc(1, 1, [{"fr": "FR1", "dp": "DP1", "evidence": "   "}]),
            _make_doc(1, 1, [
                {"fr": "FR1", "dp": "DP1", "evidence": "a.py:1"},
                {"fr": "FR1", "dp": "DP1", "evidence": "a.py:2"},
            ]),
        ]
        for payload in bad_payloads:
            code, out, _ = self._run_doc(payload)
            self.assertEqual(code, 2, out)
            parsed = json.loads(out)
            self.assertIn("error", parsed)

        proc_cli = subprocess.run(
            [sys.executable, "-B", "-I", str(SCRIPT), "dummy.json", "--format", "xml"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc_cli.returncode, 2)
        self.assertIn("error", json.loads(proc_cli.stdout))

        if hasattr(os, "mkfifo"):
            with tempfile.TemporaryDirectory() as tmp:
                fifo = Path(tmp) / "pipe.json"
                os.mkfifo(fifo)
                proc_fifo = subprocess.run(
                    [sys.executable, "-B", "-I", str(SCRIPT), str(fifo)],
                    capture_output=True,
                    text=True,
                    timeout=5,
                    check=False,
                )
                self.assertEqual(proc_fifo.returncode, 2)
                self.assertIn("error", json.loads(proc_fifo.stdout))
        if hasattr(os, "symlink"):
            with tempfile.TemporaryDirectory() as tmp:
                real = Path(tmp) / "real.json"
                link = Path(tmp) / "link.json"
                real.write_text(json.dumps(_make_doc(1, 1, [{"fr": "FR1", "dp": "DP1", "evidence": "a.py:1"}])), encoding="utf-8")
                os.symlink(real, link)
                proc_link = subprocess.run(
                    [sys.executable, "-B", "-I", str(SCRIPT), str(link)],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(proc_link.returncode, 2)
                self.assertIn("error", json.loads(proc_link.stdout))
        with tempfile.TemporaryDirectory() as tmp:
            big = Path(tmp) / "oversized.json"
            big.write_bytes(b" " * (4 * 1024 * 1024 + 16))
            proc_big = subprocess.run(
                [sys.executable, "-B", "-I", str(SCRIPT), str(big)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_big.returncode, 2)
            self.assertIn("error", json.loads(proc_big.stdout))


if __name__ == "__main__":
    unittest.main()
