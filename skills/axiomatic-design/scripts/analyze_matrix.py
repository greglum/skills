#!/usr/bin/env python3
"""Validate and analyze an MIT Axiomatic Design matrix JSON file.

Exit 0 when cleanly diagonal or lower-triangular in submitted order with complete evidence.
Exit 1 when coupling, reordering, deficiencies, missing observable effects, or ? cells exist.
Exit 2 on invalid arguments, unreadable/non-regular files, or schema errors.
"""

from __future__ import annotations

import argparse
import json
import os
import stat
import sys
from pathlib import Path
from typing import Any

if sys.version_info < (3, 10):
    print(json.dumps({"error": "Python 3.10 or later is required"}))
    sys.exit(2)

try:
    _SCRIPT_DIR = str(Path(__file__).resolve().parent)
except (OSError, RuntimeError):
    _SCRIPT_DIR = str(Path(__file__).parent)
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

from matrix_compare import compare_matrices
from matrix_graph import analyze_pass
from matrix_render import render_markdown


class InputError(Exception):
    """Raised on invalid CLI arguments, file access failures, or schema errors."""


class Parser(argparse.ArgumentParser):
    """Argument parser that emits structured JSON errors to stdout and exits with code 2."""

    def error(self, message: str) -> None:
        print(json.dumps({"error": f"invalid arguments: {message}"}))
        sys.exit(2)


