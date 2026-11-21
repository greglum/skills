#!/usr/bin/env python3
"""Validate scorer outputs, pilot agreement, and mechanical acceptance."""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
RESEARCH_DIR = Path(__file__).resolve().parent

METRICS = [
    "M01_discovery_triggering",
    "M02_sibling_boundaries",
    "M03_unique_value",
    "M04_simplicity",
    "M05_token_cost",
    "M06_structure_packaging",
    "M07_procedure",
    "M08_completion_verification",
    "M09_failure_handling",
    "M10_safety_authority",
    "M11_bundled_code",
    "M12_portability",
    "M13_consistency_composition",
    "M14_writing_style",
    "M15_freshness_provenance",
    "M16_behavioral_evidence",
]

VALID_SCORES = {1.0 + 0.5 * i for i in range(19)}


def validate_citation(citation: str, line_cache: dict[str, int]) -> str | None:
    if ":" not in citation:
        return f"citation missing ':line': {citation}"
    rel, line_s = citation.rsplit(":", 1)
    if not line_s.isdigit():
        return f"citation line is not integer: {citation}"
    line_no = int(line_s)
    if rel not in line_cache:
        target = REPO / rel
        if not target.is_file():
            return f"cited file does not exist: {rel}"
        line_cache[rel] = max(1, len(target.read_text(encoding="utf-8", errors="replace").splitlines()))
    if not (1 <= line_no <= line_cache[rel]):
        return f"cited line out of range 1..{line_cache[rel]}: {citation}"
    return None


def validate_entry(
    skill: str,
    entry: dict[str, object],
    expected_sha: str,
    line_cache: dict[str, int],
) -> list[str]:
    errors: list[str] = []
    if entry.get("skill") != skill:
        errors.append(f"{skill}: entry.skill={entry.get('skill')!r} != key")
    if expected_sha and entry.get("sha") != expected_sha:
        errors.append(f"{skill}: sha={entry.get('sha')!r} != {expected_sha!r}")
    metrics = entry.get("metrics")
    if not isinstance(metrics, dict):
        return [f"{skill}: metrics is not an object"]
    missing = set(METRICS) - set(metrics.keys())
    extra = set(metrics.keys()) - set(METRICS)
    if missing:
        errors.append(f"{skill}: missing metrics {sorted(missing)}")
    if extra:
        errors.append(f"{skill}: unknown metrics {sorted(extra)}")
    for metric in METRICS:
        if metric not in metrics:
            continue
        m = metrics[metric]
        score = m.get("score")
        if not isinstance(score, (int, float)) or float(score) not in VALID_SCORES:
            errors.append(f"{skill}.{metric}: invalid score {score!r}")
            continue
        score = float(score)
        deds = m.get("deductions", [])
        if not isinstance(deds, list):
            errors.append(f"{skill}.{metric}: deductions must be a list")
            continue
        total_ded = 0.0
        for idx, d in enumerate(deds):
            pts = d.get("points")
            if not isinstance(pts, (int, float)) or pts <= 0 or round(pts * 2) != pts * 2:
                errors.append(f"{skill}.{metric}[{idx}]: invalid points {pts!r}")
            else:
                total_ded += float(pts)
            if not str(d.get("reason", "")).strip():
                errors.append(f"{skill}.{metric}[{idx}]: empty reason")
            cit = str(d.get("citation", ""))
            err = validate_citation(cit, line_cache)
            if err:
                errors.append(f"{skill}.{metric}[{idx}]: {err}")
        expected_score = round(10.0 - min(9.0, total_ded), 2)
        if abs(score - expected_score) > 1e-6:
            errors.append(
                f"{skill}.{metric}: arithmetic mismatch score={score} vs 10-min(9,{total_ded})={expected_score}"
            )
        fix = str(m.get("fix", "")).strip()
        if score < 10.0 and not fix:
            errors.append(f"{skill}.{metric}: score {score} < 10.0 requires non-empty fix")
    return errors


