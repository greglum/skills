"""Graph matching, Hall witness, degree-1 peeling, and Tarjan SCC classification."""

from __future__ import annotations

import heapq
from collections import deque
from typing import Any


def _max_bipartite_matching(
    fr_ids: list[str],
    dp_ids: list[str],
    active: set[tuple[str, str]],
) -> dict[str, str]:
    """Compute a maximum FR->DP matching using Kuhn's DFS, preferring same-index pairs."""
    fr_adj: dict[str, list[str]] = {}
    for row_idx, fr_id in enumerate(fr_ids):
        neighbors: list[str] = []
        if row_idx < len(dp_ids) and (fr_id, dp_ids[row_idx]) in active:
            neighbors.append(dp_ids[row_idx])
        for dp_id in dp_ids:
            if (fr_id, dp_id) in active and dp_id not in neighbors:
                neighbors.append(dp_id)
        fr_adj[fr_id] = neighbors

    dp_to_fr: dict[str, str] = {}
    fr_to_dp: dict[str, str] = {}
    for row_idx, fr_id in enumerate(fr_ids):
        if row_idx < len(dp_ids):
            dp_id = dp_ids[row_idx]
            if (fr_id, dp_id) in active and dp_id not in dp_to_fr:
                dp_to_fr[dp_id] = fr_id
                fr_to_dp[fr_id] = dp_id

    def _augment(fr_id: str, visited_dps: set[str]) -> bool:
        for dp_id in fr_adj[fr_id]:
            if dp_id in visited_dps:
                continue
            visited_dps.add(dp_id)
            prev_fr = dp_to_fr.get(dp_id)
            if prev_fr is None or _augment(prev_fr, visited_dps):
                dp_to_fr[dp_id] = fr_id
                fr_to_dp[fr_id] = dp_id
                return True
        return False

    for fr_id in fr_ids:
        if fr_id not in fr_to_dp:
            _augment(fr_id, set())
    return fr_to_dp


def _hall_witness(
    fr_ids: list[str],
    dp_ids: list[str],
    active: set[tuple[str, str]],
    fr_to_dp: dict[str, str],
) -> dict[str, list[str]] | None:
    """Return a minimal violating subset {frs, dps} with len(dps) < len(frs) when match < len(fr_ids)."""
    if len(fr_to_dp) == len(fr_ids):
        return None
    dp_to_fr = {dp_id: fr_id for fr_id, dp_id in fr_to_dp.items()}
    unmatched = next(fr_id for fr_id in fr_ids if fr_id not in fr_to_dp)
    seen_frs: set[str] = {unmatched}
    seen_dps: set[str] = set()
    queue: deque[str] = deque([unmatched])
    while queue:
        cur_fr = queue.popleft()
        for dp_id in dp_ids:
            if (cur_fr, dp_id) in active and dp_id not in seen_dps:
                seen_dps.add(dp_id)
                owner = dp_to_fr.get(dp_id)
                if owner is not None and owner not in seen_frs:
                    seen_frs.add(owner)
                    queue.append(owner)
    return {
        "frs": [fr_id for fr_id in fr_ids if fr_id in seen_frs],
        "dps": [dp_id for dp_id in dp_ids if dp_id in seen_dps],
    }


def _submitted_shape(
    fr_ids: list[str],
    dp_ids: list[str],
    active: set[tuple[str, str]],
    unsatisfied_frs: list[str],
    unused_dps: list[str],
) -> str:
    m, n = len(fr_ids), len(dp_ids)
    if m > n:
        return "under_parameterized"
    if n > m:
        return "redundant"
    if unsatisfied_frs or unused_dps:
        return "incomplete_mapping"
    if any((fr_ids[idx], dp_ids[idx]) not in active for idx in range(m)):
        return "zero_diagonal"
    fr_pos = {fr_id: idx for idx, fr_id in enumerate(fr_ids)}
    dp_pos = {dp_id: idx for idx, dp_id in enumerate(dp_ids)}
    has_above = any(fr_pos[fr_id] < dp_pos[dp_id] for fr_id, dp_id in active)
    has_below = any(fr_pos[fr_id] > dp_pos[dp_id] for fr_id, dp_id in active)
    if not has_above and not has_below:
        return "diagonal"
    if not has_above:
        return "lower_triangular"
    if not has_below:
        return "upper_triangular"
    return "non_triangular"


