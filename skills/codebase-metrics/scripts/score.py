#!/usr/bin/env python3
"""Validate a frozen local assessment and calculate conservative quality scores."""

import argparse
import hashlib
import json
import math
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path
import re
import sys


DIMENSIONS = (
    "functional", "reliability", "security", "maintainability", "tests",
    "accessibility", "performance", "reproducibility",
)
DIMENSION_PROFILES = {
    "codebase": DIMENSIONS,
    "task-harness": (
        "task-contract", "task-checks", "task-recovery", "task-closure",
        "harness-isolation", "harness-evidence", "harness-feedback",
        "harness-reproducibility",
    ),
}
STATES = {"PASS", "FAIL", "UNAVAILABLE", "NOT RUN"}
HEX = re.compile(r"[0-9a-f]{64}")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key: {key}")
        result[key] = value
    return result


def exact_float(raw):
    value = float(raw)
    try:
        preserved = math.isfinite(value) and Decimal(raw) == Decimal(str(value))
    except InvalidOperation as error:
        raise ValueError(f"float precision cannot be preserved: {raw}") from error
    require(preserved, f"float precision cannot be preserved: {raw}")
    return value


def read_json(path):
    def invalid_constant(value):
        raise ValueError(f"nonfinite JSON number: {value}")
    return json.loads(path.read_text(), object_pairs_hook=unique_object,
                      parse_constant=invalid_constant, parse_float=exact_float)


def digest(value):
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"),
                         ensure_ascii=False, allow_nan=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def evidence_files(entries, root, required):
    root = root.resolve()
    require(isinstance(entries, list), "evidence must be a list")
    require(not required or entries, "verified claim needs evidence files")
    for entry in entries:
        require(isinstance(entry, dict), "evidence entry must be an object")
        path, expected = entry.get("path"), entry.get("sha256")
        require(nonempty(path) and not Path(path).is_absolute(),
                "evidence path must be relative to evidence root")
        resolved = (root / path).resolve()
        require(resolved.is_relative_to(root), "evidence escapes evidence root")
        require(resolved.is_file(), f"evidence file not found: {path}")
        require(isinstance(expected, str) and HEX.fullmatch(expected),
                f"invalid evidence sha256: {path}")
        require(hashlib.sha256(resolved.read_bytes()).hexdigest() == expected,
                f"evidence hash mismatch: {path}")


def validate_plan(plan, root):
    require(isinstance(plan, dict) and type(plan.get("schema_version")) is int
            and plan["schema_version"] == 1,
            "plan needs schema_version 1")
    require(nonempty(plan.get("assessment_id")), "assessment_id is required")
    require(nonempty(plan.get("frozen_at")), "frozen_at is required")
    require(isinstance(plan.get("scope"), dict) and plan["scope"],
            "scope must be a nonempty object")
    target = plan.get("target")
    require(type(target) in (int, float) and 0 <= target <= 10 and math.isfinite(target),
            "target must be a finite number in [0, 10]")
    dimensions = plan.get("dimensions")
    profile = plan.get("dimension_profile", "codebase")
    require(isinstance(profile, str) and profile in DIMENSION_PROFILES,
            f"unknown dimension_profile: {profile}")
    required_dimensions = DIMENSION_PROFILES[profile]
    require(isinstance(dimensions, list) and len(dimensions) == len(required_dimensions),
            "plan must contain all eight dimensions exactly once")
    ids, dimension_ids = set(), set()
    for dimension in dimensions:
        require(isinstance(dimension, dict), "dimension must be an object")
        dimension_id = dimension.get("id")
        require(dimension_id in required_dimensions and dimension_id not in dimension_ids,
                f"invalid or duplicate dimension: {dimension_id}")
        dimension_ids.add(dimension_id)
        applicable = dimension.get("applicable")
        require(type(applicable) is bool, "applicable must be boolean")
        criteria = dimension.get("criteria")
        require(isinstance(criteria, list), "criteria must be a list")
        if not applicable:
            require(not criteria and nonempty(dimension.get("reason")),
                    "N/A needs empty criteria and a reason")
            evidence_files(dimension.get("evidence"), root, required=True)
            continue
        require(criteria, "applicable dimension needs positive total weight")
        for criterion in criteria:
            require(isinstance(criterion, dict), "criterion must be an object")
            criterion_id = criterion.get("id")
            require(nonempty(criterion_id) and criterion_id not in ids,
                    "criterion IDs must be nonempty and globally unique")
            ids.add(criterion_id)
            require(type(criterion.get("weight")) is int and criterion["weight"] > 0,
                    f"{criterion_id}: weight must be a positive integer")
            require(type(criterion.get("critical")) is bool,
                    f"{criterion_id}: critical must be boolean")
            for field in ("pass_condition", "evidence_level", "raw_measure"):
                require(nonempty(criterion.get(field)),
                        f"{criterion_id}: {field} is required")
    require(ids, "assessment needs at least one applicable dimension")
    return ids


