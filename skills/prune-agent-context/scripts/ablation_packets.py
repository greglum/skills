"""Strict JSON loading, run validation, and judge-packet blinding."""

from __future__ import annotations

import hashlib
import json
import math
import posixpath
import random
import re
import secrets
from pathlib import Path
from typing import Any

DIFF_INDEX_RE = re.compile(r"^index [0-9a-f]{7,40}\.\.[0-9a-f]{7,40}(?: \d+)?$", re.MULTILINE)
DIFF_COMMIT_HEADER_RE = re.compile(r"^(?:From|commit) [0-9a-f]{7,40}\b.*$", re.MULTILINE)
NEUTRAL_BRANCHES = {"main", "master", "head", "detached"}
NEUTRAL_DIR_NAMES = {"repo", "worktree", "workspace", "tmp", "temp", "src", "app", "project"}


class EvalError(ValueError):
    """Raised when an input file violates schema or integrity constraints."""


def require(condition: bool, message: str) -> None:
    """Assert a schema or integrity invariant."""
    if not condition:
        raise EvalError(message)


def is_text(value: Any) -> bool:
    """Return True for a non-empty string."""
    return isinstance(value, str) and bool(value.strip())


def is_finite_number(value: Any) -> bool:
    """Return True for finite int or float excluding bool."""
    return type(value) in (int, float) and math.isfinite(value)


def _unique_object_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key, val in pairs:
        require(key not in out, f"duplicate JSON key: {key}")
        out[key] = val
    return out


def _reject_nonfinite(token: str) -> Any:
    raise EvalError(f"non-finite JSON number: {token}")


def load_json(path: Path) -> Any:
    """Load strict JSON rejecting duplicate keys and NaN/Infinity."""
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise EvalError(f"cannot read {path}: {exc}") from exc
    try:
        return json.loads(raw, object_pairs_hook=_unique_object_pairs, parse_constant=_reject_nonfinite)
    except json.JSONDecodeError as exc:
        raise EvalError(f"invalid JSON in {path}: {exc}") from exc


def write_json_file(path: Path, data: Any) -> str:
    """Serialize deterministic JSON and write to disk, creating parent folders."""
    payload = json.dumps(data, indent=2, sort_keys=True) + "\n"
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(payload, encoding="utf-8")
    except OSError as exc:
        raise EvalError(f"cannot write {path}: {exc}") from exc
    return payload


def canonical_sha256(data: Any) -> str:
    """Compute a deterministic SHA-256 digest of a JSON-serializable structure."""
    encoded = json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def validate_plan(plan: Any) -> dict[str, Any]:
    """Validate the pre-registered ablation plan schema."""
    require(isinstance(plan, dict), "plan must be a JSON object")
    expected_keys = {
        "schema_version", "experiment", "repo_base_sha", "tasks",
        "conditions", "replicates_per_condition", "prune_rule",
    }
    require(set(plan.keys()) == expected_keys, "plan keys must match schema exactly")
    require(type(plan["schema_version"]) is int and plan["schema_version"] == 1, "plan schema_version must be 1")
    require(is_text(plan["experiment"]), "plan experiment must be non-empty text")
    require(is_text(plan["repo_base_sha"]), "plan repo_base_sha must be non-empty text")
    require(
        type(plan["replicates_per_condition"]) is int and plan["replicates_per_condition"] >= 3,
        "plan replicates_per_condition must be an integer >= 3",
    )

    tasks = plan["tasks"]
    require(isinstance(tasks, list) and len(tasks) >= 1, "plan tasks must be a non-empty list")
    seen_tasks: set[str] = set()
    rubric_scales: set[float] = set()
    for idx, task in enumerate(tasks, 1):
        require(isinstance(task, dict), f"task {idx} must be an object")
        require(set(task.keys()) == {"id", "description", "rubric_max_score"}, f"task {idx} keys mismatch")
        require(is_text(task["id"]) and task["id"] not in seen_tasks, f"task {idx} id invalid or duplicate")
        seen_tasks.add(task["id"])
        require(is_text(task["description"]), f"task {idx} description must be non-empty")
        require(is_finite_number(task["rubric_max_score"]) and task["rubric_max_score"] > 0, f"task {idx} scale <= 0")
        rubric_scales.add(float(task["rubric_max_score"]))
    require(len(rubric_scales) == 1, "all tasks in a plan must share one rubric_max_score scale")

    conditions = plan["conditions"]
    require(isinstance(conditions, dict) and len(conditions) >= 2, "plan conditions must define at least 2 conditions")
    seen_shas: set[str] = set()
    seen_ranks: set[int] = set()
    for name, spec in conditions.items():
        require(is_text(name) and isinstance(spec, dict), f"condition {name!r} invalid")
        require(set(spec.keys()) == {"commit_sha", "rank", "label"}, f"condition {name} keys mismatch")
        require(is_text(spec["commit_sha"]) and spec["commit_sha"] not in seen_shas, f"condition {name} commit_sha bad")
        seen_shas.add(spec["commit_sha"])
        require(type(spec["rank"]) is int and spec["rank"] >= 1 and spec["rank"] not in seen_ranks, f"condition {name} rank bad")
        seen_ranks.add(spec["rank"])
        require(is_text(spec["label"]), f"condition {name} label must be non-empty")

    rule = plan["prune_rule"]
    require(isinstance(rule, dict), "plan prune_rule must be an object")
    require(
        set(rule.keys()) == {"min_median_delta", "require_no_probe_regression", "max_contaminated_replicates"},
        "plan prune_rule keys mismatch",
    )
    require(is_finite_number(rule["min_median_delta"]) and rule["min_median_delta"] > 0, "min_median_delta must be > 0")
    require(type(rule["require_no_probe_regression"]) is bool, "require_no_probe_regression must be bool")
    require(type(rule["max_contaminated_replicates"]) is int and rule["max_contaminated_replicates"] >= 0, "max_contaminated bad")
    return plan