def _unique_members(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Reject duplicate keys anywhere in a JSON object."""
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise InputError(f"duplicate JSON object member: {key!r}")
        result[key] = value
    return result


_MAX_MATRIX_BYTES = 4 * 1024 * 1024


def _read_regular_utf8(path: Path) -> str:
    """Open a non-symlink regular file non-blockingly within the size cap."""
    flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(path, flags)
    except OSError as error:
        raise InputError(f"{path}: cannot open ({error.strerror or error})")
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise InputError(f"{path}: input must be a regular file")
        if st.st_size > _MAX_MATRIX_BYTES:
            raise InputError(f"{path}: file size ({st.st_size} bytes) exceeds {_MAX_MATRIX_BYTES} byte limit")
        with os.fdopen(fd, "r", encoding="utf-8") as handle:
            fd = -1
            return handle.read()
    except UnicodeDecodeError as error:
        raise InputError(f"{path}: invalid UTF-8 ({error})")
    except OSError as error:
        raise InputError(f"{path}: cannot read ({error.strerror or error})")
    finally:
        if fd >= 0:
            os.close(fd)


def _req_str(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise InputError(f"{label} must be a nonempty string")
    return value.strip()


def _norm_source(value: Any, label: str) -> list[str]:
    if isinstance(value, str):
        if not value.strip():
            raise InputError(f"{label} must be a nonempty string or string array")
        return [value.strip()]
    if isinstance(value, list) and value and all(isinstance(item, str) and item.strip() for item in value):
        return [item.strip() for item in value]
    raise InputError(f"{label} must be a nonempty string or nonempty string array")


def _parse_items(raw_list: Any, kind: str) -> tuple[list[dict[str, Any]], list[str]]:
    if not isinstance(raw_list, list) or not raw_list:
        raise InputError(f"{kind} must be a nonempty array")
    seen: set[str] = set()
    items: list[dict[str, Any]] = []
    ids: list[str] = []
    expected_keys = {"id", "name", "source"}
    for idx, row in enumerate(raw_list):
        if not isinstance(row, dict) or set(row.keys()) != expected_keys:
            raise InputError(f"{kind}[{idx}] must have exact keys: id, name, source")
        item_id = _req_str(row["id"], f"{kind}[{idx}].id")
        if item_id in seen:
            raise InputError(f"duplicate {kind} id: {item_id!r}")
        seen.add(item_id)
        items.append({
            "id": item_id,
            "name": _req_str(row["name"], f"{kind}[{idx}].name"),
            "source": _norm_source(row["source"], f"{kind}[{idx}].source"),
        })
        ids.append(item_id)
    return items, ids


def _parse_constraints(raw_list: Any) -> list[dict[str, Any]]:
    if not isinstance(raw_list, list):
        raise InputError("constraints must be an array")
    seen: set[str] = set()
    constraints: list[dict[str, Any]] = []
    for idx, row in enumerate(raw_list):
        if not isinstance(row, dict):
            raise InputError(f"constraints[{idx}] must be an object")
        unknown = set(row.keys()) - {"id", "name", "source"}
        if unknown or not {"id", "name"} <= set(row.keys()):
            raise InputError(f"constraints[{idx}] must have id, name, and optional source")
        cid = _req_str(row["id"], f"constraints[{idx}].id")
        if cid in seen:
            raise InputError(f"duplicate constraint id: {cid!r}")
        seen.add(cid)
        entry: dict[str, Any] = {"id": cid, "name": _req_str(row["name"], f"constraints[{idx}].name")}
        if "source" in row and row["source"] is not None:
            entry["source"] = _norm_source(row["source"], f"constraints[{idx}].source")
        else:
            entry["source"] = []
        constraints.append(entry)
    return constraints


def load_matrix(path: Path) -> dict[str, Any]:
    """Read and strictly validate a version-1 matrix JSON document."""
    text = _read_regular_utf8(path)
    try:
        data = json.loads(text, object_pairs_hook=_unique_members)
    except json.JSONDecodeError as error:
        raise InputError(f"{path}: invalid JSON ({error})")
    if not isinstance(data, dict):
        raise InputError("matrix JSON root must be an object")
    required = {"version", "frs", "dps", "cells"}
    optional = {"project", "revision", "scope", "constraints"}
    unknown = set(data.keys()) - (required | optional)
    if unknown or not required <= set(data.keys()):
        raise InputError(f"root keys must be {sorted(required)} plus optional {sorted(optional)}")
    if type(data["version"]) is not int or data["version"] != 1:
        raise InputError("version must be integer 1")
    meta = {key: _req_str(data[key], key) for key in ("project", "revision", "scope") if key in data}
    constraints = _parse_constraints(data.get("constraints", []))
    frs, fr_ids = _parse_items(data["frs"], "frs")
    dps, dp_ids = _parse_items(data["dps"], "dps")
    fr_set, dp_set = set(fr_ids), set(dp_ids)

    raw_cells = data["cells"]
    if not isinstance(raw_cells, list):
        raise InputError("cells must be an array")
    cell_map: dict[tuple[str, str], dict[str, Any]] = {}
    for idx, row in enumerate(raw_cells):
        if not isinstance(row, dict):
            raise InputError(f"cells[{idx}] must be an object")
        cell_unknown = set(row.keys()) - {"fr", "dp", "evidence", "status", "observable_effect"}
        if cell_unknown or not {"fr", "dp", "evidence"} <= set(row.keys()):
            raise InputError(f"cells[{idx}] has invalid keys")
        fr_id = _req_str(row["fr"], f"cells[{idx}].fr")
        dp_id = _req_str(row["dp"], f"cells[{idx}].dp")
        if fr_id not in fr_set:
            raise InputError(f"cells[{idx}].fr references unknown FR {fr_id!r}")
        if dp_id not in dp_set:
            raise InputError(f"cells[{idx}].dp references unknown DP {dp_id!r}")
        if (fr_id, dp_id) in cell_map:
            raise InputError(f"duplicate cell ({fr_id}, {dp_id})")
        status = row.get("status", "verified")
        if status not in ("verified", "uncertain"):
            raise InputError(f"cells[{idx}].status must be 'verified' or 'uncertain'")
        obs = ""
        if "observable_effect" in row and row["observable_effect"] is not None:
            if not isinstance(row["observable_effect"], str):
                raise InputError(f"cells[{idx}].observable_effect must be a string")
            obs = row["observable_effect"].strip()
        cell_map[(fr_id, dp_id)] = {
            "fr": fr_id,
            "dp": dp_id,
            "evidence": _req_str(row["evidence"], f"cells[{idx}].evidence"),
            "status": status,
            "observable_effect": obs,
        }
    return {
        "meta": meta,
        "constraints": constraints,
        "frs": frs,
        "dps": dps,
        "fr_ids": fr_ids,
        "dp_ids": dp_ids,
        "cell_map": cell_map,
    }


def _classify_above_cell(
    cell: dict[str, Any],
    base_pass: dict[str, Any],
    canon_fr_rank: dict[str, int],
    canon_dp_rank: dict[str, int],
) -> tuple[str, dict[str, Any] | None]:
    if cell["status"] == "uncertain":
        return "uncertain", None
    key = (cell["fr"], cell["dp"])
    if key in base_pass["cycle_witnesses"]:
        return "irreducible_cycle", base_pass["cycle_witnesses"][key]
    canon_class = base_pass["canonical_classification"]
    if canon_class in ("coupled_under_parameterized", "coupled_deficient"):
        return "structural_coupling", None
    if canon_fr_rank[cell["fr"]] < canon_dp_rank[cell["dp"]]:
        if canon_class == "redundant_dps":
            return "structural_coupling", None
        return "irreducible_cycle", None
    return "order_only", None


def analyze_document(doc: dict[str, Any]) -> dict[str, Any]:
    """Run full verified and optional worst-case Axiomatic Design analysis."""
    fr_ids = doc["fr_ids"]
    dp_ids = doc["dp_ids"]
    cell_map = doc["cell_map"]
    verified_active = {k for k, c in cell_map.items() if c["status"] == "verified"}
    all_active = set(cell_map.keys())
    uncertain_cells = sorted(
        [{"fr": c["fr"], "dp": c["dp"], "evidence": c["evidence"]} for c in cell_map.values() if c["status"] == "uncertain"],
        key=lambda item: (fr_ids.index(item["fr"]), dp_ids.index(item["dp"])),
    )

    primary = analyze_pass(fr_ids, dp_ids, verified_active)
    worst_case = analyze_pass(fr_ids, dp_ids, all_active) if uncertain_cells else None

    sub_fr_rank = {fr_id: idx for idx, fr_id in enumerate(fr_ids)}
    sub_dp_rank = {dp_id: idx for idx, dp_id in enumerate(dp_ids)}
    canon_fr_rank = {fr_id: idx for idx, fr_id in enumerate(primary["canonical_fr_ids"])}
    canon_dp_rank = {dp_id: idx for idx, dp_id in enumerate(primary["canonical_dp_ids"])}

    submitted_above: list[dict[str, Any]] = []
    canonical_above: list[dict[str, Any]] = []
    required_obs_keys: set[tuple[str, str]] = set()

    for key in sorted(all_active, key=lambda k: (sub_fr_rank[k[0]], sub_dp_rank[k[1]])):
        cell = cell_map[key]
        kind, witness = _classify_above_cell(cell, primary, canon_fr_rank, canon_dp_rank)
        wc_witness = worst_case["cycle_witnesses"].get(key) if worst_case else None
        entry = {
            "fr": cell["fr"],
            "dp": cell["dp"],
            "status": cell["status"],
            "kind": kind,
            "evidence": cell["evidence"],
            "observable_effect": cell["observable_effect"],
            "cycle_witness": witness or wc_witness,
        }
        if sub_fr_rank[cell["fr"]] < sub_dp_rank[cell["dp"]]:
            submitted_above.append(entry)
            required_obs_keys.add(key)
        if canon_fr_rank[cell["fr"]] < canon_dp_rank[cell["dp"]]:
            canonical_above.append(entry)
            required_obs_keys.add(key)

    for pass_res in (primary, worst_case):
        if not pass_res:
            continue
        for block in pass_res["coupled_blocks"]:
            b_frs, b_dps = set(block["frs"]), set(block["dps"])
            pair_set = set(zip(block["frs"], block["dps"]))
            for key in all_active:
                if key[0] in b_frs and key[1] in b_dps and key not in pair_set:
                    required_obs_keys.add(key)
        if pass_res["hall_witness"]:
            h_frs = set(pass_res["hall_witness"]["frs"])
            for key in all_active:
                if key[0] in h_frs and sub_fr_rank[key[0]] != sub_dp_rank[key[1]]:
                    required_obs_keys.add(key)

    missing_obs = [
        {"fr": fr_id, "dp": dp_id, "evidence": cell_map[(fr_id, dp_id)]["evidence"]}
        for fr_id, dp_id in sorted(required_obs_keys, key=lambda k: (sub_fr_rank[k[0]], sub_dp_rank[k[1]]))
        if not cell_map[(fr_id, dp_id)]["observable_effect"]
    ]

    coverage_complete = not uncertain_cells and not missing_obs
    findings: list[dict[str, str]] = []
    if primary["unsatisfied_frs"]:
        findings.append({"code": "unsatisfied_frs", "message": f"Unsatisfied FRs: {', '.join(primary['unsatisfied_frs'])}"})
    if primary["unused_dps"]:
        findings.append({"code": "unused_dps", "message": f"Unused DPs: {', '.join(primary['unused_dps'])}"})
    if primary["canonical_classification"] == "coupled_under_parameterized":
        findings.append({"code": "under_parameterized", "message": f"Under-parameterized: {len(fr_ids)} FRs > {len(dp_ids)} DPs"})
    elif primary["canonical_classification"] == "coupled_deficient":
        findings.append({"code": "hall_deficient", "message": "No bijection from FRs to DPs; Hall witness identifies shared DP bottleneck"})
    elif primary["canonical_classification"] == "redundant_dps":
        findings.append({"code": "redundant_dps", "message": f"Redundant DPs ({', '.join(primary['redundant_dps'])}); reduced shape is {primary['reduced_classification']}"})
    elif primary["canonical_classification"] == "coupled":
        findings.append({"code": "coupled_scc", "message": f"Irreducible coupling in {len(primary['coupled_blocks'])} SCC block(s)"})
    if primary["reordering_needed"]:
        findings.append({"code": "reorder_required", "message": f"Submitted order is {primary['submitted_shape']} but canonical order is {primary['canonical_classification']}"})
    if uncertain_cells:
        findings.append({"code": "uncertain_cells", "message": f"{len(uncertain_cells)} uncertain (?) cell(s) require source verification"})
    if missing_obs:
        findings.append({"code": "missing_observable_effects", "message": f"{len(missing_obs)} coupled or above-diagonal cell(s) lack observable_effect"})

    is_clean = (
        primary["canonical_classification"] in ("diagonal", "lower_triangular")
        and not primary["reordering_needed"]
        and coverage_complete
        and not findings
    )
    status = "clean" if is_clean else ("incomplete" if not coverage_complete else "findings")

    def _public_pass(p: dict[str, Any]) -> dict[str, Any]:
        return {k: v for k, v in p.items() if k != "cycle_witnesses"}

    return {
        "version": 1,
        "status": status,
        "coverage_complete": coverage_complete,
        "meta": doc["meta"],
        "dimensions": {"frs": len(fr_ids), "dps": len(dp_ids), "constraints": len(doc["constraints"])},
        "submitted_shape": primary["submitted_shape"],
        "canonical_classification": primary["canonical_classification"],
        "reordering_needed": primary["reordering_needed"],
        "verified": _public_pass(primary),
        "worst_case": _public_pass(worst_case) if worst_case else None,
        "submitted_above_diagonal": submitted_above,
        "canonical_above_diagonal": canonical_above,
        "uncertain_cells": uncertain_cells,
        "missing_observable_effects": missing_obs,
        "findings": findings,
    }


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""
    parser = Parser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("matrix", type=Path, help="Path to matrix JSON file.")
    parser.add_argument("--compare", type=Path, default=None, help="Optional baseline matrix JSON to verify refactor deltas.")
    parser.add_argument("--format", choices=("json", "markdown"), default="json", help="Output format.")
    args = parser.parse_args(argv)
    try:
        doc = load_matrix(args.matrix)
        report = analyze_document(doc)
        if args.compare is not None:
            before_doc = load_matrix(args.compare)
            before_report = analyze_document(before_doc)
            report["comparison"] = compare_matrices(before_doc, before_report, doc, report)
    except InputError as error:
        print(json.dumps({"error": str(error)}))
        return 2
    except Exception as error:
        print(json.dumps({"error": f"{type(error).__name__}: {error}"}))
        return 2
    if args.format == "markdown":
        print(render_markdown(doc, report))
    else:
        print(json.dumps(report, indent=2))
    comparison = report.get("comparison")
    compare_clean = comparison is None or not comparison["findings"]
    return 0 if report["status"] == "clean" and compare_clean else 1


if __name__ == "__main__":
    sys.exit(main())
