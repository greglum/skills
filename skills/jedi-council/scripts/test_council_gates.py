"""Regression tests for cross-proposal action gate isolation and bundle integrity checks."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import council_tally as ct
from council_actions import classify_actions
from council_io import CouncilInputError
from council_receipts import filter_candidate_entries


def _prop(adv: str, prov: str, model: str, opt: str, actions: list[dict], *, door: str = "two_way", risks: list[dict] | None = None) -> dict:
    return {
        "advisor_id": adv,
        "provider": prov,
        "model": model,
        "option_id": opt,
        "summary": f"Plan {opt}.",
        "steps": [a["id"] for a in actions],
        "actions": actions,
        "evidence": ["repo:1"],
        "risks": risks or [{"severity": "low", "detail": "Low"}],
        "door_type": door,
        "confidence": "high",
        "flip_condition": "none",
    }


def _act(aid: str, op: str, target: str, door: str = "two_way", deps: list[str] | None = None) -> dict:
    return {"id": aid, "operation": op, "target": target, "door_type": door, "depends_on": deps or []}


class TestCouncilGateIsolation(unittest.TestCase):
    """Verify foreign action_id isolation, co-proposer upgrades, DAG signatures, and fatal precedence."""

    def test_shared_option_id_different_dag_does_not_poison_winner(self) -> None:
        s1 = {
            "schema_version": 2,
            "question": "Pick edit plan",
            "proposals": [
                _prop("seat-1", "anthropic", "c", "same", [_act("patch", "edit", "repo:a.py")]),
                _prop(
                    "seat-2", "openai", "o", "same", [_act("other", "delete", "repo:prod", "one_way")],
                    door="one_way", risks=[{"severity": "fatal", "detail": "Deletes prod"}],
                ),
                _prop("seat-3", "google", "g", "alt", [_act("read", "read", "repo:b.py")]),
            ],
        }
        bundle = ct.prepare_stage2(s1, seed=4)
        by_adv = {m["advisor_id"]: lbl for lbl, m in bundle["key_map"].items()}
        l1, l2, l3 = by_adv["seat-1"], by_adv["seat-2"], by_adv["seat-3"]
        res = ct.tally_stage2(
            bundle,
            [
                {"reviewer_id": "seat-1", "ranking": [l1, l3, l2], "door_disputes": [{"label": l2, "action_id": "other", "reason": "Prod delete"}]},
                {"reviewer_id": "seat-2", "ranking": [l1, l2, l3]},
                {"reviewer_id": "seat-3", "ranking": [l1, l2, l3]},
            ],
        )
        self.assertEqual(res["verdict_status"], "PROCEED_UNANIMOUS")
        self.assertEqual([r["action_id"] for r in res["tier1_execute_now"]], ["patch"])

    def test_cross_proposal_action_collision_variant_target_and_duplicate_pairs(self) -> None:
        s1 = {
            "schema_version": 2,
            "question": "Rollout order",
            "proposals": [
                _prop("seat-1", "anthropic", "c", "rollout", [
                    _act("step-1", "edit", "docs/README.md"),
                    _act("step-2", "migrate", "db:prod_users", deps=["step-1"]),
                    _act("step-3", "deploy", "site:prod", deps=["step-1"]),
                    _act("step-4", "deploy", "site:prod", deps=["step-1"]),
                ]),
                _prop("seat-2", "openai", "o", "rollout", [
                    _act("step-1", "migrate", "db:prod_users"),
                    _act("step-2", "deploy", "site:production", "one_way", ["step-1"]),
                ], door="mixed"),
                _prop("seat-3", "google", "g", "noop", [_act("s", "read", "repo:a")]),
            ],
        }
        bundle = ct.prepare_stage2(s1, seed=8)
        by_adv = {m["advisor_id"]: lbl for lbl, m in bundle["key_map"].items()}
        l1, l2, l3 = by_adv["seat-1"], by_adv["seat-2"], by_adv["seat-3"]
        res = ct.tally_stage2(
            bundle,
            [
                {"reviewer_id": "seat-1", "ranking": [l1, l3, l2]},
                {"reviewer_id": "seat-2", "ranking": [l1, l2, l3]},
                {
                    "reviewer_id": "seat-3", "ranking": [l1, l2, l3],
                    "fatal_objections": [{"label": l2, "action_id": "step-1", "reason": "Unsafe user migration", "evidence": "db.sql:9"}],
                },
            ],
        )
        self.assertEqual([r["action_id"] for r in res["tier1_execute_now"]], ["step-1"])
        self.assertEqual({r["action_id"]: r["status"] for r in res["blocked"]}["step-2"], "recheck_fatal_objection")
        self.assertEqual([r["action_id"] for r in res["tier2_require_approval"]], ["step-3", "step-4"])

    def test_v2_bundle_checks_action_ids_missing_anon_and_structural_fast_path(self) -> None:
        def dag_prop(adv: str, prov: str, a1: str, docs: str, t1: str) -> dict:
            return _prop(adv, prov, prov, "same", [
                _act(a1, "build_schema", "db"),
                _act(docs, "lint_docs", "docs"),
                _act(t1, "test_mig", "tests", deps=[a1]),
            ])

        same_local_renamed = {"schema_version": 2, "question": "DAG test", "proposals": [
            dag_prop("seat-1", "anthropic", "a1", "docs", "t1"),
            dag_prop("seat-2", "openai", "step1", "lint", "t2"),
            dag_prop("seat-3", "google", "act1", "d", "t3"),
        ]}
        self.assertTrue(ct.prepare_stage2(same_local_renamed, seed=1)["fast_path_eligible"])

        swapped_id_dep = {"schema_version": 2, "question": "DAG test", "proposals": [
            dag_prop("seat-1", "anthropic", "a1", "docs", "a3"),
            _prop("seat-2", "openai", "o", "same", [
                _act("docs", "build_schema", "db"),
                _act("a1", "lint_docs", "docs"),
                _act("a3", "test_mig", "tests", deps=["a1"]),
            ]),
            dag_prop("seat-3", "google", "a1", "docs", "a3"),
        ]}
        self.assertFalse(ct.prepare_stage2(swapped_id_dep, seed=1)["fast_path_eligible"])

        bundle = ct.prepare_stage2(same_local_renamed, seed=2)
        labels = sorted(bundle["key_map"].keys())
        ballots = [{"reviewer_id": s, "ranking": labels} for s in ("seat-1", "seat-2", "seat-3")]
        no_anon = json.loads(json.dumps(bundle))
        no_anon.pop("anonymized_proposals")
        with self.assertRaises(CouncilInputError):
            ct.tally_stage2(no_anon, ballots)
        swapped = json.loads(json.dumps(bundle))
        km_acts = swapped["key_map"][labels[0]]["actions"]
        km_acts[0]["id"], km_acts[1]["id"] = km_acts[1]["id"], km_acts[0]["id"]
        km_acts[2]["depends_on"] = [km_acts[0]["id"]]
        with self.assertRaises(CouncilInputError):
            ct.tally_stage2(swapped, ballots)

    def test_scoped_fatal_tier1_overrides_unapproved_tier2_when_nothing_ready(self) -> None:
        s1 = {
            "schema_version": 2,
            "question": "Mixed fatal check",
            "proposals": [
                _prop("seat-1", "anthropic", "c", "mix", [
                    _act("patch", "edit", "repo:a.py"),
                    _act("ship", "deploy", "site:prod", "one_way"),
                ], door="mixed"),
                _prop("seat-2", "openai", "o", "alt", [_act("r", "read", "repo:b.py")]),
                _prop("seat-3", "google", "g", "alt2", [_act("r2", "read", "repo:c.py")]),
            ],
        }
        bundle = ct.prepare_stage2(s1, seed=5)
        by_adv = {m["advisor_id"]: lbl for lbl, m in bundle["key_map"].items()}
        l1, l2, l3 = by_adv["seat-1"], by_adv["seat-2"], by_adv["seat-3"]
        res = ct.tally_stage2(
            bundle,
            [
                {"reviewer_id": "seat-1", "ranking": [l1, l2, l3]},
                {"reviewer_id": "seat-2", "ranking": [l1, l2, l3], "fatal_objections": [{"label": l1, "action_id": "patch", "reason": "Corrupts config"}]},
                {"reviewer_id": "seat-3", "ranking": [l1, l2, l3]},
            ],
        )
        self.assertEqual(res["verdict_status"], "RECHECK_FATAL_OBJECTION")
        self.assertFalse(res["execute_ready_actions"])

    def test_scoped_co_proposer_dispute_overlapping_verb_isolation_and_mixed_v1_fail_closed(self) -> None:
        dispute_s1 = {
            "schema_version": 2,
            "question": "Dispute propagation",
            "proposals": [
                _prop("seat-1", "anthropic", "c", "rollout", [_act("e", "edit", "docs/README.md"), _act("d", "deploy", "site:prod")]),
                _prop("seat-2", "openai", "o", "rollout", [_act("x", "edit", "docs/README.md"), _act("b", "deploy", "site:production")]),
                _prop("seat-3", "google", "g", "alt", [_act("r", "read", "repo:a")]),
            ],
        }
        db = ct.prepare_stage2(dispute_s1, seed=3)
        by_adv = {m["advisor_id"]: lbl for lbl, m in db["key_map"].items()}
        l1, l2, l3 = by_adv["seat-1"], by_adv["seat-2"], by_adv["seat-3"]
        dres = ct.tally_stage2(
            db,
            [
                {"reviewer_id": "seat-1", "ranking": [l1, l3, l2]},
                {"reviewer_id": "seat-2", "ranking": [l1, l2, l3]},
                {"reviewer_id": "seat-3", "ranking": [l1, l2, l3], "door_disputes": [{"label": l2, "action_id": "b", "reason": "Prod deploy"}]},
            ],
        )
        self.assertTrue(dres["leading_one_way_flags"])
        self.assertEqual(dres["verdict_status"], "PROCEED_PARTIAL")
        self.assertEqual([r["action_id"] for r in dres["tier1_execute_now"]], ["e"])
        self.assertEqual([r["action_id"] for r in dres["tier2_require_approval"]], ["d"])

        verb_s1 = {
            "schema_version": 2,
            "question": "Overlapping verb isolation",
            "proposals": [
                _prop("seat-1", "anthropic", "c", "fix", [_act("app", "edit", "src/app.py"), _act("stg", "deploy", "site:staging")]),
                _prop("seat-2", "openai", "o", "fix", [
                    _act("app", "edit", "src/app.py"),
                    _act("tf", "edit", "infra/prod.tf", "one_way"),
                    _act("prd", "deploy", "site:prod", "one_way"),
                ], door="mixed"),
                _prop("seat-3", "google", "g", "alt", [_act("r", "read", "repo:a")]),
            ],
        }
        vb = ct.prepare_stage2(verb_s1, seed=6)
        v_adv = {m["advisor_id"]: lbl for lbl, m in vb["key_map"].items()}
        vl1, vl2, vl3 = v_adv["seat-1"], v_adv["seat-2"], v_adv["seat-3"]
        vres = ct.tally_stage2(
            vb,
            [
                {"reviewer_id": "seat-1", "ranking": [vl1, vl3, vl2]},
                {"reviewer_id": "seat-2", "ranking": [vl1, vl2, vl3]},
                {"reviewer_id": "seat-3", "ranking": [vl1, vl2, vl3], "fatal_objections": [{"label": vl2, "action_id": "tf", "reason": "Infra risk"}]},
            ],
        )
        self.assertEqual(vres["verdict_status"], "PROCEED_UNANIMOUS")
        self.assertEqual([r["action_id"] for r in vres["tier1_execute_now"]], ["app", "stg"])

        v1_mix_oneway = {
            "schema_version": 1,
            "question": "Mixed v1 co-proposer",
            "proposals": [
                _prop("seat-1", "anthropic", "c", "same", [_act("a1", "deploy", "site:prod")]),
                {
                    "advisor_id": "seat-2", "provider": "openai", "model": "o", "option_id": "same",
                    "summary": "Same.", "steps": ["Deploy"], "evidence": ["x:1"],
                    "risks": [{"severity": "low", "detail": "Low"}], "door_type": "one_way", "confidence": "low", "flip_condition": "none",
                },
                _prop("seat-3", "google", "g", "other", [_act("r", "read", "repo:a")]),
            ],
        }
        b1 = ct.prepare_stage2(v1_mix_oneway, seed=7)
        b1_adv = {m["advisor_id"]: lbl for lbl, m in b1["key_map"].items()}
        bl1, bl2, bl3 = b1_adv["seat-1"], b1_adv["seat-2"], b1_adv["seat-3"]
        r1 = ct.tally_stage2(b1, [
            {"reviewer_id": "seat-1", "ranking": [bl1, bl3, bl2]},
            {"reviewer_id": "seat-2", "ranking": [bl1, bl2, bl3]},
            {"reviewer_id": "seat-3", "ranking": [bl1, bl2, bl3]},
        ])
        self.assertEqual(r1["verdict_status"], "ESCALATE_ONE_WAY_DOOR")
        self.assertEqual(r1["tier1_execute_now"], [])

        v1_mix_fatal = json.loads(json.dumps(v1_mix_oneway))
        v1_mix_fatal["proposals"][1]["door_type"] = "two_way"
        v1_mix_fatal["proposals"][1]["risks"] = [{"severity": "fatal", "detail": "Drops state"}]
        b2 = ct.prepare_stage2(v1_mix_fatal, seed=7)
        b2_adv = {m["advisor_id"]: lbl for lbl, m in b2["key_map"].items()}
        fl1, fl2, fl3 = b2_adv["seat-1"], b2_adv["seat-2"], b2_adv["seat-3"]
        r2 = ct.tally_stage2(b2, [
            {"reviewer_id": "seat-1", "ranking": [fl1, fl3, fl2]},
            {"reviewer_id": "seat-2", "ranking": [fl1, fl2, fl3]},
            {"reviewer_id": "seat-3", "ranking": [fl1, fl2, fl3]},
        ])
        self.assertEqual(r2["verdict_status"], "RECHECK_FATAL_OBJECTION")
        self.assertEqual(r2["tier1_execute_now"], [])

    def test_v1_mixed_tie_and_foreign_action_id_gates_fail_closed(self) -> None:
        def _v1_prop(adv: str, prov: str, opt: str, risks: list[dict] | None = None) -> dict:
            prop = _prop(adv, prov, prov[0], opt, [], risks=risks)
            del prop["actions"]
            return prop

        tie_s1 = {
            "schema_version": 1,
            "question": "Mixed v1 tie handling",
            "proposals": [
                _v1_prop("seat-1", "anthropic", "same"),
                _prop("seat-2", "openai", "o", "same", [_act("a1", "deploy", "site:prod")]),
                _prop("seat-3", "google", "g", "other", [_act("b1", "edit", "app.py")]),
                _prop("seat-4", "mistral", "m", "other2", [_act("c1", "read", "repo:a")]),
            ],
        }
        tb = ct.prepare_stage2(tie_s1, seed=1)
        t_adv = {m["advisor_id"]: lbl for lbl, m in tb["key_map"].items()}
        l1, l2, l3, l4 = t_adv["seat-1"], t_adv["seat-2"], t_adv["seat-3"], t_adv["seat-4"]
        tie_ballots = [
            {"reviewer_id": "seat-1", "ranking": [l3, l2, l4, l1]},
            {"reviewer_id": "seat-2", "ranking": [l1, l3, l4, l2]},
            {"reviewer_id": "seat-3", "ranking": [l1, l2, l4, l3]},
            {"reviewer_id": "seat-4", "ranking": [l3, l1, l2, l4]},
        ]
        fatal_tie = json.loads(json.dumps(tie_ballots))
        fatal_tie[2]["fatal_objections"] = [{"label": l2, "action_id": "a1", "reason": "Unsafe rollout"}]
        rf = ct.tally_stage2(tb, fatal_tie)
        self.assertIsNone(rf["condorcet_winner"])
        self.assertEqual(rf["tied_top_labels"], sorted([l1, l3]))
        self.assertEqual(rf["verdict_status"], "RECHECK_FATAL_OBJECTION")
        self.assertFalse(rf["execute_ready_actions"])
        self.assertTrue(rf["leading_fatal_objections"])
        self.assertEqual(rf["tier1_execute_now"], [])

        disp_tie = json.loads(json.dumps(tie_ballots))
        disp_tie[2]["door_disputes"] = [{"label": l2, "action_id": "a1", "reason": "Irreversible rollout"}]
        rd = ct.tally_stage2(tb, disp_tie)
        self.assertEqual(rd["verdict_status"], "ESCALATE_ONE_WAY_DOOR")
        self.assertFalse(rd["execute_ready_actions"])
        self.assertTrue(rd["leading_one_way_flags"])
        self.assertEqual(rd["tier1_execute_now"], [])

        risk_s1 = json.loads(json.dumps(tie_s1))
        risk_s1["proposals"][1]["risks"] = [{"severity": "fatal", "detail": "Drops state"}]
        rb = ct.prepare_stage2(risk_s1, seed=1)
        r_adv = {m["advisor_id"]: lbl for lbl, m in rb["key_map"].items()}
        rl1, rl2, rl3, rl4 = r_adv["seat-1"], r_adv["seat-2"], r_adv["seat-3"], r_adv["seat-4"]
        rr = ct.tally_stage2(rb, [
            {"reviewer_id": "seat-1", "ranking": [rl3, rl2, rl4, rl1]},
            {"reviewer_id": "seat-2", "ranking": [rl1, rl3, rl4, rl2]},
            {"reviewer_id": "seat-3", "ranking": [rl1, rl2, rl4, rl3]},
            {"reviewer_id": "seat-4", "ranking": [rl3, rl1, rl2, rl4]},
        ])
        self.assertEqual(rr["verdict_status"], "RECHECK_FATAL_OBJECTION")
        self.assertFalse(rr["execute_ready_actions"])

        bad_risk_s1 = json.loads(json.dumps(tie_s1))
        bad_risk_s1["proposals"][0]["risks"] = [{"severity": "fatal", "action_id": "a1", "detail": "Orphan action_id"}]
        with self.assertRaises(CouncilInputError):
            ct.prepare_stage2(bad_risk_s1, seed=1)

        with self.assertRaises(CouncilInputError):
            bad_f = json.loads(json.dumps(tie_ballots))
            bad_f[2]["fatal_objections"] = [{"label": l1, "action_id": "a1", "reason": "Orphan action_id"}]
            ct.tally_stage2(tb, bad_f)

        with self.assertRaises(CouncilInputError):
            bad_d = json.loads(json.dumps(tie_ballots))
            bad_d[2]["door_disputes"] = [{"label": l1, "action_id": "a1", "reason": "Orphan action_id"}]
            ct.tally_stage2(tb, bad_d)

        with self.assertRaises(CouncilInputError):
            crafted = json.loads(json.dumps(tb))
            crafted["fatal_risks"] = [{"label": l1, "action_id": "a1", "detail": "Orphan action_id"}]
            ct.tally_stage2(crafted, tie_ballots)

        key_map = {
            "Proposal A": {"advisor_id": "s1", "provider": "anthropic", "family": "anthropic", "model": "c", "option_id": "same", "door_type": "two_way", "actions": [_act("a1", "deploy", "site:prod")]},
            "Proposal B": {"advisor_id": "s2", "provider": "openai", "family": "openai", "model": "o", "option_id": "same", "door_type": "two_way", "actions": []},
            "Proposal C": {"advisor_id": "s3", "provider": "google", "family": "google", "model": "g", "option_id": "other", "door_type": "two_way", "actions": [_act("r", "read", "repo:a")]},
        }
        fatal_entry = {"label": "Proposal B", "option_id": "same", "action_id": "legacy_id", "reason": "Fatal defect"}
        dispute_entry = {"label": "Proposal B", "option_id": "same", "source": "dispute", "action_id": "legacy_id", "reason": "One-way defect"}
        self.assertEqual(len(filter_candidate_entries([fatal_entry], {"Proposal A"}, {"same"}, key_map)), 1)
        self.assertEqual(len(filter_candidate_entries([dispute_entry], {"Proposal A"}, {"same"}, key_map)), 1)

        auth = {"mode": "execute", "authorized_targets": []}
        cf = classify_actions(
            "Proposal A", key_map["Proposal A"], auth,
            quorum_met=True, vote_decision_status="PROCEED_CONSENSUS",
            leading_fatal=[fatal_entry], leading_one_way=[],
            ambiguous_tie_blocked=False, key_map=key_map,
        )
        self.assertEqual(cf["verdict_status"], "RECHECK_FATAL_OBJECTION")
        self.assertEqual(cf["tier1_execute_now"], [])

        cd = classify_actions(
            "Proposal A", key_map["Proposal A"], auth,
            quorum_met=True, vote_decision_status="PROCEED_CONSENSUS",
            leading_fatal=[], leading_one_way=[dispute_entry],
            ambiguous_tie_blocked=False, key_map=key_map,
        )
        self.assertEqual(cd["verdict_status"], "ESCALATE_ONE_WAY_DOOR")
        self.assertEqual(cd["tier1_execute_now"], [])
        self.assertEqual([r["action_id"] for r in cd["tier2_require_approval"]], ["a1"])


if __name__ == "__main__":
    unittest.main()
