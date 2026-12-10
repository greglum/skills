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
import math
import os
from pathlib import Path
import stat
import sys
import tempfile
from typing import Any

if sys.version_info < (3, 10):
    sys.exit(f"Python 3.10 or later is required; this python3 is {sys.version.split()[0]}.")

SCRIPT_DIR = str(Path(__file__).resolve().parent)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from wave_validation import (
    ALLOWED_AXES,
    DELEGATION_MODES,
    parse_axes,
    require_int,
    require_non_empty_str,
    validate_state,
    validate_wave_payload,
)

MAX_JSON_BYTES = 1024 * 1024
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


def _parse_finite_float(token: str) -> float:
    value = float(token)
    if not math.isfinite(value):
        raise ValueError(f"non-finite JSON float not allowed: {token}")
    return value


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
        return json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=_unique_object,
            parse_constant=_reject_json_constant,
            parse_float=_parse_finite_float,
        )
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


def _cmd_init(args: argparse.Namespace) -> int:
    req_clean = require_int(args.required_clean_waves, "--required-clean-waves", minimum=1)
    max_waves = require_int(args.max_waves, "--max-waves", minimum=1) if args.max_waves is not None else None
    scope = require_non_empty_str(args.scope, "--scope")
    base_rev = require_non_empty_str(args.base_rev, "--base-rev")
    axes = parse_axes(args.axes)
    state_path = Path(args.state)
    _ensure_regular_destination(state_path)
    if os.path.lexists(state_path) and not args.force:
        raise ValueError(f"{state_path} already exists; pass --force to overwrite")

    state: dict[str, Any] = {
        "schema_version": 1, "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "scope": scope, "base_rev": base_rev, "delegation_mode": args.delegation_mode,
        "required_clean_waves": req_clean, "max_waves": max_waves, "axes": axes,
        "clean_streak": 0, "clean_streak_lenses": [], "last_clean_lens": None,
        "stall_streak": 0, "verdict": "CONTINUE", "waves": [], "implemented_items": [],
        "rejected_ids": {}, "pending_tier2": [],
    }
    _atomic_write_json(state_path, state)
    print(json.dumps({
        "ok": True, "state": str(state_path), "verdict": state["verdict"],
        "delegation_mode": args.delegation_mode, "required_clean_waves": req_clean,
        "max_waves": max_waves, "axes": axes,
    }, allow_nan=False))
    return 0


def _cmd_record(args: argparse.Namespace) -> int:
    state_path = Path(args.state)
    state = validate_state(_read_json_file(state_path))
    if state["verdict"] != "CONTINUE":
        raise ValueError(f"wave ledger already reached terminal verdict {state['verdict']!r}; cannot record more waves")
    wave_data = validate_wave_payload(_read_json_file(Path(args.input)), state)
    mode, blocker = state["delegation_mode"], wave_data["hard_blocker"]

    if mode == "delegated" and blocker is None and not wave_data["advisor"]["fresh"]:
        raise ValueError("delegated wave requires advisor.fresh == true (or record hard_blocker)")
    if not wave_data["items_implemented"] and blocker is None and wave_data["base_rev"] != wave_data["end_rev"]:
        raise ValueError(
            f"non-blocked wave with no implemented items requires unchanged revision "
            f"(base_rev {wave_data['base_rev']!r} != end_rev {wave_data['end_rev']!r})"
        )

    is_clean = (
        wave_data["advisor_attests_clean"] and not wave_data["items_implemented"]
        and not wave_data["items_reverted"] and not wave_data["open_material_items"] and blocker is None
    )

    if is_clean:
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
    }, allow_nan=False))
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
    state = validate_state(_read_json_file(Path(args.state)))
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
        }, indent=2, allow_nan=False))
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
        print(json.dumps({"ok": False, "error": str(exc)}, allow_nan=False), file=sys.stderr)
        return 2
    except ValueError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, allow_nan=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