def score(plan, observations, root):
    expected_ids = validate_plan(plan, root)
    require(isinstance(observations, dict)
            and type(observations.get("schema_version")) is int
            and observations["schema_version"] == 1,
            "observations need schema_version 1")
    for field, expected in (
        ("assessment_id", plan["assessment_id"]),
        ("plan_sha256", digest(plan)),
        ("scope_sha256", digest(plan["scope"])),
    ):
        require(observations.get(field) == expected, f"{field} mismatch")
    source = observations.get("source")
    require(isinstance(source, dict) and nonempty(source.get("revision")),
            "source revision is required")
    require(isinstance(source.get("diff_sha256"), str)
            and HEX.fullmatch(source["diff_sha256"]), "source diff_sha256 is required")
    require(nonempty(observations.get("observed_at")), "observed_at is required")
    entries = observations.get("criteria")
    require(isinstance(entries, list), "observed criteria must be a list")
    by_id = {}
    for entry in entries:
        require(isinstance(entry, dict), "observation must be an object")
        criterion_id = entry.get("id")
        require(isinstance(criterion_id, str) and criterion_id in expected_ids
                and criterion_id not in by_id, "unknown or duplicate observed ID")
        status = entry.get("status")
        require(status in STATES, f"{criterion_id}: invalid status")
        require(nonempty(entry.get("reason")), f"{criterion_id}: reason is required")
        require(isinstance(entry.get("raw"), dict) and entry["raw"],
                f"{criterion_id}: raw measures or missing-data reasons are required")
        evidence_files(entry.get("evidence"), root, status in {"PASS", "FAIL"})
        by_id[criterion_id] = entry
    require(set(by_id) == expected_ids,
            f"missing observed IDs: {sorted(expected_ids - set(by_id))}")
    target_num, target_den = Fraction(str(plan["target"])).as_integer_ratio()
    rows = []
    for dimension in plan["dimensions"]:
        if not dimension["applicable"]:
            rows.append({"id": dimension["id"], "status": "N/A",
                         "reason": dimension["reason"], "score": None,
                         "target_met": None})
            continue
        total = passed = unknown = 0
        blockers, states = [], {state: 0 for state in sorted(STATES)}
        for criterion in dimension["criteria"]:
            weight = criterion["weight"]
            status = by_id[criterion["id"]]["status"]
            states[status] += weight
            total += weight
            passed += weight if status == "PASS" else 0
            unknown += weight if status in {"UNAVAILABLE", "NOT RUN"} else 0
            if criterion["critical"] and status != "PASS":
                blockers.append({"id": criterion["id"], "status": status})
        lower = Decimal(10) * passed / total
        upper = Decimal(10) * (passed + unknown) / total
        met = not blockers and 10 * passed * target_den >= target_num * total
        rows.append({"id": dimension["id"], "status": "MET" if met else "UNMET",
                     "score": float(lower), "possible_interval": [float(lower), float(upper)],
                     "total_weight": total, "pass_weight": passed,
                     "unknown_weight": unknown, "status_weights": states,
                     "critical_blockers": blockers, "target_met": met})
    return {"schema_version": 1, "assessment_id": plan["assessment_id"],
            "plan_sha256": digest(plan), "scope_sha256": digest(plan["scope"]),
            "observed_at": observations["observed_at"], "source": source,
            "target": plan["target"], "dimensions": rows,
            "all_applicable_dimensions_met": all(row["target_met"] is not False for row in rows),
            "evidence_limit": "File presence and hashes checked; evidence sufficiency requires review."}


