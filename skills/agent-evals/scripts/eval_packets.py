"""Opaque trial blinding and randomized A/B pairwise packet generation for agent-evals."""

from __future__ import annotations

import os
import random
import shutil
import tempfile
from pathlib import Path
from typing import Any

from eval_io import canonical_sha256, is_text, load_json_regular, require, verify_no_symlink_ancestors, write_json_regular

VALID_CASE_VERDICTS = frozenset({"pass", "fail", "unknown"})
VALID_PAIRWISE_WINNERS = frozenset({"first", "second", "tie", "unknown"})
METADATA_FIELDS = ("split", "capability", "lane", "latency_s", "cost_usd", "tokens")


def blind_trials_packets(
    trials: list[dict[str, Any]],
    out_dir: Path,
    key_out: Path,
    *,
    seed: int = 0,
    pairwise_arms: tuple[str, str] | None = None,
) -> dict[str, Any]:
    """Strip arm/model labels into opaque packets and randomized order-swapped pairs atomically."""
    require(isinstance(trials, list) and len(trials) > 0, "trials must be a non-empty JSON array")
    out_dir = verify_no_symlink_ancestors(out_dir)
    key_out = verify_no_symlink_ancestors(key_out)
    require(not out_dir.exists(), f"{out_dir}: blinded output directory must not already exist")
    require(not key_out.is_relative_to(out_dir), "sealed key must be written outside blinded output directory")

    rng = random.Random(seed)
    indices = list(range(len(trials)))
    rng.shuffle(indices)

    packets: list[dict[str, Any]] = []
    sealed_cases: dict[str, dict[str, Any]] = {}
    arm_task_to_case: dict[tuple[str, str, int], str] = {}
    seen_trial_ids: set[str] = set()

    for pos, orig_idx in enumerate(indices, 1):
        row = trials[orig_idx]
        require(isinstance(row, dict), f"trials[{orig_idx + 1}] must be an object")
        tid = row.get("trial_id")
        task_id = row.get("task_id")
        arm = row.get("arm")
        require(is_text(tid) and is_text(task_id) and is_text(arm), f"trials[{orig_idx + 1}] needs trial_id, task_id, arm")
        require(tid not in seen_trial_ids, f"duplicate trial_id {tid!r}")
        seen_trial_ids.add(tid)
        rep = row.get("replicate", 1)
        require(isinstance(rep, int) and not isinstance(rep, bool) and rep >= 1, f"trials[{orig_idx + 1}] invalid replicate")
        pair_key = (arm, task_id, rep)
        require(pair_key not in arm_task_to_case, f"duplicate (arm, task_id, replicate) key {pair_key!r}")

        cid = f"case-{pos:03d}"
        packets.append({
            "case_id": cid,
            "task_id": task_id,
            "output": row.get("output", ""),
            "diff": row.get("diff", ""),
            "artifact_summary": row.get("artifact_summary", ""),
        })
        sealed_cases[cid] = {
            "trial_id": tid,
            "task_id": task_id,
            "arm": arm,
            "replicate": rep,
            "model": row.get("model"),
        }
        arm_task_to_case[pair_key] = cid

    pairwise_packets: list[dict[str, Any]] = []
    sealed_pairs: dict[str, dict[str, Any]] = {}
    packet_by_case = {p["case_id"]: p for p in packets}
    if pairwise_arms is not None:
        arm_a, arm_b = pairwise_arms
        require(is_text(arm_a) and is_text(arm_b) and arm_a != arm_b, "pairwise_arms must be two distinct non-empty arm names")
        keys_a = {(tid, rep) for (a, tid, rep) in arm_task_to_case if a == arm_a}
        keys_b = {(tid, rep) for (a, tid, rep) in arm_task_to_case if a == arm_b}
        unmatched_a = sorted(keys_a - keys_b)
        unmatched_b = sorted(keys_b - keys_a)
        require(not unmatched_a and not unmatched_b, f"unmatched pairwise trials: only_in_{arm_a}={unmatched_a}, only_in_{arm_b}={unmatched_b}")
        require(len(keys_a) > 0, f"no paired trials found for arms {arm_a!r} and {arm_b!r}")

        pres_entries: list[tuple[dict[str, Any], dict[str, Any]]] = []
        for pair_num, (task_id, rep) in enumerate(sorted(keys_a), 1):
            ca = arm_task_to_case[(arm_a, task_id, rep)]
            cb = arm_task_to_case[(arm_b, task_id, rep)]
            pid = f"pair-{pair_num:03d}"
            orders = [("ab", ca, cb), ("ba", cb, ca)]
            if rng.random() < 0.5:
                orders.reverse()
            for order_tag, first_id, second_id in orders:
                first_pkt = packet_by_case[first_id]
                second_pkt = packet_by_case[second_id]
                pres_entries.append((
                    {
                        "task_id": task_id,
                        "first": {
                            "output": first_pkt["output"],
                            "diff": first_pkt["diff"],
                            "artifact_summary": first_pkt["artifact_summary"],
                        },
                        "second": {
                            "output": second_pkt["output"],
                            "diff": second_pkt["diff"],
                            "artifact_summary": second_pkt["artifact_summary"],
                        },
                    },
                    {"pair_id": pid, "task_id": task_id, "replicate": rep, "order": order_tag, "first_case_id": first_id, "second_case_id": second_id},
                ))
        rng.shuffle(pres_entries)
        for p_idx, (pub, priv) in enumerate(pres_entries, 1):
            pres_id = f"pres-{p_idx:03d}"
            pairwise_packets.append({"presentation_id": pres_id} | pub)
            sealed_pairs[pres_id] = priv

    key_payload = {
        "schema_version": 2,
        "seed": seed,
        "trials_sha256": canonical_sha256(trials),
        "packets_sha256": canonical_sha256(packets),
        "pairwise_sha256": canonical_sha256(pairwise_packets) if pairwise_arms is not None else None,
        "cases": sealed_cases,
        "pairwise_presentations": sealed_pairs,
    }

    out_dir.parent.mkdir(parents=True, exist_ok=True)
    verify_no_symlink_ancestors(out_dir)
    stage_dir = Path(tempfile.mkdtemp(prefix=".blind-stage-", dir=str(out_dir.parent)))
    written_key: Path | None = None
    try:
        os.chmod(stage_dir, 0o700)
        write_json_regular(stage_dir / "packets.json", packets, exclusive=True)
        if pairwise_arms is not None:
            write_json_regular(stage_dir / "pairwise-packets.json", pairwise_packets, exclusive=True)
        written_key = write_json_regular(key_out, key_payload, mode=0o600, exclusive=True)
        os.replace(stage_dir, out_dir)
        stage_dir = None
        written_key = None
    finally:
        if written_key is not None:
            written_key.unlink(missing_ok=True)
        if stage_dir is not None and stage_dir.exists():
            shutil.rmtree(stage_dir, ignore_errors=True)

    return {
        "packet_count": len(packets),
        "pairwise_packet_count": len(pairwise_packets),
        "packets_path": str(out_dir / "packets.json"),
        "sealed_key_path": str(key_out),
        "trials_sha256": key_payload["trials_sha256"],
        "packets_sha256": key_payload["packets_sha256"],
        "pairwise_sha256": key_payload["pairwise_sha256"],
    }