def _tarjan_sccs(nodes: list[str], adj: dict[str, list[str]]) -> list[list[str]]:
    index_counter = 0
    indices: dict[str, int] = {}
    lowlink: dict[str, int] = {}
    stack: list[str] = []
    on_stack: set[str] = set()
    sccs: list[list[str]] = []

    def _strongconnect(node: str) -> None:
        nonlocal index_counter
        indices[node] = index_counter
        lowlink[node] = index_counter
        index_counter += 1
        stack.append(node)
        on_stack.add(node)
        for nxt in adj[node]:
            if nxt not in indices:
                _strongconnect(nxt)
                lowlink[node] = min(lowlink[node], lowlink[nxt])
            elif nxt in on_stack:
                lowlink[node] = min(lowlink[node], indices[nxt])
        if lowlink[node] == indices[node]:
            comp: list[str] = []
            while True:
                member = stack.pop()
                on_stack.remove(member)
                comp.append(member)
                if member == node:
                    break
            sccs.append(comp)

    for node in nodes:
        if node not in indices:
            _strongconnect(node)
    return sccs


def _topological_sccs(
    nodes: list[str],
    node_rank: dict[str, int],
    adj: dict[str, list[str]],
) -> list[list[str]]:
    raw_sccs = _tarjan_sccs(nodes, adj)
    sccs = [sorted(comp, key=lambda n: node_rank[n]) for comp in raw_sccs]
    scc_of = {node: idx for idx, comp in enumerate(sccs) for node in comp}
    dag_adj: dict[int, set[int]] = {idx: set() for idx in range(len(sccs))}
    indeg: dict[int, int] = {idx: 0 for idx in range(len(sccs))}
    for src in nodes:
        s_src = scc_of[src]
        for dst in adj[src]:
            s_dst = scc_of[dst]
            if s_src != s_dst and s_dst not in dag_adj[s_src]:
                dag_adj[s_src].add(s_dst)
                indeg[s_dst] += 1
    heap: list[tuple[int, int]] = [
        (node_rank[comp[0]], idx) for idx, comp in enumerate(sccs) if indeg[idx] == 0
    ]
    heapq.heapify(heap)
    ordered: list[list[str]] = []
    while heap:
        _, idx = heapq.heappop(heap)
        ordered.append(sccs[idx])
        for nxt in sorted(dag_adj[idx]):
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                heapq.heappush(heap, (node_rank[sccs[nxt][0]], nxt))
    return ordered


def _shortest_cycle_witness(
    src_fr: str,
    dst_fr: str,
    adj: dict[str, list[str]],
    pair_label: dict[str, str],
    fr_to_dp: dict[str, str],
) -> dict[str, Any]:
    """Find shortest path src_fr -> ... -> dst_fr in G_core and close via (dst_fr -> src_fr)."""
    parent: dict[str, str | None] = {src_fr: None}
    queue: deque[str] = deque([src_fr])
    while queue:
        cur = queue.popleft()
        if cur == dst_fr:
            break
        for nxt in adj[cur]:
            if nxt not in parent:
                parent[nxt] = cur
                queue.append(nxt)
    path: list[str] = []
    cur_node: str | None = dst_fr if dst_fr in parent else None
    while cur_node is not None:
        path.append(cur_node)
        cur_node = parent[cur_node]
    path.reverse()
    edges = [{"fr": path[idx + 1], "dp": fr_to_dp[path[idx]]} for idx in range(len(path) - 1)]
    edges.append({"fr": src_fr, "dp": fr_to_dp[dst_fr]})
    labels = [pair_label[node] for node in path] + [pair_label[src_fr]]
    return {
        "nodes": labels,
        "edges": edges,
        "summary": " -> ".join(labels),
    }


