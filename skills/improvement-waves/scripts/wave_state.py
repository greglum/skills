#!/usr/bin/env python3
"""Deterministic wave state tracker and convergence gate for improvement-waves.

Zero external dependencies and zero network calls.
Exit 0: success, 1: validation or contract error, 2: missing or unreadable input.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import errno
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
from typing import Any

if sys.version_info < (3, 10):
    sys.exit(f"Python 3.10 or later is required; this python3 is {sys.version.split()[0]}.")

MAX_JSON_BYTES = 1024 * 1024
ALLOWED_AXES = ("cleanup", "simplification", "optimization", "enhancement")
ALLOWED_DOOR_TYPES = ("tier0", "tier1", "tier2_authorized")
DELEGATION_MODES = ("delegated", "sequential")
ADVISOR_TIERS_DELEGATED = ("flagship", "apex")
ADVISOR_TIERS_SEQUENTIAL = ("flagship", "apex", "host-sequential")
ALLOWED_ADVISOR_EFFORTS = ("medium", "high", "xhigh")
VALID_VERDICTS = (
    "CONTINUE", "CONVERGED", "CONVERGED_WITH_PENDING_DECISIONS",
    "CONVERGED_SEQUENTIAL_UNVERIFIED", "STALLED", "BUDGET_REACHED", "BLOCKED",
)
_OPEN_FLAGS = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)


class InputReadError(Exception):
    """Raised when a required file does not exist or cannot be read."""


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key, val in pairs:
        if key in out:
            raise ValueError(f"duplicate JSON key: {key!r}")
        out[key] = val
    return out


def _reject_json_constant(token: str) -> Any:
    raise ValueError(f"nonstandard JSON constant not allowed: {token}")


def _ensure_regular_destination(path: Path) -> None:
    if os.path.lexists(path):
        st = os.lstat(path)
        if stat.S_ISLNK(st.st_mode):
            raise ValueError(f"refusing symlink state path: {path}")
        if not stat.S_ISREG(st.st_mode):
            raise ValueError(f"expected regular file at state path: {path}")


def _read_json_file(path: Path) -> Any:
    if path.is_symlink():
        raise ValueError(f"refusing symlink JSON path: {path}")
    try:
        fd = os.open(path, _OPEN_FLAGS)
    except FileNotFoundError as exc:
        raise InputReadError(f"missing JSON file: {path}") from exc
    except OSError as exc:
        if exc.errno == errno.ELOOP:
            raise ValueError(f"refusing symlink JSON path: {path}") from exc
        if exc.errno in (errno.EISDIR, errno.ENXIO):
            raise ValueError(f"expected regular JSON file: {path}") from exc
        raise InputReadError(f"cannot read JSON file {path}: {exc}") from exc
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise ValueError(f"expected regular JSON file: {path}")
        if st.st_size > MAX_JSON_BYTES:
            raise ValueError(f"JSON file exceeds {MAX_JSON_BYTES} bytes: {path}")
        with os.fdopen(fd, "rb") as handle:
            fd = -1
            raw = handle.read(MAX_JSON_BYTES + 1)
    finally:
        if fd >= 0:
            os.close(fd)
    if len(raw) > MAX_JSON_BYTES:
        raise ValueError(f"JSON file exceeds {MAX_JSON_BYTES} bytes: {path}")
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object, parse_constant=_reject_json_constant)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"invalid JSON in {path}: {exc}") from exc


def _atomic_write_json(path: Path, data: dict[str, Any]) -> None:
    _ensure_regular_destination(path)
    raw = (json.dumps(data, indent=2, allow_nan=False) + "\n").encode("utf-8")
    if len(raw) > MAX_JSON_BYTES:
        raise ValueError(f"serialized state exceeds {MAX_JSON_BYTES} bytes limit")
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(raw)
        os.replace(tmp_name, path)
    finally:
        if os.path.lexists(tmp_name):
            Path(tmp_name).unlink(missing_ok=True)


def _require_non_empty_str(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value.strip()


def _require_bool(value: Any, field: str) -> bool:
    if not isinstance(value, bool):
        raise ValueError(f"{field} must be a boolean")
    return value


def _require_int(value: Any, field: str, minimum: int | None = None) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"{field} must be an integer")
    if minimum is not None and value < minimum:
        raise ValueError(f"{field} must be >= {minimum}")
    return value


def _validate_str_records(
    raw: Any, field: str, required_keys: tuple[str, ...], *, check_wave: bool = False
) -> list[dict[str, str]]:
    if not isinstance(raw, list):
        raise ValueError(f"{field} must be a list")
    out: list[dict[str, str]] = []
    for idx, item in enumerate(raw):
        if not isinstance(item, dict):
            raise ValueError(f"{field}[{idx}] must be an object")
        if check_wave:
            _require_int(item.get("wave"), f"{field}[{idx}].wave", minimum=1)
        out.append({k: _require_non_empty_str(item.get(k), f"{field}[{idx}].{k}") for k in required_keys})
    return out


def _parse_axes(raw_axes: str) -> list[str]:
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


def _validate_state(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise ValueError("state must be a JSON object with schema_version == 1")
    for key in ("scope", "base_rev"):
        _require_non_empty_str(data.get(key), f"state.{key}")
    if _require_non_empty_str(data.get("delegation_mode"), "state.delegation_mode") not in DELEGATION_MODES:
        raise ValueError(f"state.delegation_mode must be one of {DELEGATION_MODES}")
    if _require_non_empty_str(data.get("verdict"), "state.verdict") not in VALID_VERDICTS:
        raise ValueError(f"state.verdict must be one of {VALID_VERDICTS}")
    _require_int(data.get("required_clean_waves"), "state.required_clean_waves", minimum=1)
    if data.get("max_waves") is not None:
        _require_int(data.get("max_waves"), "state.max_waves", minimum=1)
    axes = data.get("axes")
    if not isinstance(axes, list) or not axes or not all(isinstance(a, str) and a in ALLOWED_AXES for a in axes):
        raise ValueError("state.axes must be a non-empty list of valid axes")
    for k in ("clean_streak", "stall_streak"):
        _require_int(data.get(k), f"state.{k}", minimum=0)
    lenses = data.get("clean_streak_lenses")
    if not isinstance(lenses, list) or not all(isinstance(x, str) and x.strip() for x in lenses):
        raise ValueError("state.clean_streak_lenses must be a list of non-empty strings")
    if data.get("last_clean_lens") is not None:
        _require_non_empty_str(data.get("last_clean_lens"), "state.last_clean_lens")
    rejected = data.get("rejected_ids")
    if not isinstance(rejected, dict) or not all(
        isinstance(k, str) and k.strip() and isinstance(v, str) and v.strip() for k, v in rejected.items()
    ):
        raise ValueError("state.rejected_ids must map non-empty IDs to non-empty reasons")
    _validate_str_records(data.get("implemented_items"), "state.implemented_items", ("id", "axis", "summary", "door_type"), check_wave=True)
    _validate_str_records(data.get("pending_tier2"), "state.pending_tier2", ("id", "summary"), check_wave=True)
    waves = data.get("waves")
    if not isinstance(waves, list):
        raise ValueError("state.waves must be a list")
    for idx, w in enumerate(waves):
        if not isinstance(w, dict):
            raise ValueError(f"state.waves[{idx}] must be an object")
        _require_int(w.get("wave"), f"state.waves[{idx}].wave", minimum=1)
        for k in ("base_rev", "end_rev", "audit_lens", "verdict_after"):
            _require_non_empty_str(w.get(k), f"state.waves[{idx}].{k}")
        for bk in ("is_clean", "advisor_attests_clean", "gates_passed", "blind_review_passed", "self_review_disclosed"):
            _require_bool(w.get(bk), f"state.waves[{idx}].{bk}")
        for lk in ("items_implemented", "items_reverted", "open_material_items"):
            if not isinstance(w.get(lk), list):
                raise ValueError(f"state.waves[{idx}].{lk} must be a list")
    return data


def _validate_implemented_items(raw_impl: Any, state: dict[str, Any]) -> list[dict[str, Any]]:
    if not isinstance(raw_impl, list):
        raise ValueError("items_implemented must be a list")
    allowed_axes = set(state["axes"])
    prior_ids = {item["id"] for item in state["implemented_items"]}
    seen_ids: set[str] = set()
    norm_impl: list[dict[str, Any]] = []
    for idx, item in enumerate(raw_impl):
        if not isinstance(item, dict):
            raise ValueError(f"items_implemented[{idx}] must be an object")
        item_id = _require_non_empty_str(item.get("id"), f"items_implemented[{idx}].id")
        if item_id in seen_ids:
            raise ValueError(f"duplicate item id in items_implemented: {item_id!r}")
        if item_id in prior_ids:
            raise ValueError(f"item id {item_id!r} was already implemented in an earlier wave")
        seen_ids.add(item_id)
        axis = _require_non_empty_str(item.get("axis"), f"items_implemented[{idx}].axis").lower()
        if axis not in allowed_axes:
            raise ValueError(f"items_implemented[{idx}].axis {axis!r} not in allowed axes {sorted(allowed_axes)}")
        summary = _require_non_empty_str(item.get("summary"), f"items_implemented[{idx}].summary")
        door_type = _require_non_empty_str(item.get("door_type"), f"items_implemented[{idx}].door_type").lower()
        if door_type not in ALLOWED_DOOR_TYPES:
            raise ValueError(f"items_implemented[{idx}].door_type {door_type!r} must be one of {ALLOWED_DOOR_TYPES}")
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
    tier = _require_non_empty_str(advisor.get("capability_tier"), "advisor.capability_tier").lower()
    allowed_tiers = ADVISOR_TIERS_DELEGATED if delegation_mode == "delegated" else ADVISOR_TIERS_SEQUENTIAL
    if tier not in allowed_tiers:
        raise ValueError(f"advisor.capability_tier {tier!r} must be one of {allowed_tiers} in {delegation_mode} mode")
    effort = _require_non_empty_str(advisor.get("effort"), "advisor.effort").lower()
    if effort not in ALLOWED_ADVISOR_EFFORTS:
        raise ValueError(f"advisor.effort {effort!r} must be one of {ALLOWED_ADVISOR_EFFORTS}")
    norm: dict[str, Any] = {"fresh": _require_bool(advisor.get("fresh"), "advisor.fresh"), "capability_tier": tier, "effort": effort}
    for opt_key in ("requested_model", "executed_model"):
        if opt_key in advisor and advisor[opt_key] is not None:
            norm[opt_key] = _require_non_empty_str(advisor[opt_key], f"advisor.{opt_key}")
    return norm


def _validate_wave_payload(payload: Any, state: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise ValueError("wave input must be a JSON object")
    expected_wave = len(state["waves"]) + 1
    wave_num = _require_int(payload.get("wave"), "wave")
    if wave_num != expected_wave:
        raise ValueError(f"wave must be {expected_wave}, got {wave_num}")
    expected_base = state["base_rev"] if expected_wave == 1 else state["waves"][-1]["end_rev"]
    base_rev = _require_non_empty_str(payload.get("base_rev"), "base_rev")
    if base_rev != expected_base:
        raise ValueError(f"wave {wave_num} base_rev {base_rev!r} must match prior revision {expected_base!r}")
    end_rev = _require_non_empty_str(payload.get("end_rev"), "end_rev")
    audit_lens = _require_non_empty_str(payload.get("audit_lens"), "audit_lens").lower()
    norm_advisor = _validate_advisor(payload.get("advisor"), state["delegation_mode"])

    attests_clean = _require_bool(payload.get("advisor_attests_clean"), "advisor_attests_clean")
    gates_passed = _require_bool(payload.get("gates_passed"), "gates_passed")
    blind_review_passed = _require_bool(payload.get("blind_review_passed"), "blind_review_passed")
    self_review_disclosed = _require_bool(payload["self_review_disclosed"], "self_review_disclosed") if "self_review_disclosed" in payload else False

    norm_impl = _validate_implemented_items(payload.get("items_implemented"), state)
    raw_reverted = payload.get("items_reverted")
    if not isinstance(raw_reverted, list):
        raise ValueError("items_reverted must be a list")
    norm_reverted = [
        _require_non_empty_str(item if isinstance(item, str) else item.get("id") if isinstance(item, dict) else None, f"items_reverted[{idx}]")
        for idx, item in enumerate(raw_reverted)
    ]
    norm_open = _validate_str_records(payload.get("open_material_items", []), "open_material_items", ("id", "summary"))
    norm_rejected = _validate_str_records(payload.get("items_rejected"), "items_rejected", ("id", "reason"))
    norm_tier2 = _validate_str_records(payload.get("pending_tier2"), "pending_tier2", ("id", "summary"))

    overlap = {i["id"] for i in norm_impl} & {i["id"] for i in norm_tier2}
    if overlap:
        raise ValueError(f"same wave cannot list item(s) in both items_implemented and pending_tier2: {sorted(overlap)}")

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


def _cmd_init(args: argparse.Namespace) -> int:
    req_clean = _require_int(args.required_clean_waves, "--required-clean-waves", minimum=1)
    max_waves = _require_int(args.max_waves, "--max-waves", minimum=1) if args.max_waves is not None else None
    scope = _require_non_empty_str(args.scope, "--scope")
    base_rev = _require_non_empty_str(args.base_rev, "--base-rev")
    axes = _parse_axes(args.axes)
    state_path = Path(args.state)
    _ensure_regular_destination(state_path)
    if os.path.lexists(state_path) and not args.force:
        raise ValueError(f"{state_path} already exists; pass --force to overwrite")

    state = {
        "schema_version": 1, "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "scope": scope, "base_rev": base_rev, "delegation_mode": args.delegation_mode,
        "required_clean_waves": req_clean, "max_waves": max_waves, "axes": axes,
        "clean_streak": 0, "clean_streak_lenses": [], "last_clean_lens": None,
        "stall_streak": 0, "verdict": "CONTINUE", "waves": [], "implemented_items": [],
        "rejected_ids": {}, "pending_tier2": [],
    }
    _atomic_write_json(state_path, state)
    print(json.dumps({"ok": True, "state": str(state_path), "verdict": state["verdict"], "delegation_mode": args.delegation_mode, "required_clean_waves": req_clean, "max_waves": max_waves, "axes": axes}))
    return 0


def _cmd_record(args: argparse.Namespace) -> int:
    state_path = Path(args.state)
    state = _validate_state(_read_json_file(state_path))
    if state["verdict"] != "CONTINUE":
        raise ValueError(f"wave ledger already reached terminal verdict {state['verdict']!r}; cannot record more waves")
    wave_data = _validate_wave_payload(_read_json_file(Path(args.input)), state)
    mode, blocker = state["delegation_mode"], wave_data["hard_blocker"]

    if mode == "delegated" and blocker is None and not wave_data["advisor"]["fresh"]:
        raise ValueError("delegated wave requires advisor.fresh == true (or record hard_blocker)")

    is_clean = (
        wave_data["advisor_attests_clean"] and not wave_data["items_implemented"]
        and not wave_data["items_reverted"] and not wave_data["open_material_items"] and blocker is None
    )

    if is_clean:
        if wave_data["base_rev"] != wave_data["end_rev"]:
            raise ValueError(f"clean wave requires unchanged revision (base_rev {wave_data['base_rev']!r} != end_rev {wave_data['end_rev']!r})")
        if not wave_data["gates_passed"]:
            raise ValueError("clean wave requires gates_passed == true")
        if wave_data["audit_lens"] in state["clean_streak_lenses"]:
            raise ValueError(f"clean wave must rotate audit_lens across active streak (repeated {wave_data['audit_lens']!r})")
        clean_streak_lenses = [*state["clean_streak_lenses"], wave_data["audit_lens"]]
        clean_streak, last_clean_lens, stall_streak = len(clean_streak_lenses), clean_streak_lenses[-1], 0
    else:
        if wave_data["items_implemented"]:
            if not wave_data["gates_passed"]:
                raise ValueError("wave with implemented items requires gates_passed == true")
            if mode == "delegated" and not wave_data["blind_review_passed"]:
                raise ValueError("delegated wave with implemented items requires blind_review_passed == true")
            if mode == "sequential" and not (wave_data["blind_review_passed"] or wave_data["self_review_disclosed"]):
                raise ValueError("sequential wave with implemented items requires blind_review_passed or self_review_disclosed")
        clean_streak_lenses, clean_streak, last_clean_lens = [], 0, None
        stall_streak = (
            state["stall_streak"] + 1
            if not wave_data["items_implemented"] and (wave_data["items_reverted"] or wave_data["open_material_items"]) and blocker is None
            else 0
        )

    existing_tier2 = {entry["id"]: entry for entry in state["pending_tier2"]}
    for item in wave_data["items_implemented"]:
        state["rejected_ids"].pop(item["id"], None)
        existing_tier2.pop(item["id"], None)
        state["implemented_items"].append({"wave": wave_data["wave"], **item})
    for item in wave_data["items_rejected"]:
        state["rejected_ids"][item["id"]] = item["reason"]
    for item in wave_data["pending_tier2"]:
        existing_tier2[item["id"]] = {"wave": wave_data["wave"], **item}
    state["pending_tier2"] = list(existing_tier2.values())

    if blocker is not None:
        verdict = "BLOCKED"
    elif clean_streak >= state["required_clean_waves"]:
        verdict = (
            "CONVERGED_SEQUENTIAL_UNVERIFIED"
            if mode == "sequential"
            else ("CONVERGED_WITH_PENDING_DECISIONS" if state["pending_tier2"] else "CONVERGED")
        )
    elif stall_streak >= 2:
        verdict = "STALLED"
    elif state["max_waves"] is not None and wave_data["wave"] >= state["max_waves"]:
        verdict = "BUDGET_REACHED"
    else:
        verdict = "CONTINUE"

    wave_data["is_clean"], wave_data["verdict_after"] = is_clean, verdict
    state["waves"].append(wave_data)
    state["clean_streak"], state["clean_streak_lenses"] = clean_streak, clean_streak_lenses
    state["last_clean_lens"], state["stall_streak"], state["verdict"] = last_clean_lens, stall_streak, verdict
    _atomic_write_json(state_path, state)
    print(json.dumps({
        "ok": True, "verdict": verdict, "delegation_mode": mode, "wave": wave_data["wave"], "is_clean": is_clean,
        "clean_streak": clean_streak, "required_clean_waves": state["required_clean_waves"], "stall_streak": stall_streak,
        "implemented_total": len(state["implemented_items"]), "pending_tier2_count": len(state["pending_tier2"]),
        "rejected_count": len(state["rejected_ids"]),
    }))
    return 0


def _md_cell(value: Any) -> str:
    return " ".join(str(value).split()).replace("|", "\\|").replace("`", "\\`")


def _format_markdown(state: dict[str, Any]) -> str:
    lines = [
        "# Improvement Waves Status", "",
        f"- **Verdict:** `{_md_cell(state['verdict'])}` (mode `{_md_cell(state['delegation_mode'])}`)",
        f"- **Scope:** `{_md_cell(state['scope'])}` (base `{_md_cell(state['base_rev'])}`)",
        f"- **Waves recorded:** {len(state['waves'])} (clean streak {state['clean_streak']}/{state['required_clean_waves']}, stall streak {state['stall_streak']})",
        f"- **Totals:** {len(state['implemented_items'])} implemented, {len(state['pending_tier2'])} pending Tier 2, {len(state['rejected_ids'])} rejected",
    ]
    if state["waves"]:
        lines.extend([
            "", "| Wave | Lens | Clean | Impl | Rev | Open | Gates | Blind | Verdict |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        ])
        for w in state["waves"]:
            lines.append(
                f"| {w['wave']} | `{_md_cell(w['audit_lens'])}` | {w['is_clean']} | "
                f"{len(w['items_implemented'])} | {len(w['items_reverted'])} | {len(w['open_material_items'])} | "
                f"{w['gates_passed']} | {w['blind_review_passed']} | `{_md_cell(w['verdict_after'])}` |"
            )
    if state["pending_tier2"]:
        lines.extend(["", "## Pending Tier 2 Decisions", ""])
        for item in state["pending_tier2"]:
            lines.append(f"- `{_md_cell(item['id'])}` (wave {item['wave']}): {_md_cell(item['summary'])}")
    return "\n".join(lines)


def _cmd_status(args: argparse.Namespace) -> int:
    state = _validate_state(_read_json_file(Path(args.state)))
    if args.format == "markdown":
        print(_format_markdown(state))
    else:
        keys = (
            "verdict", "delegation_mode", "scope", "base_rev", "clean_streak",
            "required_clean_waves", "clean_streak_lenses", "last_clean_lens", "stall_streak", "waves", "pending_tier2",
        )
        print(json.dumps({
            "ok": True, "waves_count": len(state["waves"]), "implemented_total": len(state["implemented_items"]),
            "pending_tier2_count": len(state["pending_tier2"]), "rejected_count": len(state["rejected_ids"]),
            **{k: state[k] for k in keys},
        }, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Track and enforce improvement-waves convergence state.")
    sub = parser.add_subparsers(dest="command", required=True)
    p_init = sub.add_parser("init", help="Initialize a new wave state file.")
    p_init.add_argument("--scope", required=True, help="Target scope label or path.")
    p_init.add_argument("--base-rev", required=True, help="Baseline revision or content digest.")
    p_init.add_argument("--delegation-mode", choices=DELEGATION_MODES, default="delegated", help="Delegation mode.")
    p_init.add_argument("--required-clean-waves", type=int, default=2, help="Consecutive clean waves needed to converge.")
    p_init.add_argument("--max-waves", type=int, default=None, help="Optional hard cap on wave count.")
    p_init.add_argument("--axes", default=",".join(ALLOWED_AXES), help="Comma-separated allowed improvement axes.")
    p_init.add_argument("--force", action="store_true", help="Overwrite an existing state file.")
    p_rec = sub.add_parser("record", help="Validate and record one completed wave.")
    p_rec.add_argument("--input", required=True, help="Path to wave input JSON.")
    p_stat = sub.add_parser("status", help="Inspect current wave state.")
    p_stat.add_argument("--format", choices=("json", "markdown"), default="json", help="Output format.")
    for sub_p in (p_init, p_rec, p_stat):
        sub_p.add_argument("--state", required=True, help="Path to wave state JSON.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    handlers = {"init": _cmd_init, "record": _cmd_record, "status": _cmd_status}
    try:
        return handlers[args.command](args)
    except (InputReadError, OSError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}), file=sys.stderr)
        return 2
    except ValueError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
