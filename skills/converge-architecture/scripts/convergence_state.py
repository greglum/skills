#!/usr/bin/env python3
"""Initialize, inspect, and validate durable convergence-loop state."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from typing import Any

if sys.version_info < (3, 10):
    sys.exit(f"Python 3.10 or later is required; this python3 is {sys.version.split()[0]}.")

SCRIPT_DIR = str(Path(__file__).resolve().parent)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from state_validation import (
    ACCEPTANCE_CRITERIA,
    normalize_rel,
    run_git_text,
    validate_state_data,
)


def resolve_state_dir(worktree: Path, state_dir_arg: str | None) -> Path:
    """Resolve the convergence state directory path."""
    if state_dir_arg:
        return Path(state_dir_arg).resolve()
    return (worktree / ".convergence").resolve()


def validate_git_worktree(worktree_arg: str) -> tuple[Path | None, str | None, str | None, str | None]:
    """Verify worktree_arg is a valid git checkout and return (root, head, branch, error)."""
    wt = Path(worktree_arg)
    if not wt.is_dir():
        return None, None, None, f"Worktree directory does not exist: {worktree_arg}"
    rc_top, top_out, err_top = run_git_text(wt, "rev-parse", "--show-toplevel")
    if rc_top != 0 or not top_out:
        return None, None, None, f"Not a valid Git worktree: {worktree_arg} ({err_top})"
    root = Path(top_out).resolve()
    rc_head, head_out, err_head = run_git_text(root, "rev-parse", "HEAD")
    if rc_head != 0 or not head_out:
        return None, None, None, f"Worktree has no HEAD commit: {err_head}"
    rc_br, br_out, _ = run_git_text(root, "symbolic-ref", "--short", "HEAD")
    branch = br_out if rc_br == 0 and br_out else "HEAD"
    return root, head_out, branch, None


def init_state(args: argparse.Namespace) -> int:
    """Initialize durable .convergence artifacts in the target worktree."""
    if args.max_rounds is not None and args.max_rounds < 1:
        print(json.dumps({"ok": False, "error": "--max-rounds must be at least 1"}))
        return 1
    root, head_sha, branch, err = validate_git_worktree(args.worktree)
    if err or root is None or head_sha is None or branch is None:
        print(json.dumps({"ok": False, "error": err}))
        return 1

    state_dir = resolve_state_dir(root, args.state_dir)
    state_file = state_dir / "state.json"
    if state_file.exists() and not args.force:
        print(json.dumps({"ok": False, "error": f"{state_file} already exists; resume it or pass --force"}))
        return 1

    occupied: list[str] = []
    if args.occupied_from:
        occ_path = Path(args.occupied_from)
        try:
            occ_data = json.loads(occ_path.read_text(encoding="utf-8"))
            raw_occ = occ_data.get("occupied_paths", [])
            if not isinstance(raw_occ, list) or not all(isinstance(p, str) for p in raw_occ):
                raise ValueError("occupied_paths must be a list of strings")
            occupied = sorted({normalize_rel(p) for p in raw_occ if normalize_rel(p)})
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            print(json.dumps({"ok": False, "error": f"Invalid --occupied-from file: {exc}"}))
            return 1

    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    state: dict[str, Any] = {
        "schema_version": 1,
        "created_at": now_iso,
        "worktree_path": str(root),
        "branch": branch,
        "base_sha": head_sha,
        "scope": args.scope,
        "max_rounds": args.max_rounds,
        "track_state": bool(args.track_state),
        "occupied_paths": occupied,
        "baseline_checks": [],
        "tasks": [],
        "rounds": [],
        "acceptance_criteria": {
            key: {"description": desc, "status": "unverified", "evidence": ""}
            for key, desc in ACCEPTANCE_CRITERIA.items()
        },
        "final_gates": [],
        "stop_status": "running",
        "stop_reason": "",
    }

    adr_dir = state_dir / "adr"
    adr_dir.mkdir(parents=True, exist_ok=True)
    state_file.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")

    progress_file = state_dir / "progress.md"
    if not progress_file.exists() or args.force:
        progress_file.write_text(
            "# Convergence Progress Log\n\n"
            f"- Initialized: {now_iso}\n"
            f"- Branch: `{branch}` (`{head_sha}`)\n"
            f"- Scope: `{args.scope}`\n"
            f"- Occupied paths locked: {len(occupied)}\n",
            encoding="utf-8",
        )

    map_file = state_dir / "architecture-map.md"
    if not map_file.exists() or args.force:
        map_file.write_text(
            "# Architecture Map\n\n"
            "## 1. Current vs. Day-One Target Architecture\n\n"
            "## 2. Module Dependency Graph and Cycles\n\n"
            "## 3. State Ownership Map\n\n"
            "## 4. Duplicate Implementations and Coexisting Solutions\n\n"
            "## 5. Deviations from Standards and Co-Change Hotspots\n",
            encoding="utf-8",
        )

    pending_file = state_dir / "pending-confirmations.md"
    if not pending_file.exists() or args.force:
        pending_file.write_text(
            "# Pending Confirmations\n\n"
            "Items requiring product decisions, breaking external contracts, or high-stakes choices.\n",
            encoding="utf-8",
        )

    adr_template = adr_dir / "ADR-0000-template.md"
    if not adr_template.exists() or args.force:
        adr_template.write_text(
            "# ADR-NNNN: Decision Title\n\n"
            "- Status: proposed | accepted\n"
            "- Round: R-NNN\n"
            "- Context: Entropy problem and constraints.\n"
            "- Options compared: Option A vs Option B and Deletion/Deepening Test outcome.\n"
            "- Decision: Canonical owner/standard selected.\n"
            "- Consequences and enforcement: Retired legacy paths and automated check reference.\n",
            encoding="utf-8",
        )

    print(json.dumps({"ok": True, "state_dir": str(state_dir), "base_sha": head_sha, "branch": branch}, indent=2))
    return 0


def load_state_for_command(args: argparse.Namespace) -> tuple[Path | None, Path | None, dict[str, Any] | None, str | None]:
    """Resolve worktree, state_dir, and load state.json."""
    root, _, _, err = validate_git_worktree(args.worktree)
    if err or root is None:
        return None, None, None, err
    state_dir = resolve_state_dir(root, args.state_dir)
    state_file = state_dir / "state.json"
    if not state_file.is_file():
        return root, state_dir, None, f"State file not found: {state_file}"
    try:
        data = json.loads(state_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return root, state_dir, None, f"Cannot read {state_file}: {exc}"
    if not isinstance(data, dict):
        return root, state_dir, None, f"{state_file} top level must be a JSON object"
    return root, state_dir, data, None


def cmd_validate(args: argparse.Namespace) -> int:
    """Handle validate subcommand."""
    root, state_dir, data, err = load_state_for_command(args)
    if err or root is None or state_dir is None or data is None:
        print(json.dumps({"ok": False, "errors": [err], "warnings": [], "summary": {}}, indent=2))
        return 1
    errors, warnings, summary = validate_state_data(data, root, state_dir, check_stop=args.check_stop)
    result = {"ok": len(errors) == 0, "errors": errors, "warnings": warnings, "summary": summary}
    print(json.dumps(result, indent=2))
    return 0 if not errors else 1


def cmd_status(args: argparse.Namespace) -> int:
    """Handle status subcommand."""
    root, state_dir, data, err = load_state_for_command(args)
    if err or root is None or state_dir is None or data is None:
        print(json.dumps({"ok": False, "error": err}, indent=2))
        return 1
    _, _, summary = validate_state_data(data, root, state_dir, check_stop=False)
    output = {
        "ok": True,
        "worktree_path": str(root),
        "branch": data.get("branch"),
        "base_sha": data.get("base_sha"),
        "scope": data.get("scope"),
        "max_rounds": data.get("max_rounds"),
        "summary": summary,
    }
    print(json.dumps(output, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Durable state manager for converge-architecture.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Initialize .convergence state directory.")
    p_init.add_argument("--worktree", required=True, help="Isolated Git worktree path.")
    p_init.add_argument("--state-dir", default=None, help="Override .convergence directory path.")
    p_init.add_argument("--scope", default="full-repository", help="Target scope label.")
    p_init.add_argument("--max-rounds", type=int, default=None, help="Optional maximum rounds budget.")
    p_init.add_argument("--occupied-from", default=None, help="Path to preflight_scan.py JSON output.")
    p_init.add_argument("--track-state", action="store_true", help="Allow tracking state files in git.")
    p_init.add_argument("--force", action="store_true", help="Overwrite existing state.json.")

    p_val = sub.add_parser("validate", help="Validate closed-loop round and stop invariants.")
    p_val.add_argument("--worktree", required=True, help="Isolated Git worktree path.")
    p_val.add_argument("--state-dir", default=None, help="Override .convergence directory path.")
    p_val.add_argument("--check-stop", action="store_true", help="Also enforce terminal stop-gate conditions.")

    p_stat = sub.add_parser("status", help="Summarize durable convergence progress.")
    p_stat.add_argument("--worktree", required=True, help="Isolated Git worktree path.")
    p_stat.add_argument("--state-dir", default=None, help="Override .convergence directory path.")

    args = parser.parse_args(argv)
    if args.command == "init":
        return init_state(args)
    if args.command == "validate":
        return cmd_validate(args)
    if args.command == "status":
        return cmd_status(args)
    return 1


if __name__ == "__main__":
    sys.exit(main())
