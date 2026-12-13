"""Split-door action validation, parent authority verification, and action-level classification."""

from __future__ import annotations

from typing import Any

from council_io import CouncilInputError, format_verification_warning, require_non_empty_str

ACTION_DOORS = frozenset({"two_way", "one_way"})
AUTHORITY_MODES = frozenset({"execute", "review_only"})
AUTHORITY_TOP_KEYS = frozenset({"mode", "authorized_targets"})
AUTHORITY_TARGET_KEYS = frozenset({"operation", "target", "user_message_ref", "quote"})
WILDCARD_TOKENS = frozenset({"*", "?", "all", "any"})


def _is_wildcard(text: str) -> bool:
    lowered = text.strip().lower()
    return lowered in WILDCARD_TOKENS or "*" in lowered or "?" in lowered


def _validate_depends_on(raw_deps: Any, ctx: str) -> list[str]:
    if raw_deps is None:
        return []
    if not isinstance(raw_deps, list) or not all(isinstance(d, str) and d.strip() for d in raw_deps):
        raise CouncilInputError(f"{ctx}: 'depends_on' must be a list of non-empty action ID strings")
    deps: list[str] = []
    seen: set[str] = set()
    for dep in raw_deps:
        cleaned = dep.strip()
        if cleaned not in seen:
            seen.add(cleaned)
            deps.append(cleaned)
    return deps


def topological_action_order(actions: list[dict[str, Any]], ctx: str) -> list[dict[str, Any]]:
    """Return actions in dependency-first topological order or raise CouncilInputError on cycles."""
    by_id = {act["id"]: act for act in actions}
    state: dict[str, int] = {act["id"]: 0 for act in actions}
    ordered: list[dict[str, Any]] = []

    def visit(aid: str) -> None:
        cur = state[aid]
        if cur == 1:
            raise CouncilInputError(f"{ctx}: dependency cycle involving action '{aid}'")
        if cur == 2:
            return
        state[aid] = 1
        for dep in by_id[aid]["depends_on"]:
            if dep == aid:
                raise CouncilInputError(f"{ctx}: action '{aid}' cannot depend on itself")
            if dep not in by_id:
                raise CouncilInputError(f"{ctx}: action '{aid}' depends on unknown action '{dep}'")
            visit(dep)
        state[aid] = 2
        ordered.append(by_id[aid])

    for act in actions:
        visit(act["id"])
    return ordered


def validate_actions(
    raw_actions: Any,
    proposal_door: str,
    ctx: str,
    *,
    required: bool,
) -> list[dict[str, Any]]:
    """Validate action DAG, unique IDs, non-wildcard ops/targets, and proposal door consistency."""
    if raw_actions is None or (not required and raw_actions == []):
        if required or proposal_door == "mixed":
            raise CouncilInputError(f"{ctx}: 'actions' must be a non-empty list")
        return []
    if not isinstance(raw_actions, list) or not raw_actions:
        raise CouncilInputError(f"{ctx}: 'actions' must be a non-empty list")

    cleaned: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for idx, raw in enumerate(raw_actions):
        a_ctx = f"{ctx}.actions[{idx}]"
        if not isinstance(raw, dict):
            raise CouncilInputError(f"{a_ctx} must be an object")
        action_id = require_non_empty_str(raw, "id", a_ctx)
        if action_id in seen_ids:
            raise CouncilInputError(f"{ctx}: duplicate action id '{action_id}'")
        seen_ids.add(action_id)
        operation = require_non_empty_str(raw, "operation", a_ctx).lower()
        target = require_non_empty_str(raw, "target", a_ctx)
        if _is_wildcard(operation) or _is_wildcard(target):
            raise CouncilInputError(f"{a_ctx}: wildcard operation or target is not allowed")
        door = require_non_empty_str(raw, "door_type", a_ctx).lower()
        if door not in ACTION_DOORS:
            raise CouncilInputError(f"{a_ctx}: invalid action door_type '{door}'")
        deps = _validate_depends_on(raw.get("depends_on"), a_ctx)
        summary = str(raw.get("summary", "")).strip()
        cleaned.append({
            "id": action_id,
            "operation": operation,
            "target": target,
            "door_type": door,
            "depends_on": deps,
            "summary": summary,
        })

    ordered = topological_action_order(cleaned, ctx)
    action_doors = {act["door_type"] for act in ordered}
    if proposal_door == "two_way" and "one_way" in action_doors:
        raise CouncilInputError(f"{ctx}: proposal door_type 'two_way' cannot contain one_way actions")
    if proposal_door == "one_way" and "one_way" not in action_doors:
        raise CouncilInputError(f"{ctx}: proposal door_type 'one_way' requires at least one one_way action")
    if proposal_door == "mixed" and action_doors != ACTION_DOORS:
        raise CouncilInputError(f"{ctx}: proposal door_type 'mixed' requires both two_way and one_way actions")
    return cleaned


