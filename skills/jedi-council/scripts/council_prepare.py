"""Stage 1 proposal validation, anonymization, and position-bias rotation for jedi-council."""

from __future__ import annotations

import hashlib
import json
import random
import string
from typing import Any

from council_actions import canonical_action_signature, validate_actions
from council_io import CouncilInputError, normalize_provider_family, require_non_empty_str

VALID_DOORS = frozenset({"two_way", "one_way", "mixed"})
VALID_RISKS = frozenset({"low", "medium", "high", "fatal"})
VALID_CONFIDENCE = frozenset({"low", "medium", "high"})
VALID_SCHEMA_VERSIONS = frozenset({1, 2})
MIN_PANEL_SIZE = 3


def _label_for_index(idx: int) -> str:
    return f"Proposal {string.ascii_uppercase[idx]}" if idx < 26 else f"Proposal {idx + 1}"


def _derive_seed(proposals: list[dict[str, Any]], explicit_seed: int | None) -> int:
    if explicit_seed is not None:
        return explicit_seed
    canonical = json.dumps(proposals, sort_keys=True, ensure_ascii=True, allow_nan=False).encode("utf-8")
    return int.from_bytes(hashlib.sha256(canonical).digest()[:8], "big")


def _validate_str_list(item: dict[str, Any], key: str, ctx: str) -> list[str]:
    raw = item.get(key, [])
    if not isinstance(raw, list) or not all(isinstance(v, str) for v in raw):
        raise CouncilInputError(f"{ctx}: '{key}' must be a list of strings")
    return [v.strip() for v in raw if v.strip()]


