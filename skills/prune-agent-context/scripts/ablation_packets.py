"""Strict JSON loading, run validation, and judge-packet blinding."""

from __future__ import annotations

import hashlib
import json
import math
import os
import posixpath
import random
import re
import secrets
import shutil
import stat
import tempfile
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


def _read_regular_utf8(path: Path, *, replace_errors: bool = False) -> str:
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    try:
        fd = os.open(path, flags)
    except OSError as exc:
        raise EvalError(f"cannot read {path}: {exc}") from exc
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise EvalError(f"not a regular file: {path}")
        with os.fdopen(fd, "rb") as handle:
            fd = -1
            data = handle.read()
    except OSError as exc:
        raise EvalError(f"cannot read {path}: {exc}") from exc
    finally:
        if fd >= 0:
            os.close(fd)
    try:
        return data.decode("utf-8", errors="replace" if replace_errors else "strict")
    except UnicodeDecodeError as exc:
        raise EvalError(f"invalid UTF-8 in {path}: {exc}") from exc


def load_json(path: Path) -> Any:
    """Load strict JSON rejecting duplicate keys and NaN/Infinity."""
    raw = _read_regular_utf8(path, replace_errors=False)
    try:
        return json.loads(raw, object_pairs_hook=_unique_object_pairs, parse_constant=_reject_nonfinite)
    except json.JSONDecodeError as exc:
        raise EvalError(f"invalid JSON in {path}: {exc}") from exc


def _write_atomic(path: Path, payload: str, *, mode: int | None = None) -> None:
    if path.is_symlink():
        raise EvalError(f"refusing symlink output path: {path}")
    if path.exists() and path.is_dir():
        raise EvalError(f"output path is a directory: {path}")
    tmp_path: Path | None = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, raw_tmp = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
        tmp_path = Path(raw_tmp)
        try:
            if mode is not None:
                os.fchmod(fd, mode)
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                fd = -1
                handle.write(payload)
                handle.flush()
                os.fsync(handle.fileno())
        finally:
            if fd >= 0:
                os.close(fd)
        os.replace(tmp_path, path)
        tmp_path = None
    except OSError as exc:
        raise EvalError(f"cannot write {path}: {exc}") from exc
    finally:
        if tmp_path is not None:
            tmp_path.unlink(missing_ok=True)


def write_json_file(path: Path, data: Any, *, mode: int | None = None) -> str:
    """Serialize deterministic JSON and write atomically, creating parent folders."""
    payload = json.dumps(data, indent=2, sort_keys=True) + "\n"
    _write_atomic(path, payload, mode=mode)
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


USAGE_KEYS = ("input_tokens", "cached_input_tokens", "output_tokens")


def validate_usage(usage: Any, label: str) -> dict[str, int | None]:
    """Validate per-replicate token usage and return it normalized; None means all three keys null."""
    if usage is None:
        return dict.fromkeys(USAGE_KEYS)
    require(isinstance(usage, dict), f"{label} usage must be an object or null")
    require(set(usage.keys()) == set(USAGE_KEYS), f"{label} usage keys must be exactly {', '.join(USAGE_KEYS)}")
    values = [usage[key] for key in USAGE_KEYS]
    if all(value is None for value in values):
        return dict.fromkeys(USAGE_KEYS)
    require(
        all(type(value) is int and value >= 0 for value in values),
        f"{label} usage must be all null or all non-negative integers",
    )
    require(usage["cached_input_tokens"] <= usage["input_tokens"], f"{label} usage cached_input_tokens exceeds input_tokens")
    return {key: usage[key] for key in USAGE_KEYS}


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
        if "usage" in row:
            validate_usage(row["usage"], f"run {idx}")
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


_USAGE_METADATA_RE = re.compile(
    r"""(?ix)(?:["']?(?:input_tokens|cached_input_tokens|output_tokens|prompt_tokens|completion_tokens|cache_read_input_tokens)["']?\s*[:=]\s*[0-9]+)"""
)


def _reject_usage_leak(text: str, label: str) -> None:
    if _USAGE_METADATA_RE.search(text):
        raise EvalError(f"{label} contains structured run-usage metadata that would leak condition size to the judge")


