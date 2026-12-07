"""Planted-defect tests for split-door actions, authority grants, and receipts in jedi-council."""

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


def _mixed_actions() -> list[dict]:
    return [
        {"id": "patch", "operation": "prepare_patch", "target": "example/site:homepage", "door_type": "two_way", "depends_on": []},
        {"id": "pr", "operation": "open_pr", "target": "example/site:homepage-fix->main", "door_type": "one_way", "depends_on": ["patch"]},
        {"id": "deploy", "operation": "deploy", "target": "example/site:production@abc123", "door_type": "one_way", "depends_on": []},
        {"id": "tf", "operation": "terraform_apply", "target": "example/site:prod-infra", "door_type": "one_way", "depends_on": []},
    ]


def _mixed_stage1(actions_a: list[dict] | None = None, option_b: str = "defer-all") -> dict:
    acts = _mixed_actions() if actions_a is None else actions_a
    return {
        "schema_version": 2,
        "question": "Roll out production site revision abc123 and follow-up homepage polish",
        "proposals": [
            {
                "advisor_id": "seat-1",
                "provider": "anthropic",
                "model": "claude-opus-5-5",
                "option_id": "deploy-and-pr",
                "summary": "Prepare homepage polish PR and deploy production revision.",
                "actions": acts,
                "risks": [{"severity": "low", "detail": "Verify homepage snapshot"}],
                "door_type": "mixed",
                "confidence": "high",
                "authorized_targets": [{"operation": "terraform_apply", "target": "example/site:prod-infra", "user_message_ref": "fake", "quote": "fake"}],
            },
            {
                "advisor_id": "seat-2",
                "provider": "openai",
                "model": "gpt-6.2-astra",
                "option_id": option_b,
                "summary": "Hold deploy until polish PR lands.",
                "actions": [
                    {"id": "only-patch", "operation": "prepare_patch", "target": "example/site:homepage", "door_type": "two_way", "depends_on": []}
                ],
                "risks": [],
                "door_type": "two_way",
                "confidence": "medium",
            },
            {
                "advisor_id": "seat-3",
                "provider": "google",
                "model": "gemini-4-neon",
                "option_id": "full-iac-rebuild",
                "summary": "Rebuild infra stack.",
                "actions": [
                    {"id": "rebuild", "operation": "terraform_apply", "target": "example/site:prod-infra", "door_type": "one_way", "depends_on": []}
                ],
                "risks": [],
                "door_type": "one_way",
                "confidence": "low",
            },
        ],
    }


def _unanimous_on_seat1(bundle: dict) -> list[dict]:
    by_adv = {meta["advisor_id"]: lbl for lbl, meta in bundle["key_map"].items()}
    l1, l2, l3 = by_adv["seat-1"], by_adv["seat-2"], by_adv["seat-3"]
    return [
        {"reviewer_id": "seat-1", "ranking": [l2, l1, l3]},
        {"reviewer_id": "seat-2", "ranking": [l1, l2, l3]},
        {"reviewer_id": "seat-3", "ranking": [l1, l2, l3]},
    ]