def canonical_action_signature(actions: list[dict[str, Any]]) -> tuple[Any, ...]:
    """Return local-ID-independent canonical DAG signature for cross-proposal equivalence."""
    if not actions:
        return ()
    ordered = topological_action_order(actions, "canonical_action_signature")
    node_sig: dict[str, tuple[Any, ...]] = {}
    for act in ordered:
        dep_sigs = tuple(sorted(node_sig[dep] for dep in act.get("depends_on", [])))
        node_sig[act["id"]] = (act["operation"], act["target"], act["door_type"], dep_sigs)
    return tuple(sorted(node_sig.values()))


def exact_action_signature(actions: list[dict[str, Any]]) -> tuple[tuple[str, str, str, str, tuple[str, ...]], ...]:
    """Return ID-preserving canonical signature for intra-bundle integrity checks."""
    return tuple(
        sorted(
            (act["id"], act["operation"], act["target"], act["door_type"], tuple(sorted(act.get("depends_on", []))))
            for act in actions
        )
    )


def action_op_target(target_meta: dict[str, Any], action_id: str) -> dict[str, str]:
    """Resolve operation and target fields for an action_id inside a proposal metadata record."""
    if not action_id:
        return {}
    for act in target_meta.get("actions", []):
        if act["id"] == action_id:
            return {"operation": act["operation"], "target": act["target"]}
    return {}


def _targets_alias(left: str, right: str) -> bool:
    a = left.strip().lower().split("@", 1)[0]
    b = right.strip().lower().split("@", 1)[0]
    if not a or not b:
        return False
    if a == b:
        return True
    sep_a = ":" if ":" in a else ("/" if "/" in a else "")
    sep_b = ":" if ":" in b else ("/" if "/" in b else "")
    if sep_a != sep_b:
        return False
    if sep_a:
        pa, la = a.rsplit(sep_a, 1)
        pb, lb = b.rsplit(sep_b, 1)
        if pa != pb:
            return False
    else:
        la, lb = a, b
    short, long = (la, lb) if len(la) <= len(lb) else (lb, la)
    return len(short) >= 3 and long.startswith(short)


def matching_action_ids(
    actions: list[dict[str, Any]],
    op: str,
    target: str,
    foreign_actions: list[dict[str, Any]] | None = None,
) -> list[str]:
    """Match a foreign action onto target proposal actions by exact pair or unambiguous target alias."""
    if not op:
        return []
    exact = [act["id"] for act in actions if act["operation"] == op and act["target"] == target]
    if exact:
        return exact
    foreign_pairs = {(act["operation"], act["target"]) for act in (foreign_actions or [])}
    return [
        act["id"]
        for act in actions
        if act["operation"] == op
        and (op, act["target"]) not in foreign_pairs
        and _targets_alias(act["target"], target)
    ]


