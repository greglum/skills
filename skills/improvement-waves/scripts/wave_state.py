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
VALID_VERDICTS = (
    "CONTINUE",
    "CONVERGED",
    "CONVERGED_WITH_PENDING_DECISIONS",
    "STALLED",
    "BUDGET_REACHED",
    "BLOCKED",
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
        return json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"invalid JSON in {path}: {exc}") from exc


def _atomic_write_json(path: Path, data: dict[str, Any]) -> None:
    _ensure_regular_destination(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, indent=2) + "\n"
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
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
    verdict = _require_non_empty_str(data.get("verdict"), "state.verdict")
    if verdict not in VALID_VERDICTS:
        raise ValueError(f"state.verdict {verdict!r} must be one of {VALID_VERDICTS}")
    _require_int(data.get("required_clean_waves"), "state.required_clean_waves", minimum=1)
    if data.get("max_waves") is not None:
        _require_int(data.get("max_waves"), "state.max_waves", minimum=1)
    axes = data.get("axes")
    if not isinstance(axes, list) or not axes or not all(isinstance(a, str) and a in ALLOWED_AXES for a in axes):
        raise ValueError("state.axes must be a non-empty list of valid axes")
    _require_int(data.get("clean_streak"), "state.clean_streak", minimum=0)
    _require_int(data.get("stall_streak"), "state.stall_streak", minimum=0)

    lenses = data.get("clean_streak_lenses")
    if not isinstance(lenses, list) or not all(isinstance(x, str) and x.strip() for x in lenses):
        raise ValueError("state.clean_streak_lenses must be a list of non-empty strings")
    last_lens = data.get("last_clean_lens")
    if last_lens is not None and (not isinstance(last_lens, str) or not last_lens.strip()):
        raise ValueError("state.last_clean_lens must be null or a non-empty string")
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
        for bk in ("is_clean", "gates_passed", "blind_review_passed"):
            _require_bool(w.get(bk), f"state.waves[{idx}].{bk}")
        for lk in ("items_implemented", "items_reverted"):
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

    advisor = payload.get("advisor")
    if not isinstance(advisor, dict):
        raise ValueError("advisor must be an object")
    norm_advisor: dict[str, Any] = {
        "fresh": _require_bool(advisor.get("fresh"), "advisor.fresh"),
        "capability_tier": _require_non_empty_str(advisor.get("capability_tier"), "advisor.capability_tier"),
        "effort": _require_non_empty_str(advisor.get("effort"), "advisor.effort"),
    }
    for opt_key in ("requested_model", "executed_model"):
        if opt_key in advisor and advisor[opt_key] is not None:
            norm_advisor[opt_key] = _require_non_empty_str(advisor[opt_key], f"advisor.{opt_key}")

    gates_passed = _require_bool(payload.get("gates_passed"), "gates_passed")
    blind_review_passed = _require_bool(payload.get("blind_review_passed"), "blind_review_passed")
    norm_impl = _validate_implemented_items(payload.get("items_implemented"), state)

    raw_reverted = payload.get("items_reverted")
    if not isinstance(raw_reverted, list):
        raise ValueError("items_reverted must be a list")
    norm_reverted: list[str] = []
    for idx, item in enumerate(raw_reverted):
        if isinstance(item, str):
            norm_reverted.append(_require_non_empty_str(item, f"items_reverted[{idx}]"))
        elif isinstance(item, dict):
            norm_reverted.append(_require_non_empty_str(item.get("id"), f"items_reverted[{idx}].id"))
        else:
            raise ValueError(f"items_reverted[{idx}] must be a string or object with id")

    norm_rejected = _validate_str_records(payload.get("items_rejected"), "items_rejected", ("id", "reason"))
    norm_tier2 = _validate_str_records(payload.get("pending_tier2"), "pending_tier2", ("id", "summary"))
    council_runs = payload.get("council_runs", [])
    if not isinstance(council_runs, list):
        raise ValueError("council_runs must be a list")
    raw_blocker = payload.get("hard_blocker")
    if raw_blocker is not None and not isinstance(raw_blocker, str):
        raise ValueError("hard_blocker must be a string or null")
    hard_blocker = raw_blocker.strip() or None if isinstance(raw_blocker, str) else None

    return {
        "wave": wave_num, "base_rev": base_rev, "end_rev": end_rev, "audit_lens": audit_lens,
        "advisor": norm_advisor, "gates_passed": gates_passed, "blind_review_passed": blind_review_passed,
        "items_implemented": norm_impl, "items_reverted": norm_reverted,
        "items_rejected": norm_rejected, "pending_tier2": norm_tier2,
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

    state: dict[str, Any] = {
        "schema_version": 1,
        "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "scope": scope, "base_rev": base_rev, "required_clean_waves": req_clean, "max_waves": max_waves,
        "axes": axes, "clean_streak": 0, "clean_streak_lenses": [], "last_clean_lens": None,
        "stall_streak": 0, "verdict": "CONTINUE", "waves": [], "implemented_items": [],
        "rejected_ids": {}, "pending_tier2": [],
    }
    _atomic_write_json(state_path, state)
    print(json.dumps({
        "ok": True, "state": str(state_path), "verdict": state["verdict"],
        "required_clean_waves": req_clean, "max_waves": max_waves, "axes": axes,
    }))
    return 0


def _cmd_record(args: argparse.Namespace) -> int:
    state_path = Path(args.state)
    state = _validate_state(_read_json_file(state_path))
    if state["verdict"] != "CONTINUE":
        raise ValueError(f"wave ledger already reached terminal verdict {state['verdict']!r}; cannot record more waves")
    wave_data = _validate_wave_payload(_read_json_file(Path(args.input)), state)
    is_clean = not wave_data["items_implemented"] and not wave_data["items_reverted"] and wave_data["hard_blocker"] is None

    if is_clean:
        if wave_data["base_rev"] != wave_data["end_rev"]:
            raise ValueError(
                f"clean wave requires unchanged revision (base_rev {wave_data['base_rev']!r} != end_rev {wave_data['end_rev']!r})"
            )
        if not wave_data["advisor"]["fresh"] or not wave_data["gates_passed"]:
            raise ValueError("clean wave requires advisor.fresh == true and gates_passed == true")
        if wave_data["audit_lens"] in state["clean_streak_lenses"]:
            raise ValueError(
                f"clean wave must rotate audit_lens across active streak (repeated {wave_data['audit_lens']!r})"
            )
        clean_streak_lenses = [*state["clean_streak_lenses"], wave_data["audit_lens"]]
        clean_streak, last_clean_lens, stall_streak = len(clean_streak_lenses), clean_streak_lenses[-1], 0
    else:
        if wave_data["items_implemented"] and (not wave_data["gates_passed"] or not wave_data["blind_review_passed"]):
            raise ValueError("wave with implemented items requires gates_passed == true and blind_review_passed == true")
        clean_streak_lenses, clean_streak, last_clean_lens = [], 0, None
        stall_streak = (
            state["stall_streak"] + 1
            if not wave_data["items_implemented"] and wave_data["items_reverted"] and wave_data["hard_blocker"] is None
            else 0
        )

    for item in wave_data["items_implemented"]:
        state["rejected_ids"].pop(item["id"], None)
        state["implemented_items"].append({"wave": wave_data["wave"], **item})
    for item in wave_data["items_rejected"]:
        state["rejected_ids"][item["id"]] = item["reason"]
    existing_tier2 = {entry["id"]: entry for entry in state["pending_tier2"]}
    for item in wave_data["pending_tier2"]:
        existing_tier2[item["id"]] = {"wave": wave_data["wave"], **item}
    state["pending_tier2"] = list(existing_tier2.values())

    if wave_data["hard_blocker"] is not None:
        verdict = "BLOCKED"
    elif clean_streak >= state["required_clean_waves"]:
        verdict = "CONVERGED_WITH_PENDING_DECISIONS" if state["pending_tier2"] else "CONVERGED"
    elif stall_streak >= 2:
        verdict = "STALLED"
    elif state["max_waves"] is not None and wave_data["wave"] >= state["max_waves"]:
        verdict = "BUDGET_REACHED"
    else:
        verdict = "CONTINUE"

    wave_data["is_clean"] = is_clean
    wave_data["verdict_after"] = verdict
    state["waves"].append(wave_data)
    state["clean_streak"] = clean_streak
    state["clean_streak_lenses"] = clean_streak_lenses
    state["last_clean_lens"] = last_clean_lens
    state["stall_streak"] = stall_streak
    state["verdict"] = verdict
    _atomic_write_json(state_path, state)

    print(json.dumps({
        "ok": True, "verdict": verdict, "wave": wave_data["wave"], "is_clean": is_clean,
        "clean_streak": clean_streak, "required_clean_waves": state["required_clean_waves"],
        "stall_streak": stall_streak, "implemented_total": len(state["implemented_items"]),
        "pending_tier2_count": len(state["pending_tier2"]), "rejected_count": len(state["rejected_ids"]),
    }))
    return 0


def _md_cell(value: Any) -> str:
    text = " ".join(str(value).split())
    return text.replace("|", "\\|").replace("`", "\\`")


def _format_markdown(state: dict[str, Any]) -> str:
    lines = [
        "# Improvement Waves Status",
        "",
        f"- **Verdict:** `{_md_cell(state['verdict'])}`",
        f"- **Scope:** `{_md_cell(state['scope'])}` (base `{_md_cell(state['base_rev'])}`)",
        f"- **Waves recorded:** {len(state['waves'])} (clean streak {state['clean_streak']}/{state['required_clean_waves']}, stall streak {state['stall_streak']})",
        f"- **Totals:** {len(state['implemented_items'])} implemented, {len(state['pending_tier2'])} pending Tier 2, {len(state['rejected_ids'])} rejected",
    ]
    if state["waves"]:
        lines.extend([
            "",
            "| Wave | Lens | Clean | Implemented | Reverted | Gates | Blind Review | Verdict |",
            "| --- | --- | --- | --- | --- | --- | --- | --- |",
        ])
        for w in state["waves"]:
            lines.append(
                f"| {w['wave']} | `{_md_cell(w['audit_lens'])}` | {w['is_clean']} | "
                f"{len(w['items_implemented'])} | {len(w['items_reverted'])} | "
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
        print(json.dumps({
            "ok": True, "verdict": state["verdict"], "scope": state["scope"], "base_rev": state["base_rev"],
            "waves_count": len(state["waves"]), "clean_streak": state["clean_streak"],
            "required_clean_waves": state["required_clean_waves"],
            "clean_streak_lenses": state["clean_streak_lenses"], "last_clean_lens": state["last_clean_lens"],
            "stall_streak": state["stall_streak"], "implemented_total": len(state["implemented_items"]),
            "pending_tier2_count": len(state["pending_tier2"]), "rejected_count": len(state["rejected_ids"]),
            "waves": state["waves"], "pending_tier2": state["pending_tier2"],
        }, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Track and enforce improvement-waves convergence state.")
    sub = parser.add_subparsers(dest="command", required=True)
    p_init = sub.add_parser("init", help="Initialize a new wave state file.")
    p_init.add_argument("--state", required=True, help="Path to wave state JSON.")
    p_init.add_argument("--scope", required=True, help="Target scope label or path.")
    p_init.add_argument("--base-rev", required=True, help="Baseline revision or content digest.")
    p_init.add_argument("--required-clean-waves", type=int, default=2, help="Consecutive clean waves needed to converge.")
    p_init.add_argument("--max-waves", type=int, default=None, help="Optional hard cap on wave count.")
    p_init.add_argument("--axes", default=",".join(ALLOWED_AXES), help="Comma-separated allowed improvement axes.")
    p_init.add_argument("--force", action="store_true", help="Overwrite an existing state file.")
    p_rec = sub.add_parser("record", help="Validate and record one completed wave.")
    p_rec.add_argument("--state", required=True, help="Path to wave state JSON.")
    p_rec.add_argument("--input", required=True, help="Path to wave input JSON.")
    p_stat = sub.add_parser("status", help="Inspect current wave state.")
    p_stat.add_argument("--state", required=True, help="Path to wave state JSON.")
    p_stat.add_argument("--format", choices=("json", "markdown"), default="json", help="Output format.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            return _cmd_init(args)
        if args.command == "record":
            return _cmd_record(args)
        return _cmd_status(args)
    except (InputReadError, OSError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}), file=sys.stderr)
        return 2
    except ValueError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