def score_bounds(row):
    """Return a row's reported score and possible_interval as exact decimals in [0, 10].

    Range checks run before any float conversion, so a huge integer is a clean refusal.
    """
    interval = row.get("possible_interval")
    values = [row.get("score"), *(interval if isinstance(interval, list) and len(interval) == 2 else [None])]
    require(all(type(value) in (int, float) and 0 <= value <= 10 and math.isfinite(value) for value in values),
            f"{row.get('id')}: score and two-value possible_interval in [0, 10] are required")
    score_val, low, high = (Decimal(str(value)) for value in values)
    require(score_val == low <= high,
            f"{row.get('id')}: score must equal possible_interval lower bound and lower <= upper")
    return score_val, low, high


def compare(before, after):
    """Diff two score reports, refusing unless both carry the same plan and scope hashes."""
    reasons = []
    for field in ("plan_sha256", "scope_sha256"):
        values = [report.get(field) if isinstance(report, dict) else None for report in (before, after)]
        if not all(nonempty(value) for value in values):
            reasons.append(f"{field} missing")
        elif values[0] != values[1]:
            reasons.append(f"{field} mismatch")
    if reasons:
        return {"comparable": False, "reasons": reasons}
    rows = []
    for report in (before, after):
        dimensions = report.get("dimensions")
        require(isinstance(dimensions, list) and all(isinstance(row, dict) for row in dimensions),
                "report dimensions must be a list of objects")
        by_id = {row.get("id"): row for row in dimensions}
        require(len(by_id) == len(dimensions), "report dimension IDs must be unique")
        rows.append(by_id)
    require(list(rows[0]) == list(rows[1]), "reports list different dimensions")
    deltas = []
    for dimension_id, old in rows[0].items():
        new = rows[1][dimension_id]
        require((old.get("score") is None) == (new.get("score") is None),
                f"{dimension_id}: applicability differs")
        if old.get("score") is None:
            require(old.get("possible_interval") is None and new.get("possible_interval") is None,
                    f"{dimension_id}: N/A dimension must have null possible_interval")
            deltas.append({"id": dimension_id, "score": None, "possible_interval": None})
            continue
        (old_score, old_low, old_high), (new_score, new_low, new_high) = score_bounds(old), score_bounds(new)
        deltas.append({"id": dimension_id, "score": float(new_score - old_score),
                       "possible_interval": [float(new_low - old_low), float(new_high - old_high)]})
    require(any(row["score"] is not None for row in deltas), "reports have no applicable dimensions")
    return {"comparable": True, "plan_sha256": before["plan_sha256"],
            "scope_sha256": before["scope_sha256"], "deltas": {"dimensions": deltas}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("freeze", "score", "compare"))
    parser.add_argument("plan", type=Path, help="plan JSON, or the before report for compare")
    parser.add_argument("observations", type=Path, nargs="?",
                        help="observations JSON for score, or the after report for compare")
    parser.add_argument("--evidence-root", type=Path, help="required for freeze and score")
    args = parser.parse_args()
    try:
        if args.mode == "compare":
            require(args.observations is not None, "compare requires before and after reports")
            output = compare(read_json(args.plan), read_json(args.observations))
            print(json.dumps(output, indent=2, allow_nan=False))
            return 0 if output["comparable"] else 1
        require(args.evidence_root is not None, "--evidence-root is required")
        root = args.evidence_root.resolve(strict=True)
        require(root.is_dir(), "evidence root must be a directory")
        plan = read_json(args.plan)
        validate_plan(plan, root)
        if args.mode == "freeze":
            require(args.observations is None, "freeze does not accept observations")
            output = {"assessment_id": plan["assessment_id"],
                      "plan_sha256": digest(plan), "scope_sha256": digest(plan["scope"])}
        else:
            require(args.observations is not None, "score requires observations")
            output = score(plan, read_json(args.observations), root)
        print(json.dumps(output, indent=2, allow_nan=False))
        return 0 if args.mode == "freeze" or output["all_applicable_dimensions_met"] else 1
    except (ValueError, InvalidOperation, OSError, TypeError, KeyError, OverflowError, RecursionError,
            MemoryError, RuntimeError) as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