def validate_authority(payload: Any) -> dict[str, Any]:
    """Validate parent-supplied execution mode and exact non-wildcard Tier 2 target grants."""
    if payload is None:
        return {"mode": "execute", "authorized_targets": []}
    if not isinstance(payload, dict):
        raise CouncilInputError("Authority payload must be a JSON object")
    unknown_top = sorted(set(payload.keys()) - AUTHORITY_TOP_KEYS)
    if unknown_top:
        raise CouncilInputError(f"Unknown authority field(s): {', '.join(unknown_top)}")
    if "mode" not in payload:
        raise CouncilInputError("Authority payload requires explicit 'mode' ('execute' or 'review_only')")
    raw_mode = payload["mode"]
    if not isinstance(raw_mode, str) or not raw_mode.strip():
        raise CouncilInputError("authority.mode must be 'execute' or 'review_only'")
    mode = raw_mode.strip().lower()
    if mode not in AUTHORITY_MODES:
        raise CouncilInputError(f"authority.mode must be 'execute' or 'review_only', got '{mode}'")
    raw_targets = payload.get("authorized_targets", [])
    if not isinstance(raw_targets, list):
        raise CouncilInputError("authority.authorized_targets must be a list")

    targets: list[dict[str, str]] = []
    for idx, item in enumerate(raw_targets):
        t_ctx = f"authority.authorized_targets[{idx}]"
        if not isinstance(item, dict):
            raise CouncilInputError(f"{t_ctx} must be an object")
        unknown_target = sorted(set(item.keys()) - AUTHORITY_TARGET_KEYS)
        if unknown_target:
            raise CouncilInputError(f"{t_ctx}: unknown field(s): {', '.join(unknown_target)}")
        operation = require_non_empty_str(item, "operation", t_ctx).lower()
        target = require_non_empty_str(item, "target", t_ctx)
        if _is_wildcard(operation) or _is_wildcard(target):
            raise CouncilInputError(f"{t_ctx}: wildcard operation or target grant is forbidden")
        user_ref = require_non_empty_str(item, "user_message_ref", t_ctx)
        quote = require_non_empty_str(item, "quote", t_ctx)
        targets.append({
            "operation": operation,
            "target": target,
            "user_message_ref": user_ref,
            "quote": quote,
        })
    return {"mode": mode, "authorized_targets": targets}


def _index_grants(authority: dict[str, Any]) -> dict[tuple[str, str], dict[str, str]]:
    grants: dict[tuple[str, str], dict[str, str]] = {}
    for item in authority.get("authorized_targets", []):
        key = (item["operation"], item["target"])
        grants.setdefault(
            key,
            {"user_message_ref": item["user_message_ref"], "quote": item["quote"]},
        )
    return grants


def _collect_action_gates(
    leading_label: str,
    leading_meta: dict[str, Any],
    leading_fatal: list[dict[str, str]],
    leading_one_way: list[dict[str, str]],
    key_map: dict[str, dict[str, Any]] | None = None,
) -> tuple[bool, dict[str, str], bool, set[str]]:
    actions = leading_meta["actions"]
    leader_sig = canonical_action_signature(actions)
    action_ids = {act["id"] for act in actions}

    def _match_foreign_action_ids(entry: dict[str, str], lbl: str, aid: str) -> list[str] | None:
        op, target = entry.get("operation", ""), entry.get("target", "")
        foreign_actions = None
        if key_map and lbl in key_map:
            foreign_actions = key_map[lbl].get("actions", [])
            if not foreign_actions:
                return None
            if not op or not target:
                resolved = action_op_target(key_map[lbl], aid)
                op = op or resolved.get("operation", "")
                target = target or resolved.get("target", "")
        if not op and not target:
            return None
        return matching_action_ids(actions, op, target, foreign_actions=foreign_actions)

    def _same_plan_as_leader(lbl: str) -> bool:
        if lbl == leading_label:
            return True
        if key_map is None or lbl not in key_map:
            return False
        other_actions = key_map[lbl].get("actions", [])
        if not actions or not other_actions:
            return True
        return canonical_action_signature(other_actions) == leader_sig

    unscoped_fatal = False
    scoped_fatal: dict[str, str] = {}
    for item in leading_fatal:
        aid, lbl = item.get("action_id", ""), item.get("label", "")
        msg = item.get("reason") or item.get("detail") or "fatal_objection"
        if lbl == leading_label:
            if aid in action_ids:
                scoped_fatal.setdefault(aid, msg)
            else:
                unscoped_fatal = True
        else:
            matched = _match_foreign_action_ids(item, lbl, aid) if aid else None
            if matched is not None:
                for matched_id in matched:
                    scoped_fatal.setdefault(matched_id, msg)
            elif _same_plan_as_leader(lbl):
                unscoped_fatal = True

    unscoped_one_way = False
    upgraded_one_way: set[str] = set()
    for flag in leading_one_way:
        source, lbl, aid = flag.get("source", ""), flag.get("label", ""), flag.get("action_id", "")
        if source == "dispute" and lbl == leading_label:
            if aid in action_ids:
                upgraded_one_way.add(aid)
            else:
                unscoped_one_way = True
        elif source in {"dispute", "author"} and lbl != leading_label:
            matched = _match_foreign_action_ids(flag, lbl, aid) if aid else None
            if matched is not None:
                upgraded_one_way.update(matched)
            elif _same_plan_as_leader(lbl):
                unscoped_one_way = True

    return unscoped_fatal, scoped_fatal, unscoped_one_way, upgraded_one_way


