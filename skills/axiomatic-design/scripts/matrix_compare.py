"""Compare baseline and refactored MIT Axiomatic Design matrix reports."""

from __future__ import annotations

from typing import Any

_CLASSIFICATION_RANK: dict[str, int] = {
    "coupled_under_parameterized": 0,
    "coupled_deficient": 1,
    "coupled": 2,
    "redundant_dps": 3,
    "lower_triangular": 4,
    "diagonal": 5,
}


def _above_ledger(report: dict[str, Any]) -> dict[tuple[str, str], dict[str, Any]]:
    rows: dict[tuple[str, str], dict[str, Any]] = {}
    for entry in report["submitted_above_diagonal"] + report["canonical_above_diagonal"]:
        rows.setdefault((entry["fr"], entry["dp"]), entry)
    return rows


def _scc_node_count(report: dict[str, Any]) -> int:
    return sum(len(block["frs"]) for block in report["verified"]["coupled_blocks"])


def _effective_rank(classification: str, reduced: str | None) -> int:
    rank = _CLASSIFICATION_RANK.get(classification, -1)
    if classification == "redundant_dps" and reduced:
        return min(rank, _CLASSIFICATION_RANK.get(reduced, rank))
    return rank


def compare_matrices(
    before_doc: dict[str, Any],
    before_report: dict[str, Any],
    after_doc: dict[str, Any],
    after_report: dict[str, Any],
) -> dict[str, Any]:
    """Compare before/after reports and detect FR drops, new coupling, or uncertainty cheats."""
    before_frs = before_doc["fr_ids"]
    after_frs = after_doc["fr_ids"]
    before_fr_set = set(before_frs)
    after_fr_set = set(after_frs)

    removed_frs = [fr_id for fr_id in before_frs if fr_id not in after_fr_set]
    added_frs = [fr_id for fr_id in after_frs if fr_id not in before_fr_set]
    fr_set_preserved = not removed_frs and not added_frs

    before_above = _above_ledger(before_report)
    after_above = _above_ledger(after_report)

    eliminated = [
        {"fr": key[0], "dp": key[1], "kind": entry["kind"]}
        for key, entry in before_above.items()
        if key not in after_above
    ]
    introduced = [
        {"fr": key[0], "dp": key[1], "kind": entry["kind"]}
        for key, entry in after_above.items()
        if key not in before_above
    ]

    before_scc_nodes = _scc_node_count(before_report)
    after_scc_nodes = _scc_node_count(after_report)
    scc_delta = after_scc_nodes - before_scc_nodes

    before_uncertain_count = len(before_report["uncertain_cells"])
    after_uncertain_count = len(after_report["uncertain_cells"])
    uncertain_delta = after_uncertain_count - before_uncertain_count

    before_uncertain_keys = {(cell["fr"], cell["dp"]) for cell in before_report["uncertain_cells"]}
    newly_uncertain = [
        {"fr": cell["fr"], "dp": cell["dp"]}
        for cell in after_report["uncertain_cells"]
        if (cell["fr"], cell["dp"]) not in before_uncertain_keys
    ]
    before_cells = before_doc["cell_map"]
    after_cells = after_doc["cell_map"]
    downgraded_to_uncertain = [
        item
        for item in newly_uncertain
        if (before_cell := before_cells.get((item["fr"], item["dp"]))) is not None
        and before_cell["status"] == "verified"
    ]
    for key, before_cell in before_cells.items():
        if before_cell["status"] == "verified" and key in after_cells and after_cells[key]["status"] == "uncertain":
            entry = {"fr": key[0], "dp": key[1]}
            if entry not in downgraded_to_uncertain:
                downgraded_to_uncertain.append(entry)

    before_class = before_report["canonical_classification"]
    before_reduced = before_report["verified"]["reduced_classification"]
    after_class = after_report["canonical_classification"]
    after_reduced = after_report["verified"]["reduced_classification"]
    after_still_coupled = after_class.startswith("coupled") or (
        after_class == "redundant_dps" and bool(after_reduced) and str(after_reduced).startswith("coupled")
    )

    findings: list[dict[str, str]] = []
    if removed_frs:
        findings.append({
            "code": "fr_removed",
            "message": f"Original FR(s) missing from after matrix: {', '.join(removed_frs)}",
        })
    if introduced:
        pairs = ", ".join(f"({item['fr']}, {item['dp']})" for item in introduced)
        findings.append({
            "code": "introduced_above_diagonal",
            "message": f"Introduced {len(introduced)} new above-diagonal cell(s): {pairs}",
        })
    if uncertain_delta > 0 or downgraded_to_uncertain or newly_uncertain:
        if downgraded_to_uncertain:
            pairs = ", ".join(f"({item['fr']}, {item['dp']})" for item in downgraded_to_uncertain)
            msg = f"Downgraded previously verified cell(s) to '?': {pairs} (net uncertain delta: {uncertain_delta:+d})"
        elif newly_uncertain:
            pairs = ", ".join(f"({item['fr']}, {item['dp']})" for item in newly_uncertain)
            msg = f"Introduced new '?' cell(s): {pairs} (net uncertain delta: {uncertain_delta:+d})"
        else:
            msg = f"Uncertain ('?') cell count increased by {uncertain_delta:+d}"
        findings.append({"code": "uncertain_increased", "message": msg})
    if after_still_coupled:
        block_count = len(after_report["verified"]["coupled_blocks"])
        detail = f"{after_class} (reduced: {after_reduced})" if after_class == "redundant_dps" else after_class
        findings.append({
            "code": "still_coupled",
            "message": f"After matrix remains {detail} ({block_count} SCC block(s))",
        })

    before_rank = _effective_rank(before_class, before_reduced)
    after_rank = _effective_rank(after_class, after_reduced)
    no_cheats_or_regressions = (
        not removed_frs and not introduced and uncertain_delta <= 0 and not downgraded_to_uncertain and not newly_uncertain
    )
    improved = bool(
        no_cheats_or_regressions
        and (
            after_rank > before_rank
            or (after_rank == before_rank and (scc_delta < 0 or (bool(eliminated) and not after_report["reordering_needed"])))
        )
    )

    return {
        "before_classification": before_class,
        "after_classification": after_class,
        "before_submitted_shape": before_report["submitted_shape"],
        "after_submitted_shape": after_report["submitted_shape"],
        "fr_set_preserved": fr_set_preserved,
        "removed_frs": removed_frs,
        "added_frs": added_frs,
        "eliminated_above_diagonal": eliminated,
        "introduced_above_diagonal": introduced,
        "downgraded_to_uncertain": downgraded_to_uncertain,
        "scc_delta": scc_delta,
        "uncertain_delta": uncertain_delta,
        "improved": improved,
        "findings": findings,
    }
