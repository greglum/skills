"""Capability x regression feature-map builder and Markdown renderer for agent-evals."""

from __future__ import annotations

from typing import Any

from eval_io import is_finite_number, is_text, require
from eval_scoring import percentile


def _check_overhead_spike(
    base_val: float | None,
    cand_val: float | None,
    max_overhead: float,
) -> tuple[float | None, bool]:
    if base_val is None or cand_val is None:
        return None, False
    if base_val == 0.0:
        return None, cand_val > 0.0
    if base_val < 0.0:
        return None, False
    ratio = round((cand_val - base_val) / base_val, 6)
    return ratio, ratio > max_overhead


def build_feature_map(
    baseline_trials: list[dict[str, Any]],
    candidate_trials: list[dict[str, Any]],
    *,
    max_slice_drop: float = 0.02,
    max_overhead: float = 0.20,
    saturation_threshold: float = 0.95,
    consistency_k: int = 3,
) -> dict[str, Any]:
    """Slice baseline vs candidate by capability and lane, gating regressions and missing evidence."""
    require(isinstance(baseline_trials, list) and len(baseline_trials) > 0, "baseline trials must be non-empty")
    require(isinstance(candidate_trials, list) and len(candidate_trials) > 0, "candidate trials must be non-empty")
    require(is_finite_number(max_slice_drop) and 0.0 <= max_slice_drop <= 1.0, "max_slice_drop must be in [0, 1]")
    require(is_finite_number(max_overhead) and max_overhead >= 0.0, "max_overhead must be finite and >= 0")
    require(is_finite_number(saturation_threshold) and 0.0 < saturation_threshold <= 1.0, "saturation_threshold must be in (0, 1]")
    require(isinstance(consistency_k, int) and not isinstance(consistency_k, bool) and consistency_k >= 1, "consistency_k must be >= 1")

    def index_by_slice(rows: list[dict[str, Any]], label: str) -> dict[str, dict[str, Any]]:
        buckets: dict[str, dict[str, Any]] = {}
        for idx, row in enumerate(rows, 1):
            require(isinstance(row, dict), f"{label}[{idx}] must be an object")
            cap = row.get("capability")
            lane = row.get("lane", "capability")
            status = row.get("status")
            require(is_text(cap), f"{label}[{idx}] missing capability")
            require(lane in ("regression", "capability"), f"{label}[{idx}] invalid lane {lane!r}")
            require(status in ("pass", "fail", "unknown", "harness_error"), f"{label}[{idx}] invalid status {status!r}")
            b = buckets.setdefault(
                cap,
                {"lane": lane, "pass": 0, "fail": 0, "unknown": 0, "harness_error": 0, "lat": [], "cost": [], "tok": []},
            )
            require(b["lane"] == lane, f"capability {cap!r} mixed lanes in {label}")
            b[status] += 1
            if is_finite_number(row.get("latency_s")):
                require(float(row["latency_s"]) >= 0.0, f"{label}[{idx}] negative latency_s")
                b["lat"].append(float(row["latency_s"]))
            if is_finite_number(row.get("cost_usd")):
                require(float(row["cost_usd"]) >= 0.0, f"{label}[{idx}] negative cost_usd")
                b["cost"].append(float(row["cost_usd"]))
            if is_finite_number(row.get("tokens")):
                require(float(row["tokens"]) >= 0.0, f"{label}[{idx}] negative tokens")
                b["tok"].append(float(row["tokens"]))
        return buckets

    base_map = index_by_slice(baseline_trials, "baseline")
    cand_map = index_by_slice(candidate_trials, "candidate")

    def summarize(b: dict[str, Any] | None) -> dict[str, Any]:
        if b is None:
            return {
                "graded": 0,
                "pass_rate": None,
                "pass_pow_k": None,
                "p50_s": None,
                "p95_s": None,
                "mean_cost": None,
                "mean_tokens": None,
                "errors": 0,
                "unknown": 0,
            }
        graded = b["pass"] + b["fail"]
        rate = round(b["pass"] / graded, 6) if graded > 0 else None
        return {
            "graded": graded,
            "pass_rate": rate,
            "pass_pow_k": round(rate ** consistency_k, 6) if rate is not None else None,
            "p50_s": percentile(b["lat"], 50),
            "p95_s": percentile(b["lat"], 95),
            "mean_cost": round(sum(b["cost"]) / len(b["cost"]), 6) if b["cost"] else None,
            "mean_tokens": round(sum(b["tok"]) / len(b["tok"]), 2) if b["tok"] else None,
            "errors": b["harness_error"],
            "unknown": b["unknown"],
        }

    base_pass = sum(b["pass"] for b in base_map.values())
    base_graded = sum(b["pass"] + b["fail"] for b in base_map.values())
    cand_pass = sum(b["pass"] for b in cand_map.values())
    cand_graded = sum(b["pass"] + b["fail"] for b in cand_map.values())
    agg_base = round(base_pass / base_graded, 6) if base_graded > 0 else None
    agg_cand = round(cand_pass / cand_graded, 6) if cand_graded > 0 else None
    agg_delta = round(agg_cand - agg_base, 6) if (agg_base is not None and agg_cand is not None) else None

    slices: list[dict[str, Any]] = []
    alerts: list[dict[str, Any]] = []
    graduation_candidates: list[str] = []

    for cap in sorted(set(base_map) | set(cand_map)):
        b_raw = base_map.get(cap)
        c_raw = cand_map.get(cap)
        if b_raw is not None and c_raw is not None:
            require(
                b_raw["lane"] == c_raw["lane"],
                f"capability {cap!r} lane mismatch between baseline ({b_raw['lane']!r}) and candidate ({c_raw['lane']!r})",
            )
        lane = (c_raw or b_raw)["lane"]
        bs = summarize(b_raw)
        cs = summarize(c_raw)
        delta = round(cs["pass_rate"] - bs["pass_rate"], 6) if (cs["pass_rate"] is not None and bs["pass_rate"] is not None) else None
        lat_ratio, lat_spike = _check_overhead_spike(bs["p50_s"], cs["p50_s"], max_overhead)
        cost_ratio, cost_spike = _check_overhead_spike(bs["mean_cost"], cs["mean_cost"], max_overhead)

        flags: list[str] = []
        if c_raw is None:
            flags.append("UNMATCHED_SLICE")
            alerts.append({"capability": cap, "lane": lane, "kind": "MISSING_CANDIDATE_SLICE"})
        elif b_raw is None:
            flags.append("UNMATCHED_SLICE")
            if lane == "regression":
                alerts.append({"capability": cap, "lane": lane, "kind": "MISSING_BASELINE_SLICE"})
        if cs["errors"] > 0 or cs["unknown"] > 0:
            flags.append("INCOMPLETE_TRIALS")
            if lane == "regression" and cs["graded"] > 0:
                alerts.append({
                    "capability": cap,
                    "lane": lane,
                    "kind": "INCOMPLETE_REGRESSION_TRIALS",
                    "errors": cs["errors"],
                    "unknown": cs["unknown"],
                })
        if c_raw is not None and cs["graded"] == 0:
            flags.append("UNGRADED_SLICE")
            alerts.append({"capability": cap, "lane": lane, "kind": "UNGRADED_SLICE"})
        if delta is not None and delta < -max_slice_drop:
            kind = "SILENT_REGRESSION" if (agg_delta is not None and agg_delta >= 0) else "SLICE_REGRESSION"
            flags.append(kind)
            alerts.append({"capability": cap, "lane": lane, "kind": kind, "delta": delta})
        if lat_spike:
            flags.append("LATENCY_SPIKE")
            alerts.append({"capability": cap, "lane": lane, "kind": "LATENCY_SPIKE", "ratio": lat_ratio})
        if cost_spike:
            flags.append("COST_SPIKE")
            alerts.append({"capability": cap, "lane": lane, "kind": "COST_SPIKE", "ratio": cost_ratio})
        if (
            lane == "capability"
            and cs["graded"] >= consistency_k
            and cs["pass_pow_k"] is not None
            and cs["pass_pow_k"] >= saturation_threshold
        ):
            flags.append("SATURATED_GRADUATE_TO_REGRESSION")
            graduation_candidates.append(cap)

        slices.append({
            "capability": cap,
            "lane": lane,
            "baseline": bs,
            "candidate": cs,
            "pass_rate_delta": delta,
            "latency_p50_ratio": lat_ratio,
            "cost_ratio": cost_ratio,
            "flags": flags,
        })

    return {
        "gate_passed": len(alerts) == 0,
        "thresholds": {
            "max_slice_drop": max_slice_drop,
            "max_overhead": max_overhead,
            "saturation_threshold": saturation_threshold,
            "consistency_k": consistency_k,
        },
        "aggregate": {
            "baseline_pass_rate": agg_base,
            "candidate_pass_rate": agg_cand,
            "delta": agg_delta,
        },
        "alerts": alerts,
        "graduation_candidates": graduation_candidates,
        "slices": slices,
    }


