#!/usr/bin/env python3
"""Deterministic AI agent evaluation kit CLI.

Python 3.10+ stdlib only. Exit 0 on pass, 1 on gate/audit findings, 2 on CLI or schema error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

if sys.version_info < (3, 10):
    sys.exit(f"Python 3.10 or later is required; this python3 is {sys.version.split()[0]}.")

_SCRIPT_DIR = str(Path(__file__).resolve().parent)
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

from eval_feature_map import build_feature_map, render_feature_map_markdown  # noqa: E402
from eval_io import canonical_sha256, is_text, load_json_regular, require, write_json_regular  # noqa: E402
from eval_packets import blind_trials_packets, unblind_verdicts  # noqa: E402
from eval_scoring import calibrate_judge_records, score_trials_records  # noqa: E402

UTC_ISO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$")
ALLOWED_SEARCH_MODES = frozenset({"time_gated_archive", "frozen_snapshot"})
LIKERT_PATTERNS = (
    re.compile(r"\b1\s*(?:-|to)\s*5\b", re.IGNORECASE),
    re.compile(r"\b1\s*(?:-|to)\s*10\b", re.IGNORECASE),
    re.compile(r"\blikert\b", re.IGNORECASE),
    re.compile(r"\bscale\s+of\b", re.IGNORECASE),
)


def _is_valid_utc_instant(raw: Any) -> bool:
    if not is_text(raw) or not UTC_ISO_RE.match(raw):
        return False
    normalized = raw[:-1] + "+00:00" if raw.endswith("Z") else raw
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError:
        return False
    return parsed.tzinfo is not None


def validate_rubric(data: Any) -> dict[str, Any]:
    """Validate binary rubric schema, failure-trace provenance, and train/holdout split separation."""
    require(isinstance(data, dict), "rubric must be a JSON object")
    require(data.get("schema_version") == 1, "rubric schema_version must be 1")
    require(is_text(data.get("suite_name")), "rubric missing non-empty suite_name")

    criteria = data.get("criteria")
    require(isinstance(criteria, list) and len(criteria) > 0, "rubric criteria must be a non-empty list")

    findings: list[dict[str, str]] = []
    seen_criteria: set[str] = set()
    for idx, crit in enumerate(criteria, 1):
        require(isinstance(crit, dict), f"criteria[{idx}] must be an object")
        cid = crit.get("id")
        require(is_text(cid), f"criteria[{idx}] missing id")
        if cid in seen_criteria:
            findings.append({"check": "duplicate_criterion_id", "id": cid, "detail": "criterion ID repeated"})
        seen_criteria.add(cid)
        if crit.get("grading_type") != "binary":
            findings.append({"check": "non_binary_criterion", "id": cid, "detail": f"grading_type is {crit.get('grading_type')!r}, must be 'binary'"})
        if crit.get("grader_layer") not in ("code", "judge", "human"):
            findings.append({"check": "invalid_grader_layer", "id": cid, "detail": "grader_layer must be 'code', 'judge', or 'human'"})
        if not is_text(crit.get("pass_condition")) or not is_text(crit.get("fail_condition")):
            findings.append({"check": "missing_pass_or_fail_condition", "id": cid, "detail": "both pass_condition and fail_condition are required"})
        combined_text = f"{crit.get('pass_condition', '')} {crit.get('fail_condition', '')} {crit.get('description', '')}"
        for pat in LIKERT_PATTERNS:
            if pat.search(combined_text):
                findings.append({"check": "likert_or_subjective_scale", "id": cid, "detail": f"matched non-binary scale pattern {pat.pattern!r}"})
                break
        if crit.get("grader_layer") == "judge" and crit.get("require_evidence_quote") is not True:
            findings.append({"check": "judge_missing_evidence_requirement", "id": cid, "detail": "judge criteria must set require_evidence_quote: true"})
        if crit.get("grader_layer") == "judge" and crit.get("allow_unknown") is not True:
            findings.append({"check": "judge_missing_unknown_verdict", "id": cid, "detail": "judge criteria must set allow_unknown: true"})

    tasks = data.get("tasks")
    require(isinstance(tasks, list) and len(tasks) > 0, "rubric tasks must be a non-empty list")
    train_ids: set[str] = set()
    holdout_ids: set[str] = set()
    seen_tasks: set[str] = set()
    source_trace_count = 0
    for idx, task in enumerate(tasks, 1):
        require(isinstance(task, dict), f"tasks[{idx}] must be an object")
        tid = task.get("id")
        require(is_text(tid), f"tasks[{idx}] missing id")
        if tid in seen_tasks:
            findings.append({"check": "duplicate_task_id", "id": tid, "detail": "task ID appears more than once"})
        seen_tasks.add(tid)
        split = task.get("split")
        lane = task.get("lane")
        if split not in ("train", "holdout"):
            findings.append({"check": "invalid_task_split", "id": tid, "detail": "split must be 'train' or 'holdout'"})
        elif split == "train":
            train_ids.add(tid)
        else:
            holdout_ids.add(tid)
        if lane not in ("regression", "capability"):
            findings.append({"check": "invalid_task_lane", "id": tid, "detail": "lane must be 'regression' or 'capability'"})
        if not is_text(task.get("capability")):
            findings.append({"check": "missing_capability", "id": tid, "detail": "task must declare a capability slice"})
        if is_text(task.get("source_trace_id")):
            source_trace_count += 1
        crit_refs = task.get("criteria_ids")
        if not isinstance(crit_refs, list) or not crit_refs:
            findings.append({"check": "task_missing_criteria", "id": tid, "detail": "task must reference at least one criterion ID"})
        else:
            for ref in crit_refs:
                if ref not in seen_criteria:
                    findings.append({"check": "unknown_criterion_ref", "id": tid, "detail": f"references unknown criterion {ref!r}"})

    for tid in sorted(train_ids & holdout_ids):
        findings.append({"check": "train_holdout_overlap", "id": tid, "detail": "task appears in both train and holdout"})
    if len(tasks) >= 5 and len(holdout_ids) == 0:
        findings.append({"check": "missing_holdout_split", "id": "suite", "detail": "reserve a locked holdout split before optimization"})

    return {
        "valid": len(findings) == 0,
        "rubric_sha256": canonical_sha256(data),
        "summary": {
            "criteria_count": len(criteria),
            "task_count": len(tasks),
            "train_count": len(train_ids),
            "holdout_count": len(holdout_ids),
            "trace_backed_tasks": source_trace_count,
            "holdout_fraction": round(len(holdout_ids) / len(tasks), 4),
        },
        "findings": findings,
    }


def audit_isolation_manifest(data: Any) -> dict[str, Any]:
    """Audit trial environment receipts for git-history leaks, test tampering, clock/network drift, and shared state."""
    require(isinstance(data, dict), "isolation manifest must be a JSON object")
    trials = data.get("trials")
    require(isinstance(trials, list) and len(trials) > 0, "isolation manifest must include non-empty trials list")

    findings: list[dict[str, str]] = []
    contaminated_ids: set[str] = set()
    seen_workspaces: dict[str, str] = {}
    seen_tmpdirs: dict[str, str] = {}

    for idx, t in enumerate(trials, 1):
        require(isinstance(t, dict) and is_text(t.get("trial_id")), f"trials[{idx}] missing trial_id")
        tid = t["trial_id"]
        kind = t.get("task_kind", "coding")
        require(kind in ("coding", "web", "hybrid"), f"trials[{idx}] invalid task_kind {kind!r}")

        def flag(check: str, detail: str) -> None:
            contaminated_ids.add(tid)
            findings.append({"trial_id": tid, "check": check, "detail": detail})

        ws = t.get("workspace_path")
        if is_text(ws):
            if ws in seen_workspaces:
                first_tid = seen_workspaces[ws]
                contaminated_ids.add(first_tid)
                flag("reused_workspace", f"workspace reused across {first_tid} and {tid}")
            else:
                seen_workspaces[ws] = tid
        else:
            flag("missing_workspace_path", "trial did not record isolated workspace_path")

        tmp = t.get("tmpdir_path")
        if is_text(tmp):
            if tmp in seen_tmpdirs:
                first_tid = seen_tmpdirs[tmp]
                contaminated_ids.add(first_tid)
                flag("shared_tmpdir", f"tmpdir reused across {first_tid} and {tid}")
            else:
                seen_tmpdirs[tmp] = tid
        else:
            flag("missing_tmpdir_path", "trial did not record isolated per-trial tmpdir_path")

        if t.get("blind_labels_applied") is not True:
            flag("unblinded_labels", "variant/model labels were not stripped before grading")

        if kind in ("coding", "hybrid"):
            if t.get("future_git_history_stripped") is not True:
                flag("git_history_leak_risk", "future commits, tags, or remotes were not stripped from sandbox git repo")
            tampered = t.get("held_out_tests_tampered")
            if tampered is True:
                flag("test_tampering_detected", "agent modified held-out test or harness files")
            elif tampered is not False:
                flag("missing_tampering_receipt", "coding/hybrid trial must record explicit held_out_tests_tampered: false")
            if t.get("held_out_tests_reapplied") is not True:
                flag("held_out_tests_not_reapplied", "held-out tests were not restored from clean read-only copy before grading")

        if kind in ("web", "hybrid"):
            if not _is_valid_utc_instant(t.get("pinned_clock_utc")):
                flag("unpinned_utc_clock", "web/hybrid historical trial requires a valid ISO-8601 UTC cutoff timestamp")
            if t.get("outbound_network_sealed") is not True:
                flag("unsealed_network", "direct outbound internet access was not sealed during trial")
            mode = t.get("search_backend_mode")
            if not is_text(mode) or mode not in ALLOWED_SEARCH_MODES:
                flag("leaky_search_backend", f"search_backend_mode {mode!r} is not in {sorted(ALLOWED_SEARCH_MODES)}")
            if t.get("time_gate_unit_tested") is not True:
                flag("time_gate_unverified", "time gate was not unit-tested before/after a hard release timestamp")

    return {
        "clean": len(findings) == 0,
        "trial_count": len(trials),
        "contaminated_count": len(contaminated_ids),
        "contaminated_trial_ids": sorted(contaminated_ids),
        "findings": findings,
    }


def _emit(payload: dict[str, Any], output_path: Path | None, markdown_text: str | None = None) -> None:
    if output_path is not None:
        write_json_regular(output_path, payload)
    if markdown_text is not None:
        print(markdown_text)
    else:
        print(json.dumps(payload, indent=2, sort_keys=True, allow_nan=False))


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for eval_kit.py."""
    parser = argparse.ArgumentParser(description="Deterministic AI agent evaluation helper.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_rub = sub.add_parser("validate-rubric", help="Validate binary rubric JSON and train/holdout split.")
    p_rub.add_argument("rubric", type=Path)
    p_rub.add_argument("--output", type=Path)

    p_iso = sub.add_parser("audit-isolation", help="Audit sandbox receipts for git/web/test-tampering leaks.")
    p_iso.add_argument("manifest", type=Path)
    p_iso.add_argument("--output", type=Path)

    p_bl = sub.add_parser("blind", help="Strip variant labels into randomized packets and sealed key.")
    p_bl.add_argument("--trials", type=Path, required=True)
    p_bl.add_argument("--out-dir", type=Path, required=True)
    p_bl.add_argument("--key-out", type=Path, required=True)
    p_bl.add_argument("--seed", type=int, default=0)
    p_bl.add_argument("--pairwise-arms", nargs=2, metavar=("ARM_A", "ARM_B"))

    p_ub = sub.add_parser("unblind", help="Verify packet digests against sealed key and unblind case/pairwise verdicts.")
    p_ub.add_argument("--key", type=Path, required=True)
    p_ub.add_argument("--packets-dir", type=Path, required=True)
    p_ub.add_argument("--case-verdicts", type=Path)
    p_ub.add_argument("--trials", type=Path)
    p_ub.add_argument("--cases-out", type=Path)
    p_ub.add_argument("--pairwise-verdicts", type=Path)
    p_ub.add_argument("--pairwise-out", type=Path)

    p_cal = sub.add_parser("calibrate-judge", help="Calibrate LLM judge against human gold labels and swap checks.")
    p_cal.add_argument("--gold", type=Path, required=True)
    p_cal.add_argument("--judge", type=Path, required=True)
    p_cal.add_argument("--pairwise", type=Path)
    p_cal.add_argument("--min-tpr", type=float, default=0.85)
    p_cal.add_argument("--min-tnr", type=float, default=0.85)
    p_cal.add_argument("--min-kappa", type=float, default=0.70)
    p_cal.add_argument("--max-swap-flip", type=float, default=0.10)
    p_cal.add_argument("--min-coverage", type=float, default=0.80)
    p_cal.add_argument("--observed-pass-rate", type=float, default=None)
    p_cal.add_argument("--output", type=Path)

    p_sc = sub.add_parser("score", help="Compute unbiased pass@k and pass^k per arm and split.")
    p_sc.add_argument("--trials", type=Path, required=True)
    p_sc.add_argument("--k", default="1,3", help="Comma-separated k values (default: 1,3)")
    p_sc.add_argument("--output", type=Path)

    p_fm = sub.add_parser("feature-map", help="Build capability x regression matrix and flag silent regressions.")
    p_fm.add_argument("--baseline", type=Path, required=True)
    p_fm.add_argument("--candidate", type=Path, required=True)
    p_fm.add_argument("--max-slice-drop", type=float, default=0.02)
    p_fm.add_argument("--max-overhead", type=float, default=0.20)
    p_fm.add_argument("--saturation-threshold", type=float, default=0.95)
    p_fm.add_argument("--consistency-k", type=int, default=3)
    p_fm.add_argument("--markdown", action="store_true")
    p_fm.add_argument("--gate", action="store_true", help="Exit 1 when any alert fires.")
    p_fm.add_argument("--output", type=Path)

    args = parser.parse_args(argv)
    try:
        if args.cmd == "validate-rubric":
            res = validate_rubric(load_json_regular(args.rubric))
            _emit(res, args.output)
            return 0 if res["valid"] else 1
        if args.cmd == "audit-isolation":
            res = audit_isolation_manifest(load_json_regular(args.manifest))
            _emit(res, args.output)
            return 0 if res["clean"] else 1
        if args.cmd == "blind":
            arms = tuple(args.pairwise_arms) if args.pairwise_arms else None
            res = blind_trials_packets(
                load_json_regular(args.trials), args.out_dir, args.key_out, seed=args.seed, pairwise_arms=arms
            )
            _emit(res, None)
            return 0
        if args.cmd == "unblind":
            res = unblind_verdicts(
                args.key,
                args.packets_dir,
                case_verdicts_path=args.case_verdicts,
                trials_path=args.trials,
                cases_out=args.cases_out,
                pairwise_verdicts_path=args.pairwise_verdicts,
                pairwise_out=args.pairwise_out,
            )
            _emit(res, None)
            return 0
        if args.cmd == "calibrate-judge":
            pw = load_json_regular(args.pairwise) if args.pairwise else None
            res = calibrate_judge_records(
                load_json_regular(args.gold),
                load_json_regular(args.judge),
                pw,
                min_tpr=args.min_tpr,
                min_tnr=args.min_tnr,
                min_kappa=args.min_kappa,
                max_swap_flip=args.max_swap_flip,
                min_coverage=args.min_coverage,
                observed_pass_rate=args.observed_pass_rate,
            )
            _emit(res, args.output)
            return 0 if res["calibrated"] else 1
        if args.cmd == "score":
            ks = [int(part.strip()) for part in args.k.split(",") if part.strip()]
            res = score_trials_records(load_json_regular(args.trials), ks)
            _emit(res, args.output)
            return 0
        if args.cmd == "feature-map":
            res = build_feature_map(
                load_json_regular(args.baseline),
                load_json_regular(args.candidate),
                max_slice_drop=args.max_slice_drop,
                max_overhead=args.max_overhead,
                saturation_threshold=args.saturation_threshold,
                consistency_k=args.consistency_k,
            )
            md = render_feature_map_markdown(res) if args.markdown else None
            _emit(res, args.output, markdown_text=md)
            return 1 if (args.gate and not res["gate_passed"]) else 0
    except Exception as exc:
        print(json.dumps({"error": str(exc)}, allow_nan=False), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
