"""Validation rules and Git/path helpers for converge-architecture state."""

from __future__ import annotations

import os
from pathlib import Path
import subprocess
from typing import Any

ACCEPTANCE_CRITERIA = {
    "authoritative_business_concepts": "Each core business concept has a clear authoritative implementation.",
    "clear_module_boundaries": "Each core module has a clear responsibility and public interface.",
    "no_unexplained_duplicates": "There are no unexplained multiple implementations of the same semantics.",
    "no_unapproved_cycles": "There are no unapproved circular dependencies between core modules.",
    "domain_decoupled": "Business logic is reasonably decoupled from UI, storage, frameworks, and external services.",
    "feature_locality": "New features can be completed within clear module boundaries.",
    "automated_anti_regression": "Established critical architectural standards have automated anti-regression checks.",
    "contracts_preserved": "All existing functionality, data compatibility, and external contracts are preserved.",
}

TASK_STATUSES = {"queued", "in_progress", "done", "blocked", "pending_confirmation", "dropped"}
TASK_PRIORITIES = {"high", "medium", "low"}
ROUND_STATUSES = {"in_progress", "done", "reverted", "aborted"}
REVIEW_STATUSES = {"passed", "self_review_disclosed"}
ANTI_REG_STATUSES = {"enforced_and_proven", "existing_check_covers", "not_applicable"}
CRITERION_STATUSES = {"unverified", "verified", "failed", "not_applicable"}
TERMINAL_STOP_STATUSES = {"CONVERGED", "BUDGET_REACHED", "BLOCKED_ONLY", "STOPPED_ON_HARD_BLOCKER"}
ALL_STOP_STATUSES = {"running", *TERMINAL_STOP_STATUSES}


def run_git(repo: Path, *args: str, timeout: int = 20) -> tuple[int, bytes, str]:
    """Run a git command against repo with prompt suppression."""
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    env.setdefault("LC_ALL", "C")
    try:
        proc = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, timeout=timeout, env=env)
        return proc.returncode, proc.stdout, proc.stderr.decode("utf-8", "replace").strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 1, b"", str(exc)


def run_git_text(repo: Path, *args: str, timeout: int = 20) -> tuple[int, str, str]:
    """Run a git command and decode stdout as stripped UTF-8."""
    rc, out, err = run_git(repo, *args, timeout=timeout)
    return rc, out.decode("utf-8", "replace").strip(), err


def normalize_rel(path_str: str) -> str:
    """Normalize a repository-relative path for overlap comparisons."""
    norm = path_str.replace("\\", "/").strip()
    while norm.startswith("./"):
        norm = norm[2:]
    return norm.rstrip("/")


def relative_if_inside(child: Path, parent: Path) -> str | None:
    """Return normalized POSIX path of child inside parent, or None if outside."""
    try:
        return normalize_rel(child.resolve().relative_to(parent.resolve()).as_posix())
    except ValueError:
        return None


def parse_status_z_entries(raw: bytes) -> list[tuple[str, str]]:
    """Parse git status --porcelain=v1 -z entries into (xy, path) tuples."""
    tokens = raw.split(b"\x00")
    entries: list[tuple[str, str]] = []
    idx = 0
    while idx < len(tokens):
        entry = tokens[idx]
        if len(entry) >= 3:
            xy = entry[:2].decode("utf-8", "replace")
            entries.append((xy, normalize_rel(entry[3:].decode("utf-8", "replace"))))
            if ("R" in xy or "C" in xy) and idx + 1 < len(tokens):
                idx += 1
        idx += 1
    return entries


def non_empty(val: Any) -> bool:
    """Return True when val is a non-empty non-whitespace string."""
    return isinstance(val, str) and bool(val.strip())


def validate_checks_list(checks: Any, label: str) -> list[str]:
    """Validate verification/final_gates list structure and required zero exit codes."""
    if not isinstance(checks, list) or not checks:
        return [f"{label} must be a non-empty list"]
    errors: list[str] = []
    has_required = False
    for idx, item in enumerate(checks):
        if not isinstance(item, dict):
            errors.append(f"{label}[{idx}] must be an object")
            continue
        if not non_empty(item.get("command")):
            errors.append(f"{label}[{idx}].command must be a non-empty string")
        code = item.get("exit_code")
        if not isinstance(code, int) or isinstance(code, bool):
            errors.append(f"{label}[{idx}].exit_code must be an integer")
            continue
        if item.get("required"):
            has_required = True
            if code != 0:
                errors.append(f"{label}[{idx}] required command exited {code}: {item.get('command')}")
    if not has_required:
        errors.append(f"{label} must contain at least one required: true check")
    return errors


