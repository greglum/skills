"""Markdown formatter for MIT Axiomatic Design matrix reports."""

from __future__ import annotations

from typing import Any


def _md_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\r\n", " ").replace("\r", " ").replace("\n", " ")


def _render_matrix_table(
    fr_ids: list[str],
    dp_ids: list[str],
    cell_map: dict[tuple[str, str], dict[str, Any]],
) -> list[str]:
    lines = [
        "| FR \\ DP | " + " | ".join(_md_cell(dp_id) for dp_id in dp_ids) + " |",
        "| --- | " + " | ".join("---" for _ in dp_ids) + " |",
    ]
    for fr_id in fr_ids:
        marks = []
        for dp_id in dp_ids:
            cell = cell_map.get((fr_id, dp_id))
            marks.append("." if cell is None else ("?" if cell["status"] == "uncertain" else "X"))
        lines.append(f"| **{_md_cell(fr_id)}** | " + " | ".join(marks) + " |")
    return lines


def render_markdown(doc: dict[str, Any], report: dict[str, Any]) -> str:
    """Render named FR/DP tables, matrices, verdict, and above-diagonal coupling ledger."""
    out: list[str] = ["## MIT Axiomatic Design Analysis", ""]
    meta = doc["meta"]
    if meta:
        parts = [f"**{k.title()}:** {_md_cell(v)}" for k, v in meta.items()]
        out.append(" | ".join(parts))
        out.append("")

    out.extend(["### 1. Functional Requirements (FRs)", "", "| ID | Functional Requirement | Source |", "| --- | --- | --- |"])
    for item in doc["frs"]:
        out.append(f"| `{_md_cell(item['id'])}` | {_md_cell(item['name'])} | {_md_cell(', '.join(item['source']))} |")
    out.append("")

    out.extend(["### 2. Design Parameters (DPs)", "", "| ID | Design Parameter | Source |", "| --- | --- | --- |"])
    for item in doc["dps"]:
        out.append(f"| `{_md_cell(item['id'])}` | {_md_cell(item['name'])} | {_md_cell(', '.join(item['source']))} |")
    out.append("")

    if doc["constraints"]:
        out.extend(["### 3. Constraints", "", "| ID | Constraint | Source |", "| --- | --- | --- |"])
        for item in doc["constraints"]:
            src = ", ".join(item["source"]) if item["source"] else "-"
            out.append(f"| `{_md_cell(item['id'])}` | {_md_cell(item['name'])} | {_md_cell(src)} |")
        out.append("")

    out.extend(["### 4. Design Matrix [A] (Submitted Order)", ""])
    out.extend(_render_matrix_table(doc["fr_ids"], doc["dp_ids"], doc["cell_map"]))
    out.append("")

    v = report["verified"]
    if report["reordering_needed"] and v["canonical_fr_ids"] and v["canonical_dp_ids"]:
        out.extend(["### 5. Canonical Design Matrix [A'] (Reordered)", ""])
        out.extend(_render_matrix_table(v["canonical_fr_ids"], v["canonical_dp_ids"], doc["cell_map"]))
        out.append("")

    out.extend([
        "### Shape Verdict",
        "",
        f"- **Dimensions:** {report['dimensions']['frs']} FRs x {report['dimensions']['dps']} DPs ({v['dimension_relation']})",
        f"- **Submitted Shape:** `{report['submitted_shape']}`",
        f"- **Canonical Classification:** `{report['canonical_classification']}`",
        f"- **Lower-Triangular or Diagonal:** {'yes' if report['canonical_classification'] in ('diagonal', 'lower_triangular') else 'no'}",
    ])
    if v["reduced_classification"]:
        out.append(f"- **Reduced Classification (after dropping redundant DPs {', '.join(v['redundant_dps'])}):** `{v['reduced_classification']}`")
    if report["worst_case"]:
        out.append(f"- **Worst-Case Classification (including '?' cells):** `{report['worst_case']['canonical_classification']}`")
    if v["coupled_blocks"]:
        blocks = "; ".join(", ".join(block["pairs"]) for block in v["coupled_blocks"])
        out.append(f"- **Coupled SCC Blocks:** {blocks}")
    if v["hall_witness"]:
        hw = v["hall_witness"]
        out.append(f"- **Hall Witness:** FRs [{', '.join(hw['frs'])}] share only DPs [{', '.join(hw['dps'])}]")
    if v["unsatisfied_frs"]:
        out.append(f"- **Unsatisfied FRs:** {', '.join(v['unsatisfied_frs'])}")
    if v["unused_dps"]:
        out.append(f"- **Unused DPs:** {', '.join(v['unused_dps'])}")
    out.append("")

    out.extend(["### Above-Diagonal Coupling Ledger", ""])
    ledger_rows: dict[tuple[str, str], dict[str, Any]] = {}
    for entry in report["submitted_above_diagonal"] + report["canonical_above_diagonal"]:
        ledger_rows.setdefault((entry["fr"], entry["dp"]), entry)
    if not ledger_rows:
        out.append("None (0 above-diagonal cells).")
    else:
        out.extend([
            "| Cell (FR, DP) | Kind | Cycle / Earlier-DP Link | Source Evidence | Observable Effect on DP Change |",
            "| --- | --- | --- | --- | --- |",
        ])
        for entry in ledger_rows.values():
            link = entry["cycle_witness"]["summary"] if entry["cycle_witness"] else "-"
            obs = entry["observable_effect"] or "MISSING"
            out.append(
                f"| `({_md_cell(entry['fr'])}, {_md_cell(entry['dp'])})` | `{entry['kind']}` | "
                f"{_md_cell(link)} | {_md_cell(entry['evidence'])} | {_md_cell(obs)} |"
            )
    extra_coupled_rows: list[tuple[str, str, dict[str, Any]]] = []
    sub_fr_rank = {fr_id: idx for idx, fr_id in enumerate(doc["fr_ids"])}
    sub_dp_rank = {dp_id: idx for idx, dp_id in enumerate(doc["dp_ids"])}
    seen_extra: set[tuple[str, str]] = set(ledger_rows)
    for pass_data in (v, report.get("worst_case")):
        if not pass_data:
            continue
        for block in pass_data["coupled_blocks"]:
            b_frs, b_dps = set(block["frs"]), set(block["dps"])
            pair_set = set(zip(block["frs"], block["dps"]))
            for key, cell in doc["cell_map"].items():
                if key[0] in b_frs and key[1] in b_dps and key not in pair_set and key not in seen_extra:
                    seen_extra.add(key)
                    extra_coupled_rows.append((key[0], key[1], cell))
        if pass_data["hall_witness"]:
            h_frs = set(pass_data["hall_witness"]["frs"])
            for key, cell in doc["cell_map"].items():
                if key[0] in h_frs and sub_fr_rank[key[0]] != sub_dp_rank[key[1]] and key not in seen_extra:
                    seen_extra.add(key)
                    extra_coupled_rows.append((key[0], key[1], cell))
    if extra_coupled_rows:
        extra_coupled_rows.sort(key=lambda row: (sub_fr_rank[row[0]], sub_dp_rank[row[1]]))
        out.extend(["", "**Coupled Off-Diagonal & Bottleneck Evidence:**"])
        for fr_id, dp_id, cell in extra_coupled_rows:
            obs = cell["observable_effect"] or "MISSING"
            out.append(f"- `({_md_cell(fr_id)}, {_md_cell(dp_id)})`: {_md_cell(cell['evidence'])} | {_md_cell(obs)}")
    if report["missing_observable_effects"]:
        out.extend(["", "**Missing Observable Effects:**"])
        for item in report["missing_observable_effects"]:
            out.append(f"- `({_md_cell(item['fr'])}, {_md_cell(item['dp'])})` ({_md_cell(item['evidence'])})")
    comp = report.get("comparison")
    if comp is not None:
        eliminated = ", ".join(f"`({_md_cell(e['fr'])}, {_md_cell(e['dp'])})`" for e in comp["eliminated_above_diagonal"]) or "none"
        introduced = ", ".join(f"`({_md_cell(e['fr'])}, {_md_cell(e['dp'])})`" for e in comp["introduced_above_diagonal"]) or "none"
        out.extend([
            "",
            "### Before vs After Comparison",
            "",
            f"- **Classification Transition:** `{comp['before_classification']}` -> `{comp['after_classification']}`",
            f"- **FR Set Preserved:** {'yes' if comp['fr_set_preserved'] else 'no'}",
            f"- **Eliminated Above-Diagonal Cells:** {eliminated}",
            f"- **Introduced Above-Diagonal Cells:** {introduced}",
            f"- **Coupled SCC FR Delta:** {comp['scc_delta']:+d}",
            f"- **Uncertain Cell Delta:** {comp['uncertain_delta']:+d}",
            f"- **Improved Without Regression:** {'yes' if comp['improved'] else 'no'}",
        ])
        if comp["removed_frs"]:
            out.append(f"- **Removed FRs:** {_md_cell(', '.join(comp['removed_frs']))}")
        if comp["added_frs"]:
            out.append(f"- **Added FRs:** {_md_cell(', '.join(comp['added_frs']))}")
        if comp["findings"]:
            out.append("- **Comparison Findings:**")
            for finding in comp["findings"]:
                out.append(f"  - `{finding['code']}`: {_md_cell(finding['message'])}")
        else:
            out.append("- **Comparison Findings:** none")
    out.append("")
    return "\n".join(out)