def prepare_stage2(payload: Any, seed: int | None = None) -> dict[str, Any]:
    """Validate Stage 1 proposals, strip identities, and build position-rotated reviewer packets."""
    if isinstance(payload, dict):
        question = str(payload.get("question", "")).strip()
        raw_proposals = payload.get("proposals")
        raw_version = payload.get("schema_version", 1)
    elif isinstance(payload, list):
        question, raw_proposals, raw_version = "", payload, 1
    else:
        raise CouncilInputError("Stage 1 input must be a JSON array or an object containing 'proposals'")

    if isinstance(raw_version, bool) or not isinstance(raw_version, int) or raw_version not in VALID_SCHEMA_VERSIONS:
        raise CouncilInputError(f"Unsupported schema_version: {raw_version!r}")
    schema_version = raw_version

    if not isinstance(raw_proposals, list) or len(raw_proposals) < MIN_PANEL_SIZE:
        raise CouncilInputError(f"Stage 1 requires at least {MIN_PANEL_SIZE} proposals")

    cleaned: list[dict[str, Any]] = []
    seen_advisors: set[str] = set()
    families: set[str] = set()
    for idx, item in enumerate(raw_proposals):
        ctx = f"proposals[{idx}]"
        if not isinstance(item, dict):
            raise CouncilInputError(f"{ctx} must be a JSON object")
        advisor_id = require_non_empty_str(item, "advisor_id", ctx)
        if advisor_id in seen_advisors:
            raise CouncilInputError(f"Duplicate advisor_id: {advisor_id}")
        seen_advisors.add(advisor_id)
        provider = require_non_empty_str(item, "provider", ctx)
        family = normalize_provider_family(provider)
        model = require_non_empty_str(item, "model", ctx)
        option_id = require_non_empty_str(item, "option_id", ctx).lower()
        summary = require_non_empty_str(item, "summary", ctx)
        door_type = require_non_empty_str(item, "door_type", ctx).lower()
        if door_type not in VALID_DOORS:
            raise CouncilInputError(f"{ctx}: invalid door_type '{door_type}'")
        actions = validate_actions(item.get("actions"), door_type, ctx, required=(schema_version == 2))
        action_ids = {act["id"] for act in actions}
        confidence = str(item.get("confidence", "medium")).strip().lower()
        if confidence not in VALID_CONFIDENCE:
            raise CouncilInputError(f"{ctx}: invalid confidence '{confidence}'")
        raw_risks = item.get("risks", [])
        if not isinstance(raw_risks, list):
            raise CouncilInputError(f"{ctx}: 'risks' must be a list")
        risks: list[dict[str, str]] = []
        for r_idx, risk in enumerate(raw_risks):
            r_ctx = f"{ctx}.risks[{r_idx}]"
            if not isinstance(risk, dict):
                raise CouncilInputError(f"{r_ctx} must be an object")
            sev = require_non_empty_str(risk, "severity", r_ctx).lower()
            if sev not in VALID_RISKS:
                raise CouncilInputError(f"{r_ctx}: invalid severity '{sev}'")
            risk_entry: dict[str, str] = {"severity": sev, "detail": require_non_empty_str(risk, "detail", r_ctx)}
            if "action_id" in risk and risk["action_id"] is not None:
                aid = require_non_empty_str(risk, "action_id", r_ctx)
                if action_ids and aid not in action_ids:
                    raise CouncilInputError(f"{r_ctx}: unknown action_id '{aid}'")
                risk_entry["action_id"] = aid
            risks.append(risk_entry)
        families.add(family)
        cleaned.append({
            "advisor_id": advisor_id,
            "provider": provider,
            "family": family,
            "model": model,
            "option_id": option_id,
            "summary": summary,
            "steps": _validate_str_list(item, "steps", ctx),
            "actions": actions,
            "evidence": _validate_str_list(item, "evidence", ctx),
            "risks": risks,
            "door_type": door_type,
            "confidence": confidence,
            "flip_condition": str(item.get("flip_condition", "")).strip(),
        })

    used_seed = _derive_seed(cleaned, seed)
    order = list(range(len(cleaned)))
    random.Random(used_seed).shuffle(order)

    anonymized: list[dict[str, Any]] = []
    key_map: dict[str, dict[str, Any]] = {}
    one_way_flags: list[dict[str, str]] = []
    fatal_risks: list[dict[str, str]] = []

    for label_idx, orig_idx in enumerate(order):
        prop = cleaned[orig_idx]
        label = _label_for_index(label_idx)
        key_map[label] = {
            "advisor_id": prop["advisor_id"],
            "provider": prop["provider"],
            "family": prop["family"],
            "model": prop["model"],
            "option_id": prop["option_id"],
            "door_type": prop["door_type"],
            "actions": prop["actions"],
        }
        if prop["actions"]:
            for act in prop["actions"]:
                if act["door_type"] == "one_way":
                    one_way_flags.append({
                        "label": label,
                        "option_id": prop["option_id"],
                        "advisor_id": prop["advisor_id"],
                        "action_id": act["id"],
                        "operation": act["operation"],
                        "target": act["target"],
                    })
        elif prop["door_type"] in {"one_way", "mixed"}:
            one_way_flags.append({"label": label, "option_id": prop["option_id"], "advisor_id": prop["advisor_id"]})
        for risk in prop["risks"]:
            if risk["severity"] == "fatal":
                entry = {"label": label, "option_id": prop["option_id"], "detail": risk["detail"]}
                if "action_id" in risk:
                    entry["action_id"] = risk["action_id"]
                fatal_risks.append(entry)
        anonymized.append({
            k: prop[k]
            for k in ("option_id", "summary", "steps", "actions", "evidence", "risks", "door_type", "confidence", "flip_condition")
        } | {"label": label})

    n_props = len(anonymized)
    reviewer_packets = {
        prop["advisor_id"]: anonymized[rev_idx % n_props:] + anonymized[:rev_idx % n_props]
        for rev_idx, prop in enumerate(cleaned)
    }

    if len(families) >= 3:
        heterogeneity = "full_cross_family"
    elif len(families) == 2:
        heterogeneity = "partial_cross_family"
    else:
        heterogeneity = "degraded_single_family"

    distinct_options = {p["option_id"] for p in cleaned}
    action_sigs = {canonical_action_signature(p["actions"]) for p in cleaned}
    fast_path_eligible = (
        len(distinct_options) == 1
        and len(action_sigs) == 1
        and len(families) >= 2
        and len(one_way_flags) == 0
        and len(fatal_risks) == 0
    )

    return {
        "ok": True,
        "schema_version": schema_version,
        "question": question,
        "seed": used_seed,
        "panel_size": len(cleaned),
        "distinct_families": sorted(families),
        "heterogeneity": heterogeneity,
        "fast_path_eligible": fast_path_eligible,
        "one_way_flags": one_way_flags,
        "fatal_risks": fatal_risks,
        "key_map": key_map,
        "anonymized_proposals": anonymized,
        "reviewer_packets": reviewer_packets,
    }