def _check_outside_dir(path: Path, forbidden_dir: Path, label: str) -> Path:
    verified = verify_no_symlink_ancestors(path)
    resolved_dir = forbidden_dir.resolve()
    require(
        not verified.is_relative_to(resolved_dir),
        f"{label} ({path}) must be written outside blinded packets directory ({forbidden_dir})",
    )
    return verified


def _unblind_cases(
    sealed_cases: dict[str, dict[str, Any]],
    expected_packets_sha: str,
    expected_trials_sha: str,
    case_batch: Any,
    original_trials: Any,
) -> list[dict[str, Any]]:
    require(isinstance(case_batch, dict), "case verdicts must be a JSON object with packets_sha256 and verdicts")
    require(
        case_batch.get("packets_sha256") == expected_packets_sha,
        "case verdicts packets_sha256 does not match sealed key",
    )
    verdicts = case_batch.get("verdicts")
    require(isinstance(verdicts, list) and len(verdicts) > 0, "case verdicts.verdicts must be a non-empty JSON array")
    require(isinstance(original_trials, list) and len(original_trials) > 0, "trials must be a non-empty JSON array")
    require(
        canonical_sha256(original_trials) == expected_trials_sha,
        "trials canonical_sha256 does not match sealed key",
    )

    trials_by_id: dict[str, dict[str, Any]] = {}
    for idx, row in enumerate(original_trials, 1):
        require(isinstance(row, dict) and is_text(row.get("trial_id")), f"trials[{idx}] missing trial_id")
        tid = row["trial_id"]
        require(tid not in trials_by_id, f"duplicate trial_id {tid!r} in trials")
        trials_by_id[tid] = row

    verdict_by_case: dict[str, dict[str, Any]] = {}
    for idx, row in enumerate(verdicts, 1):
        require(isinstance(row, dict) and is_text(row.get("case_id")), f"case verdicts[{idx}] missing case_id")
        cid = row["case_id"]
        require(cid in sealed_cases, f"unknown case_id {cid!r} in case verdicts")
        require(cid not in verdict_by_case, f"duplicate case_id {cid!r} in case verdicts")
        verdict = row.get("verdict")
        require(verdict in VALID_CASE_VERDICTS, f"case verdicts[{idx}] invalid verdict {verdict!r}")
        verdict_by_case[cid] = row

    missing_cases = sorted(set(sealed_cases) - set(verdict_by_case))
    require(not missing_cases, f"missing case verdicts for {missing_cases}")

    merged: list[dict[str, Any]] = []
    for cid in sorted(sealed_cases):
        meta = sealed_cases[cid]
        tid = meta["trial_id"]
        require(tid in trials_by_id, f"sealed case {cid} references trial_id {tid!r} missing from trials")
        orig = trials_by_id[tid]
        require(orig.get("task_id") == meta["task_id"], f"trial {tid} task_id mismatch with sealed key")
        require(orig.get("arm") == meta["arm"], f"trial {tid} arm mismatch with sealed key")
        require(orig.get("replicate", 1) == meta["replicate"], f"trial {tid} replicate mismatch with sealed key")

        orig_status = orig.get("status")
        judge_verdict = verdict_by_case[cid]["verdict"]
        if orig_status == "harness_error":
            require(
                judge_verdict == "unknown",
                f"conflicting outcome on trial {tid}: judge verdict {judge_verdict!r} cannot override harness_error",
            )
            final_status = "harness_error"
        elif orig_status == "fail":
            final_status = "fail"
        else:
            final_status = judge_verdict

        out_row: dict[str, Any] = {
            "trial_id": tid,
            "task_id": meta["task_id"],
            "arm": meta["arm"],
            "replicate": meta["replicate"],
            "status": final_status,
        }
        for field in METADATA_FIELDS:
            if field in orig:
                out_row[field] = orig[field]
        if is_text(verdict_by_case[cid].get("evidence")):
            out_row["judge_evidence"] = verdict_by_case[cid]["evidence"]
        merged.append(out_row)

    merged.sort(key=lambda r: (r["arm"], r["task_id"], r["replicate"], r["trial_id"]))
    return merged


