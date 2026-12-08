#!/usr/bin/env python3
"""Deterministic anonymizer, position-bias rotator, and Condorcet/Borda tally CLI for jedi-council."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

_SCRIPT_DIR = str(Path(__file__).resolve().parent)
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

from council_actions import action_op_target, classify_actions, validate_authority
from council_io import (
    CouncilInputError,
    evaluate_tier_parity,
    format_verification_warning,
    normalize_provider_family,
    read_json_safe,
    require_non_empty_str,
    serialize_json_safe,
    write_text_atomic,
)
from council_prepare import prepare_stage2
from council_receipts import (
    filter_candidate_entries,
    format_markdown_receipt,
    optional_action_id,
    validate_bundle_fatal_risks,
    validate_bundle_key_map,
)
from council_scoring import (
    compute_rubric_averages,
    compute_self_bias_deltas,
    find_condorcet_winner,
    score_rankings,
)


def tally_stage2(
    bundle: dict[str, Any],
    ballots_payload: Any,
    *,
    include_self_votes: bool = False,
    exclude_same_family: bool = False,
    allow_external_reviewers: bool = False,
    authority: dict[str, Any] | None = None,
    expected_subject_digest: str | None = None,
) -> dict[str, Any]:
    """Aggregate Stage 2 ballots via self-excluded Condorcet and Borda scoring with quorum and door gates."""
    key_map, schema_version = validate_bundle_key_map(bundle)
    raw_digest = bundle.get("subject_digest")
    if raw_digest is not None and not isinstance(raw_digest, str):
        raise CouncilInputError("Bundle 'subject_digest' must be a string when present")
    bundle_digest = raw_digest.strip() if isinstance(raw_digest, str) else ""
    if expected_subject_digest is not None:
        if not isinstance(expected_subject_digest, str) or not expected_subject_digest.strip():
            raise CouncilInputError("expected_subject_digest must be a non-empty string when provided")
        expected_clean = expected_subject_digest.strip()
        if not bundle_digest:
            raise CouncilInputError(
                f"Bundle is missing 'subject_digest' (expected '{expected_clean}'); rerun Stage 1 on the current revision"
            )
        if bundle_digest != expected_clean:
            raise CouncilInputError(
                f"Subject digest mismatch: bundle='{bundle_digest}', expected='{expected_clean}'; rerun Stage 1 on the current revision"
            )
    derived_aliases = {
        meta["raw_option_id"]: meta["option_id"]
        for meta in key_map.values()
        if meta.get("raw_option_id") and meta["raw_option_id"] != meta["option_id"]
    }
    raw_aliases = bundle.get("applied_option_aliases")
    if raw_aliases is not None:
        if not isinstance(raw_aliases, dict) or not all(
            isinstance(k, str) and isinstance(v, str) for k, v in raw_aliases.items()
        ):
            raise CouncilInputError("Bundle 'applied_option_aliases' must be an object of string mappings when present")
        if raw_aliases != derived_aliases:
            raise CouncilInputError("Bundle 'applied_option_aliases' does not match key_map raw_option_id mappings")
        applied_option_aliases = dict(raw_aliases)
    else:
        applied_option_aliases = derived_aliases
    authority_cfg = validate_authority(authority)
    labels = sorted(key_map.keys())
    label_set = set(labels)
    stage1_fatal_risks = validate_bundle_fatal_risks(bundle, key_map, label_set)
    panel_size = len(labels)
    owner_by_label = {lbl: meta["advisor_id"] for lbl, meta in key_map.items()}
    family_by_label = {lbl: meta["family"] for lbl, meta in key_map.items()}
    family_by_advisor = {meta["advisor_id"]: meta["family"] for meta in key_map.values()}
    known_advisors = set(family_by_advisor.keys())

    if isinstance(ballots_payload, dict):
        raw_ballots = ballots_payload.get("ballots")
    elif isinstance(ballots_payload, list):
        raw_ballots = ballots_payload
    else:
        raise CouncilInputError("Ballots input must be a JSON array or an object containing 'ballots'")
    if not isinstance(raw_ballots, list) or not raw_ballots:
        raise CouncilInputError("At least one Stage 2 ballot is required")

    validated_ballots: list[dict[str, Any]] = []
    seen_reviewers: set[str] = set()
    fatal_objections: list[dict[str, str]] = []
    door_disputes: list[dict[str, str]] = []
    dissents: list[dict[str, str]] = []

    for idx, item in enumerate(raw_ballots):
        ctx = f"ballots[{idx}]"
        if not isinstance(item, dict):
            raise CouncilInputError(f"{ctx} must be a JSON object")
        reviewer_id = require_non_empty_str(item, "reviewer_id", ctx)
        if reviewer_id in seen_reviewers:
            raise CouncilInputError(f"Duplicate reviewer_id: {reviewer_id}")
        if not allow_external_reviewers and reviewer_id not in known_advisors:
            raise CouncilInputError(f"{ctx}: unknown reviewer_id '{reviewer_id}' (expected one of {sorted(known_advisors)})")
        seen_reviewers.add(reviewer_id)
        ranking = item.get("ranking")
        if not isinstance(ranking, list) or len(ranking) != panel_size or not all(isinstance(r, str) for r in ranking):
            raise CouncilInputError(f"{ctx}: 'ranking' must be a list of {panel_size} label strings")
        if set(ranking) != label_set:
            raise CouncilInputError(f"{ctx}: 'ranking' must be an exact permutation of {labels}")
        validated_ballots.append({**item, "reviewer_id": reviewer_id})

        if "fatal_objections" in item and item["fatal_objections"] is not None:
            raw_obj = item["fatal_objections"]
            if not isinstance(raw_obj, list):
                raise CouncilInputError(f"{ctx}: 'fatal_objections' must be a list")
            for o_idx, obj in enumerate(raw_obj):
                o_ctx = f"{ctx}.fatal_objections[{o_idx}]"
                if not isinstance(obj, dict):
                    raise CouncilInputError(f"{o_ctx} must be an object")
                target_lbl = require_non_empty_str(obj, "label", o_ctx)
                if target_lbl not in label_set:
                    raise CouncilInputError(f"{o_ctx}: unknown label '{target_lbl}'")
                action_id = optional_action_id(obj, key_map[target_lbl], o_ctx)
                fatal_objections.append({
                    "source": "peer_objection",
                    "reviewer_id": reviewer_id,
                    "label": target_lbl,
                    "option_id": key_map[target_lbl]["option_id"],
                    "reason": require_non_empty_str(obj, "reason", o_ctx),
                    "evidence": str(obj.get("evidence", "")).strip(),
                    "action_id": action_id,
                    **action_op_target(key_map[target_lbl], action_id),
                })

        if "door_disputes" in item and item["door_disputes"] is not None:
            raw_disp = item["door_disputes"]
            if not isinstance(raw_disp, list):
                raise CouncilInputError(f"{ctx}: 'door_disputes' must be a list")
            for d_idx, disp in enumerate(raw_disp):
                d_ctx = f"{ctx}.door_disputes[{d_idx}]"
                if not isinstance(disp, dict):
                    raise CouncilInputError(f"{d_ctx} must be an object")
                target_lbl = require_non_empty_str(disp, "label", d_ctx)
                if target_lbl not in label_set:
                    raise CouncilInputError(f"{d_ctx}: unknown label '{target_lbl}'")
                action_id = optional_action_id(disp, key_map[target_lbl], d_ctx)
                door_disputes.append({
                    "reviewer_id": reviewer_id,
                    "label": target_lbl,
                    "option_id": key_map[target_lbl]["option_id"],
                    "reason": require_non_empty_str(disp, "reason", d_ctx),
                    "action_id": action_id,
                    **action_op_target(key_map[target_lbl], action_id),
                })

        dissent = item.get("strongest_dissent")
        if dissent is not None and not isinstance(dissent, str):
            raise CouncilInputError(f"{ctx}: 'strongest_dissent' must be a string")
        if isinstance(dissent, str) and dissent.strip():
            dissents.append({"reviewer_id": reviewer_id, "detail": dissent.strip()})

    raw_borda, raw_wins, raw_active = score_rankings(
        labels, validated_ballots, owner_by_label, family_by_label, family_by_advisor, exclude_self=False
    )
    excl_borda, excl_wins, excl_active = score_rankings(
        labels, validated_ballots, owner_by_label, family_by_label, family_by_advisor,
        exclude_self=not include_self_votes, exclude_same_family=exclude_same_family,
    )
    use_excluded = (not include_self_votes) or exclude_same_family
    active_borda = excl_borda if use_excluded else raw_borda
    active_wins = excl_wins if use_excluded else raw_wins
    active_ballots = excl_active if use_excluded else raw_active
    if exclude_same_family:
        active_mode = "same_family_excluded"
    elif not include_self_votes:
        active_mode = "self_excluded"
    else:
        active_mode = "raw_all_ballots"

    condorcet_winner, has_cycle, cycle_members = find_condorcet_winner(labels, active_wins)
    rubric_avg = compute_rubric_averages(
        labels, validated_ballots, owner_by_label, family_by_label, family_by_advisor,
        exclude_self=not include_self_votes, exclude_same_family=exclude_same_family,
    )
    self_deltas = compute_self_bias_deltas(labels, validated_ballots, owner_by_label)

    sorted_borda = sorted(
        labels,
        key=lambda lbl: (-active_borda[lbl], -rubric_avg.get(lbl, {}).get("overall_mean", 0.0), lbl),
    )
    top_score = active_borda[sorted_borda[0]]
    tied_top = [lbl for lbl in labels if active_borda[lbl] == top_score]
    borda_winner = tied_top[0] if len(tied_top) == 1 else None
    leading_label = condorcet_winner or sorted_borda[0]

    candidate_set = {leading_label}
    if condorcet_winner is None:
        candidate_set.update(tied_top)
        candidate_set.update(cycle_members)
    candidate_options = {key_map[lbl]["option_id"] for lbl in candidate_set}

    eligible_leader_ballots = 0
    leader_first_votes = 0
    for ballot in validated_ballots:
        reviewer = ballot["reviewer_id"]
        filtered = [
            lbl for lbl in ballot["ranking"]
            if not (
                (not include_self_votes and owner_by_label[lbl] == reviewer)
                or (exclude_same_family and family_by_advisor.get(reviewer) == family_by_label[lbl])
            )
        ]
        if leading_label in filtered:
            eligible_leader_ballots += 1
            if filtered[0] == leading_label:
                leader_first_votes += 1

    author_one_way: list[dict[str, str]] = []
    for lbl, meta in key_map.items():
        if meta["actions"]:
            for act in meta["actions"]:
                if act["door_type"] == "one_way":
                    author_one_way.append({
                        "label": lbl,
                        "option_id": meta["option_id"],
                        "advisor_id": meta["advisor_id"],
                        "source": "author",
                        "action_id": act["id"],
                        "operation": act["operation"],
                        "target": act["target"],
                    })
        elif meta["door_type"] in {"one_way", "mixed"}:
            author_one_way.append({
                "label": lbl,
                "option_id": meta["option_id"],
                "advisor_id": meta["advisor_id"],
                "source": "author",
            })
    all_one_way = author_one_way + [
        {
            "label": d["label"],
            "option_id": d["option_id"],
            "advisor_id": d["reviewer_id"],
            "source": "dispute",
            "reason": d["reason"],
            "action_id": d.get("action_id", ""),
            **action_op_target(key_map[d["label"]], d.get("action_id", "")),
        }
        for d in door_disputes
    ]
    leading_one_way = filter_candidate_entries(all_one_way, candidate_set, candidate_options, key_map)
    all_fatal = stage1_fatal_risks + fatal_objections
    leading_fatal = filter_candidate_entries(all_fatal, candidate_set, candidate_options, key_map)
    quorum_met = len(validated_ballots) >= panel_size and active_ballots >= panel_size

    distinct_families = sorted({meta["family"] for meta in key_map.values()})
    heterogeneity = (
        "full_cross_family" if len(distinct_families) >= 3
        else "partial_cross_family" if len(distinct_families) == 2
        else "degraded_single_family"
    )
    echo_consensus_warning = heterogeneity == "degraded_single_family"
    tier_parity, tier_mismatch_warning, distinct_tiers = evaluate_tier_parity(
        [meta.get("capability_tier", "") for meta in key_map.values()]
    )

    if not quorum_met:
        vote_decision_status = "INSUFFICIENT_QUORUM"
    elif echo_consensus_warning or tier_mismatch_warning:
        vote_decision_status = "PROCEED_CHAIRMAN_TIEBREAK"
    elif (
        eligible_leader_ballots > 0
        and leader_first_votes == eligible_leader_ballots
        and len(tied_top) == 1
        and condorcet_winner == leading_label
    ):
        vote_decision_status = "PROCEED_UNANIMOUS"
    elif condorcet_winner is not None and borda_winner == condorcet_winner:
        vote_decision_status = "PROCEED_CONSENSUS"
    else:
        vote_decision_status = "PROCEED_CHAIRMAN_TIEBREAK"

    leading_meta = key_map[leading_label]
    ambiguous_tie_blocked = (
        condorcet_winner is None
        and len(candidate_options) > 1
        and bool(leading_fatal or leading_one_way)
    )
    if leading_meta["actions"]:
        action_summary = classify_actions(
            leading_label,
            leading_meta,
            authority_cfg,
            quorum_met=quorum_met,
            vote_decision_status=vote_decision_status,
            leading_fatal=leading_fatal,
            leading_one_way=leading_one_way,
            ambiguous_tie_blocked=ambiguous_tie_blocked,
            key_map=key_map,
            echo_consensus_warning=echo_consensus_warning,
            tier_mismatch_warning=tier_mismatch_warning,
        )
        verdict_status = action_summary["verdict_status"]
        door_tier = action_summary["door_tier"]
        standing_approval_execute = action_summary["standing_approval_execute"]
        execute_ready_actions = action_summary["execute_ready_actions"]
        tier1_execute_now = action_summary["tier1_execute_now"]
        tier2_authorized_execute_now = action_summary["tier2_authorized_execute_now"]
        tier2_require_approval = action_summary["tier2_require_approval"]
        blocked_actions = action_summary["blocked"]
    else:
        verify_reason = format_verification_warning(echo_consensus_warning, tier_mismatch_warning)
        if not quorum_met:
            verdict_status, door_tier = "INSUFFICIENT_QUORUM", "Blocked (Insufficient Ballot Quorum)"
        elif authority_cfg["mode"] == "review_only":
            verdict_status, door_tier = "REVIEW_ONLY_HOLD", "Hold (Review-Only Authority)"
        elif leading_one_way:
            verdict_status, door_tier = "ESCALATE_ONE_WAY_DOOR", "Tier 2 (One-Way Door)"
        elif leading_fatal:
            verdict_status, door_tier = "RECHECK_FATAL_OBJECTION", "Tier 1 (Two-Way Door, Verify Fatal Objection)"
        elif vote_decision_status == "PROCEED_CHAIRMAN_TIEBREAK" and verify_reason:
            verdict_status = "PROCEED_CHAIRMAN_TIEBREAK"
            door_tier = f"Tier 1 (Two-Way Door, {verify_reason})"
        elif vote_decision_status == "PROCEED_CHAIRMAN_TIEBREAK":
            verdict_status, door_tier = "PROCEED_CHAIRMAN_TIEBREAK", "Tier 1 (Two-Way Door, Chairman Tiebreak)"
        else:
            verdict_status, door_tier = vote_decision_status, "Tier 1 (Two-Way Door, Standing Approval)"
        standing_approval_execute = verdict_status in {
            "PROCEED_UNANIMOUS", "PROCEED_CONSENSUS", "PROCEED_CHAIRMAN_TIEBREAK",
        }
        execute_ready_actions = standing_approval_execute
        tier1_execute_now = []
        tier2_authorized_execute_now = []
        tier2_require_approval = []
        blocked_actions = []
    standings = [
        {
            "label": lbl,
            "option_id": key_map[lbl]["option_id"],
            "advisor_id": key_map[lbl]["advisor_id"],
            "provider": key_map[lbl]["provider"],
            "family": key_map[lbl]["family"],
            "model": key_map[lbl]["model"],
            "capability_tier": key_map[lbl].get("capability_tier", ""),
            "borda_score": active_borda[lbl],
            "raw_borda_score": raw_borda[lbl],
            "self_bias_delta": self_deltas[lbl],
            "rubric_average": rubric_avg.get(lbl, {}),
        }
        for lbl in sorted_borda
    ]

    return {
        "ok": True,
        "schema_version": schema_version,
        "question": bundle.get("question", ""),
        "subject_digest": bundle_digest,
        "subject_digest_verified": expected_subject_digest is not None,
        "applied_option_aliases": applied_option_aliases,
        "decision_status": vote_decision_status,
        "verdict_status": verdict_status,
        "door_tier": door_tier,
        "standing_approval_execute": standing_approval_execute,
        "execute_ready_actions": execute_ready_actions,
        "echo_consensus_warning": echo_consensus_warning,
        "tier_parity": tier_parity,
        "distinct_tiers": distinct_tiers,
        "tier_mismatch_warning": tier_mismatch_warning,
        "chairman_verification_required": echo_consensus_warning or tier_mismatch_warning,
        "authority_mode": authority_cfg["mode"],
        "tier1_execute_now": tier1_execute_now,
        "tier2_authorized_execute_now": tier2_authorized_execute_now,
        "tier2_require_approval": tier2_require_approval,
        "blocked": blocked_actions,
        "quorum_met": quorum_met,
        "panel_size": panel_size,
        "ballots_submitted": len(validated_ballots),
        "ballots_counted": active_ballots,
        "leading_label": leading_label,
        "leading_option_id": key_map[leading_label]["option_id"],
        "scoring_mode": active_mode,
        "heterogeneity": heterogeneity,
        "distinct_families": distinct_families,
        "condorcet_winner": condorcet_winner,
        "condorcet_cycle": has_cycle,
        "cycle_members": cycle_members,
        "borda_winner": borda_winner,
        "tied_top_labels": tied_top if len(tied_top) > 1 else [],
        "standings": standings,
        "pairwise_wins": active_wins,
        "one_way_flags": all_one_way,
        "leading_one_way_flags": leading_one_way,
        "stage1_fatal_risks": stage1_fatal_risks,
        "fatal_objections": all_fatal,
        "leading_fatal_objections": leading_fatal,
        "dissents": dissents,
    }


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""
    parser = argparse.ArgumentParser(description="Prepare anonymized packets and tally jedi-council ballots.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    prep = subparsers.add_parser("prepare", help="Anonymize Stage 1 proposals and rotate order per reviewer.")
    prep.add_argument("--input", required=True, help="Stage 1 proposals JSON file path or '-' for stdin.")
    prep.add_argument("--output", default=None, help="Optional output file path (stdout if omitted).")
    prep.add_argument("--seed", type=int, default=None, help="Optional integer seed for deterministic shuffling.")
    prep.add_argument("--option-aliases", default=None, help="Optional JSON file mapping variant option_id slugs to canonical slugs.")
    prep.add_argument("--subject-digest", default=None, help="Optional repo revision or subject digest binding Stage 1 inputs.")

    tal = subparsers.add_parser("tally", help="Compute Condorcet and self-excluded Borda consensus.")
    tal.add_argument("--bundle", required=True, help="Stage 2 bundle JSON produced by 'prepare'.")
    tal.add_argument("--ballots", required=True, help="Stage 2 ballots JSON file path or '-' for stdin.")
    tal.add_argument("--include-self-votes", action="store_true", help="Include self-rankings in primary tally.")
    tal.add_argument("--exclude-same-family", action="store_true", help="Exclude votes for proposals from the reviewer's own model family.")
    tal.add_argument("--allow-external-reviewers", action="store_true", help="Allow reviewer_id values not present in Stage 1 advisors.")
    tal.add_argument("--authority", default=None, help="Optional parent-supplied authority JSON granting mode and exact Tier 2 targets.")
    tal.add_argument("--expected-subject-digest", default=None, help="Optional expected subject_digest; fails closed if bundle drifted.")
    tal.add_argument("--format", choices=("json", "markdown"), default="json", help="Output format.")
    tal.add_argument("--output", default=None, help="Optional output file path (stdout if omitted).")

    args = parser.parse_args(argv)
    try:
        if args.command == "prepare":
            aliases_payload = read_json_safe(args.option_aliases) if args.option_aliases is not None else None
            result = prepare_stage2(
                read_json_safe(args.input),
                seed=args.seed,
                option_aliases=aliases_payload,
                subject_digest=args.subject_digest,
            )
            write_text_atomic(args.output, serialize_json_safe(result))
            return 0
        authority_payload = read_json_safe(args.authority) if args.authority is not None else None
        result = tally_stage2(
            read_json_safe(args.bundle),
            read_json_safe(args.ballots),
            include_self_votes=args.include_self_votes,
            exclude_same_family=args.exclude_same_family,
            allow_external_reviewers=args.allow_external_reviewers,
            authority=authority_payload,
            expected_subject_digest=args.expected_subject_digest,
        )
        rendered = format_markdown_receipt(result) if args.format == "markdown" else serialize_json_safe(result)
        write_text_atomic(args.output, rendered)
        return 0
    except Exception as exc:
        sys.stderr.write(json.dumps({"ok": False, "error": str(exc)}, allow_nan=False) + "\n")
        return 2


__all__ = ["normalize_provider_family", "prepare_stage2", "tally_stage2"]

if __name__ == "__main__":
    sys.exit(main())