def _validate_round_commit(sha: Any, prefix: str, root: Path, errors: list[str]) -> None:
    if not non_empty(sha):
        errors.append(f"{prefix}.commit_sha is required for a done round")
        return
    rc_obj, _, _ = run_git(root, "rev-parse", "--verify", "--quiet", f"{sha}^{{commit}}")
    if rc_obj != 0:
        errors.append(f"{prefix}.commit_sha '{sha}' is not a valid commit in {root}")
        return
    if run_git(root, "merge-base", "--is-ancestor", sha, "HEAD")[0] != 0:
        errors.append(f"{prefix}.commit_sha '{sha}' is not an ancestor of worktree HEAD")


def _validate_anti_regression(anti: Any, prefix: str, errors: list[str]) -> None:
    if not isinstance(anti, dict):
        errors.append(f"{prefix}.anti_regression must be an object")
        return
    st = anti.get("status")
    if st not in ANTI_REG_STATUSES:
        errors.append(f"{prefix}.anti_regression.status invalid: {st}")
        return
    if st == "enforced_and_proven":
        if not non_empty(anti.get("check_ref")):
            errors.append(f"{prefix}.anti_regression.check_ref is required")
        if not non_empty(anti.get("bad_form_proof")):
            errors.append(f"{prefix}.anti_regression.bad_form_proof is required")
    elif st == "existing_check_covers" and not non_empty(anti.get("check_ref")):
        errors.append(f"{prefix}.anti_regression.check_ref is required")
    elif st == "not_applicable" and not non_empty(anti.get("reason")):
        errors.append(f"{prefix}.anti_regression.reason is required")


def validate_round_done(
    rnd: dict[str, Any],
    idx: int,
    root: Path,
    task_map: dict[str, dict[str, Any]],
    occupied_set: set[str],
) -> list[str]:
    """Validate closed-loop invariants for a completed round."""
    errors: list[str] = []
    prefix = f"rounds[{idx}] ({rnd.get('round_id', '?')})"

    task_ids = rnd.get("task_ids")
    if not isinstance(task_ids, list) or not task_ids or not all(non_empty(t) for t in task_ids):
        errors.append(f"{prefix}.task_ids must be a non-empty list of task IDs")
    else:
        for tid in task_ids:
            if tid not in task_map:
                errors.append(f"{prefix} references unknown task_id '{tid}'")
            elif task_map[tid].get("status") != "done":
                errors.append(f"{prefix} task '{tid}' status is '{task_map[tid].get('status')}', expected 'done'")

    _validate_round_commit(rnd.get("commit_sha"), prefix, root, errors)
    errors.extend(validate_checks_list(rnd.get("verification"), f"{prefix}.verification"))

    if rnd.get("legacy_retired") is not True:
        w = rnd.get("coexistence_waiver")
        if not isinstance(w, dict) or not non_empty(w.get("reason")) or not non_empty(w.get("revisit_trigger")):
            errors.append(f"{prefix} requires legacy_retired: true or coexistence_waiver(reason, revisit_trigger)")

    review = rnd.get("review")
    if not isinstance(review, dict):
        errors.append(f"{prefix}.review must be an object")
    else:
        if review.get("status") not in REVIEW_STATUSES:
            errors.append(f"{prefix}.review.status invalid: {review.get('status')}")
        if review.get("unresolved_blockers") != 0 or isinstance(review.get("unresolved_blockers"), bool):
            errors.append(f"{prefix}.review.unresolved_blockers must be 0")

    _validate_anti_regression(rnd.get("anti_regression"), prefix, errors)

    overrides = rnd.get("override_occupied_paths", [])
    if not isinstance(overrides, list) or not all(isinstance(p, str) for p in overrides):
        errors.append(f"{prefix}.override_occupied_paths must be a list of strings")
        override_set: set[str] = set()
    else:
        override_set = {normalize_rel(p) for p in overrides}
    touched = rnd.get("touched_paths")
    if not isinstance(touched, list) or not touched or not all(non_empty(p) for p in touched):
        errors.append(f"{prefix}.touched_paths must be a non-empty list of paths")
    else:
        collisions = sorted(({normalize_rel(p) for p in touched} & occupied_set) - override_set)
        if collisions:
            errors.append(f"{prefix}.touched_paths collides with occupied_paths: {', '.join(collisions)}")
    return errors


