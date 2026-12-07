"""Pure Condorcet, Borda, self/family exclusion, and rubric scoring for jedi-council."""

from __future__ import annotations

import math
from typing import Any

from council_io import CouncilInputError

RUBRIC_KEYS = ("correctness_evidence", "simplicity", "risk_reversibility", "execution_clarity")


def _is_excluded(
    label: str,
    reviewer: str,
    owner_by_label: dict[str, str],
    family_by_label: dict[str, str],
    family_by_advisor: dict[str, str],
    exclude_self: bool,
    exclude_same_family: bool,
) -> bool:
    if exclude_self and owner_by_label.get(label) == reviewer:
        return True
    if exclude_same_family:
        rev_fam = family_by_advisor.get(reviewer)
        lbl_fam = family_by_label.get(label)
        if rev_fam and lbl_fam and rev_fam == lbl_fam:
            return True
    return False


def score_rankings(
    labels: list[str],
    ballots: list[dict[str, Any]],
    owner_by_label: dict[str, str],
    family_by_label: dict[str, str],
    family_by_advisor: dict[str, str],
    *,
    exclude_self: bool,
    exclude_same_family: bool = False,
) -> tuple[dict[str, int], dict[str, dict[str, int]], int]:
    """Compute Borda totals and pairwise win counts under seat or family exclusion."""
    borda = {lbl: 0 for lbl in labels}
    wins = {a: {b: 0 for b in labels if b != a} for a in labels}
    active_ballots = 0

    for ballot in ballots:
        reviewer = ballot["reviewer_id"]
        ranking = [
            lbl for lbl in ballot["ranking"]
            if not _is_excluded(
                lbl, reviewer, owner_by_label, family_by_label, family_by_advisor, exclude_self, exclude_same_family
            )
        ]
        if len(ranking) < 2:
            continue
        active_ballots += 1
        span = len(ranking)
        for pos, lbl in enumerate(ranking):
            borda[lbl] += span - 1 - pos
        for i in range(span):
            higher = ranking[i]
            for j in range(i + 1, span):
                lower = ranking[j]
                wins[higher][lower] += 1
    return borda, wins, active_ballots


def compute_self_bias_deltas(
    labels: list[str],
    ballots: list[dict[str, Any]],
    owner_by_label: dict[str, str],
) -> dict[str, float | None]:
    """Measure normalized own-ballot score minus mean peer normalized score in [-1.0, 1.0]."""
    own_norm: dict[str, float] = {}
    peer_norms: dict[str, list[float]] = {lbl: [] for lbl in labels}
    span = len(labels)
    denom = max(span - 1, 1)

    for ballot in ballots:
        reviewer = ballot["reviewer_id"]
        for pos, lbl in enumerate(ballot["ranking"]):
            norm = (span - 1 - pos) / denom
            if owner_by_label.get(lbl) == reviewer:
                own_norm[lbl] = norm
            else:
                peer_norms[lbl].append(norm)

    deltas: dict[str, float | None] = {}
    for lbl in labels:
        if lbl in own_norm and peer_norms[lbl]:
            peer_mean = sum(peer_norms[lbl]) / len(peer_norms[lbl])
            deltas[lbl] = round(own_norm[lbl] - peer_mean, 3)
        else:
            deltas[lbl] = None
    return deltas


def find_condorcet_winner(labels: list[str], wins: dict[str, dict[str, int]]) -> tuple[str | None, bool, list[str]]:
    """Return (condorcet_winner, has_cycle, cycle_members) from a pairwise win matrix."""
    if len(labels) < 2:
        return (labels[0] if labels else None), False, []
    has_any_comparison = any(
        wins[a][b] > 0 or wins[b][a] > 0
        for a in labels for b in labels if a != b
    )
    if not has_any_comparison:
        return None, False, []
    for cand in labels:
        if all(wins[cand][other] > wins[other][cand] for other in labels if other != cand):
            return cand, False, []

    directed: dict[str, set[str]] = {lbl: set() for lbl in labels}
    for a in labels:
        for b in labels:
            if a != b and wins[a][b] > wins[b][a]:
                directed[a].add(b)

    cycle_members: set[str] = set()
    for start in labels:
        stack: list[tuple[str, list[str]]] = [(start, [start])]
        seen: set[str] = set()
        while stack:
            node, path = stack.pop()
            for nxt in directed[node]:
                if nxt == start and len(path) >= 2:
                    cycle_members.update(path)
                elif nxt not in seen and nxt not in path:
                    seen.add(nxt)
                    stack.append((nxt, path + [nxt]))
    ordered_cycle = sorted(cycle_members)
    return None, bool(ordered_cycle), ordered_cycle


def compute_rubric_averages(
    labels: list[str],
    ballots: list[dict[str, Any]],
    owner_by_label: dict[str, str],
    family_by_label: dict[str, str],
    family_by_advisor: dict[str, str],
    *,
    exclude_self: bool,
    exclude_same_family: bool = False,
) -> dict[str, dict[str, float]]:
    """Validate finite 1..5 rubric scores and average per proposal across active ballots."""
    totals: dict[str, dict[str, list[float]]] = {lbl: {k: [] for k in RUBRIC_KEYS} for lbl in labels}
    for b_idx, ballot in enumerate(ballots):
        reviewer = ballot["reviewer_id"]
        scores = ballot.get("rubric_scores")
        if scores is None:
            continue
        if not isinstance(scores, dict):
            raise CouncilInputError(f"ballots[{b_idx}]: 'rubric_scores' must be an object")
        for lbl, criteria in scores.items():
            if lbl not in totals:
                raise CouncilInputError(f"ballots[{b_idx}].rubric_scores: unknown label '{lbl}'")
            if not isinstance(criteria, dict):
                raise CouncilInputError(f"ballots[{b_idx}].rubric_scores['{lbl}'] must be an object")
            excluded = _is_excluded(
                lbl, reviewer, owner_by_label, family_by_label, family_by_advisor, exclude_self, exclude_same_family
            )
            for key, val in criteria.items():
                if key not in RUBRIC_KEYS:
                    continue
                if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val):
                    raise CouncilInputError(
                        f"ballots[{b_idx}].rubric_scores['{lbl}']['{key}'] must be a finite number in [1, 5]"
                    )
                if not (1.0 <= float(val) <= 5.0):
                    raise CouncilInputError(
                        f"ballots[{b_idx}].rubric_scores['{lbl}']['{key}']={val} out of range [1, 5]"
                    )
                if not excluded:
                    totals[lbl][key].append(float(val))
    averages: dict[str, dict[str, float]] = {}
    for lbl in labels:
        row: dict[str, float] = {}
        all_vals: list[float] = []
        for key in RUBRIC_KEYS:
            vals = totals[lbl][key]
            if vals:
                row[key] = round(sum(vals) / len(vals), 2)
                all_vals.extend(vals)
        if all_vals:
            row["overall_mean"] = round(sum(all_vals) / len(all_vals), 2)
        averages[lbl] = row
    return averages
