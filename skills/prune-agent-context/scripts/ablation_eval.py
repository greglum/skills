#!/usr/bin/env python3
"""Pre-register, blind, transcript-audit, and score A/B/C agent-context ablations.

Python 3.10+ stdlib only. Exit 0 on valid execution, 2 on schema/integrity/CLI error.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from ablation_packets import (  # noqa: E402
    EvalError,
    blind_runs,
    canonical_sha256,
    is_finite_number,
    is_text,
    load_json,
    require,
    validate_plan,
    validate_usage,
    write_json_file,
)
from transcript_audit import audit_transcripts  # noqa: E402


def _iqr(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    ordered = sorted(values)
    mid = len(ordered) // 2
    lower = ordered[:mid]
    upper = ordered[mid + (len(ordered) % 2) :]
    return round(statistics.median(upper) - statistics.median(lower), 4)


def _validate_sealed_cases(key_data: Any, plan: dict[str, Any]) -> dict[str, dict[str, Any]]:
    require(isinstance(key_data, dict) and isinstance(key_data.get("cases"), dict), "invalid sealed key JSON")
    cases: dict[str, dict[str, Any]] = key_data["cases"]
    task_ids = {t["id"] for t in plan["tasks"]}
    conditions = plan["conditions"]
    reps = plan["replicates_per_condition"]
    seen_slots: set[tuple[str, str, int]] = set()
    seen_run_ids: set[str] = set()
    req_fields = {"run_id", "task_id", "condition", "replicate", "commit_sha", "status", "probe_passed", "probe_total"}

    for cid, meta in cases.items():
        require(is_text(cid) and isinstance(meta, dict), f"sealed key entry {cid!r} invalid")
        require(req_fields.issubset(meta.keys()), f"sealed key {cid} missing required fields")
        require(is_text(meta["run_id"]) and meta["run_id"] not in seen_run_ids, f"sealed key {cid} run_id invalid/dup")
        seen_run_ids.add(meta["run_id"])
        require(meta["task_id"] in task_ids, f"sealed key {cid} references unplanned task_id {meta['task_id']!r}")
        require(meta["condition"] in conditions, f"sealed key {cid} references unplanned condition {meta['condition']!r}")
        require(
            meta["commit_sha"] == conditions[meta["condition"]]["commit_sha"],
            f"sealed key {cid} commit_sha does not match frozen plan condition {meta['condition']}",
        )
        require(type(meta["replicate"]) is int and 1 <= meta["replicate"] <= reps, f"sealed key {cid} replicate out of range")
        require(meta["status"] in {"success", "failure", "timeout", "skipped"}, f"sealed key {cid} invalid status")
        require(
            type(meta["probe_passed"]) is int
            and type(meta["probe_total"]) is int
            and 0 <= meta["probe_passed"] <= meta["probe_total"],
            f"sealed key {cid} invalid probe counts",
        )
        meta["usage"] = validate_usage(meta.get("usage"), f"sealed key {cid}")
        slot = (meta["task_id"], meta["condition"], meta["replicate"])
        require(slot not in seen_slots, f"duplicate replicate slot {slot}")
        seen_slots.add(slot)
    return cases


def _usage_stats(rows: list[dict[str, Any]]) -> dict[str, Any]:
    reported = [row for row in rows if row["input_tokens"] is not None]
    return {
        "median_input_tokens": statistics.median(r["input_tokens"] for r in reported) if reported else None,
        "median_cached_input_tokens": statistics.median(r["cached_input_tokens"] for r in reported) if reported else None,
        "median_output_tokens": statistics.median(r["output_tokens"] for r in reported) if reported else None,
        "usage_reported_count": len(reported),
        "usage_missing_count": len(rows) - len(reported),
    }


def _validate_audit(audit: Any, expected_run_ids: set[str]) -> tuple[set[str], set[str], list[dict[str, Any]]]:
    require(isinstance(audit, dict), "invalid transcript audit JSON")
    require(isinstance(audit.get("run_audits"), list), "transcript audit missing run_audits list")
    require(isinstance(audit.get("contaminated_run_ids"), list), "transcript audit missing contaminated_run_ids list")
    require(all(is_text(rid) for rid in audit["contaminated_run_ids"]), "contaminated_run_ids must contain strings")
    audited_ids: set[str] = set()
    for idx, entry in enumerate(audit["run_audits"], 1):
        require(isinstance(entry, dict) and is_text(entry.get("run_id")), f"run_audits[{idx}] missing run_id")
        audited_ids.add(entry["run_id"])
    unaudited = expected_run_ids - audited_ids
    never_opened = audit.get("never_opened_files", [])
    require(isinstance(never_opened, list), "transcript audit never_opened_files must be a list")
    return set(audit["contaminated_run_ids"]), unaudited, list(never_opened)


def score_ablation(
    plan_path: Path,
    expected_plan_sha: str,
    key_path: Path,
    grades_path: Path,
    audit_path: Path,
) -> dict[str, Any]:
    """Unblind grades, verify plan digest, transcript audit coverage, and apply the pre-registered prune rule."""
    plan = validate_plan(load_json(plan_path))
    actual_sha = canonical_sha256(plan)
    require(actual_sha == expected_plan_sha.strip(), f"plan_sha256 mismatch: expected {expected_plan_sha}, got {actual_sha}")

    cases = _validate_sealed_cases(load_json(key_path), plan)
    expected_run_ids = {meta["run_id"] for meta in cases.values()}
    contaminated_ids, unaudited_ids, never_opened = _validate_audit(load_json(audit_path), expected_run_ids)

    grades_raw = load_json(grades_path)
    require(isinstance(grades_raw, list), "grades must be a JSON array")
    rubric_max = float(plan["tasks"][0]["rubric_max_score"])
    grades_by_case: dict[str, float] = {}
    for idx, entry in enumerate(grades_raw, 1):
        require(isinstance(entry, dict), f"grade {idx} must be an object")
        cid = entry.get("case_id")
        require(is_text(cid) and cid in cases, f"grade {idx} references unknown case_id {cid!r}")
        require(cid not in grades_by_case, f"duplicate grade for {cid}")
        score_val = entry.get("rubric_score")
        require(is_finite_number(score_val) and 0 <= score_val <= rubric_max, f"grade for {cid} outside [0, {rubric_max}]")
        grades_by_case[cid] = float(score_val)

    slots = {(m["task_id"], m["condition"], m["replicate"]): {**m, "case_id": cid, "rubric_score": grades_by_case.get(cid)} for cid, m in cases.items()}
    reps = plan["replicates_per_condition"]
    cond_order = sorted(plan["conditions"].keys(), key=lambda c: plan["conditions"][c]["rank"])
    rule = plan["prune_rule"]
    min_delta = float(rule["min_median_delta"])
    no_probe_reg = bool(rule["require_no_probe_regression"])
    max_contam = int(rule["max_contaminated_replicates"])

    per_task: dict[str, dict[str, dict[str, Any]]] = {}
    condition_stats: dict[str, dict[str, Any]] = {}

    for task in plan["tasks"]:
        tid = task["id"]
        per_task[tid] = {}
        for cond in cond_order:
            scores: list[float] = []
            n_missing = n_failed = n_contam = n_unaudited = p_pass = p_tot = 0
            for rep in range(1, reps + 1):
                slot = slots.get((tid, cond, rep))
                if slot is None:
                    n_missing += 1
                    continue
                if slot["run_id"] in unaudited_ids:
                    n_unaudited += 1
                if slot["run_id"] in contaminated_ids:
                    n_contam += 1
                p_pass += int(slot["probe_passed"])
                p_tot += int(slot["probe_total"])
                if slot["status"] != "success" or slot["rubric_score"] is None:
                    n_failed += 1
                else:
                    scores.append(float(slot["rubric_score"]))
            per_task[tid][cond] = {
                "n_planned": reps,
                "n_scored": len(scores),
                "n_missing": n_missing,
                "n_failed": n_failed,
                "n_contaminated": n_contam,
                "n_unaudited": n_unaudited,
                "median": round(statistics.median(scores), 4) if scores else None,
                "min": round(min(scores), 4) if scores else None,
                "max": round(max(scores), 4) if scores else None,
                "iqr": _iqr(scores) if scores else None,
                "probe_passed_total": p_pass,
                "probe_total": p_tot,
                "probe_pass_rate": round(p_pass / p_tot, 4) if p_tot > 0 else None,
            }

    for cond in cond_order:
        t_rows = [per_task[t["id"]][cond] for t in plan["tasks"]]
        medians = [r["median"] for r in t_rows if r["median"] is not None]
        p_pass = sum(r["probe_passed_total"] for r in t_rows)
        p_tot = sum(r["probe_total"] for r in t_rows)
        condition_stats[cond] = {
            "label": plan["conditions"][cond]["label"],
            "rank": plan["conditions"][cond]["rank"],
            "commit_sha": plan["conditions"][cond]["commit_sha"],
            "n_planned": sum(r["n_planned"] for r in t_rows),
            "n_scored": sum(r["n_scored"] for r in t_rows),
            "n_missing": sum(r["n_missing"] for r in t_rows),
            "n_failed": sum(r["n_failed"] for r in t_rows),
            "n_contaminated": sum(r["n_contaminated"] for r in t_rows),
            "n_unaudited": sum(r["n_unaudited"] for r in t_rows),
            "median": round(statistics.mean(medians), 4) if len(medians) == len(t_rows) else None,
            "probe_passed_total": p_pass,
            "probe_total": p_tot,
            "probe_pass_rate": round(p_pass / p_tot, 4) if p_tot > 0 else None,
            "usage": _usage_stats([m["usage"] for m in cases.values() if m["condition"] == cond]),
        }

    comparisons: list[dict[str, Any]] = []
    verdict_map: dict[tuple[str, str], str] = {}
    for i, smaller in enumerate(cond_order):
        for larger in cond_order[i + 1 :]:
            s_stat, l_stat = condition_stats[smaller], condition_stats[larger]
            delta = (
                round(l_stat["median"] - s_stat["median"], 4)
                if l_stat["median"] is not None and s_stat["median"] is not None
                else None
            )
            probe_incomplete = False
            probe_regressed = False
            task_regressed = False
            for task in plan["tasks"]:
                st, lt = per_task[task["id"]][smaller], per_task[task["id"]][larger]
                if st["median"] is not None and lt["median"] is not None and lt["median"] < st["median"]:
                    task_regressed = True
                if no_probe_reg:
                    if st["probe_total"] <= 0 or lt["probe_total"] <= 0 or st["probe_total"] != lt["probe_total"]:
                        probe_incomplete = True
                    elif lt["probe_pass_rate"] < st["probe_pass_rate"]:
                        probe_regressed = True

            if s_stat["n_unaudited"] > 0 or l_stat["n_unaudited"] > 0:
                verdict = "INCONCLUSIVE_UNAUDITED"
            elif (
                s_stat["n_missing"] > 0
                or l_stat["n_missing"] > 0
                or s_stat["n_failed"] > 0
                or l_stat["n_failed"] > 0
                or delta is None
                or probe_incomplete
            ):
                verdict = "INCONCLUSIVE_INCOMPLETE"
            elif s_stat["n_contaminated"] > max_contam or l_stat["n_contaminated"] > max_contam:
                verdict = "INCONCLUSIVE_CONTAMINATED"
            elif probe_regressed:
                verdict = "PRUNE_PROBE_REGRESSION"
            elif task_regressed:
                verdict = "PRUNE_TASK_REGRESSION"
            elif delta >= min_delta:
                verdict = "KEEP_LARGER"
            else:
                verdict = "PRUNE_LARGER"

            verdict_map[(smaller, larger)] = verdict
            comparisons.append(
                {
                    "smaller": smaller,
                    "larger": larger,
                    "median_delta": delta,
                    "min_median_delta": min_delta,
                    "smaller_probe_rate": s_stat["probe_pass_rate"],
                    "larger_probe_rate": l_stat["probe_pass_rate"],
                    "verdict": verdict,
                }
            )

    if any(v.startswith("INCONCLUSIVE") for v in verdict_map.values()):
        winner = "INCONCLUSIVE"
    else:
        winner = cond_order[0]
        for idx, cand in enumerate(cond_order[1:], 1):
            earlier = cond_order[:idx]
            has_reg = any(
                verdict_map[(prev, cand)] in {"PRUNE_PROBE_REGRESSION", "PRUNE_TASK_REGRESSION"}
                for prev in earlier
            )
            if not has_reg and verdict_map[(winner, cand)] == "KEEP_LARGER":
                winner = cand

    pruned = (
        []
        if winner == "INCONCLUSIVE"
        else [c for c in cond_order if c != winner and condition_stats[c]["rank"] > condition_stats[winner]["rank"]]
    )

    return {
        "schema_version": 1,
        "experiment": plan["experiment"],
        "plan_sha256": actual_sha,
        "prune_rule": rule,
        "recommended_winner": winner,
        "pruned_conditions": pruned,
        "conditions": condition_stats,
        "per_task": per_task,
        "comparisons": comparisons,
        "never_opened_files": never_opened,
    }


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser."""
    parser = argparse.ArgumentParser(description="Blinded A/B/C ablation workflow tool.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_freeze = sub.add_parser("freeze", help="Validate and SHA-256 hash a pre-registered ablation plan.")
    p_freeze.add_argument("--plan", required=True, help="Path to plan.json.")
    p_freeze.add_argument("--output", help="Optional path to write frozen digest JSON.")

    p_blind = sub.add_parser("blind", help="Create blinded grading packets and a sealed answer key.")
    p_blind.add_argument("--runs", required=True, help="Path to runs.json.")
    p_blind.add_argument("--out-dir", required=True, help="Directory for blinded judge packets.")
    p_blind.add_argument("--key-out", required=True, help="Path for sealed key JSON (must be outside out-dir).")
    p_blind.add_argument("--plan", default=None, help="Optional plan.json to auto-redact condition labels.")
    p_blind.add_argument("--seed", type=int, default=None, help="Optional RNG seed for reproducible shuffling.")

    p_audit = sub.add_parser("audit-transcripts", help="Audit transcripts for opened files and contamination leaks.")
    p_audit.add_argument("--inventory", required=True, help="Path to inventory_context.py scan JSON.")
    p_audit.add_argument("--runs", required=True, help="Path to runs.json.")
    p_audit.add_argument("--output", help="Optional path to write transcript audit JSON.")

    p_score = sub.add_parser("score", help="Unblind grades and apply the pre-registered prune rule.")
    p_score.add_argument("--plan", required=True, help="Path to plan.json.")
    p_score.add_argument("--plan-sha", required=True, help="Frozen plan_sha256 from freeze.")
    p_score.add_argument("--key", required=True, help="Path to sealed key JSON.")
    p_score.add_argument("--grades", required=True, help="Path to blinded judge grades JSON.")
    p_score.add_argument("--transcript-audit", required=True, help="Path to audit-transcripts JSON.")
    p_score.add_argument("--output", help="Optional path to write scorecard JSON.")
    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "freeze":
            plan = validate_plan(load_json(Path(args.plan)))
            out = {"schema_version": 1, "plan_sha256": canonical_sha256(plan), "plan": plan}
            payload = write_json_file(Path(args.output), out) if args.output else json.dumps(out, indent=2, sort_keys=True) + "\n"
            sys.stdout.write(payload)
            return 0

        if args.command == "blind":
            out = blind_runs(
                Path(args.runs),
                Path(args.out_dir),
                Path(args.key_out),
                args.seed,
                Path(args.plan) if args.plan else None,
            )
            sys.stdout.write(json.dumps(out, indent=2, sort_keys=True) + "\n")
            return 0

        if args.command == "audit-transcripts":
            out = audit_transcripts(Path(args.inventory), Path(args.runs))
            payload = write_json_file(Path(args.output), out) if args.output else json.dumps(out, indent=2, sort_keys=True) + "\n"
            sys.stdout.write(payload)
            return 0

        out = score_ablation(
            Path(args.plan),
            args.plan_sha,
            Path(args.key),
            Path(args.grades),
            Path(args.transcript_audit),
        )
        payload = write_json_file(Path(args.output), out) if args.output else json.dumps(out, indent=2, sort_keys=True) + "\n"
        sys.stdout.write(payload)
        return 0
    except (EvalError, OSError, UnicodeDecodeError) as exc:
        sys.stderr.write(f"error: {exc}\n")
        return 2


if __name__ == "__main__":
    sys.exit(main())
