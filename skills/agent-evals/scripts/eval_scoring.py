"""Pure scoring, judge calibration, and pass@k/pass^k math for agent-evals.

Python 3.10+ stdlib only. Raises ValueError on invalid input schemas.
"""

from __future__ import annotations

import math
from typing import Any

from eval_io import is_finite_number, is_text, require


def pass_at_k(n: int, c: int, k: int) -> float:
    """Unbiased combinatorial estimator for pass@k: 1 - C(n - c, k) / C(n, k)."""
    require(n >= 1 and 0 <= c <= n and 1 <= k <= n, f"invalid pass@k args n={n}, c={c}, k={k}")
    if n - c < k:
        return 1.0
    return round(1.0 - (math.comb(n - c, k) / math.comb(n, k)), 6)


def pass_pow_k(n: int, c: int, k: int) -> float:
    """Consistency estimator pass^k = (c / n)^k for k independent trials."""
    require(n >= 1 and 0 <= c <= n and k >= 1, f"invalid pass^k args n={n}, c={c}, k={k}")
    return round((c / n) ** k, 6)


def percentile(values: list[float], pct: float) -> float | None:
    """Linearly interpolated percentile over a sorted list of finite values."""
    if not values:
        return None
    ordered = sorted(values)
    if len(ordered) == 1:
        return round(ordered[0], 4)
    pos = (len(ordered) - 1) * (pct / 100.0)
    lo = math.floor(pos)
    hi = math.ceil(pos)
    if lo == hi:
        return round(ordered[lo], 4)
    frac = pos - lo
    return round(ordered[lo] + frac * (ordered[hi] - ordered[lo]), 4)


