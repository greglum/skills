"""Validation rules and normalization helpers for wave_state.py."""

from __future__ import annotations

from typing import Any

ALLOWED_AXES = ("cleanup", "simplification", "optimization", "enhancement")
ALLOWED_DOOR_TYPES = ("tier0", "tier1", "tier2_authorized")
DELEGATION_MODES = ("delegated", "sequential")
ADVISOR_TIERS_DELEGATED = ("flagship", "apex")
ADVISOR_TIERS_SEQUENTIAL = ("flagship", "apex", "host-sequential")
ALLOWED_ADVISOR_EFFORTS = ("medium", "high", "xhigh")
VALID_VERDICTS = (
    "CONTINUE",
    "CONVERGED",
    "CONVERGED_WITH_PENDING_DECISIONS",
    "CONVERGED_SEQUENTIAL_UNVERIFIED",
    "STALLED",
    "BUDGET_REACHED",
    "BLOCKED",
)


def require_non_empty_str(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value.strip()


def require_bool(value: Any, field: str) -> bool:
    if not isinstance(value, bool):
        raise ValueError(f"{field} must be a boolean")
    return value


def require_int(value: Any, field: str, minimum: int | None = None) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"{field} must be an integer")
    if minimum is not None and value < minimum:
        raise ValueError(f"{field} must be >= {minimum}")
    return value


def validate_str_records(
    raw: Any, field: str, required_keys: tuple[str, ...], *, check_wave: bool = False
) -> list[dict[str, str]]:
    if not isinstance(raw, list):
        raise ValueError(f"{field} must be a list")
    out: list[dict[str, str]] = []
    for idx, item in enumerate(raw):
        if not isinstance(item, dict):
            raise ValueError(f"{field}[{idx}] must be an object")
        if check_wave:
            require_int(item.get("wave"), f"{field}[{idx}].wave", minimum=1)
        out.append({k: require_non_empty_str(item.get(k), f"{field}[{idx}].{k}") for k in required_keys})
    return out


def parse_axes(raw_axes: str) -> list[str]:
    parts = [part.strip().lower() for part in raw_axes.split(",") if part.strip()]
    if not parts:
        raise ValueError("--axes must contain at least one valid axis")
    seen: list[str] = []
    for axis in parts:
        if axis not in ALLOWED_AXES:
            raise ValueError(f"unknown axis {axis!r}; expected subset of {ALLOWED_AXES}")
        if axis not in seen:
            seen.append(axis)
    return seen