def render_feature_map_markdown(report: dict[str, Any]) -> str:
    """Render a capability x regression feature map as a compact Markdown table."""
    agg = report["aggregate"]

    def fmt_pct(v: float | None) -> str:
        return "n/a" if v is None else f"{v * 100:.1f}%"

    def fmt_delta(v: float | None) -> str:
        return "n/a" if v is None else f"{v * 100:+.1f}pp"

    lines = [
        f"Aggregate pass rate: {fmt_pct(agg['baseline_pass_rate'])} -> {fmt_pct(agg['candidate_pass_rate'])} ({fmt_delta(agg['delta'])})",
        f"Gate: {'PASS' if report['gate_passed'] else 'FAIL'} ({len(report['alerts'])} alert(s))",
        "",
        "| Capability | Lane | Baseline | Candidate | Delta | p50 Latency | Cost | Flags |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for s in report["slices"]:
        lat = "n/a" if s["latency_p50_ratio"] is None else f"{s['latency_p50_ratio'] * 100:+.0f}%"
        cost = "n/a" if s["cost_ratio"] is None else f"{s['cost_ratio'] * 100:+.0f}%"
        flags = ", ".join(s["flags"]) if s["flags"] else "ok"
        lines.append(
            f"| {s['capability']} | {s['lane']} | {fmt_pct(s['baseline']['pass_rate'])} | "
            f"{fmt_pct(s['candidate']['pass_rate'])} | {fmt_delta(s['pass_rate_delta'])} | {lat} | {cost} | {flags} |"
        )
    if report["graduation_candidates"]:
        lines.append("")
        lines.append("Graduate to regression lane: " + ", ".join(report["graduation_candidates"]))
    return "\n".join(lines)
