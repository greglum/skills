"""End-to-end and planted-defect tests for eval_kit.py unblind round trips."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

EVAL_KIT = Path(__file__).resolve().parent / "eval_kit.py"


class TestUnblindEndToEndAndPlantedDefects(unittest.TestCase):
    def _sample_trials(self) -> list[dict]:
        return [
            {"trial_id": "b1", "task_id": "t1", "arm": "baseline", "replicate": 1, "split": "holdout", "capability": "bug-fix", "lane": "regression", "latency_s": 1.0, "cost_usd": 0.04, "output": "base t1"},
            {"trial_id": "c1", "task_id": "t1", "arm": "candidate", "replicate": 1, "split": "holdout", "capability": "bug-fix", "lane": "regression", "latency_s": 1.0, "cost_usd": 0.04, "output": "cand t1"},
            {"trial_id": "b2", "task_id": "t2", "arm": "baseline", "replicate": 1, "split": "holdout", "capability": "edge-refusal", "lane": "regression", "latency_s": 1.0, "cost_usd": 0.04, "output": "base t2"},
            {"trial_id": "c2", "task_id": "t2", "arm": "candidate", "replicate": 1, "split": "holdout", "capability": "edge-refusal", "lane": "regression", "status": "fail", "latency_s": 1.0, "cost_usd": 0.04, "output": "cand t2 code fail"},
        ]

    def test_blind_unblind_calibrate_score_feature_map_cli_round_trip(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            trials_path = root / "trials.json"
            trials_path.write_text(json.dumps(self._sample_trials()), encoding="utf-8")
            blinded_dir = root / "blinded"
            key_path = root / "sealed-key.json"

            p_blind = subprocess.run(
                [sys.executable, "-B", "-I", str(EVAL_KIT), "blind", "--trials", str(trials_path), "--out-dir", str(blinded_dir), "--key-out", str(key_path), "--seed", "11", "--pairwise-arms", "baseline", "candidate"],
                capture_output=True, text=True,
            )
            self.assertEqual(p_blind.returncode, 0, p_blind.stderr)
            blind_res = json.loads(p_blind.stdout)
            packets_sha = blind_res["packets_sha256"]
            pairwise_sha = blind_res["pairwise_sha256"]

            packets = json.loads((blinded_dir / "packets.json").read_text(encoding="utf-8"))
            pw_packets = json.loads((blinded_dir / "pairwise-packets.json").read_text(encoding="utf-8"))
            case_by_id = {p["case_id"]: p for p in packets}

            case_verdicts = {
                "packets_sha256": packets_sha,
                "verdicts": [{"case_id": p["case_id"], "verdict": "pass", "evidence": p["output"]} for p in packets],
            }
            consistent_pw = {
                "packets_sha256": packets_sha,
                "pairwise_sha256": pairwise_sha,
                "verdicts": [
                    {
                        "presentation_id": pw["presentation_id"],
                        "winner": "first" if case_by_id[pw["first_case_id"]]["output"].startswith("cand") else "second",
                    }
                    for pw in pw_packets
                ],
            }
            biased_pw = {
                "packets_sha256": packets_sha,
                "pairwise_sha256": pairwise_sha,
                "verdicts": [{"presentation_id": pw["presentation_id"], "winner": "first"} for pw in pw_packets],
            }

            cv_path = root / "case-verdicts.json"
            pw_ok_path = root / "pw-ok.json"
            pw_bad_path = root / "pw-bad.json"
            cv_path.write_text(json.dumps(case_verdicts), encoding="utf-8")
            pw_ok_path.write_text(json.dumps(consistent_pw), encoding="utf-8")
            pw_bad_path.write_text(json.dumps(biased_pw), encoding="utf-8")

            scored_out = root / "scored-trials.json"
            pair_ok_out = root / "pairwise-ok.json"
            p_ub = subprocess.run(
                [sys.executable, "-B", "-I", str(EVAL_KIT), "unblind", "--key", str(key_path), "--packets-dir", str(blinded_dir), "--case-verdicts", str(cv_path), "--trials", str(trials_path), "--cases-out", str(scored_out), "--pairwise-verdicts", str(pw_ok_path), "--pairwise-out", str(pair_ok_out)],
                capture_output=True, text=True,
            )
            self.assertEqual(p_ub.returncode, 0, p_ub.stderr)

            scored = json.loads(scored_out.read_text(encoding="utf-8"))
            by_tid = {r["trial_id"]: r for r in scored}
            self.assertEqual(by_tid["c2"]["status"], "fail")
            self.assertEqual(by_tid["b1"]["status"], "pass")

            pair_bad_out = root / "pairwise-bad.json"
            p_ub_bad = subprocess.run(
                [sys.executable, "-B", "-I", str(EVAL_KIT), "unblind", "--key", str(key_path), "--packets-dir", str(blinded_dir), "--pairwise-verdicts", str(pw_bad_path), "--pairwise-out", str(pair_bad_out)],
                capture_output=True, text=True,
            )
            self.assertEqual(p_ub_bad.returncode, 0, p_ub_bad.stderr)

            gold_path = root / "gold.json"
            judge_path = root / "judge.json"
            gold_rows = [{"case_id": f"g{i}", "verdict": "pass" if i < 5 else "fail"} for i in range(10)]
            judge_rows = [{"case_id": f"g{i}", "verdict": "pass" if i < 5 else "fail", "evidence": "q"} for i in range(10)]
            gold_path.write_text(json.dumps(gold_rows), encoding="utf-8")
            judge_path.write_text(json.dumps(judge_rows), encoding="utf-8")

            p_cal_ok = subprocess.run(
                [sys.executable, "-B", "-I", str(EVAL_KIT), "calibrate-judge", "--gold", str(gold_path), "--judge", str(judge_path), "--pairwise", str(pair_ok_out)],
                capture_output=True, text=True,
            )
            self.assertEqual(p_cal_ok.returncode, 0, p_cal_ok.stderr)
            self.assertEqual(json.loads(p_cal_ok.stdout)["pairwise_swap"]["flip_rate"], 0.0)

            p_cal_bad = subprocess.run(
                [sys.executable, "-B", "-I", str(EVAL_KIT), "calibrate-judge", "--gold", str(gold_path), "--judge", str(judge_path), "--pairwise", str(pair_bad_out)],
                capture_output=True, text=True,
            )
            self.assertEqual(p_cal_bad.returncode, 1)
            self.assertEqual(json.loads(p_cal_bad.stdout)["pairwise_swap"]["flip_rate"], 1.0)

            p_score = subprocess.run(
                [sys.executable, "-B", "-I", str(EVAL_KIT), "score", "--trials", str(scored_out), "--k", "1"],
                capture_output=True, text=True,
            )
            self.assertEqual(p_score.returncode, 0, p_score.stderr)
            arms = json.loads(p_score.stdout)["arms"]
            self.assertEqual(arms["baseline"]["holdout"]["aggregate_graded_pass_rate"], 1.0)
            self.assertEqual(arms["candidate"]["holdout"]["aggregate_graded_pass_rate"], 0.5)

            base_f = root / "base-arm.json"
            cand_f = root / "cand-arm.json"
            base_f.write_text(json.dumps([r for r in scored if r["arm"] == "baseline"]), encoding="utf-8")
            cand_f.write_text(json.dumps([r for r in scored if r["arm"] == "candidate"]), encoding="utf-8")
            p_fm = subprocess.run(
                [sys.executable, "-B", "-I", str(EVAL_KIT), "feature-map", "--baseline", str(base_f), "--candidate", str(cand_f), "--gate"],
                capture_output=True, text=True,
            )
            self.assertEqual(p_fm.returncode, 1)
            self.assertEqual(json.loads(p_fm.stdout)["alerts"][0]["capability"], "edge-refusal")

    def test_unblind_planted_defects_reject_without_partial_writes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            trials = self._sample_trials()
            trials[3]["status"] = "harness_error"
            trials_path = root / "trials.json"
            trials_path.write_text(json.dumps(trials), encoding="utf-8")
            blinded_dir = root / "blinded"
            key_path = root / "sealed-key.json"

            p_b = subprocess.run(
                [sys.executable, "-B", "-I", str(EVAL_KIT), "blind", "--trials", str(trials_path), "--out-dir", str(blinded_dir), "--key-out", str(key_path), "--seed", "3", "--pairwise-arms", "baseline", "candidate"],
                capture_output=True, text=True,
            )
            self.assertEqual(p_b.returncode, 0, p_b.stderr)
            bres = json.loads(p_b.stdout)
            packets = json.loads((blinded_dir / "packets.json").read_text(encoding="utf-8"))
            pw_packets = json.loads((blinded_dir / "pairwise-packets.json").read_text(encoding="utf-8"))

            pw_wrong_run = root / "pw-wrong-run.json"
            pw_wrong_run.write_text(json.dumps({
                "packets_sha256": "0" * 64,
                "pairwise_sha256": bres["pairwise_sha256"],
                "verdicts": [{"presentation_id": pw["presentation_id"], "winner": "first"} for pw in pw_packets],
            }), encoding="utf-8")
            out_wrong = root / "out-wrong.json"
            p_wr = subprocess.run(
                [sys.executable, "-B", "-I", str(EVAL_KIT), "unblind", "--key", str(key_path), "--packets-dir", str(blinded_dir), "--pairwise-verdicts", str(pw_wrong_run), "--pairwise-out", str(out_wrong)],
                capture_output=True, text=True,
            )
            self.assertEqual(p_wr.returncode, 2)
            self.assertFalse(out_wrong.exists())

            pw_missing = root / "pw-missing.json"
            pw_missing.write_text(json.dumps({
                "packets_sha256": bres["packets_sha256"],
                "pairwise_sha256": bres["pairwise_sha256"],
                "verdicts": [{"presentation_id": pw_packets[0]["presentation_id"], "winner": "first"}],
            }), encoding="utf-8")
            out_miss = root / "out-miss.json"
            p_miss = subprocess.run(
                [sys.executable, "-B", "-I", str(EVAL_KIT), "unblind", "--key", str(key_path), "--packets-dir", str(blinded_dir), "--pairwise-verdicts", str(pw_missing), "--pairwise-out", str(out_miss)],
                capture_output=True, text=True,
            )
            self.assertEqual(p_miss.returncode, 2)
            self.assertFalse(out_miss.exists())

            cv_conflict = root / "cv-conflict.json"
            cv_conflict.write_text(json.dumps({
                "packets_sha256": bres["packets_sha256"],
                "verdicts": [{"case_id": p["case_id"], "verdict": "pass", "evidence": "q"} for p in packets],
            }), encoding="utf-8")
            out_conf = root / "out-conf.json"
            p_conf = subprocess.run(
                [sys.executable, "-B", "-I", str(EVAL_KIT), "unblind", "--key", str(key_path), "--packets-dir", str(blinded_dir), "--case-verdicts", str(cv_conflict), "--trials", str(trials_path), "--cases-out", str(out_conf)],
                capture_output=True, text=True,
            )
            self.assertEqual(p_conf.returncode, 2)
            self.assertFalse(out_conf.exists())

            inside_out = blinded_dir / "leaked.json"
            p_in = subprocess.run(
                [sys.executable, "-B", "-I", str(EVAL_KIT), "unblind", "--key", str(key_path), "--packets-dir", str(blinded_dir), "--pairwise-verdicts", str(pw_wrong_run), "--pairwise-out", str(inside_out)],
                capture_output=True, text=True,
            )
            self.assertEqual(p_in.returncode, 2)
            self.assertFalse(inside_out.exists())

            packets[0]["output"] = "tampered"
            (blinded_dir / "packets.json").write_text(json.dumps(packets), encoding="utf-8")
            p_tamp = subprocess.run(
                [sys.executable, "-B", "-I", str(EVAL_KIT), "unblind", "--key", str(key_path), "--packets-dir", str(blinded_dir), "--pairwise-verdicts", str(pw_wrong_run), "--pairwise-out", str(out_wrong)],
                capture_output=True, text=True,
            )
            self.assertEqual(p_tamp.returncode, 2)

            case_only_dir = root / "blinded-case-only"
            case_only_key = root / "key-case-only.json"
            p_co = subprocess.run(
                [sys.executable, "-B", "-I", str(EVAL_KIT), "blind", "--trials", str(trials_path), "--out-dir", str(case_only_dir), "--key-out", str(case_only_key), "--seed", "5"],
                capture_output=True, text=True,
            )
            self.assertEqual(p_co.returncode, 0, p_co.stderr)
            co_res = json.loads(p_co.stdout)
            co_packets = json.loads((case_only_dir / "packets.json").read_text(encoding="utf-8"))
            co_cv = root / "co-cv.json"
            co_cv.write_text(json.dumps({
                "packets_sha256": co_res["packets_sha256"],
                "verdicts": [{"case_id": p["case_id"], "verdict": "unknown" if "code fail" in p["output"] else "pass"} for p in co_packets],
            }), encoding="utf-8")
            co_out = root / "co-scored.json"
            p_co_ub = subprocess.run(
                [sys.executable, "-B", "-I", str(EVAL_KIT), "unblind", "--key", str(case_only_key), "--packets-dir", str(case_only_dir), "--case-verdicts", str(co_cv), "--trials", str(trials_path), "--cases-out", str(co_out)],
                capture_output=True, text=True,
            )
            self.assertEqual(p_co_ub.returncode, 0, p_co_ub.stderr)
            co_scored = {r["trial_id"]: r["status"] for r in json.loads(co_out.read_text(encoding="utf-8"))}
            self.assertEqual(co_scored["c2"], "harness_error")

            mutated_trials = root / "mutated-trials.json"
            altered = self._sample_trials()
            altered[3]["status"] = "pass"
            mutated_trials.write_text(json.dumps(altered), encoding="utf-8")
            mut_out = root / "mut-out.json"
            p_mut = subprocess.run(
                [sys.executable, "-B", "-I", str(EVAL_KIT), "unblind", "--key", str(case_only_key), "--packets-dir", str(case_only_dir), "--case-verdicts", str(co_cv), "--trials", str(mutated_trials), "--cases-out", str(mut_out)],
                capture_output=True, text=True,
            )
            self.assertEqual(p_mut.returncode, 2)
            self.assertFalse(mut_out.exists())

            existing_pw = root / "existing-pw.json"
            existing_pw.write_text("keep", encoding="utf-8")
            joint_cases_out = root / "joint-cases.json"
            good_pw = root / "good-pw.json"
            good_pw.write_text(json.dumps({
                "packets_sha256": bres["packets_sha256"],
                "pairwise_sha256": bres["pairwise_sha256"],
                "verdicts": [{"presentation_id": pw["presentation_id"], "winner": "first"} for pw in pw_packets],
            }), encoding="utf-8")
            joint_dir = root / "joint-blinded"
            joint_key = root / "joint-key.json"
            p_jb = subprocess.run(
                [sys.executable, "-B", "-I", str(EVAL_KIT), "blind", "--trials", str(trials_path), "--out-dir", str(joint_dir), "--key-out", str(joint_key), "--seed", "9", "--pairwise-arms", "baseline", "candidate"],
                capture_output=True, text=True,
            )
            self.assertEqual(p_jb.returncode, 0, p_jb.stderr)
            jres = json.loads(p_jb.stdout)
            jpackets = json.loads((joint_dir / "packets.json").read_text(encoding="utf-8"))
            jpw = json.loads((joint_dir / "pairwise-packets.json").read_text(encoding="utf-8"))
            jcv = root / "jcv.json"
            jcv.write_text(json.dumps({
                "packets_sha256": jres["packets_sha256"],
                "verdicts": [{"case_id": p["case_id"], "verdict": "unknown" if "code fail" in p["output"] else "pass"} for p in jpackets],
            }), encoding="utf-8")
            jpwv = root / "jpwv.json"
            jpwv.write_text(json.dumps({
                "packets_sha256": jres["packets_sha256"],
                "pairwise_sha256": jres["pairwise_sha256"],
                "verdicts": [{"presentation_id": pw["presentation_id"], "winner": "first"} for pw in jpw],
            }), encoding="utf-8")
            p_joint_fail = subprocess.run(
                [sys.executable, "-B", "-I", str(EVAL_KIT), "unblind", "--key", str(joint_key), "--packets-dir", str(joint_dir), "--case-verdicts", str(jcv), "--trials", str(trials_path), "--cases-out", str(joint_cases_out), "--pairwise-verdicts", str(jpwv), "--pairwise-out", str(existing_pw)],
                capture_output=True, text=True,
            )
            self.assertEqual(p_joint_fail.returncode, 2)
            self.assertEqual(existing_pw.read_text(encoding="utf-8"), "keep")
            self.assertFalse(joint_cases_out.exists())

            sym_sub = root / "sym-sub"
            sym_sub.symlink_to(joint_dir)
            dotdot_out = sym_sub / ".." / "escaped.json"
            p_sym = subprocess.run(
                [sys.executable, "-B", "-I", str(EVAL_KIT), "unblind", "--key", str(joint_key), "--packets-dir", str(joint_dir), "--pairwise-verdicts", str(jpwv), "--pairwise-out", str(dotdot_out)],
                capture_output=True, text=True,
            )
            self.assertEqual(p_sym.returncode, 2)
            self.assertFalse((root / "escaped.json").exists())


if __name__ == "__main__":
    unittest.main()