def blind_runs(
    runs_path: Path,
    out_dir: Path,
    key_out: Path,
    seed: int | None,
    plan_path: Path | None = None,
) -> dict[str, Any]:
    """Generate anonymized judge packets and a sealed answer key outside out_dir."""
    require(not out_dir.is_symlink(), f"refusing symlink out-dir: {out_dir}")
    require(not key_out.is_symlink(), f"refusing symlink key-out: {key_out}")
    resolved_out = out_dir.resolve()
    resolved_key = key_out.resolve()
    require(
        resolved_key != resolved_out and not resolved_key.is_relative_to(resolved_out),
        "key-out must be placed outside out-dir so the judge never sees the mapping",
    )
    if resolved_out.exists():
        require(resolved_out.is_dir(), f"out-dir is not a directory: {resolved_out}")
    if resolved_key.exists():
        require(not resolved_key.is_dir(), f"key-out is a directory: {resolved_key}")

    runs = validate_runs(load_json(runs_path))
    plan_data = load_json(plan_path) if plan_path is not None else None
    leak_tokens, cond_regex = _collect_leak_tokens(runs, plan_data)

    order = list(runs)
    rng = random.Random(seed) if seed is not None else secrets.SystemRandom()
    rng.shuffle(order)

    staged_files: list[tuple[str, str]] = []
    manifest_cases: list[dict[str, Any]] = []
    sealed_cases: dict[str, dict[str, Any]] = {}
    width = max(2, len(str(len(order))))

    for idx, row in enumerate(order, 1):
        case_id = f"case-{idx:0{width}d}"
        diff_src = Path(row["diff_path"])
        diff_raw = _read_regular_utf8(diff_src, replace_errors=True)
        _reject_usage_leak(diff_raw, f"diff_path for {row['run_id']}")
        diff_clean, diff_redactions = sanitize_text(diff_raw, leak_tokens, cond_regex)
        diff_name = f"{case_id}.patch"
        staged_files.append((diff_name, diff_clean))

        art_name: str | None = None
        art_redactions = 0
        art_path_raw = row.get("artifact_summary_path")
        if is_text(art_path_raw):
            art_src = Path(art_path_raw)
            art_raw = _read_regular_utf8(art_src, replace_errors=True)
            _reject_usage_leak(art_raw, f"artifact_summary_path for {row['run_id']}")
            art_clean, art_redactions = sanitize_text(art_raw, leak_tokens, cond_regex)
            art_name = f"{case_id}.artifact.txt"
            staged_files.append((art_name, art_clean))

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
            "usage": validate_usage(row.get("usage"), row["run_id"]),
            "leak_redactions": diff_redactions + art_redactions,
        }

    existed = resolved_out.exists()
    stage_parent = resolved_out if existed else resolved_out.parent
    stage_dir: Path | None = None
    try:
        stage_parent.mkdir(parents=True, exist_ok=True)
        stage_dir = Path(tempfile.mkdtemp(prefix=".blind-stage-", dir=stage_parent))
        for fname, content in staged_files:
            (stage_dir / fname).write_text(content, encoding="utf-8")
        manifest_payload = json.dumps(
            {"schema_version": 1, "case_count": len(manifest_cases), "cases": manifest_cases},
            indent=2,
            sort_keys=True,
        ) + "\n"
        (stage_dir / "manifest.json").write_text(manifest_payload, encoding="utf-8")

        write_json_file(resolved_key, {"schema_version": 1, "case_count": len(sealed_cases), "cases": sealed_cases}, mode=0o600)

        if not existed:
            os.rename(stage_dir, resolved_out)
            stage_dir = None
        else:
            new_names = {fname for fname, _ in staged_files} | {"manifest.json"}
            for name in new_names:
                os.replace(stage_dir / name, resolved_out / name)
            for stale in list(resolved_out.glob("case-*.patch")) + list(resolved_out.glob("case-*.artifact.txt")):
                if stale.name not in new_names:
                    stale.unlink(missing_ok=True)
            stage_dir.rmdir()
            stage_dir = None
    except OSError as exc:
        raise EvalError(f"cannot publish blinded packets to {resolved_out}: {exc}") from exc
    finally:
        if stage_dir is not None and stage_dir.exists():
            shutil.rmtree(stage_dir, ignore_errors=True)

    return {"manifest_path": str(resolved_out / "manifest.json"), "key_path": str(resolved_key), "cases": len(sealed_cases)}