def _analyze_square(
    fr_ids: list[str],
    dp_ids: list[str],
    active: set[tuple[str, str]],
    fr_to_dp: dict[str, str],
    submitted_fr_rank: dict[str, int],
) -> dict[str, Any]:
    rem_frs = list(fr_ids)
    rem_dps = list(dp_ids)
    prefix: list[tuple[str, str]] = []
    suffix: list[tuple[str, str]] = []
    while rem_frs:
        peeled = False
        for fr_id in rem_frs:
            choices = [dp_id for dp_id in rem_dps if (fr_id, dp_id) in active]
            if len(choices) == 1:
                dp_id = choices[0]
                prefix.append((fr_id, dp_id))
                rem_frs.remove(fr_id)
                rem_dps.remove(dp_id)
                peeled = True
                break
        if peeled:
            continue
        for dp_id in reversed(rem_dps):
            choices = [fr_id for fr_id in rem_frs if (fr_id, dp_id) in active]
            if len(choices) == 1:
                fr_id = choices[0]
                suffix.insert(0, (fr_id, dp_id))
                rem_frs.remove(fr_id)
                rem_dps.remove(dp_id)
                peeled = True
                break
        if not peeled:
            break

    if not rem_frs:
        canonical_pairs = prefix + suffix
        c_fr = {fr_id: idx for idx, (fr_id, _) in enumerate(canonical_pairs)}
        c_dp = {dp_id: idx for idx, (_, dp_id) in enumerate(canonical_pairs)}
        has_below = any(c_fr[fr_id] > c_dp[dp_id] for fr_id, dp_id in active)
        return {
            "classification": "lower_triangular" if has_below else "diagonal",
            "canonical_pairs": canonical_pairs,
            "coupled_blocks": [],
            "cycle_witnesses": {},
        }

    rem_dp_set = set(rem_dps)
    keep_diag = all(
        submitted_fr_rank[fr_id] < len(dp_ids)
        and dp_ids[submitted_fr_rank[fr_id]] in rem_dp_set
        and (fr_id, dp_ids[submitted_fr_rank[fr_id]]) in active
        for fr_id in rem_frs
    )
    if keep_diag:
        core_match = {fr_id: dp_ids[submitted_fr_rank[fr_id]] for fr_id in rem_frs}
    else:
        core_match = {fr_id: fr_to_dp[fr_id] for fr_id in rem_frs}

    dp_owner = {dp_id: fr_id for fr_id, dp_id in core_match.items()}
    adj: dict[str, list[str]] = {fr_id: [] for fr_id in rem_frs}
    for src_fr in rem_frs:
        src_dp = core_match[src_fr]
        for dst_fr in rem_frs:
            if dst_fr != src_fr and (dst_fr, src_dp) in active:
                adj[src_fr].append(dst_fr)

    ordered_sccs = _topological_sccs(rem_frs, submitted_fr_rank, adj)
    ordered_core: list[tuple[str, str]] = []
    coupled_blocks: list[dict[str, Any]] = []
    scc_lookup: dict[str, int] = {}
    for scc_idx, comp in enumerate(ordered_sccs):
        for fr_id in comp:
            scc_lookup[fr_id] = scc_idx
            ordered_core.append((fr_id, core_match[fr_id]))
        if len(comp) >= 2:
            coupled_blocks.append({
                "frs": list(comp),
                "dps": [core_match[fr_id] for fr_id in comp],
                "pairs": [f"{fr_id}/{core_match[fr_id]}" for fr_id in comp],
            })

    canonical_pairs = prefix + ordered_core + suffix
    c_fr = {fr_id: idx for idx, (fr_id, _) in enumerate(canonical_pairs)}
    c_dp = {dp_id: idx for idx, (_, dp_id) in enumerate(canonical_pairs)}
    pair_label = {fr_id: f"{fr_id}/{core_match[fr_id]}" for fr_id in rem_frs}
    cycle_witnesses: dict[tuple[str, str], dict[str, Any]] = {}
    for fr_id, dp_id in active:
        if fr_id in scc_lookup and dp_id in dp_owner:
            partner_fr = dp_owner[dp_id]
            if partner_fr != fr_id and scc_lookup[fr_id] == scc_lookup[partner_fr] and c_fr[fr_id] < c_dp[dp_id]:
                cycle_witnesses[(fr_id, dp_id)] = _shortest_cycle_witness(
                    fr_id, partner_fr, adj, pair_label, core_match
                )

    return {
        "classification": "coupled",
        "canonical_pairs": canonical_pairs,
        "coupled_blocks": coupled_blocks,
        "cycle_witnesses": cycle_witnesses,
    }