def _validate_tasks(tasks_raw: Any, errors: list[str]) -> tuple[dict[str, dict[str, Any]], dict[str, int], list[str]]:
    task_map: dict[str, dict[str, Any]] = {}
    counts: dict[str, int] = {s: 0 for s in TASK_STATUSES}
    thrash: list[str] = []
    if not isinstance(tasks_raw, list):
        errors.append("tasks must be a list")
        return task_map, counts, thrash
    for idx, task in enumerate(tasks_raw):
        if not isinstance(task, dict):
            errors.append(f"tasks[{idx}] must be an object")
            continue
        tid = task.get("id")
        if not non_empty(tid):
            errors.append(f"tasks[{idx}].id must be a non-empty string")
            continue
        if tid in task_map:
            errors.append(f"Duplicate task id: {tid}")
            continue
        task_map[tid] = task
        if not non_empty(task.get("title")):
            errors.append(f"tasks[{idx}] ({tid}).title must be non-empty")
        if task.get("priority") not in TASK_PRIORITIES:
            errors.append(f"tasks[{idx}] ({tid}).priority invalid")
        status = task.get("status")
        if status not in TASK_STATUSES:
            errors.append(f"tasks[{idx}] ({tid}).status invalid")
            continue
        counts[status] += 1
        failed = task.get("failed_attempts", 0)
        if not isinstance(failed, int) or isinstance(failed, bool) or failed < 0:
            errors.append(f"tasks[{idx}] ({tid}).failed_attempts must be a non-negative integer")
        elif status in {"queued", "in_progress"} and failed >= 2 and not non_empty(task.get("new_hypothesis")):
            errors.append(f"tasks[{idx}] ({tid}) has failed_attempts={failed} without new_hypothesis")
            thrash.append(tid)
        if status in {"blocked", "pending_confirmation"} and not non_empty(task.get("blocker_reason") or task.get("reason")):
            errors.append(f"tasks[{idx}] ({tid}) status '{status}' requires blocker_reason")
    return task_map, counts, thrash


def _validate_stop_gate(
    state: dict[str, Any],
    root: Path,
    state_rel: str | None,
    track_state: bool,
    task_map: dict[str, dict[str, Any]],
    counts: dict[str, int],
    criteria: Any,
    stop_status: Any,
    errors: list[str],
) -> None:
    if stop_status not in TERMINAL_STOP_STATUSES:
        errors.append(f"--check-stop requires terminal stop_status, got '{stop_status}'")
    rc_wt, raw_wt, err_wt = run_git(root, "status", "--porcelain=v1", "-z", "-uall")
    if rc_wt != 0:
        errors.append(f"Failed to check worktree status: {err_wt}")
    else:
        dirty = [
            f"{xy} {p}"
            for xy, p in parse_status_z_entries(raw_wt)
            if not (not track_state and state_rel and xy == "??" and (p == state_rel or p.startswith(state_rel + "/")))
        ]
        if dirty:
            errors.append(f"Worktree has uncommitted product changes at stop gate: {', '.join(dirty)}")

    open_hm = [
        t["id"]
        for t in task_map.values()
        if t.get("status") in {"queued", "in_progress"} and t.get("priority") in {"high", "medium"}
    ]
    if stop_status == "CONVERGED":
        if open_hm:
            errors.append(f"CONVERGED disallowed with open high/medium tasks: {', '.join(open_hm)}")
        if isinstance(criteria, dict):
            for key in ACCEPTANCE_CRITERIA:
                entry = criteria.get(key, {})
                if not isinstance(entry, dict) or entry.get("status") != "verified" or not non_empty(entry.get("evidence")):
                    errors.append(f"CONVERGED requires acceptance_criteria.{key} status='verified' with evidence")
        errors.extend(validate_checks_list(state.get("final_gates"), "final_gates"))
    elif stop_status == "BLOCKED_ONLY":
        if open_hm:
            errors.append(f"BLOCKED_ONLY disallowed with open high/medium tasks: {', '.join(open_hm)}")
        if counts["blocked"] + counts["pending_confirmation"] == 0:
            errors.append("BLOCKED_ONLY requires at least one blocked or pending_confirmation task")
    elif stop_status == "BUDGET_REACHED":
        errors.extend(validate_checks_list(state.get("final_gates"), "final_gates"))
        if not non_empty(state.get("stop_reason")):
            errors.append("BUDGET_REACHED requires non-empty stop_reason")
    elif stop_status == "STOPPED_ON_HARD_BLOCKER" and not non_empty(state.get("stop_reason")):
        errors.append("STOPPED_ON_HARD_BLOCKER requires non-empty stop_reason")