def validate_runs(runs: Any) -> list[dict[str, Any]]:
    """Validate replicate run descriptors strictly."""
    require(isinstance(runs, list) and len(runs) >= 1, "runs must be a non-empty JSON array")
    seen_ids: set[str] = set()
    required = {
        "run_id",
        "task_id",
        "condition",
        "replicate",
        "status",
        "branch",
        "commit_sha",
        "diff_path",
        "probe_passed",
        "probe_total",
    }
    for idx, row in enumerate(runs, 1):
        require(isinstance(row, dict), f"run {idx} must be an object")
        require(required.issubset(row.keys()), f"run {idx} missing required fields")
        require(is_text(row["run_id"]) and row["run_id"] not in seen_ids, f"run {idx} run_id invalid or duplicate")
        seen_ids.add(row["run_id"])
        for field in ("task_id", "condition", "branch", "commit_sha", "diff_path"):
            require(is_text(row[field]), f"run {idx} {field} must be non-empty text")
        require(type(row["replicate"]) is int and row["replicate"] >= 1, f"run {idx} replicate must be int >= 1")
        require(row["status"] in {"success", "failure", "timeout", "skipped"}, f"run {idx} invalid status")
        require(
            type(row["probe_passed"]) is int
            and type(row["probe_total"]) is int
            and 0 <= row["probe_passed"] <= row["probe_total"],
            f"run {idx} invalid probe counts",
        )
        if "excluded_paths" in row and row["excluded_paths"] is not None:
            require(
                isinstance(row["excluded_paths"], list) and all(is_text(p) for p in row["excluded_paths"]),
                f"run {idx} excluded_paths must be a list of non-empty strings",
            )
        for opt in ("worktree_path", "artifact_summary_path", "transcript_path"):
            if opt in row and row[opt] is not None:
                require(isinstance(row[opt], str), f"run {idx} {opt} must be a string or null")
    return runs


def _build_condition_regex(cond_tokens: set[str]) -> re.Pattern[str]:
    defaults = {"A", "B", "C", "full", "full-current", "domain-only", "minimal", "minimal-root"}
    escaped = [re.escape(tok) for tok in sorted(defaults | cond_tokens, key=len, reverse=True) if tok]
    return re.compile(rf"\bcondition[\s:_-]+(?:{'|'.join(escaped)})\b", re.IGNORECASE)


def sanitize_text(text: str, leak_tokens: list[str], cond_regex: re.Pattern[str]) -> tuple[str, int]:
    """Strip diff metadata headers and redact sensitive condition, branch, worktree, and SHA leaks."""
    redactions = 0

    def _sub(pattern: re.Pattern[str], repl: str, current: str) -> str:
        nonlocal redactions
        updated, count = pattern.subn(repl, current)
        redactions += count
        return updated

    cleaned = DIFF_INDEX_RE.sub("index [REDACTED_SHA]..[REDACTED_SHA]", text)
    cleaned = DIFF_COMMIT_HEADER_RE.sub("commit [REDACTED_SHA]", cleaned)
    cleaned = _sub(cond_regex, "[REDACTED_LEAK]", cleaned)
    for token in leak_tokens:
        esc = re.escape(token)
        pat = re.compile(rf"(?<![A-Za-z0-9_]){esc}(?![A-Za-z0-9_])", re.IGNORECASE) if len(token) < 12 else re.compile(esc, re.IGNORECASE)
        cleaned = _sub(pat, "[REDACTED_LEAK]", cleaned)
    return cleaned, redactions