def _unblind_pairwise(
    sealed_pairs: dict[str, dict[str, Any]],
    expected_packets_sha: str,
    expected_pairwise_sha: str | None,
    pw_batch: Any,
) -> list[dict[str, Any]]:
    require(is_text(expected_pairwise_sha), "sealed key has no pairwise_sha256; cannot unblind pairwise verdicts")
    require(isinstance(sealed_pairs, dict) and len(sealed_pairs) > 0, "sealed key missing pairwise_presentations")
    require(
        isinstance(pw_batch, dict),
        "pairwise verdicts must be a JSON object with packets_sha256, pairwise_sha256, and verdicts",
    )
    require(
        pw_batch.get("packets_sha256") == expected_packets_sha,
        "pairwise verdicts packets_sha256 does not match sealed key",
    )
    require(
        pw_batch.get("pairwise_sha256") == expected_pairwise_sha,
        "pairwise verdicts pairwise_sha256 does not match sealed key",
    )
    verdicts = pw_batch.get("verdicts")
    require(isinstance(verdicts, list) and len(verdicts) > 0, "pairwise verdicts.verdicts must be a non-empty JSON array")

    seen_pres: set[str] = set()
    by_pair: dict[str, dict[str, str]] = {}
    for idx, row in enumerate(verdicts, 1):
        require(isinstance(row, dict) and is_text(row.get("presentation_id")), f"pairwise verdicts[{idx}] missing presentation_id")
        pid = row["presentation_id"]
        require(pid in sealed_pairs, f"unknown presentation_id {pid!r} in pairwise verdicts")
        require(pid not in seen_pres, f"duplicate presentation_id {pid!r} in pairwise verdicts")
        seen_pres.add(pid)
        winner = row.get("winner")
        require(winner in VALID_PAIRWISE_WINNERS, f"pairwise verdicts[{idx}] invalid winner {winner!r}")
        pmeta = sealed_pairs[pid]
        pair_id = pmeta["pair_id"]
        order = pmeta["order"]
        require(order in ("ab", "ba"), f"sealed presentation {pid} has invalid order {order!r}")
        pair_slot = by_pair.setdefault(pair_id, {})
        require(order not in pair_slot, f"duplicate order {order!r} for pair_id {pair_id!r}")
        pair_slot[order] = winner

    missing_pres = sorted(set(sealed_pairs) - seen_pres)
    require(not missing_pres, f"missing pairwise verdicts for {missing_pres}")

    assembled: list[dict[str, Any]] = []
    for pair_id in sorted(by_pair):
        slot = by_pair[pair_id]
        require("ab" in slot and "ba" in slot, f"pair {pair_id!r} missing ab or ba presentation verdict")
        assembled.append({"pair_id": pair_id, "ab_winner": slot["ab"], "ba_winner": slot["ba"]})
    return assembled