def validate_state_data(
    state: dict[str, Any],
    root: Path,
    state_dir: Path,
    check_stop: bool,
) -> tuple[list[str], list[str], dict[str, Any]]:
    """Validate convergence state invariants and return (errors, warnings, summary)."""
    errors: list[str] = []
    if state.get("schema_version") != 1:
        errors.append("schema_version must be 1")
    for key in ("base_sha", "worktree_path", "occupied_paths", "tasks", "rounds", "acceptance_criteria", "stop_status"):
        if key not in state:
            errors.append(f"Missing required field: {key}")
    if errors:
        return errors, [], {}

    occ_raw = state.get("occupied_paths")
    if not isinstance(occ_raw, list) or not all(isinstance(p, str) for p in occ_raw):
        errors.append("occupied_paths must be a list of strings")
        occ_set: set[str] = set()
    else:
        occ_set = {normalize_rel(p) for p in occ_raw if normalize_rel(p)}

    task_map, counts, thrash = _validate_tasks(state.get("tasks"), errors)

    rounds_raw = state.get("rounds")
    seen_rounds: set[str] = set()
    done_rounds = 0
    if not isinstance(rounds_raw, list):
        errors.append("rounds must be a list")
    else:
        for idx, rnd in enumerate(rounds_raw):
            if not isinstance(rnd, dict):
                errors.append(f"rounds[{idx}] must be an object")
                continue
            rid = rnd.get("round_id") or rnd.get("id")
            if not non_empty(rid):
                errors.append(f"rounds[{idx}].round_id must be non-empty")
                continue
            if rid in seen_rounds:
                errors.append(f"Duplicate round_id: {rid}")
            seen_rounds.add(rid)
            rs = rnd.get("status")
            if rs not in ROUND_STATUSES:
                errors.append(f"rounds[{idx}] ({rid}).status invalid")
            elif rs == "done":
                done_rounds += 1
                errors.extend(validate_round_done(rnd, idx, root, task_map, occ_set))

    track_state = bool(state.get("track_state", False))
    state_rel = relative_if_inside(state_dir, root)
    if not track_state and state_rel:
        rc_i, i_raw, _ = run_git(root, "diff", "--cached", "--name-only", "-z", "--", state_rel)
        rc_l, l_raw, _ = run_git(root, "ls-files", "-z", "--", state_rel)
        leaked = sorted(
            {p for p in (i_raw.decode("utf-8", "replace").split("\x00") if rc_i == 0 else []) if p}
            | {p for p in (l_raw.decode("utf-8", "replace").split("\x00") if rc_l == 0 else []) if p}
        )
        if leaked:
            errors.append(f"State files must not be staged or tracked when track_state is false: {', '.join(leaked)}")

    criteria = state.get("acceptance_criteria")
    verified_criteria = 0
    if not isinstance(criteria, dict):
        errors.append("acceptance_criteria must be an object")
    else:
        for key in ACCEPTANCE_CRITERIA:
            entry = criteria.get(key)
            if not isinstance(entry, dict):
                errors.append(f"acceptance_criteria.{key} is missing")
            elif entry.get("status") not in CRITERION_STATUSES:
                errors.append(f"acceptance_criteria.{key}.status invalid")
            elif entry.get("status") == "verified":
                verified_criteria += 1

    stop_status = state.get("stop_status")
    if stop_status not in ALL_STOP_STATUSES:
        errors.append(f"stop_status invalid: {stop_status}")
    if check_stop:
        _validate_stop_gate(state, root, state_rel, track_state, task_map, counts, criteria, stop_status, errors)

    return errors, [], {
        "tasks_by_status": counts,
        "done_rounds": done_rounds,
        "total_rounds": len(seen_rounds),
        "verified_criteria": verified_criteria,
        "total_criteria": len(ACCEPTANCE_CRITERIA),
        "thrash_candidates": thrash,
        "stop_status": stop_status,
    }
