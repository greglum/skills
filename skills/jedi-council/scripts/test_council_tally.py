"""Planted-defect unit tests for jedi-council scripts."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SCRIPT_PATH = SCRIPT_DIR / "council_tally.py"
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import council_tally as ct
from council_io import CouncilInputError


def _sample_proposals(door_types: tuple[str, str, str] = ("two_way", "two_way", "two_way")) -> dict:
    return {
        "question": "Choose state storage strategy for local session cache",
        "proposals": [
            {
                "advisor_id": "seat-1",
                "provider": "anthropic",
                "model": "claude-opus-5-5",
                "option_id": "sqlite-wal",
                "summary": "Use SQLite in WAL mode with a single writer queue.",
                "steps": ["Add schema", "Enable WAL"],
                "evidence": ["src/cache.py:12"],
                "risks": [{"severity": "low", "detail": "Requires file lock hygiene"}],
                "door_type": door_types[0],
                "confidence": "high",
                "flip_condition": "Multi-host shared writes required",
            },
            {
                "advisor_id": "seat-2",
                "provider": "openai",
                "model": "gpt-6.2-astra",
                "option_id": "json-files",
                "summary": "Store atomic JSON files per session.",
                "steps": ["Write temp file", "Atomic rename"],
                "evidence": ["src/store.py:44"],
                "risks": [{"severity": "medium", "detail": "Slow full-text filtering"}],
                "door_type": door_types[1],
                "confidence": "medium",
                "flip_condition": "More than 50k sessions",
            },
            {
                "advisor_id": "seat-3",
                "provider": "google",
                "model": "gemini-4-neon",
                "option_id": "sqlite-wal-indexed",
                "summary": "Use SQLite WAL plus secondary timestamp index.",
                "steps": ["Create table", "Add index"],
                "evidence": ["src/cache.py:18"],
                "risks": [{"severity": "low", "detail": "Small index overhead"}],
                "door_type": door_types[2],
                "confidence": "high",
                "flip_condition": "Read-only filesystem",
            },
        ],
    }


class TestCouncilTally(unittest.TestCase):
    """Verify blinding, self-bias exclusion, quorum, Condorcet/Borda, door gates, and error contracts."""

    def test_prepare_strips_identity_and_rotates_presentation_order(self) -> None:
        bundle = ct.prepare_stage2(_sample_proposals(), seed=42)
        self.assertEqual(bundle["heterogeneity"], "full_cross_family")
        self.assertEqual(bundle["distinct_families"], ["anthropic", "google", "openai"])
        self.assertFalse(bundle["fast_path_eligible"])

        seen_orders = set()
        for packet in bundle["reviewer_packets"].values():
            self.assertEqual(len(packet), 3)
            seen_orders.add(tuple(entry["label"] for entry in packet))
            for entry in packet:
                for secret_key in ("advisor_id", "provider", "family", "model"):
                    self.assertNotIn(secret_key, entry)
        self.assertEqual(len(seen_orders), 3)

    def test_missing_door_type_or_severity_and_small_panel_are_rejected(self) -> None:
        no_door = _sample_proposals()
        del no_door["proposals"][0]["door_type"]
        with self.assertRaises(CouncilInputError):
            ct.prepare_stage2(no_door)

        no_sev = _sample_proposals()
        del no_sev["proposals"][0]["risks"][0]["severity"]
        with self.assertRaises(CouncilInputError):
            ct.prepare_stage2(no_sev)

        two_only = _sample_proposals()
        two_only["proposals"] = two_only["proposals"][:2]
        with self.assertRaises(CouncilInputError):
            ct.prepare_stage2(two_only)

    def test_fast_path_blocks_single_family_aliases_fatal_risk_and_one_way(self) -> None:
        same = _sample_proposals()
        for prop in same["proposals"]:
            prop["option_id"] = "SQLite-WAL"
        self.assertTrue(ct.prepare_stage2(same, seed=7)["fast_path_eligible"])

        same_family = _sample_proposals()
        for prop, alias in zip(same_family["proposals"], ("anthropic", "claude", "claudeAgent")):
            prop["provider"] = alias
            prop["option_id"] = "sqlite-wal"
        res_fam = ct.prepare_stage2(same_family, seed=7)
        self.assertEqual(res_fam["heterogeneity"], "degraded_single_family")
        self.assertFalse(res_fam["fast_path_eligible"])

        same["proposals"][1]["risks"].append({"severity": "fatal", "detail": "Corrupts NFS"})
        self.assertFalse(ct.prepare_stage2(same, seed=7)["fast_path_eligible"])
        same["proposals"][1]["risks"].pop()
        same["proposals"][2]["door_type"] = "one_way"
        self.assertFalse(ct.prepare_stage2(same, seed=7)["fast_path_eligible"])

    def test_self_vote_exclusion_and_normalized_self_bias_delta(self) -> None:
        bundle = ct.prepare_stage2(_sample_proposals(), seed=11)
        by_adv = {meta["advisor_id"]: lbl for lbl, meta in bundle["key_map"].items()}
        l1, l2, l3 = by_adv["seat-1"], by_adv["seat-2"], by_adv["seat-3"]

        ballots = [
            {"reviewer_id": "seat-1", "ranking": [l1, l3, l2], "strongest_dissent": "Monitor WAL growth."},
            {"reviewer_id": "seat-2", "ranking": [l2, l3, l1]},
            {"reviewer_id": "seat-3", "ranking": [l1, l2, l3]},
        ]
        result = ct.tally_stage2(bundle, ballots)
        self.assertEqual(result["scoring_mode"], "self_excluded")
        self.assertEqual(result["verdict_status"], "PROCEED_UNANIMOUS")
        self.assertTrue(result["standing_approval_execute"])
        self.assertEqual(result["condorcet_winner"], l3)
        standings = {row["label"]: row for row in result["standings"]}
        self.assertGreater(standings[l2]["self_bias_delta"], 0.0)
        self.assertLess(standings[l3]["self_bias_delta"], 0.0)

    def test_unknown_reviewer_and_missing_quorum_block_execution(self) -> None:
        bundle = ct.prepare_stage2(_sample_proposals(), seed=3)
        labels = sorted(bundle["key_map"].keys())
        with self.assertRaises(CouncilInputError):
            ct.tally_stage2(bundle, [{"reviewer_id": "Seat-1", "ranking": labels}])

        partial = ct.tally_stage2(bundle, [{"reviewer_id": "seat-1", "ranking": labels}])
        self.assertEqual(partial["verdict_status"], "INSUFFICIENT_QUORUM")
        self.assertFalse(partial["standing_approval_execute"])

    def test_non_list_fatal_objections_raises_and_cycle_objection_rechecks(self) -> None:
        bundle = ct.prepare_stage2(_sample_proposals(), seed=5)
        a, b, c = sorted(bundle["key_map"].keys())

        with self.assertRaises(CouncilInputError):
            ct.tally_stage2(
                bundle,
                [
                    {"reviewer_id": "seat-1", "ranking": [a, b, c], "fatal_objections": {"label": a, "reason": "bad"}},
                    {"reviewer_id": "seat-2", "ranking": [a, b, c]},
                    {"reviewer_id": "seat-3", "ranking": [a, b, c]},
                ],
            )

        cycle_with_obj = ct.tally_stage2(
            bundle,
            [
                {"reviewer_id": "ext-1", "ranking": [a, b, c]},
                {
                    "reviewer_id": "ext-2",
                    "ranking": [b, c, a],
                    "fatal_objections": [{"label": b, "reason": "Breaks migration", "evidence": "src/m.py:9"}],
                },
                {"reviewer_id": "ext-3", "ranking": [c, a, b]},
            ],
            allow_external_reviewers=True,
        )
        self.assertTrue(cycle_with_obj["condorcet_cycle"])
        self.assertEqual(cycle_with_obj["verdict_status"], "RECHECK_FATAL_OBJECTION")
        self.assertFalse(cycle_with_obj["standing_approval_execute"])

    def test_one_way_door_and_door_disputes_scope_to_winner(self) -> None:
        bundle = ct.prepare_stage2(_sample_proposals(("two_way", "one_way", "two_way")), seed=9)
        by_adv = {meta["advisor_id"]: lbl for lbl, meta in bundle["key_map"].items()}
        l1, l2, l3 = by_adv["seat-1"], by_adv["seat-2"], by_adv["seat-3"]

        losing_one_way = ct.tally_stage2(
            bundle,
            [
                {"reviewer_id": "seat-1", "ranking": [l3, l1, l2]},
                {"reviewer_id": "seat-2", "ranking": [l3, l1, l2]},
                {"reviewer_id": "seat-3", "ranking": [l1, l3, l2]},
            ],
        )
        self.assertEqual(losing_one_way["verdict_status"], "PROCEED_UNANIMOUS")
        self.assertEqual(len(losing_one_way["one_way_flags"]), 1)
        self.assertEqual(len(losing_one_way["leading_one_way_flags"]), 0)

        disputed_winner = ct.tally_stage2(
            bundle,
            [
                {"reviewer_id": "seat-1", "ranking": [l3, l1, l2], "door_disputes": [{"label": l3, "reason": "Drops prod table"}]},
                {"reviewer_id": "seat-2", "ranking": [l3, l1, l2]},
                {"reviewer_id": "seat-3", "ranking": [l1, l3, l2]},
            ],
        )
        self.assertEqual(disputed_winner["verdict_status"], "ESCALATE_ONE_WAY_DOOR")
        self.assertFalse(disputed_winner["standing_approval_execute"])

    def test_stage1_fatal_risk_whitespace_self_vote_and_empty_family_exclusion(self) -> None:
        with_fatal = _sample_proposals()
        with_fatal["proposals"][2]["risks"].append({"severity": "fatal", "detail": "Silent index corruption"})
        bundle = ct.prepare_stage2(with_fatal, seed=11)
        by_adv = {meta["advisor_id"]: lbl for lbl, meta in bundle["key_map"].items()}
        l1, l2, l3 = by_adv["seat-1"], by_adv["seat-2"], by_adv["seat-3"]

        res_fatal = ct.tally_stage2(
            bundle,
            [
                {"reviewer_id": "seat-1 ", "ranking": [l3, l1, l2]},
                {"reviewer_id": "seat-2", "ranking": [l3, l2, l1]},
                {"reviewer_id": "seat-3", "ranking": [l3, l1, l2]},
            ],
        )
        self.assertEqual(res_fatal["verdict_status"], "RECHECK_FATAL_OBJECTION")
        self.assertFalse(res_fatal["standing_approval_execute"])
        self.assertEqual(res_fatal["leading_fatal_objections"][0]["evidence"], "stage1_fatal_risk")

        standings = {row["label"]: row for row in res_fatal["standings"]}
        self.assertEqual(standings[l1]["borda_score"], 1)

        same_fam = _sample_proposals()
        for prop in same_fam["proposals"]:
            prop["provider"] = "anthropic"
        fam_bundle = ct.prepare_stage2(same_fam, seed=2)
        a, b, c = sorted(fam_bundle["key_map"].keys())
        no_votes = ct.tally_stage2(
            fam_bundle,
            [
                {"reviewer_id": "seat-1", "ranking": [a, b, c]},
                {"reviewer_id": "seat-2", "ranking": [a, b, c]},
                {"reviewer_id": "seat-3", "ranking": [a, b, c]},
            ],
            exclude_same_family=True,
        )
        self.assertEqual(no_votes["verdict_status"], "INSUFFICIENT_QUORUM")
        self.assertFalse(no_votes["standing_approval_execute"])
        self.assertEqual(no_votes["ballots_counted"], 0)
        self.assertEqual(ct.normalize_provider_family("cursor"), "cursor")

    def test_cli_rejects_nan_out_of_range_rubric_and_tampered_bundle_with_exit_2(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            stage1 = tmp_dir / "stage1.json"
            bundle = tmp_dir / "bundle.json"
            bad_ballots = tmp_dir / "bad_ballots.json"
            stage1.write_text(json.dumps(_sample_proposals()), encoding="utf-8")

            proc_prep = subprocess.run(
                [sys.executable, "-B", "-I", str(SCRIPT_PATH), "prepare", "--input", str(stage1), "--output", str(bundle)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(proc_prep.returncode, 0, proc_prep.stderr)

            bad_ballots.write_text(
                '[{"reviewer_id":"seat-1","ranking":["Proposal A","Proposal B","Proposal C"],'
                '"rubric_scores":{"Proposal A":{"simplicity":NaN}}}]',
                encoding="utf-8",
            )
            proc_nan = subprocess.run(
                [sys.executable, "-B", "-I", str(SCRIPT_PATH), "tally", "--bundle", str(bundle), "--ballots", str(bad_ballots)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(proc_nan.returncode, 2)
            self.assertFalse(json.loads(proc_nan.stderr)["ok"])

            bad_ballots.write_text(json.dumps([{"reviewer_id": "seat-1", "ranking": [[1], [2], [3]]}]), encoding="utf-8")
            proc_type = subprocess.run(
                [sys.executable, "-B", "-I", str(SCRIPT_PATH), "tally", "--bundle", str(bundle), "--ballots", str(bad_ballots)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(proc_type.returncode, 2)
            self.assertFalse(json.loads(proc_type.stderr)["ok"])

    def test_stage1_fatal_risk_triggers_recheck_and_blocks_standing_approval(self) -> None:
        proposals = _sample_proposals()
        proposals["proposals"][2]["risks"].append({"severity": "fatal", "detail": "Drops WAL journal on NFS"})
        bundle = ct.prepare_stage2(proposals, seed=13)
        by_adv = {meta["advisor_id"]: lbl for lbl, meta in bundle["key_map"].items()}
        l1, l2, l3 = by_adv["seat-1"], by_adv["seat-2"], by_adv["seat-3"]
        ballots = [
            {"reviewer_id": "seat-1", "ranking": [l3, l1, l2]},
            {"reviewer_id": "seat-2", "ranking": [l3, l2, l1]},
            {"reviewer_id": "seat-3", "ranking": [l1, l3, l2]},
        ]
        result = ct.tally_stage2(bundle, ballots)
        self.assertEqual(result["verdict_status"], "RECHECK_FATAL_OBJECTION")
        self.assertFalse(result["standing_approval_execute"])
        self.assertEqual(len(result["stage1_fatal_risks"]), 1)
        self.assertEqual(len(result["leading_fatal_objections"]), 1)

    def test_empty_eligible_electorate_under_same_family_exclusion_blocks_quorum(self) -> None:
        same_family = _sample_proposals()
        for prop, alias in zip(same_family["proposals"], ("anthropic", "claude", "claudeAgent")):
            prop["provider"] = alias
        bundle = ct.prepare_stage2(same_family, seed=17)
        labels = sorted(bundle["key_map"].keys())
        ballots = [
            {"reviewer_id": "seat-1", "ranking": labels},
            {"reviewer_id": "seat-2", "ranking": labels},
            {"reviewer_id": "seat-3", "ranking": labels},
        ]
        result = ct.tally_stage2(bundle, ballots, exclude_same_family=True)
        self.assertEqual(result["scoring_mode"], "same_family_excluded")
        self.assertEqual(result["ballots_counted"], 0)
        self.assertFalse(result["quorum_met"])
        self.assertEqual(result["verdict_status"], "INSUFFICIENT_QUORUM")
        self.assertFalse(result["standing_approval_execute"])


if __name__ == "__main__":
    unittest.main()