def classify_actions(
    leading_label: str,
    leading_meta: dict[str, Any],
    authority: dict[str, Any],
    *,
    quorum_met: bool,
    vote_decision_status: str,
    leading_fatal: list[dict[str, str]],
    leading_one_way: list[dict[str, str]],
    ambiguous_tie_blocked: bool,
    key_map: dict[str, dict[str, Any]] | None = None,
    echo_consensus_warning: bool = False,
    tier_mismatch_warning: bool = False,
) -> dict[str, Any]:
    """Classify each action of the selected proposal into disjoint execution or escalation buckets."""
    actions = topological_action_order(leading_meta["actions"], f"bundle.key_map['{leading_label}']")
    grants = _index_grants(authority)
    mode = authority["mode"]
    unscoped_fatal, scoped_fatal, unscoped_one_way, upgraded_one_way = _collect_action_gates(
        leading_label, leading_meta, leading_fatal, leading_one_way, key_map=key_map
    )

    tier1_execute_now: list[dict[str, Any]] = []
    tier2_authorized_execute_now: list[dict[str, Any]] = []
    tier2_require_approval: list[dict[str, Any]] = []
    blocked: list[dict[str, Any]] = []
    ready_ids: set[str] = set()

    def make_row(
        act: dict[str, Any],
        effective_door: str,
        status: str,
        reason: str,
        authority_ref: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        return {
            "label": leading_label,
            "action_id": act["id"],
            "operation": act["operation"],
            "target": act["target"],
            "door_type": effective_door,
            "depends_on": list(act["depends_on"]),
            "status": status,
            "reason": reason,
            "authority_ref": authority_ref,
        }

    for act in actions:
        aid = act["id"]
        effective_door = "one_way" if (act["door_type"] == "one_way" or unscoped_one_way or aid in upgraded_one_way) else "two_way"
        if not quorum_met:
            blocked.append(make_row(act, effective_door, "blocked", "insufficient_quorum"))
            continue
        if ambiguous_tie_blocked:
            blocked.append(make_row(act, effective_door, "blocked", "unresolved_tie_or_objection"))
            continue
        if mode == "review_only":
            if effective_door == "one_way":
                tier2_require_approval.append(make_row(act, effective_door, "review_only_hold", "review_only_mode"))
            else:
                blocked.append(make_row(act, effective_door, "review_only_hold", "review_only_mode"))
            continue
        if unscoped_fatal or aid in scoped_fatal:
            reason = scoped_fatal.get(aid, "proposal_fatal_objection")
            blocked.append(make_row(act, effective_door, "recheck_fatal_objection", reason))
            continue
        missing_deps = [dep for dep in act["depends_on"] if dep not in ready_ids]
        if missing_deps:
            blocked.append(
                make_row(act, effective_door, "blocked_dependency", f"waiting on {', '.join(missing_deps)}")
            )
            continue
        if effective_door == "two_way":
            tier1_execute_now.append(make_row(act, effective_door, "execute_now", "tier1_two_way_door"))
            ready_ids.add(aid)
            continue
        grant = grants.get((act["operation"], act["target"]))
        if grant is not None:
            tier2_authorized_execute_now.append(
                make_row(act, effective_door, "execute_authorized", "user_authorized_target", grant)
            )
            ready_ids.add(aid)
        else:
            tier2_require_approval.append(
                make_row(act, effective_door, "ESCALATE_ONE_WAY_DOOR", "missing_explicit_target_grant")
            )

    ready_count = len(tier1_execute_now) + len(tier2_authorized_execute_now)
    execute_ready_actions = ready_count > 0

    verify_reason = format_verification_warning(echo_consensus_warning, tier_mismatch_warning)
    verify_suffix = f"; {verify_reason}" if verify_reason else ""
    if not quorum_met:
        verdict_status = "INSUFFICIENT_QUORUM"
        door_tier = "Blocked (Insufficient Ballot Quorum)"
        standing_approval = False
    elif mode == "review_only":
        verdict_status = "REVIEW_ONLY_HOLD"
        door_tier = "Hold (Review-Only Authority)"
        standing_approval = False
    elif unscoped_fatal or (ambiguous_tie_blocked and leading_fatal):
        verdict_status = "RECHECK_FATAL_OBJECTION"
        door_tier = "Blocked (Verify Fatal Objection)"
        standing_approval = False
    elif ambiguous_tie_blocked:
        verdict_status = "ESCALATE_ONE_WAY_DOOR"
        door_tier = "Tier 2 (Resolve Tied One-Way Candidate)"
        standing_approval = False
    elif ready_count > 0 and (tier2_require_approval or blocked):
        verdict_status = "PROCEED_PARTIAL"
        door_tier = f"Mixed (Execute Ready Actions, Escalate Unapproved Tier 2{verify_suffix})"
        standing_approval = False
    elif ready_count > 0 and tier2_authorized_execute_now:
        verdict_status = "PROCEED_AUTHORIZED_TARGETS"
        door_tier = f"Tier 2 Authorized (Execute Named Targets{verify_suffix})"
        standing_approval = False
    elif ready_count > 0:
        verdict_status = vote_decision_status
        if vote_decision_status == "PROCEED_CHAIRMAN_TIEBREAK" and verify_reason:
            door_tier = f"Tier 1 (Two-Way Door, {verify_reason})"
        elif vote_decision_status == "PROCEED_CHAIRMAN_TIEBREAK":
            door_tier = "Tier 1 (Two-Way Door, Chairman Tiebreak)"
        else:
            door_tier = "Tier 1 (Two-Way Door, Standing Approval)"
        standing_approval = True
    elif any(row["status"] == "recheck_fatal_objection" for row in blocked):
        verdict_status = "RECHECK_FATAL_OBJECTION"
        door_tier = "Blocked (Verify Fatal Objection)"
        standing_approval = False
    elif tier2_require_approval:
        verdict_status = "ESCALATE_ONE_WAY_DOOR"
        door_tier = "Tier 2 (One-Way Door)"
        standing_approval = False
    else:
        verdict_status = "RECHECK_FATAL_OBJECTION"
        door_tier = "Tier 1 (Two-Way Door, Verify Fatal Objection)"
        standing_approval = False

    return {
        "verdict_status": verdict_status,
        "door_tier": door_tier,
        "standing_approval_execute": standing_approval,
        "execute_ready_actions": execute_ready_actions,
        "tier1_execute_now": tier1_execute_now,
        "tier2_authorized_execute_now": tier2_authorized_execute_now,
        "tier2_require_approval": tier2_require_approval,
        "blocked": blocked,
    }
