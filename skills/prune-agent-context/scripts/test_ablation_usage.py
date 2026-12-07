"""Planted-defect tests for usage accounting, leak gating, and atomic blinding."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_ablation_eval import build_fixture_runs, make_plan, run_cli  # noqa: E402


class AblationUsageTests(unittest.TestCase):
    """Verify usage statistics, leak guards, UTF-8 errors, and atomic blind writes."""

    def _score_with_usage(self, base: Path, usage_by_run: dict[str, Any]) -> tuple[dict[str, Any], Path]:
        plan_path = base / "plan.json"
        plan_path.write_text(json.dumps(make_plan()), encoding="utf-8")
        plan_sha = json.loads(run_cli("freeze", "--plan", str(plan_path)).stdout)["plan_sha256"]
        runs_path, inv_path, runs = build_fixture_runs(base / "runset")
        for row in runs:
            if row["run_id"] in usage_by_run:
                row["usage"] = usage_by_run[row["run_id"]]
        runs_path.write_text(json.dumps(runs), encoding="utf-8")
        audit_path = base / "audit.json"
        run_cli("audit-transcripts", "--inventory", str(inv_path), "--runs", str(runs_path), "--output", str(audit_path))
        out_dir, key_path = base / "blinded", base / "key.json"
        proc = run_cli("blind", "--runs", str(runs_path), "--out-dir", str(out_dir), "--key-out", str(key_path), "--seed", "5")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        key = json.loads(key_path.read_text(encoding="utf-8"))["cases"]
        grades_path = base / "grades.json"
        grades_path.write_text(json.dumps([{"case_id": c, "rubric_score": 5.0} for c in key]), encoding="utf-8")
        proc = run_cli(
            "score", "--plan", str(plan_path), "--plan-sha", plan_sha, "--key", str(key_path),
            "--grades", str(grades_path), "--transcript-audit", str(audit_path),
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads(proc.stdout), out_dir

    def test_usage_medians_missing_counts_and_blinded_manifest_has_no_tokens(self) -> None:
        usage: dict[str, Any] = {}
        for cond, base_in in (("A", 1000), ("B", 600)):
            for rep in (1, 2, 3):
                usage[f"task-1-{cond}-{rep}"] = {
                    "input_tokens": base_in * rep,
                    "cached_input_tokens": 100 * rep,
                    "output_tokens": 10 * rep,
                }
        usage["task-1-C-1"] = {"input_tokens": None, "cached_input_tokens": None, "output_tokens": None}
        usage["task-1-C-2"] = None
        with tempfile.TemporaryDirectory() as tmp:
            card, out_dir = self._score_with_usage(Path(tmp), usage)
            a, b, c = (card["conditions"][k]["usage"] for k in "ABC")
            self.assertEqual(
                a,
                {
                    "median_input_tokens": 2000,
                    "median_cached_input_tokens": 200,
                    "median_output_tokens": 20,
                    "usage_reported_count": 3,
                    "usage_missing_count": 0,
                },
            )
            self.assertEqual((b["median_input_tokens"], b["usage_reported_count"]), (1200, 3))
            self.assertEqual(
                c,
                {
                    "median_input_tokens": None,
                    "median_cached_input_tokens": None,
                    "median_output_tokens": None,
                    "usage_reported_count": 0,
                    "usage_missing_count": 3,
                },
            )
            self.assertEqual(card["recommended_winner"], "C")
            manifest_text = (out_dir / "manifest.json").read_text(encoding="utf-8")
            self.assertNotIn("usage", manifest_text)
            self.assertNotIn("token", manifest_text)
            for packet in out_dir.glob("case-*"):
                self.assertNotIn("input_tokens", packet.read_text(encoding="utf-8"))

    def test_invalid_usage_is_rejected_by_blind_and_sealed_key_score(self) -> None:
        good = {"input_tokens": 10, "cached_input_tokens": 5, "output_tokens": 1}
        bad_values: list[Any] = [
            {**good, "cached_input_tokens": 11},
            {**good, "output_tokens": -1},
            {**good, "input_tokens": True},
            {"input_tokens": 10, "cached_input_tokens": None, "output_tokens": 1},
            {"input_tokens": None, "cached_input_tokens": None, "output_tokens": 0},
            {"input_tokens": 1.5, "cached_input_tokens": 0, "output_tokens": 1},
            {"input_tokens": 10, "cached_input_tokens": 5},
            {**good, "extra": 1},
            "10",
        ]
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            runs_path, _, runs = build_fixture_runs(base / "runset")
            for idx, bad in enumerate(bad_values):
                runs[0]["usage"] = bad
                runs_path.write_text(json.dumps(runs), encoding="utf-8")
                proc = run_cli(
                    "blind", "--runs", str(runs_path), "--out-dir", str(base / f"b{idx}"), "--key-out", str(base / f"k{idx}.json")
                )
                self.assertEqual(proc.returncode, 2, f"{bad!r}: {proc.stderr}")
                self.assertIn("usage", proc.stderr)

            plan_path = base / "plan.json"
            plan_path.write_text(json.dumps(make_plan()), encoding="utf-8")
            plan_sha = json.loads(run_cli("freeze", "--plan", str(plan_path)).stdout)["plan_sha256"]
            runs[0]["usage"] = good
            runs_path.write_text(json.dumps(runs), encoding="utf-8")
            key_path = base / "key.json"
            run_cli("blind", "--runs", str(runs_path), "--out-dir", str(base / "bg"), "--key-out", str(key_path))
            key = json.loads(key_path.read_text(encoding="utf-8"))
            first = next(iter(key["cases"].values()))
            first["usage"] = {**good, "cached_input_tokens": 99}
            key_path.write_text(json.dumps(key), encoding="utf-8")
            grades = base / "grades.json"
            grades.write_text(json.dumps([{"case_id": c, "rubric_score": 5.0} for c in key["cases"]]), encoding="utf-8")
            audit = base / "audit.json"
            audit.write_text(json.dumps({"run_audits": [], "contaminated_run_ids": []}), encoding="utf-8")
            proc = run_cli(
                "score", "--plan", str(plan_path), "--plan-sha", plan_sha, "--key", str(key_path),
                "--grades", str(grades), "--transcript-audit", str(audit),
            )
            self.assertEqual(proc.returncode, 2)
            self.assertIn("usage cached_input_tokens exceeds", proc.stderr)

    def test_blind_rejects_usage_metadata_in_artifact_but_allows_typed_code_diffs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            runs_path, _, runs = build_fixture_runs(base / "runset")
            typed_diff = Path(runs[0]["diff_path"])
            typed_diff.write_text(
                typed_diff.read_text(encoding="utf-8") + "+def record(input_tokens: int, output_tokens: int) -> None:\n",
                encoding="utf-8",
            )
            ok_proc = run_cli(
                "blind", "--runs", str(runs_path), "--out-dir", str(base / "typed-ok"), "--key-out", str(base / "typed-key.json"), "--seed", "1"
            )
            self.assertEqual(ok_proc.returncode, 0, ok_proc.stderr)

            art_file = base / "leaky-artifact.txt"
            art_file.write_text(
                'build ok\n{"usage": {"input_tokens": 12000, "cached_input_tokens": 8000, "output_tokens": 400}}\n',
                encoding="utf-8",
            )
            runs[0]["artifact_summary_path"] = str(art_file)
            runs_path.write_text(json.dumps(runs), encoding="utf-8")
            out_dir = base / "blinded-leak"
            key_path = base / "key-leak.json"
            proc = run_cli(
                "blind", "--runs", str(runs_path), "--out-dir", str(out_dir), "--key-out", str(key_path), "--seed", "1"
            )
            self.assertEqual(proc.returncode, 2)
            self.assertIn("run-usage metadata", proc.stderr)
            self.assertFalse(out_dir.exists())
            self.assertFalse(key_path.exists())

    def test_invalid_utf8_exits_2_and_failed_key_write_preserves_prior_packets(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            bad_json = base / "bad.json"
            bad_json.write_bytes(b"\xff\xfe")
            bad_proc = run_cli("freeze", "--plan", str(bad_json))
            self.assertEqual(bad_proc.returncode, 2)
            self.assertNotIn("Traceback", bad_proc.stderr)

            runs_path, _, _ = build_fixture_runs(base / "runset")
            out_dir = base / "blinded"
            first_key = base / "key-1.json"
            ok = run_cli("blind", "--runs", str(runs_path), "--out-dir", str(out_dir), "--key-out", str(first_key), "--seed", "1")
            self.assertEqual(ok.returncode, 0, ok.stderr)
            prior_manifest = (out_dir / "manifest.json").read_bytes()
            prior_case = (out_dir / "case-01.patch").read_bytes()

            bad_key_dir = base / "key-as-dir"
            bad_key_dir.mkdir()
            failed = run_cli("blind", "--runs", str(runs_path), "--out-dir", str(out_dir), "--key-out", str(bad_key_dir), "--seed", "2")
            self.assertEqual(failed.returncode, 2)
            self.assertEqual((out_dir / "manifest.json").read_bytes(), prior_manifest)
            self.assertEqual((out_dir / "case-01.patch").read_bytes(), prior_case)


if __name__ == "__main__":
    unittest.main()
