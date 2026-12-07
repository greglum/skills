"""Opaque trial blinding and randomized A/B pairwise packet generation for agent-evals."""

from __future__ import annotations

import os
import random
import shutil
import tempfile
from pathlib import Path
from typing import Any

from eval_io import canonical_sha256, is_text, require, verify_no_symlink_ancestors, write_json_regular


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
    verify_no_symlink_ancestors(out_dir)
    verify_no_symlink_ancestors(key_out)
    require(not out_dir.exists(), f"{out_dir}: blinded output directory must not already exist")
    resolved_out = out_dir.resolve()
    resolved_key = key_out.resolve()
    require(not resolved_key.is_relative_to(resolved_out), "sealed key must be written outside blinded output directory")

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
                pres_entries.append((
                    {"pair_id": pid, "task_id": task_id, "first_case_id": first_id, "second_case_id": second_id},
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
        "packets_sha256": canonical_sha256(packets),
        "pairwise_sha256": canonical_sha256(pairwise_packets) if pairwise_arms is not None else None,
        "cases": sealed_cases,
        "pairwise_presentations": sealed_pairs,
    }

    out_dir.parent.mkdir(parents=True, exist_ok=True)
    verify_no_symlink_ancestors(out_dir)
    stage_dir = Path(tempfile.mkdtemp(prefix=".blind-stage-", dir=str(out_dir.parent)))
    try:
        os.chmod(stage_dir, 0o700)
        write_json_regular(stage_dir / "packets.json", packets, exclusive=True)
        if pairwise_arms is not None:
            write_json_regular(stage_dir / "pairwise-packets.json", pairwise_packets, exclusive=True)
        write_json_regular(key_out, key_payload, mode=0o600, exclusive=True)
        os.replace(stage_dir, out_dir)
        stage_dir = None
    finally:
        if stage_dir is not None and stage_dir.exists():
            shutil.rmtree(stage_dir, ignore_errors=True)

    return {
        "packet_count": len(packets),
        "pairwise_packet_count": len(pairwise_packets),
        "packets_path": str(out_dir / "packets.json"),
        "sealed_key_path": str(key_out),
        "packets_sha256": key_payload["packets_sha256"],
    }