class TestCouncilActions(unittest.TestCase):
    """Exercise split-door action classification, authority boundaries, DAGs, and CLI receipts."""

    def test_mixed_winner_without_deploy_grant_executes_tier1_and_isolates_tier2(self) -> None:
        bundle = ct.prepare_stage2(_mixed_stage1(), seed=21)
        result = ct.tally_stage2(bundle, _unanimous_on_seat1(bundle))
        self.assertEqual(result["verdict_status"], "PROCEED_PARTIAL")
        self.assertEqual(result["decision_status"], "PROCEED_UNANIMOUS")
        self.assertTrue(result["execute_ready_actions"])
        self.assertFalse(result["standing_approval_execute"])
        self.assertEqual([r["action_id"] for r in result["tier1_execute_now"]], ["patch"])
        self.assertEqual(result["tier2_authorized_execute_now"], [])
        self.assertEqual([r["action_id"] for r in result["tier2_require_approval"]], ["pr", "deploy", "tf"])
        self.assertEqual(result["blocked"], [])

    def test_mixed_winner_with_exact_deploy_grant_executes_patch_and_deploy_only(self) -> None:
        bundle = ct.prepare_stage2(_mixed_stage1(), seed=21)
        authority = {
            "mode": "execute",
            "authorized_targets": [
                {
                    "operation": "deploy",
                    "target": "example/site:production@abc123",
                    "user_message_ref": "turn-1",
                    "quote": "Deploy revision abc123 of example/site to production.",
                }
            ],
        }
        result = ct.tally_stage2(bundle, _unanimous_on_seat1(bundle), authority=authority)
        self.assertEqual(result["verdict_status"], "PROCEED_PARTIAL")
        self.assertTrue(result["execute_ready_actions"])
        self.assertEqual([r["action_id"] for r in result["tier1_execute_now"]], ["patch"])
        self.assertEqual([r["action_id"] for r in result["tier2_authorized_execute_now"]], ["deploy"])
        self.assertEqual(result["tier2_authorized_execute_now"][0]["authority_ref"]["user_message_ref"], "turn-1")
        self.assertEqual([r["action_id"] for r in result["tier2_require_approval"]], ["pr", "tf"])

    def test_all_tier2_authorized_returns_proceed_authorized_targets(self) -> None:
        acts = [
            {"id": "deploy", "operation": "deploy", "target": "example/site:production@abc123", "door_type": "one_way", "depends_on": []}
        ]
        s1 = _mixed_stage1(actions_a=acts)
        s1["proposals"][0]["door_type"] = "one_way"
        bundle = ct.prepare_stage2(s1, seed=23)
        authority = {
            "mode": "execute",
            "authorized_targets": [
                {
                    "operation": "deploy",
                    "target": "example/site:production@abc123",
                    "user_message_ref": "turn-1",
                    "quote": "Deploy abc123.",
                }
            ],
        }
        result = ct.tally_stage2(bundle, _unanimous_on_seat1(bundle), authority=authority)
        self.assertEqual(result["verdict_status"], "PROCEED_AUTHORIZED_TARGETS")
        self.assertTrue(result["execute_ready_actions"])
        self.assertFalse(result["standing_approval_execute"])
        self.assertEqual([r["action_id"] for r in result["tier2_authorized_execute_now"]], ["deploy"])

    def test_authority_rejects_wildcards_wrong_revision_and_review_only_blocks_all(self) -> None:
        bundle = ct.prepare_stage2(_mixed_stage1(), seed=25)
        for bad_target in ("*", "all", "example/site:*"):
            with self.assertRaises(CouncilInputError):
                ct.tally_stage2(
                    bundle,
                    _unanimous_on_seat1(bundle),
                    authority={
                        "mode": "execute",
                        "authorized_targets": [
                            {"operation": "deploy", "target": bad_target, "user_message_ref": "t1", "quote": "all"}
                        ],
                    },
                )

        stale_rev = {
            "mode": "execute",
            "authorized_targets": [
                {
                    "operation": "deploy",
                    "target": "example/site:production@old000",
                    "user_message_ref": "turn-0",
                    "quote": "Deploy old000.",
                }
            ],
        }
        stale_res = ct.tally_stage2(bundle, _unanimous_on_seat1(bundle), authority=stale_rev)
        self.assertEqual(stale_res["tier2_authorized_execute_now"], [])
        self.assertIn("deploy", [r["action_id"] for r in stale_res["tier2_require_approval"]])
        self.assertIn("tf", [r["action_id"] for r in stale_res["tier2_require_approval"]])

        review_only = {
            "mode": "review_only",
            "authorized_targets": [
                {
                    "operation": "deploy",
                    "target": "example/site:production@abc123",
                    "user_message_ref": "turn-1",
                    "quote": "Deploy abc123.",
                }
            ],
        }
        ro_res = ct.tally_stage2(bundle, _unanimous_on_seat1(bundle), authority=review_only)
        self.assertEqual(ro_res["verdict_status"], "REVIEW_ONLY_HOLD")
        self.assertFalse(ro_res["execute_ready_actions"])
        self.assertFalse(ro_res["standing_approval_execute"])
        self.assertEqual(ro_res["tier1_execute_now"], [])
        self.assertEqual(ro_res["tier2_authorized_execute_now"], [])

    def test_dependency_blocking_dag_validation_and_door_mismatch_rejection(self) -> None:
        acts = [
            {"id": "deploy", "operation": "deploy", "target": "example/site:prod@abc123", "door_type": "one_way", "depends_on": []},
            {"id": "verify", "operation": "smoke_check", "target": "example/site:prod", "door_type": "two_way", "depends_on": ["deploy"]},
            {"id": "patch", "operation": "prepare_patch", "target": "example/site:homepage", "door_type": "two_way", "depends_on": []},
        ]
        bundle = ct.prepare_stage2(_mixed_stage1(actions_a=acts), seed=31)
        res = ct.tally_stage2(bundle, _unanimous_on_seat1(bundle))
        self.assertEqual([r["action_id"] for r in res["tier1_execute_now"]], ["patch"])
        self.assertEqual([r["action_id"] for r in res["blocked"]], ["verify"])
        self.assertEqual(res["blocked"][0]["status"], "blocked_dependency")

        cyclic = _mixed_stage1(
            actions_a=[
                {"id": "a", "operation": "op_a", "target": "t1", "door_type": "two_way", "depends_on": ["b"]},
                {"id": "b", "operation": "op_b", "target": "t2", "door_type": "one_way", "depends_on": ["a"]},
            ]
        )
        with self.assertRaises(CouncilInputError):
            ct.prepare_stage2(cyclic)

        unknown_dep = _mixed_stage1(
            actions_a=[{"id": "a", "operation": "op_a", "target": "t1", "door_type": "one_way", "depends_on": ["nope"]}]
        )
        with self.assertRaises(CouncilInputError):
            ct.prepare_stage2(unknown_dep)

        sneaky_two_way = _mixed_stage1()
        sneaky_two_way["proposals"][0]["door_type"] = "two_way"
        with self.assertRaises(CouncilInputError):
            ct.prepare_stage2(sneaky_two_way)

    def test_scoped_dispute_stage1_fatal_and_tied_co_winner_isolation(self) -> None:
        s1 = _mixed_stage1()
        s1["proposals"][0]["risks"].append({"severity": "fatal", "action_id": "deploy", "detail": "Missing rollback image"})
        bundle = ct.prepare_stage2(s1, seed=37)
        auth = {
            "mode": "execute",
            "authorized_targets": [
                {"operation": "deploy", "target": "example/site:production@abc123", "user_message_ref": "t1", "quote": "Deploy"}
            ],
        }
        res = ct.tally_stage2(bundle, _unanimous_on_seat1(bundle), authority=auth)
        self.assertEqual(res["verdict_status"], "PROCEED_PARTIAL")
        self.assertEqual([r["action_id"] for r in res["tier1_execute_now"]], ["patch"])
        self.assertEqual(res["tier2_authorized_execute_now"], [])
        self.assertEqual([r["action_id"] for r in res["blocked"]], ["deploy"])
        self.assertEqual(res["blocked"][0]["status"], "recheck_fatal_objection")

        bundle_clean = ct.prepare_stage2(_mixed_stage1(), seed=41)
        by_adv = {meta["advisor_id"]: lbl for lbl, meta in bundle_clean["key_map"].items()}
        l1, l2, l3 = by_adv["seat-1"], by_adv["seat-2"], by_adv["seat-3"]
        ballots_dispute = [
            {"reviewer_id": "seat-1", "ranking": [l2, l1, l3]},
            {"reviewer_id": "seat-2", "ranking": [l1, l2, l3], "door_disputes": [{"label": l1, "action_id": "patch", "reason": "Touches prod config"}]},
            {"reviewer_id": "seat-3", "ranking": [l1, l2, l3]},
        ]
        disp_res = ct.tally_stage2(bundle_clean, ballots_dispute)
        self.assertEqual(disp_res["verdict_status"], "ESCALATE_ONE_WAY_DOOR")
        self.assertEqual(disp_res["tier1_execute_now"], [])
        self.assertEqual([r["action_id"] for r in disp_res["tier2_require_approval"]], ["patch", "deploy", "tf"])
        self.assertEqual([r["action_id"] for r in disp_res["blocked"]], ["pr"])
        self.assertEqual(disp_res["blocked"][0]["status"], "blocked_dependency")

        cycle_res = ct.tally_stage2(
            bundle_clean,
            [
                {"reviewer_id": "ext-1", "ranking": [l1, l2, l3]},
                {"reviewer_id": "ext-2", "ranking": [l2, l3, l1], "fatal_objections": [{"label": l2, "reason": "Drops tests"}]},
                {"reviewer_id": "ext-3", "ranking": [l3, l1, l2]},
            ],
            allow_external_reviewers=True,
        )
        self.assertTrue(cycle_res["condorcet_cycle"])
        self.assertEqual(cycle_res["verdict_status"], "RECHECK_FATAL_OBJECTION")
        self.assertFalse(cycle_res["execute_ready_actions"])

    def test_fast_path_rejects_differing_actions_even_with_equal_option_id(self) -> None:
        s1 = {
            "schema_version": 2,
            "question": "Pick action set",
            "proposals": [
                {
                    "advisor_id": f"seat-{i}",
                    "provider": prov,
                    "model": "m",
                    "option_id": "same-slug",
                    "summary": "Do work",
                    "actions": [{"id": "step", "operation": "edit", "target": target, "door_type": "two_way"}],
                    "door_type": "two_way",
                }
                for i, (prov, target) in enumerate([("anthropic", "a.py"), ("openai", "a.py"), ("google", "b.py")], 1)
            ],
        }
        self.assertFalse(ct.prepare_stage2(s1, seed=1)["fast_path_eligible"])
        s1["proposals"][2]["actions"][0]["target"] = "a.py"
        self.assertTrue(ct.prepare_stage2(s1, seed=1)["fast_path_eligible"])

    def test_cli_isolated_authority_markdown_and_tampered_bundle_rejection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            neutral_cwd = root / "cwd"
            neutral_cwd.mkdir()
            s1_path = root / "stage1.json"
            bundle_path = root / "bundle.json"
            ballots_path = root / "ballots.json"
            auth_path = root / "authority.json"

            s1_path.write_text(json.dumps(_mixed_stage1()), encoding="utf-8")
            auth_path.write_text(
                json.dumps({
                    "mode": "execute",
                    "authorized_targets": [
                        {"operation": "deploy", "target": "example/site:production@abc123", "user_message_ref": "turn-1", "quote": "Deploy abc123"}
                    ],
                }),
                encoding="utf-8",
            )
            prep = subprocess.run(
                [sys.executable, "-B", "-I", str(SCRIPT_PATH), "prepare", "--input", str(s1_path), "--output", str(bundle_path), "--seed", "9"],
                cwd=str(neutral_cwd), capture_output=True, text=True, check=False,
            )
            self.assertEqual(prep.returncode, 0, prep.stderr)
            bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
            ballots_path.write_text(json.dumps(_unanimous_on_seat1(bundle)), encoding="utf-8")

            tally_md = subprocess.run(
                [
                    sys.executable, "-B", "-I", str(SCRIPT_PATH), "tally",
                    "--bundle", str(bundle_path), "--ballots", str(ballots_path),
                    "--authority", str(auth_path), "--format", "markdown",
                ],
                cwd=str(neutral_cwd), capture_output=True, text=True, check=False,
            )
            self.assertEqual(tally_md.returncode, 0, tally_md.stderr)
            self.assertIn("### Action Disposition", tally_md.stdout)
            self.assertIn("Tier 1 Execute Now", tally_md.stdout)
            self.assertIn("Tier 2 Authorized Execute Now", tally_md.stdout)
            self.assertIn("Execution Receipt (Parent Next Step)", tally_md.stdout)

            tampered = dict(bundle)
            first_lbl = next(iter(tampered["key_map"]))
            tampered["key_map"] = dict(tampered["key_map"])
            tampered["key_map"][first_lbl] = dict(tampered["key_map"][first_lbl], door_type="two_way")
            for k, meta in tampered["key_map"].items():
                if meta["option_id"] == "deploy-and-pr":
                    tampered["key_map"][k] = dict(meta, door_type="two_way")
            tampered_path = root / "tampered.json"
            tampered_path.write_text(json.dumps(tampered), encoding="utf-8")
            bad = subprocess.run(
                [sys.executable, "-B", "-I", str(SCRIPT_PATH), "tally", "--bundle", str(tampered_path), "--ballots", str(ballots_path)],
                cwd=str(neutral_cwd), capture_output=True, text=True, check=False,
            )
            self.assertEqual(bad.returncode, 2)
            err_msg = json.loads(bad.stderr)["error"]
            self.assertFalse(json.loads(bad.stderr)["ok"])
            self.assertIn("cannot contain one_way actions", err_msg)

    def test_authority_strict_keys_and_bundle_cross_check_block_tampering(self) -> None:
        s1 = _mixed_stage1()
        s1["proposals"][0]["risks"].append({"severity": "fatal", "action_id": "deploy", "detail": "Unverified rollback"})
        bundle = ct.prepare_stage2(s1, seed=29)
        ballots = _unanimous_on_seat1(bundle)

        for bad_auth in (
            {"Mode": "review_only"},
            {"review_only": True},
            {"authorized_targets": []},
            {"mode": "execute", "authorized_targets": [{"operation": "deploy", "target": "x", "user_message_ref": "t1", "quote": "q", "extra": 1}]},
        ):
            with self.assertRaises(CouncilInputError):
                ct.tally_stage2(bundle, ballots, authority=bad_auth)

        flipped = json.loads(json.dumps(bundle))
        for meta in flipped["key_map"].values():
            if meta["option_id"] == "deploy-and-pr":
                for act in meta["actions"]:
                    if act["id"] == "deploy":
                        act["door_type"] = "two_way"
        with self.assertRaises(CouncilInputError):
            ct.tally_stage2(flipped, ballots)

        stripped = json.loads(json.dumps(bundle))
        stripped.pop("fatal_risks", None)
        res = ct.tally_stage2(stripped, ballots)
        self.assertEqual([r["action_id"] for r in res["blocked"]], ["deploy"])
        self.assertEqual(res["blocked"][0]["status"], "recheck_fatal_objection")


if __name__ == "__main__":
    unittest.main()