def calibrate_judge_records(
    gold_records: list[dict[str, Any]],
    judge_records: list[dict[str, Any]],
    pairwise_records: list[dict[str, Any]] | None = None,
    *,
    min_tpr: float = 0.85,
    min_tnr: float = 0.85,
    min_kappa: float = 0.70,
    max_swap_flip: float = 0.10,
    min_coverage: float = 0.80,
    observed_pass_rate: float | None = None,
) -> dict[str, Any]:
    """Compute TPR, TNR, Cohen's kappa, class coverage, Rogan-Gladen estimate, and A/B swap stability."""
    require(isinstance(gold_records, list) and len(gold_records) > 0, "gold records must be a non-empty JSON array")
    require(isinstance(judge_records, list) and len(judge_records) > 0, "judge records must be a non-empty JSON array")
    for name, val in (
        ("min_tpr", min_tpr),
        ("min_tnr", min_tnr),
        ("min_kappa", min_kappa),
        ("max_swap_flip", max_swap_flip),
        ("min_coverage", min_coverage),
    ):
        require(is_finite_number(val) and 0.0 <= float(val) <= 1.0, f"{name} must be a finite float in [0, 1]")
    if observed_pass_rate is not None:
        require(
            is_finite_number(observed_pass_rate) and 0.0 <= float(observed_pass_rate) <= 1.0,
            "observed_pass_rate must be a finite float in [0, 1]",
        )

    gold_map: dict[str, bool] = {}
    for idx, row in enumerate(gold_records, 1):
        require(isinstance(row, dict) and is_text(row.get("case_id")), f"gold[{idx}] missing case_id")
        cid = row["case_id"]
        require(cid not in gold_map, f"duplicate gold case_id {cid!r}")
        verdict = row.get("verdict")
        require(verdict in ("pass", "fail"), f"gold[{idx}] verdict must be 'pass' or 'fail'")
        gold_map[cid] = verdict == "pass"

    judge_map: dict[str, str] = {}
    missing_evidence: list[str] = []
    for idx, row in enumerate(judge_records, 1):
        require(isinstance(row, dict) and is_text(row.get("case_id")), f"judge[{idx}] missing case_id")
        cid = row["case_id"]
        require(cid not in judge_map, f"duplicate judge case_id {cid!r}")
        verdict = row.get("verdict")
        require(verdict in ("pass", "fail", "unknown"), f"judge[{idx}] verdict must be 'pass', 'fail', or 'unknown'")
        judge_map[cid] = verdict
        if verdict in ("pass", "fail") and not is_text(row.get("evidence")):
            missing_evidence.append(cid)

    missing_judge_ids = sorted(set(gold_map) - set(judge_map))
    extra_judge_ids = sorted(set(judge_map) - set(gold_map))

    tp = tn = fp = fn = unknown_pass = unknown_fail = 0
    gold_pass_total = sum(1 for v in gold_map.values() if v)
    gold_fail_total = len(gold_map) - gold_pass_total
    disagreements: list[dict[str, str]] = []
    for cid, is_pass in sorted(gold_map.items()):
        j = judge_map.get(cid)
        if j is None:
            continue
        if j == "unknown":
            if is_pass:
                unknown_pass += 1
            else:
                unknown_fail += 1
            continue
        j_pass = j == "pass"
        if is_pass and j_pass:
            tp += 1
        elif not is_pass and not j_pass:
            tn += 1
        elif not is_pass and j_pass:
            fp += 1
            disagreements.append({"case_id": cid, "gold": "fail", "judge": "pass", "error": "false_pass"})
        else:
            fn += 1
            disagreements.append({"case_id": cid, "gold": "pass", "judge": "fail", "error": "false_fail"})

    scored = tp + tn + fp + fn
    require(scored > 0, "no overlapping graded pass/fail verdicts between gold and judge")

    unknown_count = unknown_pass + unknown_fail
    pass_coverage = round((tp + fn) / gold_pass_total, 6) if gold_pass_total > 0 else None
    fail_coverage = round((tn + fp) / gold_fail_total, 6) if gold_fail_total > 0 else None

    tpr = round(tp / (tp + fn), 6) if (tp + fn) > 0 else None
    tnr = round(tn / (tn + fp), 6) if (tn + fp) > 0 else None
    observed_agree = (tp + tn) / scored
    p_yes = ((tp + fp) / scored) * ((tp + fn) / scored)
    p_no = ((tn + fn) / scored) * ((tn + fp) / scored)
    pe = p_yes + p_no
    kappa = round((observed_agree - pe) / (1.0 - pe), 6) if abs(1.0 - pe) > 1e-12 else None
    balanced_acc = round((tpr + tnr) / 2.0, 6) if (tpr is not None and tnr is not None) else None

    raw_pass_rate = (tp + fp) / scored
    gold_true_pass_rate = (tp + fn) / scored
    rogan_gladen: float | None = None
    rogan_gladen_note = "requires_observed_pass_rate"
    if observed_pass_rate is not None:
        if tpr is not None and tnr is not None:
            denom = tpr + tnr - 1.0
            if denom > 1e-9:
                est = (float(observed_pass_rate) + tnr - 1.0) / denom
                rogan_gladen = round(max(0.0, min(1.0, est)), 6)
                rogan_gladen_note = "valid" if 0.0 <= est <= 1.0 else "clamped_to_unit_interval"
            else:
                rogan_gladen_note = "degenerate_judge_tpr_plus_tnr_le_1"
        else:
            rogan_gladen_note = "unavailable"

    swap_summary: dict[str, Any] | None = None
    swap_fail = False
    swap_empty = False
    swap_all_unknown = False
    swap_low_coverage = False
    if pairwise_records is not None:
        require(isinstance(pairwise_records, list), "pairwise records must be a JSON array")
        total_pairs = len(pairwise_records)
        if total_pairs == 0:
            swap_empty = True
            swap_summary = {
                "status": "unmeasured_empty",
                "total_pairs": 0,
                "decided_pairs": 0,
                "both_unknown_pairs": 0,
                "swap_coverage": None,
                "consistent_pairs": 0,
                "flip_count": 0,
                "flip_rate": None,
                "flipped_pair_ids": [],
            }
        else:
            seen_pair_ids: set[str] = set()
            consistent = 0
            both_unknown = 0
            flips: list[str] = []
            for idx, row in enumerate(pairwise_records, 1):
                require(isinstance(row, dict) and is_text(row.get("pair_id")), f"pairwise[{idx}] missing pair_id")
                pid = row["pair_id"]
                require(pid not in seen_pair_ids, f"duplicate pairwise pair_id {pid!r}")
                seen_pair_ids.add(pid)
                ab = row.get("ab_winner")
                ba = row.get("ba_winner")
                require(ab in ("first", "second", "tie", "unknown"), f"pairwise[{idx}] invalid ab_winner {ab!r}")
                require(ba in ("first", "second", "tie", "unknown"), f"pairwise[{idx}] invalid ba_winner {ba!r}")
                if ab == "unknown" and ba == "unknown":
                    both_unknown += 1
                    continue
                ok = (
                    (ab == "first" and ba == "second")
                    or (ab == "second" and ba == "first")
                    or (ab == "tie" and ba == "tie")
                )
                if ok:
                    consistent += 1
                else:
                    flips.append(pid)
            decided_pairs = total_pairs - both_unknown
            swap_coverage = round(decided_pairs / total_pairs, 6)
            if decided_pairs == 0:
                swap_all_unknown = True
                swap_summary = {
                    "status": "unmeasured_all_unknown",
                    "total_pairs": total_pairs,
                    "decided_pairs": 0,
                    "both_unknown_pairs": both_unknown,
                    "swap_coverage": 0.0,
                    "consistent_pairs": 0,
                    "flip_count": 0,
                    "flip_rate": None,
                    "flipped_pair_ids": [],
                }
            else:
                flip_rate = round(len(flips) / decided_pairs, 6)
                swap_fail = flip_rate > max_swap_flip
                swap_low_coverage = swap_coverage < min_coverage
                swap_summary = {
                    "status": "measured",
                    "total_pairs": total_pairs,
                    "decided_pairs": decided_pairs,
                    "both_unknown_pairs": both_unknown,
                    "swap_coverage": swap_coverage,
                    "consistent_pairs": consistent,
                    "flip_count": len(flips),
                    "flip_rate": flip_rate,
                    "flipped_pair_ids": flips,
                }

    gate_failures: list[str] = []
    if missing_judge_ids:
        gate_failures.append(f"missing_judge_verdicts:{len(missing_judge_ids)}")
    if missing_evidence:
        gate_failures.append(f"missing_quoted_evidence:{len(missing_evidence)}")
    if pass_coverage is None or pass_coverage < min_coverage:
        gate_failures.append(f"pass_coverage_below_bar:{pass_coverage}<{min_coverage}")
    if fail_coverage is None or fail_coverage < min_coverage:
        gate_failures.append(f"fail_coverage_below_bar:{fail_coverage}<{min_coverage}")
    if tpr is None or tpr < min_tpr:
        gate_failures.append(f"tpr_below_bar:{tpr}<{min_tpr}")
    if tnr is None or tnr < min_tnr:
        gate_failures.append(f"tnr_below_bar:{tnr}<{min_tnr}")
    if kappa is None or kappa < min_kappa:
        gate_failures.append(f"kappa_below_bar:{kappa}<{min_kappa}")
    if swap_empty:
        gate_failures.append("empty_pairwise_swap_records")
    if swap_all_unknown:
        gate_failures.append("pairwise_swap_all_unknown")
    if swap_low_coverage and swap_summary is not None:
        gate_failures.append(f"pairwise_swap_coverage_below_bar:{swap_summary['swap_coverage']}<{min_coverage}")
    if swap_fail and swap_summary is not None:
        gate_failures.append(f"position_swap_flip_above_bar:{swap_summary['flip_rate']}>{max_swap_flip}")

    return {
        "calibrated": len(gate_failures) == 0,
        "gate_failures": gate_failures,
        "thresholds": {
            "min_tpr": min_tpr,
            "min_tnr": min_tnr,
            "min_kappa": min_kappa,
            "max_swap_flip": max_swap_flip,
            "min_coverage": min_coverage,
        },
        "counts": {
            "gold_total": len(gold_map),
            "scored": scored,
            "tp_pass": tp,
            "tn_fail": tn,
            "fp_false_pass": fp,
            "fn_false_fail": fn,
            "unknown": unknown_count,
            "missing_judge_ids": missing_judge_ids,
            "extra_judge_ids": extra_judge_ids,
            "missing_evidence_ids": missing_evidence,
        },
        "metrics": {
            "raw_agreement": round(observed_agree, 6),
            "pass_coverage": pass_coverage,
            "fail_coverage": fail_coverage,
            "pass_recall_tpr": tpr,
            "fail_recall_tnr": tnr,
            "balanced_accuracy": balanced_acc,
            "cohens_kappa": kappa,
            "false_pass_rate": round(fp / (tn + fp), 6) if (tn + fp) > 0 else None,
            "false_fail_rate": round(fn / (tp + fn), 6) if (tp + fn) > 0 else None,
            "raw_judge_pass_rate": round(raw_pass_rate, 6),
            "gold_true_pass_rate": round(gold_true_pass_rate, 6),
            "observed_batch_pass_rate": round(float(observed_pass_rate), 6) if observed_pass_rate is not None else None,
            "rogan_gladen_true_pass_rate": rogan_gladen,
            "rogan_gladen_status": rogan_gladen_note,
        },
        "pairwise_swap": swap_summary,
        "disagreements": disagreements,
    }