def unblind_verdicts(
    key_path: Path,
    packets_dir: Path,
    *,
    case_verdicts_path: Path | None = None,
    trials_path: Path | None = None,
    cases_out: Path | None = None,
    pairwise_verdicts_path: Path | None = None,
    pairwise_out: Path | None = None,
) -> dict[str, Any]:
    """Verify packet digests against sealed key v2 and unblind case and pairwise verdicts atomically."""
    want_cases = any(p is not None for p in (case_verdicts_path, trials_path, cases_out))
    want_pairwise = any(p is not None for p in (pairwise_verdicts_path, pairwise_out))
    require(want_cases or want_pairwise, "specify case unblind flags, pairwise unblind flags, or both")
    if want_cases:
        require(
            case_verdicts_path is not None and trials_path is not None and cases_out is not None,
            "case unblinding requires --case-verdicts, --trials, and --cases-out",
        )
    if want_pairwise:
        require(
            pairwise_verdicts_path is not None and pairwise_out is not None,
            "pairwise unblinding requires --pairwise-verdicts and --pairwise-out",
        )

    require(packets_dir.is_dir() and not packets_dir.is_symlink(), f"{packets_dir}: invalid packets directory")
    key_data = load_json_regular(key_path)
    require(isinstance(key_data, dict) and key_data.get("schema_version") == 2, "sealed key must be schema_version 2")
    expected_packets_sha = key_data.get("packets_sha256")
    require(is_text(expected_packets_sha), "sealed key missing packets_sha256")
    expected_pairwise_sha = key_data.get("pairwise_sha256")
    sealed_cases = key_data.get("cases")
    require(isinstance(sealed_cases, dict) and len(sealed_cases) > 0, "sealed key missing cases")

    packets_data = load_json_regular(packets_dir / "packets.json")
    actual_packets_sha = canonical_sha256(packets_data)
    require(actual_packets_sha == expected_packets_sha, "packets.json canonical_sha256 mismatch with sealed key")

    if expected_pairwise_sha is not None:
        pw_packets_data = load_json_regular(packets_dir / "pairwise-packets.json")
        actual_pw_sha = canonical_sha256(pw_packets_data)
        require(actual_pw_sha == expected_pairwise_sha, "pairwise-packets.json canonical_sha256 mismatch with sealed key")

    merged_cases: list[dict[str, Any]] | None = None
    assembled_pairs: list[dict[str, Any]] | None = None
    verified_cases_out: Path | None = None
    verified_pairwise_out: Path | None = None
    if want_cases and case_verdicts_path and trials_path and cases_out:
        expected_trials_sha = key_data.get("trials_sha256")
        require(is_text(expected_trials_sha), "sealed key missing trials_sha256")
        verified_cases_out = _check_outside_dir(cases_out, packets_dir, "--cases-out")
        require(not verified_cases_out.exists(), f"{verified_cases_out}: refusing to overwrite existing file")
        merged_cases = _unblind_cases(
            sealed_cases,
            expected_packets_sha,
            expected_trials_sha,
            load_json_regular(case_verdicts_path),
            load_json_regular(trials_path),
        )
    if want_pairwise and pairwise_verdicts_path and pairwise_out:
        verified_pairwise_out = _check_outside_dir(pairwise_out, packets_dir, "--pairwise-out")
        require(not verified_pairwise_out.exists(), f"{verified_pairwise_out}: refusing to overwrite existing file")
        assembled_pairs = _unblind_pairwise(
            key_data.get("pairwise_presentations", {}),
            expected_packets_sha,
            expected_pairwise_sha,
            load_json_regular(pairwise_verdicts_path),
        )
    if verified_cases_out is not None and verified_pairwise_out is not None:
        require(
            verified_cases_out != verified_pairwise_out,
            "--cases-out and --pairwise-out must be distinct paths",
        )

    written_cases: Path | None = None
    try:
        if merged_cases is not None and verified_cases_out is not None:
            written_cases = write_json_regular(verified_cases_out, merged_cases, exclusive=True)
        if assembled_pairs is not None and verified_pairwise_out is not None:
            write_json_regular(verified_pairwise_out, assembled_pairs, exclusive=True)
    except Exception:
        if written_cases is not None:
            written_cases.unlink(missing_ok=True)
        raise

    return {
        "packets_sha256": expected_packets_sha,
        "pairwise_sha256": expected_pairwise_sha,
        "unblinded_case_count": len(merged_cases) if merged_cases is not None else 0,
        "unblinded_pair_count": len(assembled_pairs) if assembled_pairs is not None else 0,
        "cases_out": str(verified_cases_out) if verified_cases_out is not None else None,
        "pairwise_out": str(verified_pairwise_out) if verified_pairwise_out is not None else None,
    }
