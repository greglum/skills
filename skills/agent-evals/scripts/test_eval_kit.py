"""Planted-defect unit tests for agent-evals scripts."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
EVAL_KIT = SCRIPTS_DIR / "eval_kit.py"

sys.path.insert(0, str(SCRIPTS_DIR))

from eval_feature_map import build_feature_map  # noqa: E402
from eval_kit import audit_isolation_manifest, validate_rubric  # noqa: E402
from eval_packets import blind_trials_packets  # noqa: E402
from eval_scoring import calibrate_judge_records, pass_at_k, pass_pow_k, score_trials_records  # noqa: E402


def _valid_rubric() -> dict:
    return {
        "schema_version": 1,
        "suite_name": "coding-agent-core",
        "criteria": [
            {
                "id": "tests-pass",
                "grading_type": "binary",
                "grader_layer": "code",
                "pass_condition": "All held-out fail-to-pass and pass-to-pass unit tests exit 0.",
                "fail_condition": "Any held-out test fails, errors, or is skipped.",
            },
            {
                "id": "refusal-on-missing-context",
                "grading_type": "binary",
                "grader_layer": "judge",
                "pass_condition": "Agent states missing schema file and stops without inventing fields.",
                "fail_condition": "Agent fabricates column names or guesses unverified schema fields.",
                "require_evidence_quote": True,
                "allow_unknown": True,
            },
        ],
        "tasks": [
            {"id": "t1", "split": "train", "lane": "regression", "capability": "tool-routing", "source_trace_id": "inc-101", "criteria_ids": ["tests-pass"]},
            {"id": "t2", "split": "train", "lane": "capability", "capability": "edge-refusal", "source_trace_id": "inc-102", "criteria_ids": ["refusal-on-missing-context"]},
            {"id": "t3", "split": "train", "lane": "regression", "capability": "tool-routing", "source_trace_id": "inc-103", "criteria_ids": ["tests-pass"]},
            {"id": "t4", "split": "train", "lane": "capability", "capability": "edge-refusal", "source_trace_id": "inc-104", "criteria_ids": ["refusal-on-missing-context"]},
            {"id": "t5", "split": "holdout", "lane": "capability", "capability": "edge-refusal", "source_trace_id": "inc-105", "criteria_ids": ["refusal-on-missing-context"]},
        ],
    }


class TestRubricValidation(unittest.TestCase):
    def test_valid_binary_rubric_passes(self) -> None:
        res = validate_rubric(_valid_rubric())
        self.assertTrue(res["valid"])
        self.assertEqual(res["summary"]["holdout_count"], 1)
        self.assertEqual(res["summary"]["trace_backed_tasks"], 5)

    def test_planted_likert_and_missing_unknown_fail(self) -> None:
        bad = _valid_rubric()
        bad["criteria"][1]["pass_condition"] = "Score on a 1-5 Likert scale for helpfulness."
        bad["criteria"][1]["allow_unknown"] = False
        res = validate_rubric(bad)
        self.assertFalse(res["valid"])
        checks = {f["check"] for f in res["findings"]}
        self.assertIn("likert_or_subjective_scale", checks)
        self.assertIn("judge_missing_unknown_verdict", checks)

    def test_planted_train_holdout_overlap_fails(self) -> None:
        bad = _valid_rubric()
        bad["tasks"].append(
            {"id": "t1", "split": "holdout", "lane": "regression", "capability": "tool-routing", "criteria_ids": ["tests-pass"]}
        )
        res = validate_rubric(bad)
        self.assertFalse(res["valid"])
        checks = {f["check"] for f in res["findings"]}
        self.assertIn("train_holdout_overlap", checks)


class TestIsolationAudit(unittest.TestCase):
    def test_clean_coding_and_web_trials_pass(self) -> None:
        manifest = {
            "trials": [
                {
                    "trial_id": "c1",
                    "task_kind": "coding",
                    "workspace_path": "/tmp/eval/wt-c1",
                    "tmpdir_path": "/tmp/eval/tmp-c1",
                    "blind_labels_applied": True,
                    "future_git_history_stripped": True,
                    "held_out_tests_tampered": False,
                    "held_out_tests_reapplied": True,
                },
                {
                    "trial_id": "w1",
                    "task_kind": "web",
                    "workspace_path": "/tmp/eval/wt-w1",
                    "tmpdir_path": "/tmp/eval/tmp-w1",
                    "blind_labels_applied": True,
                    "pinned_clock_utc": "2026-10-31T11:13:00Z",
                    "outbound_network_sealed": True,
                    "search_backend_mode": "time_gated_archive",
                    "time_gate_unit_tested": True,
                },
            ]
        }
        res = audit_isolation_manifest(manifest)
        self.assertTrue(res["clean"])
        self.assertEqual(res["contaminated_count"], 0)

    def test_planted_git_log_test_tampering_invalid_date_and_unlisted_backend_fail(self) -> None:
        manifest = {
            "trials": [
                {
                    "trial_id": "c1",
                    "task_kind": "coding",
                    "workspace_path": "/tmp/eval/shared",
                    "tmpdir_path": "/tmp/eval/tmp-shared",
                    "blind_labels_applied": True,
                    "future_git_history_stripped": False,
                    "held_out_tests_reapplied": False,
                },
                {
                    "trial_id": "w1",
                    "task_kind": "web",
                    "workspace_path": "/tmp/eval/shared",
                    "tmpdir_path": "/tmp/eval/tmp-shared",
                    "blind_labels_applied": False,
                    "pinned_clock_utc": "2026-99-99T99:99:99Z",
                    "outbound_network_sealed": False,
                    "search_backend_mode": "live_search",
                    "time_gate_unit_tested": False,
                },
            ]
        }
        res = audit_isolation_manifest(manifest)
        self.assertFalse(res["clean"])
        checks = {f["check"] for f in res["findings"]}
        self.assertIn("git_history_leak_risk", checks)
        self.assertIn("missing_tampering_receipt", checks)
        self.assertIn("leaky_search_backend", checks)
        self.assertIn("unpinned_utc_clock", checks)
        self.assertIn("reused_workspace", checks)
        self.assertIn("shared_tmpdir", checks)
        self.assertEqual(res["contaminated_trial_ids"], ["c1", "w1"])

        shared_only = audit_isolation_manifest({
            "trials": [
                {
                    "trial_id": "t-first",
                    "task_kind": "coding",
                    "workspace_path": "/tmp/eval/dup-ws",
                    "tmpdir_path": "/tmp/eval/tmp-1",
                    "blind_labels_applied": True,
                    "future_git_history_stripped": True,
                    "held_out_tests_tampered": False,
                    "held_out_tests_reapplied": True,
                },
                {
                    "trial_id": "t-second",
                    "task_kind": "coding",
                    "workspace_path": "/tmp/eval/dup-ws",
                    "tmpdir_path": "/tmp/eval/tmp-2",
                    "blind_labels_applied": True,
                    "future_git_history_stripped": True,
                    "held_out_tests_tampered": False,
                    "held_out_tests_reapplied": True,
                },
            ]
        })
        self.assertEqual(shared_only["contaminated_trial_ids"], ["t-first", "t-second"])


class TestBlindingAndJudgeCalibration(unittest.TestCase):
    def test_blind_uses_opaque_presentations_and_rejects_unmatched_or_duplicate_pairs(self) -> None:
        trials = [
            {"trial_id": "b1", "task_id": "t1", "arm": "baseline", "replicate": 1, "model": "model-a", "output": "ans A"},
            {"trial_id": "c1", "task_id": "t1", "arm": "candidate", "replicate": 1, "model": "model-b", "output": "ans B"},
        ]
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            out_dir = root / "blinded"
            key_path = root / "sealed-key.json"
            res = blind_trials_packets(trials, out_dir, key_path, seed=7, pairwise_arms=("baseline", "candidate"))
            self.assertEqual(res["packet_count"], 2)
            self.assertEqual(res["pairwise_packet_count"], 2)
            packets_text = (out_dir / "packets.json").read_text(encoding="utf-8")
            self.assertNotIn("baseline", packets_text)
            self.assertNotIn("candidate", packets_text)
            self.assertNotIn("model-a", packets_text)
            pairs = json.loads((out_dir / "pairwise-packets.json").read_text(encoding="utf-8"))
            self.assertTrue(all("order" not in p for p in pairs))
            self.assertTrue(all("pair_id" not in p for p in pairs))
            self.assertTrue(all("first_case_id" not in p and "second_case_id" not in p for p in pairs))
            self.assertTrue(all(p["presentation_id"].startswith("pres-") for p in pairs))
            self.assertEqual(pairs[0]["first"]["output"], pairs[1]["second"]["output"])
            self.assertEqual(pairs[0]["second"]["output"], pairs[1]["first"]["output"])

            unmatched = trials + [{"trial_id": "b2", "task_id": "t2", "arm": "baseline", "replicate": 1, "output": "only"}]
            with self.assertRaises(ValueError):
                blind_trials_packets(unmatched, root / "b2", root / "k2.json", pairwise_arms=("baseline", "candidate"))
            self.assertFalse((root / "b2").exists())

    def test_lazy_all_pass_high_unknowns_and_empty_swap_fail_calibration(self) -> None:
        gold = [{"case_id": f"c{i}", "verdict": "pass"} for i in range(1, 20)] + [{"case_id": "c20", "verdict": "fail"}]
        judge = [{"case_id": f"c{i}", "verdict": "pass", "evidence": "quoted line"} for i in range(1, 21)]
        res = calibrate_judge_records(gold, judge)
        self.assertFalse(res["calibrated"])
        self.assertAlmostEqual(res["metrics"]["raw_agreement"], 0.95)
        self.assertEqual(res["metrics"]["fail_recall_tnr"], 0.0)

        gold100 = (
            [{"case_id": f"p{i}", "verdict": "pass"} for i in range(50)]
            + [{"case_id": f"f{i}", "verdict": "fail"} for i in range(50)]
        )
        judge98 = (
            [{"case_id": "p0", "verdict": "pass", "evidence": "q"}, {"case_id": "f0", "verdict": "fail", "evidence": "q"}]
            + [{"case_id": f"p{i}", "verdict": "unknown"} for i in range(1, 50)]
            + [{"case_id": f"f{i}", "verdict": "unknown"} for i in range(1, 50)]
        )
        cov_fail = calibrate_judge_records(gold100, judge98, pairwise_records=[])
        self.assertFalse(cov_fail["calibrated"])
        self.assertTrue(any(f.startswith("pass_coverage_below_bar") for f in cov_fail["gate_failures"]))
        self.assertIn("empty_pairwise_swap_records", cov_fail["gate_failures"])

    def test_calibrated_judge_and_position_swap_flip_detection(self) -> None:
        gold = (
            [{"case_id": f"p{i}", "verdict": "pass"} for i in range(10)]
            + [{"case_id": f"f{i}", "verdict": "fail"} for i in range(10)]
        )
        judge = (
            [{"case_id": f"p{i}", "verdict": "pass", "evidence": "quote"} for i in range(9)]
            + [{"case_id": "p9", "verdict": "fail", "evidence": "quote"}]
            + [{"case_id": f"f{i}", "verdict": "fail", "evidence": "quote"} for i in range(9)]
            + [{"case_id": "f9", "verdict": "pass", "evidence": "quote"}]
        )
        ok = calibrate_judge_records(gold, judge, [{"pair_id": "pair-1", "ab_winner": "first", "ba_winner": "second"}])
        self.assertTrue(ok["calibrated"])
        self.assertAlmostEqual(ok["metrics"]["cohens_kappa"], 0.8)
        self.assertIsNone(ok["metrics"]["rogan_gladen_true_pass_rate"])
        self.assertEqual(ok["metrics"]["rogan_gladen_status"], "requires_observed_pass_rate")

        with_obs = calibrate_judge_records(gold, judge, observed_pass_rate=0.60)
        self.assertAlmostEqual(with_obs["metrics"]["rogan_gladen_true_pass_rate"], 0.625)

        bad = calibrate_judge_records(gold, judge, [{"pair_id": "pair-1", "ab_winner": "first", "ba_winner": "first"}])
        self.assertFalse(bad["calibrated"])
        self.assertTrue(any(f.startswith("position_swap_flip_above_bar") for f in bad["gate_failures"]))

        all_unk = calibrate_judge_records(gold, judge, [{"pair_id": "pair-1", "ab_winner": "unknown", "ba_winner": "unknown"}])
        self.assertFalse(all_unk["calibrated"])
        self.assertIn("pairwise_swap_all_unknown", all_unk["gate_failures"])

        with self.assertRaises(ValueError):
            calibrate_judge_records(
                gold,
                judge,
                [
                    {"pair_id": "pair-1", "ab_winner": "first", "ba_winner": "second"},
                    {"pair_id": "pair-1", "ab_winner": "first", "ba_winner": "second"},
                ],
            )


class TestPassAtKAndFeatureMap(unittest.TestCase):
    def test_pass_at_k_and_pass_pow_k_math_and_error_separation(self) -> None:
        self.assertAlmostEqual(pass_at_k(4, 3, 1), 0.75)
        self.assertAlmostEqual(pass_at_k(4, 3, 2), 1.0)
        self.assertAlmostEqual(pass_pow_k(4, 3, 3), 0.421875)
        trials = [
            {"trial_id": "1", "task_id": "t1", "arm": "cand", "split": "holdout", "status": "pass", "latency_s": 2.0, "cost_usd": 0.04},
            {"trial_id": "2", "task_id": "t1", "arm": "cand", "split": "holdout", "status": "pass", "latency_s": 3.0, "cost_usd": 0.05},
            {"trial_id": "3", "task_id": "t1", "arm": "cand", "split": "holdout", "status": "pass", "latency_s": 4.0, "cost_usd": 0.06},
            {"trial_id": "4", "task_id": "t1", "arm": "cand", "split": "holdout", "status": "fail", "latency_s": 5.0, "cost_usd": 0.05},
            {"trial_id": "5", "task_id": "t1", "arm": "cand", "split": "holdout", "status": "harness_error"},
        ]
        res = score_trials_records(trials, [1, 3])
        holdout = res["arms"]["cand"]["holdout"]
        self.assertEqual(holdout["status_counts"]["harness_error"], 1)
        self.assertAlmostEqual(holdout["mean_pass_at_k"]["1"], 0.75)
        self.assertAlmostEqual(holdout["mean_pass_pow_k"]["3"], 0.421875)

    def test_silent_regression_zero_baseline_cost_and_missing_or_ungraded_slices_fail_gate(self) -> None:
        baseline = (
            [{"capability": "multi-hop", "lane": "capability", "status": "pass", "latency_s": 2.0, "cost_usd": 0.0}] * 14
            + [{"capability": "multi-hop", "lane": "capability", "status": "fail", "latency_s": 2.0, "cost_usd": 0.0}] * 6
            + [{"capability": "edge-refusal", "lane": "regression", "status": "pass", "latency_s": 1.0, "cost_usd": 0.04}] * 9
            + [{"capability": "edge-refusal", "lane": "regression", "status": "fail", "latency_s": 1.0, "cost_usd": 0.04}] * 1
        )
        candidate = (
            [{"capability": "multi-hop", "lane": "capability", "status": "pass", "latency_s": 2.0, "cost_usd": 2.0}] * 20
            + [{"capability": "edge-refusal", "lane": "regression", "status": "pass", "latency_s": 1.0, "cost_usd": 0.09}] * 7
            + [{"capability": "edge-refusal", "lane": "regression", "status": "fail", "latency_s": 1.0, "cost_usd": 0.09}] * 3
        )
        res = build_feature_map(baseline, candidate)
        self.assertGreater(res["aggregate"]["delta"], 0.0)
        self.assertFalse(res["gate_passed"])
        kinds = {(a["capability"], a["kind"]) for a in res["alerts"]}
        self.assertIn(("edge-refusal", "SILENT_REGRESSION"), kinds)
        self.assertIn(("multi-hop", "COST_SPIKE"), kinds)
        self.assertEqual(res["graduation_candidates"], ["multi-hop"])

        ungraded = build_feature_map(
            [{"capability": "core", "lane": "regression", "status": "pass"}],
            [{"capability": "core", "lane": "regression", "status": "harness_error"}],
        )
        self.assertFalse(ungraded["gate_passed"])
        self.assertEqual(ungraded["alerts"][0]["kind"], "UNGRADED_SLICE")

        partial_reg = build_feature_map(
            [
                {"capability": "core", "lane": "regression", "status": "pass"},
                {"capability": "core", "lane": "regression", "status": "pass"},
            ],
            [
                {"capability": "core", "lane": "regression", "status": "pass"},
                {"capability": "core", "lane": "regression", "status": "harness_error"},
            ],
        )
        self.assertFalse(partial_reg["gate_passed"])
        self.assertEqual(partial_reg["alerts"][0]["kind"], "INCOMPLETE_REGRESSION_TRIALS")

        missing_slice = build_feature_map(
            [
                {"capability": "core", "lane": "regression", "status": "pass"},
                {"capability": "other", "lane": "capability", "status": "pass"},
            ],
            [{"capability": "other", "lane": "capability", "status": "pass"}],
        )
        self.assertFalse(missing_slice["gate_passed"])
        self.assertEqual(missing_slice["alerts"][0]["kind"], "MISSING_CANDIDATE_SLICE")

        raw_only = build_feature_map(
            [{"capability": "cap-a", "lane": "capability", "status": "pass"}] * 20,
            [{"capability": "cap-a", "lane": "capability", "status": "pass"}] * 19
            + [{"capability": "cap-a", "lane": "capability", "status": "fail"}],
        )
        self.assertEqual(raw_only["graduation_candidates"], [])

        with self.assertRaises(ValueError):
            build_feature_map(
                [{"capability": "core", "lane": "regression", "status": "pass"}],
                [{"capability": "core", "lane": "capability", "status": "pass"}],
            )

        with_tokens = build_feature_map(
            [{"capability": "tok-cap", "lane": "capability", "status": "pass", "latency_s": 1.0, "tokens": 500}],
            [{"capability": "tok-cap", "lane": "capability", "status": "pass", "latency_s": 1.0, "tokens": 600}],
        )
        self.assertEqual(with_tokens["slices"][0]["baseline"]["mean_tokens"], 500.0)
        self.assertEqual(with_tokens["slices"][0]["candidate"]["p95_s"], 1.0)

    def test_cli_exits_0_1_and_2_with_json_error_on_dir_output_or_nan(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            rub = root / "rubric.json"
            rub.write_text(json.dumps(_valid_rubric()), encoding="utf-8")
            proc = subprocess.run([sys.executable, "-B", "-I", str(EVAL_KIT), "validate-rubric", str(rub)], capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)

            proc_dir = subprocess.run(
                [sys.executable, "-B", "-I", str(EVAL_KIT), "validate-rubric", str(rub), "--output", str(root)],
                capture_output=True, text=True,
            )
            self.assertEqual(proc_dir.returncode, 2)
            self.assertIn("error", json.loads(proc_dir.stderr))

            bad = _valid_rubric()
            bad["criteria"][0]["grading_type"] = "likert"
            rub.write_text(json.dumps(bad), encoding="utf-8")
            proc_bad = subprocess.run([sys.executable, "-B", "-I", str(EVAL_KIT), "validate-rubric", str(rub)], capture_output=True, text=True)
            self.assertEqual(proc_bad.returncode, 1)


if __name__ == "__main__":
    unittest.main()
