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

from council_io import (
    CouncilInputError,
    normalize_provider_family,
    read_json_safe,
    require_non_empty_str,
    write_text_atomic,
)
from council_prepare import MIN_PANEL_SIZE, VALID_DOORS, prepare_stage2
from council_scoring import (
    compute_rubric_averages,
    compute_self_bias_deltas,
    find_condorcet_winner,
    score_rankings,
)


def _validate_bundle_key_map(bundle: Any) -> dict[str, dict[str, str]]:
    if not isinstance(bundle, dict) or not isinstance(bundle.get("key_map"), dict):
        raise CouncilInputError("Bundle must be a JSON object produced by 'prepare' containing 'key_map'")
    raw_km = bundle["key_map"]
    if len(raw_km) < MIN_PANEL_SIZE:
        raise CouncilInputError(f"Bundle 'key_map' must contain at least {MIN_PANEL_SIZE} proposal labels")
    validated: dict[str, dict[str, str]] = {}
    for lbl, meta in raw_km.items():
        if not isinstance(lbl, str) or not lbl.strip():
            raise CouncilInputError("Bundle 'key_map' keys must be non-empty strings")
        if not isinstance(meta, dict):
            raise CouncilInputError(f"Bundle key_map['{lbl}'] must be an object")
        ctx = f"bundle.key_map['{lbl}']"
        provider = require_non_empty_str(meta, "provider", ctx)
        family = str(meta.get("family") or normalize_provider_family(provider)).strip().lower()
        door = require_non_empty_str(meta, "door_type", ctx).lower()
        if door not in VALID_DOORS:
            raise CouncilInputError(f"{ctx}: invalid door_type '{door}'")
        validated[lbl] = {
            "advisor_id": require_non_empty_str(meta, "advisor_id", ctx),
            "provider": provider,
            "family": family,
            "model": require_non_empty_str(meta, "model", ctx),
            "option_id": require_non_empty_str(meta, "option_id", ctx).lower(),
            "door_type": door,
        }
    return validated