def compare_pair(a_data: dict[str, dict], b_data: dict[str, dict]) -> dict[str, object]:
    diffs: list[float] = []
    gt1: list[tuple[str, str, float, float, float]] = []
    by_metric: dict[str, list[float]] = defaultdict(list)
    signed_by_metric: dict[str, list[float]] = defaultdict(list)

    skills = sorted(set(a_data.keys()) & set(b_data.keys()))
    for s in skills:
        ma = a_data[s]["metrics"]
        mb = b_data[s]["metrics"]
        for m in METRICS:
            sa = float(ma[m]["score"])
            sb = float(mb[m]["score"])
            d = abs(sa - sb)
            diffs.append(d)
            by_metric[m].append(d)
            signed_by_metric[m].append(sa - sb)
            if d > 1.0:
                gt1.append((s, m, sa, sb, d))
    n = len(diffs)
    return {
        "skills": skills,
        "pair_count": n,
        "mad": round(sum(diffs) / n, 3) if n else 0.0,
        "exact_pct": round(100.0 * sum(d == 0 for d in diffs) / n, 1) if n else 0.0,
        "within_0_5_pct": round(100.0 * sum(d <= 0.5 for d in diffs) / n, 1) if n else 0.0,
        "within_1_0_pct": round(100.0 * sum(d <= 1.0 for d in diffs) / n, 1) if n else 0.0,
        "gt_1_0_count": len(gt1),
        "gt_1_0_pct": round(100.0 * len(gt1) / n, 1) if n else 0.0,
        "gt_1_0_items": gt1,
        "per_metric_mad": {m: round(sum(v) / len(v), 3) for m, v in sorted(by_metric.items())},
        "per_metric_bias_a_minus_b": {
            m: round(sum(v) / len(v), 3) for m, v in sorted(signed_by_metric.items())
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_check = sub.add_parser("check-file")
    p_check.add_argument("json_path", type=Path)
    p_check.add_argument("--sha", default="")
    p_check.add_argument("--expected-skills", default="")

    p_pilot = sub.add_parser("pilot")
    p_pilot.add_argument("file_a", type=Path)
    p_pilot.add_argument("file_b", type=Path)
    p_pilot.add_argument("--sha", default="")
    p_pilot.add_argument("--out", type=Path, default=None)

    p_full = sub.add_parser("full")
    p_full.add_argument("scores_json", type=Path)

    args = parser.parse_args()
    line_cache: dict[str, int] = {}

    if args.cmd == "check-file":
        data = json.loads(args.json_path.read_text())
        errors = []
        if args.expected_skills:
            exp = set(args.expected_skills.split(","))
            if set(data.keys()) != exp:
                errors.append(f"skill set mismatch: missing={sorted(exp - set(data))}, extra={sorted(set(data) - exp)}")
        for k, v in sorted(data.items()):
            errors.extend(validate_entry(k, v, args.sha, line_cache))
        for e in errors:
            print("ERR:", e)
        print(f"Checked {len(data)} entries, {len(errors)} errors")
        return 1 if errors else 0

    if args.cmd == "pilot":
        a = json.loads(args.file_a.read_text())
        b = json.loads(args.file_b.read_text())
        errors = []
        if set(a.keys()) != set(b.keys()):
            errors.append(f"skill mismatch between A and B: {sorted(set(a)^set(b))}")
        for label, d in (("A", a), ("B", b)):
            for k, v in sorted(d.items()):
                for e in validate_entry(k, v, args.sha, line_cache):
                    errors.append(f"[{label}] {e}")
        if errors:
            for e in errors:
                print("ERR:", e)
            print(f"Pilot validation failed with {len(errors)} errors")
            return 1
        stats = compare_pair(a, b)
        print(json.dumps(stats, indent=2))
        if args.out:
            args.out.write_text(json.dumps(stats, indent=2) + "\n")
        return 0

    if args.cmd == "full":
        doc = json.loads(args.scores_json.read_text())
        facts = json.loads((RESEARCH_DIR / "facts.json").read_text())["skills"]
        skills = doc["skills"]
        errors = []
        if set(skills.keys()) != set(facts.keys()):
            errors.append(f"catalog mismatch: missing={sorted(set(facts)-set(skills))}, extra={sorted(set(skills)-set(facts))}")
        for idx, name in enumerate(sorted(facts.keys())):
            if name not in skills:
                continue
            row = skills[name]
            raters = row.get("raters", [])
            if not raters:
                errors.append(f"{name}: no rater records")
            if idx % 5 == 0 and len(raters) < 2:
                errors.append(f"{name} (index {idx}): missing second scorer")
            for r in raters:
                errors.extend(validate_entry(name, r, doc.get("sha", ""), line_cache))
            # Check final merged metrics
            final_m = row.get("final_metrics", {})
            if set(final_m.keys()) != set(METRICS):
                errors.append(f"{name}: final_metrics key mismatch")
            else:
                errors.extend(validate_entry(name, {"skill": name, "sha": doc.get("sha", ""), "metrics": final_m}, doc.get("sha", ""), line_cache))
                for m, v in final_m.items():
                    sc = v.get("score")
                    if float(sc) <= 6.0 and not v.get("verifier_status"):
                        errors.append(f"{name}.final.{m}: score {sc} <= 6.0 missing Carbon verifier_status")
        # Check Markdown sizes < 20,000 bytes in RESEARCH_DIR
        for md in sorted(RESEARCH_DIR.rglob("*.md")):
            sz = md.stat().st_size
            if sz >= 20000:
                errors.append(f"{md.relative_to(REPO)}: {sz} bytes >= 20000 limit")
        for e in errors[:50]:
            print("ERR:", e)
        print(f"Full validation: {len(skills)} skills, {len(errors)} errors")
        return 1 if errors else 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
