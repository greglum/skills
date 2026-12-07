#!/usr/bin/env python3
"""Snapshot and safely apply a staged Agent Skill candidate."""

from __future__ import annotations

import argparse
import json
import os  # noqa: F401
import sys
import tempfile  # noqa: F401
from pathlib import Path
from typing import Any

if __name__ == "__main__":
    _script_dir = str(Path(__file__).resolve().parent)
    if _script_dir not in sys.path:
        sys.path.insert(0, _script_dir)

from bundle_apply import (  # noqa: F401
    apply_bundle_plan,
    apply_plan,
    copy_candidate_file,
)
from bundle_manifest import (  # noqa: F401
    ApplyError,
    bundle_entries,
    file_state,
    flatten_bundle_files,
    guard_output_path,
    normalize_bundle_paths,
    read_bundle_manifest,
    read_bundle_with_bytes,
    read_manifest,
    read_tree_with_bytes,
    tree_files,
    write_bundle_manifest,
    write_manifest,
)


def build_plan(
    target: Path,
    candidate: Path,
    baseline: dict[str, dict[str, Any]],
    candidate_manifest: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Validate live drift and return the exact candidate synchronization plan."""
    current = tree_files(target)
    staged, candidate_bytes = read_tree_with_bytes(candidate)
    if candidate_manifest is not None and staged != candidate_manifest:
        raise ApplyError("candidate differs from its validated manifest")

    drifted = sorted(path for path, state in baseline.items() if current.get(path) != state)
    if drifted:
        raise ApplyError(f"live target drifted after snapshot: {', '.join(drifted)}")

    post_snapshot = sorted(set(current) - set(baseline))
    collisions = sorted(path for path in post_snapshot if path in staged)
    if collisions:
        raise ApplyError("candidate would overwrite post-snapshot files: " + ", ".join(collisions))

    return {
        "write": sorted(path for path, state in staged.items() if baseline.get(path) != state),
        "delete": sorted(set(baseline) - set(staged)),
        "preserve": post_snapshot,
        "_target_files": current,
        "_candidate_files": staged,
        "_candidate_bytes": candidate_bytes,
    }


def build_bundle_plan(
    target_root: Path,
    candidate_root: Path,
    baseline: dict[str, Any],
    candidate_manifest: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Validate a selected live bundle and return one synchronization plan."""
    paths = baseline["paths"]
    baseline_entries = baseline["entries"]
    current_entries = bundle_entries(target_root, paths)
    staged_entries, candidate_bytes = read_bundle_with_bytes(candidate_root, paths)
    candidate_deletions: set[str] = set()
    if candidate_manifest is not None:
        if candidate_manifest["paths"] != paths:
            raise ApplyError("candidate bundle selects different paths from the baseline")
        if candidate_manifest["entries"] != staged_entries:
            raise ApplyError("candidate bundle differs from its validated manifest")
        candidate_deletions = set(candidate_manifest["deletions"])

    for relative in paths:
        baseline_kind = baseline_entries[relative]["kind"]
        current_kind = current_entries[relative]["kind"]
        staged_kind = staged_entries[relative]["kind"]
        if baseline_kind != "absent" and current_kind != baseline_kind:
            raise ApplyError(f"live bundle path drifted after snapshot: {relative}")
        if baseline_kind != "absent" and staged_kind not in {baseline_kind, "absent"}:
            raise ApplyError(f"candidate changes bundle path kind: {relative}")
        if baseline_kind != "absent" and staged_kind == "absent":
            if relative not in candidate_deletions:
                raise ApplyError(
                    "candidate bundle path is absent without an explicit deletion: " + relative
                )
        elif relative in candidate_deletions:
            raise ApplyError(f"candidate deletion path was absent at baseline: {relative}")
        if baseline_kind == "absent" and current_kind != "absent" and staged_kind != "absent":
            raise ApplyError(f"candidate would overwrite post-snapshot path: {relative}")

    baseline_files = flatten_bundle_files(baseline_entries)
    current_files = flatten_bundle_files(current_entries)
    staged_files = flatten_bundle_files(staged_entries)
    drifted = sorted(
        path for path, state in baseline_files.items() if current_files.get(path) != state
    )
    if drifted:
        raise ApplyError(f"live bundle drifted after snapshot: {', '.join(drifted)}")
    post_snapshot = sorted(set(current_files) - set(baseline_files))
    collisions = sorted(path for path in post_snapshot if path in staged_files)
    if collisions:
        raise ApplyError(
            "candidate would overwrite post-snapshot bundle files: " + ", ".join(collisions)
        )

    return {
        "write": sorted(
            path for path, state in staged_files.items() if baseline_files.get(path) != state
        ),
        "delete": sorted(set(baseline_files) - set(staged_files)),
        "preserve": post_snapshot,
        "_create_dirs": sorted(
            rel
            for rel in paths
            if baseline_entries[rel]["kind"] == "absent"
            and staged_entries[rel]["kind"] == "directory"
            and not staged_entries[rel]["files"]
        ),
        "_delete_dirs": sorted(
            rel
            for rel in paths
            if baseline_entries[rel]["kind"] == "directory" and staged_entries[rel]["kind"] == "absent"
        ),
        "_paths": paths,
        "_target_entries": current_entries,
        "_candidate_entries": staged_entries,
        "_candidate_bytes": candidate_bytes,
    }


def public_plan(plan: dict[str, object]) -> dict[str, object]:
    """Return the stable user-facing portion of an internal synchronization plan."""
    out = {key: plan[key] for key in ("write", "delete", "preserve")}
    for pub, priv in (("create_dirs", "_create_dirs"), ("delete_dirs", "_delete_dirs")):
        if priv in plan:
            out[pub] = plan[priv]
    return out


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line interface."""
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    snapshot = subparsers.add_parser("snapshot", help="Record baseline hashes for a target.")
    snapshot.add_argument("target", type=Path)
    snapshot.add_argument("manifest", type=Path)

    snapshot_bundle = subparsers.add_parser(
        "snapshot-bundle", help="Record file states for selected paths below a root."
    )
    snapshot_bundle.add_argument("root", type=Path)
    snapshot_bundle.add_argument("manifest", type=Path)
    snapshot_bundle.add_argument("--path", action="append", required=True, dest="paths")
    snapshot_bundle.add_argument(
        "--delete-path",
        action="append",
        default=[],
        dest="deletion_paths",
        help="Declare one selected path intentionally absent from a candidate bundle.",
    )

    apply = subparsers.add_parser("apply", help="Preview or apply a staged candidate.")
    apply.add_argument("target", type=Path)
    apply.add_argument("candidate", type=Path)
    apply.add_argument("manifest", type=Path)
    apply.add_argument(
        "--candidate-manifest",
        type=Path,
        help="Manifest created from the validated candidate; required with --apply.",
    )
    apply.add_argument(
        "--apply",
        action="store_true",
        help="Perform the synchronization; without this flag the command is a dry run.",
    )
    apply.add_argument("--rollback-root", type=Path)

    apply_bundle = subparsers.add_parser(
        "apply-bundle", help="Preview or atomically apply a selected-path candidate bundle."
    )
    apply_bundle.add_argument("target_root", type=Path)
    apply_bundle.add_argument("candidate_root", type=Path)
    apply_bundle.add_argument("manifest", type=Path)
    apply_bundle.add_argument("--candidate-manifest", type=Path)
    apply_bundle.add_argument("--apply", action="store_true")
    apply_bundle.add_argument("--rollback-root", type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the snapshot or application command."""
    args = build_parser().parse_args(argv)
    try:
        if args.command == "snapshot":
            write_manifest(args.target, args.manifest)
            print(f"baseline manifest: {args.manifest}")
            return 0

        if args.command == "snapshot-bundle":
            write_bundle_manifest(args.root, args.paths, args.manifest, args.deletion_paths)
            print(f"bundle manifest: {args.manifest}")
            return 0

        if args.command == "apply-bundle":
            baseline_bundle = read_bundle_manifest(args.manifest, args.target_root)
            if args.apply and args.candidate_manifest is None:
                raise ApplyError("--candidate-manifest is required with --apply")
            candidate_bundle = (
                read_bundle_manifest(args.candidate_manifest, args.candidate_root)
                if args.candidate_manifest is not None
                else None
            )
            bundle_plan = build_bundle_plan(
                args.target_root,
                args.candidate_root,
                baseline_bundle,
                candidate_bundle,
            )
            if not args.apply:
                print(json.dumps({"mode": "dry-run", **public_plan(bundle_plan)}, indent=2))
                return 0
            rollback = apply_bundle_plan(
                args.target_root, args.candidate_root, bundle_plan, args.rollback_root
            )
            print(
                json.dumps(
                    {
                        "mode": "applied",
                        "rollback": str(rollback),
                        **public_plan(bundle_plan),
                    },
                    indent=2,
                )
            )
            return 0

        baseline = read_manifest(args.manifest, args.target)
        if args.apply and args.candidate_manifest is None:
            raise ApplyError("--candidate-manifest is required with --apply")
        expected_candidate = (
            read_manifest(args.candidate_manifest, args.candidate)
            if args.candidate_manifest is not None
            else None
        )
        plan = build_plan(args.target, args.candidate, baseline, expected_candidate)
        if not args.apply:
            print(json.dumps({"mode": "dry-run", **public_plan(plan)}, indent=2))
            return 0
        rollback = apply_plan(args.target, args.candidate, plan, args.rollback_root)
        print(
            json.dumps(
                {"mode": "applied", "rollback": str(rollback), **public_plan(plan)}, indent=2
            )
        )
        return 0
    except (ApplyError, OSError) as exc:
        print(f"[apply-candidate] error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