def tally_stage2(
    bundle: dict[str, Any],
    ballots_payload: Any,
    *,
    include_self_votes: bool = False,
    exclude_same_family: bool = False,
    allow_external_reviewers: bool = False,
) -> dict[str, Any]:
    """Aggregate Stage 2 ballots via self-excluded Condorcet and Borda scoring with quorum and door gates."""
    key_map = _validate_bundle_key_map(bundle)
    labels = sorted(key_map.keys())
    label_set = set(labels)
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
                fatal_objections.append({
                    "reviewer_id": reviewer_id,
                    "label": target_lbl,
                    "option_id": key_map[target_lbl]["option_id"],
                    "reason": require_non_empty_str(obj, "reason", o_ctx),
                    "evidence": str(obj.get("evidence", "")).strip(),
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
                door_disputes.append({
                    "reviewer_id": reviewer_id,
                    "label": target_lbl,
                    "option_id": key_map[target_lbl]["option_id"],
                    "reason": require_non_empty_str(disp, "reason", d_ctx),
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
    use_excluded = not include_self_votes or exclude_same_family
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

    all_one_way = [
        {"label": lbl, "option_id": meta["option_id"], "advisor_id": meta["advisor_id"], "source": "author"}
        for lbl, meta in key_map.items() if meta["door_type"] == "one_way"
    ] + [
        {"label": d["label"], "option_id": d["option_id"], "advisor_id": d["reviewer_id"], "source": "dispute", "reason": d["reason"]}
        for d in door_disputes
    ]
    leading_one_way = [
        f for f in all_one_way if f["label"] in candidate_set or f["option_id"] in candidate_options
    ]
    raw_stage1_fatal = bundle.get("fatal_risks", [])
    if not isinstance(raw_stage1_fatal, list):
        raise CouncilInputError("Bundle 'fatal_risks' must be a list when present")
    stage1_fatal: list[dict[str, str]] = []
    for f_idx, risk in enumerate(raw_stage1_fatal):
        f_ctx = f"bundle.fatal_risks[{f_idx}]"
        if not isinstance(risk, dict):
            raise CouncilInputError(f"{f_ctx} must be an object")
        target_lbl = require_non_empty_str(risk, "label", f_ctx)
        if target_lbl not in label_set:
            raise CouncilInputError(f"{f_ctx}: unknown label '{target_lbl}'")
        stage1_fatal.append({
            "reviewer_id": key_map[target_lbl]["advisor_id"],
            "label": target_lbl,
            "option_id": key_map[target_lbl]["option_id"],
            "reason": require_non_empty_str(risk, "detail", f_ctx),
            "evidence": "stage1_fatal_risk",
        })

    all_fatal = stage1_fatal + fatal_objections
    leading_fatal = [
        o for o in all_fatal if o["label"] in candidate_set or o["option_id"] in candidate_options
    ]
    quorum_met = len(validated_ballots) >= panel_size and active_ballots >= panel_size

    if not quorum_met:
        verdict_status, door_tier = "INSUFFICIENT_QUORUM", "Blocked (Insufficient Ballot Quorum)"
    elif leading_one_way:
        verdict_status, door_tier = "ESCALATE_ONE_WAY_DOOR", "Tier 2 (One-Way Door)"
    elif leading_fatal:
        verdict_status, door_tier = "RECHECK_FATAL_OBJECTION", "Tier 1 (Two-Way Door, Verify Fatal Objection)"
    elif (
        eligible_leader_ballots > 0
        and leader_first_votes == eligible_leader_ballots
        and len(tied_top) == 1
        and condorcet_winner == leading_label
    ):
        verdict_status, door_tier = "PROCEED_UNANIMOUS", "Tier 1 (Two-Way Door, Standing Approval)"
    elif condorcet_winner is not None and borda_winner == condorcet_winner:
        verdict_status, door_tier = "PROCEED_CONSENSUS", "Tier 1 (Two-Way Door, Standing Approval)"
    else:
        verdict_status, door_tier = "PROCEED_CHAIRMAN_TIEBREAK", "Tier 1 (Two-Way Door, Chairman Tiebreak)"

    distinct_families = sorted({meta["family"] for meta in key_map.values()})
    heterogeneity = (
        "full_cross_family" if len(distinct_families) >= 3
        else "partial_cross_family" if len(distinct_families) == 2
        else "degraded_single_family"
    )
    standings = [
        {
            "label": lbl,
            "option_id": key_map[lbl]["option_id"],
            "advisor_id": key_map[lbl]["advisor_id"],
            "provider": key_map[lbl]["provider"],
            "family": key_map[lbl]["family"],
            "model": key_map[lbl]["model"],
            "borda_score": active_borda[lbl],
            "raw_borda_score": raw_borda[lbl],
            "self_bias_delta": self_deltas[lbl],
            "rubric_average": rubric_avg.get(lbl, {}),
        }
        for lbl in sorted_borda
    ]

    return {
        "ok": True,
        "question": bundle.get("question", ""),
        "verdict_status": verdict_status,
        "door_tier": door_tier,
        "standing_approval_execute": verdict_status in {
            "PROCEED_UNANIMOUS", "PROCEED_CONSENSUS", "PROCEED_CHAIRMAN_TIEBREAK",
        },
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
        "fatal_objections": all_fatal,
        "leading_fatal_objections": leading_fatal,
        "dissents": dissents,
    }


def format_markdown_receipt(result: dict[str, Any]) -> str:
    """Render a compact, plain-punctuation Markdown Decision Receipt."""
    lines = [
        "## Council Decision Receipt",
        "",
        f"- **Question:** {result.get('question') or 'Unspecified'}",
        f"- **Verdict:** `{result['verdict_status']}` ({result['door_tier']})",
        f"- **Leading option:** `{result['leading_option_id']}` ({result['leading_label']})",
        f"- **Panel heterogeneity:** `{result['heterogeneity']}` ({', '.join(result.get('distinct_families', [])) or 'none'})",
        f"- **Quorum and mode:** `{result['ballots_counted']}/{result['panel_size']}` ballots (`{result['scoring_mode']}`)",
        f"- **Condorcet winner:** `{result['condorcet_winner'] or 'none'}` (cycle: `{result['condorcet_cycle']}`)",
        "",
        "| Label | Option | Advisor (Family / Model) | Borda | Raw | Self Bias | Rubric |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in result["standings"]:
        mean = row["rubric_average"].get("overall_mean", "-")
        bias = "-" if row["self_bias_delta"] is None else f"{row['self_bias_delta']:+.3f}"
        lines.append(
            f"| {row['label']} | `{row['option_id']}` | {row['advisor_id']} ({row['family']} / {row['model']}) "
            f"| {row['borda_score']} | {row['raw_borda_score']} | {bias} | {mean} |"
        )
    if result["one_way_flags"]:
        lines.extend(["", "### One-Way Door Flags"])
        for flag in result["one_way_flags"]:
            extra = f" ({flag['reason']})" if flag.get("reason") else ""
            lines.append(f"- `{flag['label']}` (`{flag['option_id']}`, {flag['source']} by {flag['advisor_id']}){extra}")
    if result["fatal_objections"]:
        lines.extend(["", "### Fatal Objections"])
        for obj in result["fatal_objections"]:
            ev = f" (evidence: {obj['evidence']})" if obj["evidence"] else ""
            lines.append(f"- On `{obj['label']}` (`{obj['option_id']}`) from {obj['reviewer_id']}: {obj['reason']}{ev}")
    if result["dissents"]:
        lines.extend(["", "### Preserved Minority Dissent"])
        for item in result["dissents"]:
            lines.append(f"- {item['reviewer_id']}: {item['detail']}")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""
    parser = argparse.ArgumentParser(description="Prepare anonymized packets and tally jedi-council ballots.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    prep = subparsers.add_parser("prepare", help="Anonymize Stage 1 proposals and rotate order per reviewer.")
    prep.add_argument("--input", required=True, help="Stage 1 proposals JSON file path or '-' for stdin.")
    prep.add_argument("--output", default=None, help="Optional output file path (stdout if omitted).")
    prep.add_argument("--seed", type=int, default=None, help="Optional integer seed for deterministic shuffling.")

    tal = subparsers.add_parser("tally", help="Compute Condorcet and self-excluded Borda consensus.")
    tal.add_argument("--bundle", required=True, help="Stage 2 bundle JSON produced by 'prepare'.")
    tal.add_argument("--ballots", required=True, help="Stage 2 ballots JSON file path or '-' for stdin.")
    tal.add_argument("--include-self-votes", action="store_true", help="Include self-rankings in primary tally.")
    tal.add_argument("--exclude-same-family", action="store_true", help="Exclude votes for proposals from the reviewer's own model family.")
    tal.add_argument("--allow-external-reviewers", action="store_true", help="Allow reviewer_id values not present in Stage 1 advisors.")
    tal.add_argument("--format", choices=("json", "markdown"), default="json", help="Output format.")
    tal.add_argument("--output", default=None, help="Optional output file path (stdout if omitted).")

    args = parser.parse_args(argv)
    try:
        if args.command == "prepare":
            result = prepare_stage2(read_json_safe(args.input), seed=args.seed)
            write_text_atomic(args.output, json.dumps(result, indent=2, allow_nan=False) + "\n")
            return 0
        result = tally_stage2(
            read_json_safe(args.bundle),
            read_json_safe(args.ballots),
            include_self_votes=args.include_self_votes,
            exclude_same_family=args.exclude_same_family,
            allow_external_reviewers=args.allow_external_reviewers,
        )
        rendered = format_markdown_receipt(result) if args.format == "markdown" else json.dumps(result, indent=2, allow_nan=False) + "\n"
        write_text_atomic(args.output, rendered)
        return 0
    except Exception as exc:
        sys.stderr.write(json.dumps({"ok": False, "error": str(exc)}, allow_nan=False) + "\n")
        return 2


if __name__ == "__main__":
    sys.exit(main())