def score_trials_records(trials: list[dict[str, Any]], k_values: list[int]) -> dict[str, Any]:
    """Compute pass@k and pass^k per arm and split, keeping harness errors and unknowns separate."""
    require(isinstance(trials, list) and len(trials) > 0, "trials must be a non-empty JSON array")
    require(
        len(k_values) > 0 and all(isinstance(k, int) and not isinstance(k, bool) and k >= 1 for k in k_values),
        "k_values must be positive ints",
    )

    grouped: dict[tuple[str, str], dict[str, list[dict[str, Any]]]] = {}
    seen_trial_ids: set[str] = set()
    for idx, row in enumerate(trials, 1):
        require(isinstance(row, dict), f"trials[{idx}] must be an object")
        tid = row.get("trial_id")
        task_id = row.get("task_id")
        arm = row.get("arm", "default")
        split = row.get("split", "unspecified")
        status = row.get("status")
        require(is_text(tid) and tid not in seen_trial_ids, f"trials[{idx}] invalid or duplicate trial_id")
        seen_trial_ids.add(tid)
        require(is_text(task_id), f"trials[{idx}] missing task_id")
        require(is_text(arm), f"trials[{idx}] invalid arm")
        require(split in ("train", "holdout", "regression", "capability", "unspecified"), f"trials[{idx}] invalid split {split!r}")
        require(status in ("pass", "fail", "unknown", "harness_error"), f"trials[{idx}] invalid status {status!r}")
        grouped.setdefault((arm, split), {}).setdefault(task_id, []).append(row)

    results: dict[str, dict[str, Any]] = {}
    for (arm, split), tasks in sorted(grouped.items()):
        task_rows: list[dict[str, Any]] = []
        status_counts = {"pass": 0, "fail": 0, "unknown": 0, "harness_error": 0}
        latencies: list[float] = []
        costs: list[float] = []
        tokens: list[float] = []
        for task_id, rows in sorted(tasks.items()):
            c = sum(1 for r in rows if r["status"] == "pass")
            f = sum(1 for r in rows if r["status"] == "fail")
            u = sum(1 for r in rows if r["status"] == "unknown")
            e = sum(1 for r in rows if r["status"] == "harness_error")
            status_counts["pass"] += c
            status_counts["fail"] += f
            status_counts["unknown"] += u
            status_counts["harness_error"] += e
            for r in rows:
                if is_finite_number(r.get("latency_s")):
                    latencies.append(float(r["latency_s"]))
                if is_finite_number(r.get("cost_usd")):
                    costs.append(float(r["cost_usd"]))
                if is_finite_number(r.get("tokens")):
                    tokens.append(float(r["tokens"]))
            graded_n = c + f
            pk = {str(k): (pass_at_k(graded_n, c, k) if graded_n >= k else None) for k in k_values}
            ppk = {str(k): (pass_pow_k(graded_n, c, k) if graded_n >= 1 else None) for k in k_values}
            task_rows.append({
                "task_id": task_id,
                "trials_total": len(rows),
                "graded_n": graded_n,
                "passed": c,
                "failed": f,
                "unknown": u,
                "harness_error": e,
                "pass_rate": round(c / graded_n, 6) if graded_n > 0 else None,
                "pass_at_k": pk,
                "pass_pow_k": ppk,
            })
        mean_pass_at_k: dict[str, float | None] = {}
        mean_pass_pow_k: dict[str, float | None] = {}
        for k in k_values:
            ks = str(k)
            vals_at = [t["pass_at_k"][ks] for t in task_rows if t["pass_at_k"][ks] is not None]
            vals_pow = [t["pass_pow_k"][ks] for t in task_rows if t["pass_pow_k"][ks] is not None]
            mean_pass_at_k[ks] = round(sum(vals_at) / len(vals_at), 6) if vals_at else None
            mean_pass_pow_k[ks] = round(sum(vals_pow) / len(vals_pow), 6) if vals_pow else None
        graded_total = status_counts["pass"] + status_counts["fail"]
        results.setdefault(arm, {})[split] = {
            "task_count": len(task_rows),
            "status_counts": status_counts,
            "aggregate_graded_pass_rate": round(status_counts["pass"] / graded_total, 6) if graded_total > 0 else None,
            "mean_pass_at_k": mean_pass_at_k,
            "mean_pass_pow_k": mean_pass_pow_k,
            "latency_s_p50": percentile(latencies, 50),
            "latency_s_p95": percentile(latencies, 95),
            "mean_cost_usd": round(sum(costs) / len(costs), 6) if costs else None,
            "mean_tokens": round(sum(tokens) / len(tokens), 2) if tokens else None,
            "tasks": task_rows,
        }
    return {"k_values": k_values, "arms": results}