def _collect_leak_tokens(runs: list[dict[str, Any]], plan_data: dict[str, Any] | None) -> tuple[list[str], re.Pattern[str]]:
    raw_tokens: set[str] = set()
    cond_tokens: set[str] = set()
    distinct_branches = {row["branch"].strip() for row in runs if is_text(row.get("branch"))}

    for row in runs:
        cond_tokens.add(row["condition"].strip())
        run_id = row["run_id"].strip()
        if len(run_id) >= 4:
            raw_tokens.add(run_id)
        branch = row["branch"].strip()
        if len(distinct_branches) > 1 and branch.lower() not in NEUTRAL_BRANCHES and len(branch) >= 4:
            raw_tokens.add(branch)
        sha = row["commit_sha"].strip()
        for prefix_len in (len(sha), 12, 7):
            if len(sha) >= prefix_len and prefix_len >= 7:
                raw_tokens.add(sha[:prefix_len])
        wt_raw = row.get("worktree_path")
        if is_text(wt_raw):
            wt_clean = wt_raw.strip().rstrip("/")
            raw_tokens.add(wt_clean)
            try:
                raw_tokens.add(str(Path(wt_clean).resolve()).rstrip("/"))
            except OSError:
                pass
            bname = posixpath.basename(wt_clean.replace("\\", "/"))
            if len(bname) >= 5 and bname.lower() not in NEUTRAL_DIR_NAMES:
                raw_tokens.add(bname)

    if isinstance(plan_data, dict) and isinstance(plan_data.get("conditions"), dict):
        for name, spec in plan_data["conditions"].items():
            if is_text(name):
                cond_tokens.add(name.strip())
            if isinstance(spec, dict) and is_text(spec.get("label")):
                lbl = spec["label"].strip()
                cond_tokens.add(lbl)
                if len(lbl) >= 5:
                    raw_tokens.add(lbl)

    return sorted(raw_tokens, key=len, reverse=True), _build_condition_regex(cond_tokens)


def blind_runs(
    runs_path: Path,
    out_dir: Path,
    key_out: Path,
    seed: int | None,
    plan_path: Path | None = None,
) -> dict[str, Any]:
    """Generate anonymized judge packets and a sealed answer key outside out_dir."""
    resolved_out = out_dir.resolve()
    resolved_key = key_out.resolve()
    require(
        resolved_key != resolved_out and not resolved_key.is_relative_to(resolved_out),
        "key-out must be placed outside out-dir so the judge never sees the mapping",
    )
    runs = validate_runs(load_json(runs_path))
    plan_data = load_json(plan_path) if plan_path is not None else None
    leak_tokens, cond_regex = _collect_leak_tokens(runs, plan_data)

    order = list(runs)
    rng = random.Random(seed) if seed is not None else secrets.SystemRandom()
    rng.shuffle(order)

    resolved_out.mkdir(parents=True, exist_ok=True)
    for stale in list(resolved_out.glob("case-*.patch")) + list(resolved_out.glob("case-*.artifact.txt")):
        stale.unlink(missing_ok=True)
    (resolved_out / "manifest.json").unlink(missing_ok=True)

    manifest_cases: list[dict[str, Any]] = []
    sealed_cases: dict[str, dict[str, Any]] = {}
    width = max(2, len(str(len(order))))

    for idx, row in enumerate(order, 1):
        case_id = f"case-{idx:0{width}d}"
        diff_src = Path(row["diff_path"])
        require(diff_src.is_file(), f"diff_path not found for {row['run_id']}: {diff_src}")
        diff_clean, diff_redactions = sanitize_text(
            diff_src.read_text(encoding="utf-8", errors="replace"), leak_tokens, cond_regex
        )
        diff_name = f"{case_id}.patch"
        (resolved_out / diff_name).write_text(diff_clean, encoding="utf-8")

        art_name: str | None = None
        art_redactions = 0
        art_path_raw = row.get("artifact_summary_path")
        if is_text(art_path_raw):
            art_src = Path(art_path_raw)
            require(art_src.is_file(), f"artifact_summary_path not found for {row['run_id']}: {art_src}")
            art_clean, art_redactions = sanitize_text(
                art_src.read_text(encoding="utf-8", errors="replace"), leak_tokens, cond_regex
            )
            art_name = f"{case_id}.artifact.txt"
            (resolved_out / art_name).write_text(art_clean, encoding="utf-8")

        manifest_cases.append(
            {
                "case_id": case_id,
                "task_id": row["task_id"],
                "diff_file": diff_name,
                "artifact_summary_file": art_name,
            }
        )
        sealed_cases[case_id] = {
            "run_id": row["run_id"],
            "task_id": row["task_id"],
            "condition": row["condition"],
            "replicate": row["replicate"],
            "commit_sha": row["commit_sha"],
            "status": row["status"],
            "probe_passed": row["probe_passed"],
            "probe_total": row["probe_total"],
            "leak_redactions": diff_redactions + art_redactions,
        }

    write_json_file(resolved_out / "manifest.json", {"schema_version": 1, "case_count": len(manifest_cases), "cases": manifest_cases})
    write_json_file(resolved_key, {"schema_version": 1, "case_count": len(sealed_cases), "cases": sealed_cases})
    return {"manifest_path": str(resolved_out / "manifest.json"), "key_path": str(resolved_key), "cases": len(sealed_cases)}