def analyze_pass(
    fr_ids: list[str],
    dp_ids: list[str],
    active: set[tuple[str, str]],
) -> dict[str, Any]:
    """Run bipartite matching, Hall deficiency, peeling, and SCC analysis on active cells."""
    m, n = len(fr_ids), len(dp_ids)
    fr_rank = {fr_id: idx for idx, fr_id in enumerate(fr_ids)}
    unsatisfied_frs = [fr_id for fr_id in fr_ids if not any((fr_id, dp_id) in active for dp_id in dp_ids)]
    unused_dps = [dp_id for dp_id in dp_ids if not any((fr_id, dp_id) in active for fr_id in fr_ids)]
    dim_rel = "square" if m == n else ("under_parameterized" if m > n else "redundant")
    sub_shape = _submitted_shape(fr_ids, dp_ids, active, unsatisfied_frs, unused_dps)

    matching = _max_bipartite_matching(fr_ids, dp_ids, active)
    witness = _hall_witness(fr_ids, dp_ids, active, matching)
    reduced_classification: str | None = None
    redundant_dps: list[str] = []
    coupled_blocks: list[dict[str, Any]] = []
    cycle_witnesses: dict[tuple[str, str], dict[str, Any]] = {}

    if m > n:
        canon_class = "coupled_under_parameterized"
        canon_frs, canon_dps = list(fr_ids), list(dp_ids)
        canon_pairs: list[tuple[str, str]] = []
    elif len(matching) < m:
        canon_class = "coupled_deficient"
        canon_frs, canon_dps = list(fr_ids), list(dp_ids)
        canon_pairs = []
    elif n > m:
        canon_class = "redundant_dps"
        matched_set = set(matching.values())
        matched_dps = [dp_id for dp_id in dp_ids if dp_id in matched_set]
        redundant_dps = [dp_id for dp_id in dp_ids if dp_id not in matched_set]
        sub_active = {(fr_id, dp_id) for fr_id, dp_id in active if dp_id in matched_set}
        sq = _analyze_square(fr_ids, matched_dps, sub_active, matching, fr_rank)
        reduced_classification = sq["classification"]
        coupled_blocks = sq["coupled_blocks"]
        cycle_witnesses = sq["cycle_witnesses"]
        canon_pairs = sq["canonical_pairs"]
        canon_frs = [fr_id for fr_id, _ in canon_pairs]
        canon_dps = [dp_id for _, dp_id in canon_pairs] + redundant_dps
    else:
        sq = _analyze_square(fr_ids, dp_ids, active, matching, fr_rank)
        canon_class = sq["classification"]
        coupled_blocks = sq["coupled_blocks"]
        cycle_witnesses = sq["cycle_witnesses"]
        canon_pairs = sq["canonical_pairs"]
        canon_frs = [fr_id for fr_id, _ in canon_pairs]
        canon_dps = [dp_id for _, dp_id in canon_pairs]

    reordering_needed = bool(
        m == n and len(matching) == m and (canon_frs != fr_ids or canon_dps != dp_ids)
    )
    return {
        "dimension_relation": dim_rel,
        "submitted_shape": sub_shape,
        "canonical_classification": canon_class,
        "reduced_classification": reduced_classification,
        "reordering_needed": reordering_needed,
        "canonical_fr_ids": canon_frs,
        "canonical_dp_ids": canon_dps,
        "canonical_pairs": [{"fr": fr_id, "dp": dp_id} for fr_id, dp_id in canon_pairs],
        "matching": matching,
        "hall_witness": witness,
        "unsatisfied_frs": unsatisfied_frs,
        "unused_dps": unused_dps,
        "redundant_dps": redundant_dps,
        "coupled_blocks": coupled_blocks,
        "cycle_witnesses": cycle_witnesses,
    }