def validate_state(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise ValueError("state must be a JSON object with schema_version == 1")
    for key in ("scope", "base_rev"):
        require_non_empty_str(data.get(key), f"state.{key}")
    if require_non_empty_str(data.get("delegation_mode"), "state.delegation_mode") not in DELEGATION_MODES:
        raise ValueError(f"state.delegation_mode must be one of {DELEGATION_MODES}")
    if require_non_empty_str(data.get("verdict"), "state.verdict") not in VALID_VERDICTS:
        raise ValueError(f"state.verdict must be one of {VALID_VERDICTS}")
    require_int(data.get("required_clean_waves"), "state.required_clean_waves", minimum=1)
    if data.get("max_waves") is not None:
        require_int(data.get("max_waves"), "state.max_waves", minimum=1)
    axes = data.get("axes")
    if not isinstance(axes, list) or not axes or not all(isinstance(a, str) and a in ALLOWED_AXES for a in axes):
        raise ValueError("state.axes must be a non-empty list of valid axes")
    for k in ("clean_streak", "stall_streak"):
        require_int(data.get(k), f"state.{k}", minimum=0)
    lenses = data.get("clean_streak_lenses")
    if not isinstance(lenses, list) or not all(isinstance(x, str) and x.strip() for x in lenses):
        raise ValueError("state.clean_streak_lenses must be a list of non-empty strings")
    if data.get("last_clean_lens") is not None:
        require_non_empty_str(data.get("last_clean_lens"), "state.last_clean_lens")
    rejected = data.get("rejected_ids")
    if not isinstance(rejected, dict) or not all(
        isinstance(k, str) and k.strip() and isinstance(v, str) and v.strip() for k, v in rejected.items()
    ):
        raise ValueError("state.rejected_ids must map non-empty IDs to non-empty reasons")
    validate_str_records(data.get("implemented_items"), "state.implemented_items", ("id", "axis", "summary", "door_type"), check_wave=True)
    validate_str_records(data.get("pending_tier2"), "state.pending_tier2", ("id", "summary"), check_wave=True)
    waves = data.get("waves")
    if not isinstance(waves, list):
        raise ValueError("state.waves must be a list")
    for idx, w in enumerate(waves):
        if not isinstance(w, dict):
            raise ValueError(f"state.waves[{idx}] must be an object")
        require_int(w.get("wave"), f"state.waves[{idx}].wave", minimum=1)
        for k in ("base_rev", "end_rev", "audit_lens", "verdict_after"):
            require_non_empty_str(w.get(k), f"state.waves[{idx}].{k}")
        for bk in ("is_clean", "advisor_attests_clean", "gates_passed", "blind_review_passed", "self_review_disclosed"):
            require_bool(w.get(bk), f"state.waves[{idx}].{bk}")
        for lk in ("items_implemented", "items_reverted", "open_material_items"):
            if not isinstance(w.get(lk), list):
                raise ValueError(f"state.waves[{idx}].{lk} must be a list")
    return data


def _validate_implemented_items(raw_impl: Any, state: dict[str, Any]) -> list[dict[str, Any]]:
    if not isinstance(raw_impl, list):
        raise ValueError("items_implemented must be a list")
    allowed_axes = set(state["axes"])
    prior_ids = {item["id"] for item in state["implemented_items"]}
    pending_tier2_ids = {item["id"] for item in state["pending_tier2"]}
    seen_ids: set[str] = set()
    norm_impl: list[dict[str, Any]] = []
    for idx, item in enumerate(raw_impl):
        if not isinstance(item, dict):
            raise ValueError(f"items_implemented[{idx}] must be an object")
        item_id = require_non_empty_str(item.get("id"), f"items_implemented[{idx}].id")
        if item_id in seen_ids:
            raise ValueError(f"duplicate item id in items_implemented: {item_id!r}")
        if item_id in prior_ids:
            raise ValueError(f"item id {item_id!r} was already implemented in an earlier wave")
        seen_ids.add(item_id)
        axis = require_non_empty_str(item.get("axis"), f"items_implemented[{idx}].axis").lower()
        if axis not in allowed_axes:
            raise ValueError(f"items_implemented[{idx}].axis {axis!r} not in allowed axes {sorted(allowed_axes)}")
        summary = require_non_empty_str(item.get("summary"), f"items_implemented[{idx}].summary")
        door_type = require_non_empty_str(item.get("door_type"), f"items_implemented[{idx}].door_type").lower()
        if door_type not in ALLOWED_DOOR_TYPES:
            raise ValueError(f"items_implemented[{idx}].door_type {door_type!r} must be one of {ALLOWED_DOOR_TYPES}")
        if item_id in pending_tier2_ids and door_type != "tier2_authorized":
            raise ValueError(f"item {item_id!r} is parked in pending_tier2 and requires door_type == 'tier2_authorized'")
        entry: dict[str, Any] = {"id": item_id, "axis": axis, "summary": summary, "door_type": door_type}
        if item_id in state["rejected_ids"]:
            reopened = item.get("reopened_reason")
            if not isinstance(reopened, str) or not reopened.strip():
                raise ValueError(f"item {item_id!r} was previously rejected and requires non-empty reopened_reason")
            entry["reopened_reason"] = reopened.strip()
        norm_impl.append(entry)
    return norm_impl


def _validate_advisor(advisor: Any, delegation_mode: str) -> dict[str, Any]:
    if not isinstance(advisor, dict):
        raise ValueError("advisor must be an object")
    tier = require_non_empty_str(advisor.get("capability_tier"), "advisor.capability_tier").lower()
    allowed_tiers = ADVISOR_TIERS_DELEGATED if delegation_mode == "delegated" else ADVISOR_TIERS_SEQUENTIAL
    if tier not in allowed_tiers:
        raise ValueError(f"advisor.capability_tier {tier!r} must be one of {allowed_tiers} in {delegation_mode} mode")
    effort = require_non_empty_str(advisor.get("effort"), "advisor.effort").lower()
    if effort not in ALLOWED_ADVISOR_EFFORTS:
        raise ValueError(f"advisor.effort {effort!r} must be one of {ALLOWED_ADVISOR_EFFORTS}")
    norm: dict[str, Any] = {"fresh": require_bool(advisor.get("fresh"), "advisor.fresh"), "capability_tier": tier, "effort": effort}
    for opt_key in ("requested_model", "executed_model"):
        if opt_key in advisor and advisor[opt_key] is not None:
            norm[opt_key] = require_non_empty_str(advisor[opt_key], f"advisor.{opt_key}")
    return norm


def validate_wave_payload(payload: Any, state: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise ValueError("wave input must be a JSON object")
    expected_wave = len(state["waves"]) + 1
    wave_num = require_int(payload.get("wave"), "wave")
    if wave_num != expected_wave:
        raise ValueError(f"wave must be {expected_wave}, got {wave_num}")
    expected_base = state["base_rev"] if expected_wave == 1 else state["waves"][-1]["end_rev"]
    base_rev = require_non_empty_str(payload.get("base_rev"), "base_rev")
    if base_rev != expected_base:
        raise ValueError(f"wave {wave_num} base_rev {base_rev!r} must match prior revision {expected_base!r}")
    end_rev = require_non_empty_str(payload.get("end_rev"), "end_rev")
    audit_lens = require_non_empty_str(payload.get("audit_lens"), "audit_lens").lower()
    norm_advisor = _validate_advisor(payload.get("advisor"), state["delegation_mode"])

    attests_clean = require_bool(payload.get("advisor_attests_clean"), "advisor_attests_clean")
    gates_passed = require_bool(payload.get("gates_passed"), "gates_passed")
    blind_review_passed = require_bool(payload.get("blind_review_passed"), "blind_review_passed")
    self_review_disclosed = require_bool(payload["self_review_disclosed"], "self_review_disclosed") if "self_review_disclosed" in payload else False

    norm_impl = _validate_implemented_items(payload.get("items_implemented"), state)
    raw_reverted = payload.get("items_reverted")
    if not isinstance(raw_reverted, list):
        raise ValueError("items_reverted must be a list")
    norm_reverted = [
        require_non_empty_str(item if isinstance(item, str) else item.get("id") if isinstance(item, dict) else None, f"items_reverted[{idx}]")
        for idx, item in enumerate(raw_reverted)
    ]
    norm_open = validate_str_records(payload.get("open_material_items", []), "open_material_items", ("id", "summary"))
    norm_rejected = validate_str_records(payload.get("items_rejected"), "items_rejected", ("id", "reason"))
    norm_tier2 = validate_str_records(payload.get("pending_tier2"), "pending_tier2", ("id", "summary"))

    overlap = {i["id"] for i in norm_impl} & {i["id"] for i in norm_tier2}
    if overlap:
        raise ValueError(f"same wave cannot list item(s) in both items_implemented and pending_tier2: {sorted(overlap)}")
    already_impl_tier2 = {i["id"] for i in norm_tier2} & {item["id"] for item in state["implemented_items"]}
    if already_impl_tier2:
        raise ValueError(f"pending_tier2 cannot reference already-implemented item(s): {sorted(already_impl_tier2)}")

    council_runs = payload.get("council_runs", [])
    if not isinstance(council_runs, list):
        raise ValueError("council_runs must be a list")
    raw_blocker = payload.get("hard_blocker")
    if raw_blocker is not None and not isinstance(raw_blocker, str):
        raise ValueError("hard_blocker must be a string or null")
    hard_blocker = raw_blocker.strip() or None if isinstance(raw_blocker, str) else None
    if attests_clean and (norm_impl or norm_reverted or norm_open or hard_blocker is not None):
        raise ValueError("advisor_attests_clean == true contradicts non-empty implemented, reverted, open_material_items, or hard_blocker")

    return {
        "wave": wave_num, "base_rev": base_rev, "end_rev": end_rev, "audit_lens": audit_lens, "advisor": norm_advisor,
        "advisor_attests_clean": attests_clean, "gates_passed": gates_passed, "blind_review_passed": blind_review_passed,
        "self_review_disclosed": self_review_disclosed, "items_implemented": norm_impl, "items_reverted": norm_reverted,
        "open_material_items": norm_open, "items_rejected": norm_rejected, "pending_tier2": norm_tier2,
        "council_runs": council_runs, "hard_blocker": hard_blocker,
    }
