"""Bundle validation and Markdown receipt formatting for jedi-council."""

from __future__ import annotations

from typing import Any

from council_actions import (
    action_op_target,
    canonical_action_signature,
    exact_action_signature,
    matching_action_ids,
    validate_actions,
)
from council_io import (
    CouncilInputError,
    normalize_capability_tier,
    normalize_option_id,
    require_non_empty_str,
    resolve_model_family,
)
from council_prepare import MIN_PANEL_SIZE, VALID_DOORS, VALID_SCHEMA_VERSIONS

FORBIDDEN_ANON_FIELDS = frozenset({"advisor_id", "provider", "family", "model", "capability_tier"})


def _find_leaked_fields(payload: Any) -> set[str]:
    found: set[str] = set()
    if isinstance(payload, dict):
        for key, val in payload.items():
            if key in FORBIDDEN_ANON_FIELDS:
                found.add(key)
            found.update(_find_leaked_fields(val))
    elif isinstance(payload, list):
        for item in payload:
            found.update(_find_leaked_fields(item))
    return found


def optional_action_id(item: dict[str, Any], target_meta: dict[str, Any], ctx: str) -> str:
    """Validate optional action_id against a proposal's declared actions."""
    if "action_id" not in item or item["action_id"] is None:
        return ""
    aid = require_non_empty_str(item, "action_id", ctx)
    target_actions = target_meta.get("actions", [])
    if target_actions and aid not in {act["id"] for act in target_actions}:
        raise CouncilInputError(f"{ctx}: unknown action_id '{aid}'")
    return aid


def validate_bundle_key_map(bundle: Any) -> tuple[dict[str, dict[str, Any]], int]:
    """Re-validate Stage 2 bundle key_map and action DAGs before tallying."""
    if not isinstance(bundle, dict) or not isinstance(bundle.get("key_map"), dict):
        raise CouncilInputError("Bundle must be a JSON object produced by 'prepare' containing 'key_map'")
    raw_version = bundle.get("schema_version", 1)
    if isinstance(raw_version, bool) or not isinstance(raw_version, int) or raw_version not in VALID_SCHEMA_VERSIONS:
        raise CouncilInputError(f"Unsupported bundle schema_version: {raw_version!r}")
    raw_km = bundle["key_map"]
    if len(raw_km) < MIN_PANEL_SIZE:
        raise CouncilInputError(f"Bundle 'key_map' must contain at least {MIN_PANEL_SIZE} proposal labels")
    validated: dict[str, dict[str, Any]] = {}
    for lbl, meta in raw_km.items():
        if not isinstance(lbl, str) or not lbl.strip():
            raise CouncilInputError("Bundle 'key_map' keys must be non-empty strings")
        if not isinstance(meta, dict):
            raise CouncilInputError(f"Bundle key_map['{lbl}'] must be an object")
        ctx = f"bundle.key_map['{lbl}']"
        provider = require_non_empty_str(meta, "provider", ctx)
        model = require_non_empty_str(meta, "model", ctx)
        expected_family = resolve_model_family(provider, model)
        if "family" in meta and meta["family"] is not None:
            raw_fam = require_non_empty_str(meta, "family", ctx).lower()
            if raw_fam != expected_family:
                raise CouncilInputError(
                    f"{ctx}: tampered family '{raw_fam}' does not match '{expected_family}' for {provider}/{model}"
                )
        door = require_non_empty_str(meta, "door_type", ctx).lower()
        if door not in VALID_DOORS:
            raise CouncilInputError(f"{ctx}: invalid door_type '{door}'")
        actions = validate_actions(meta.get("actions"), door, ctx, required=(raw_version == 2))
        option_id = normalize_option_id(require_non_empty_str(meta, "option_id", ctx))
        raw_option_id = (
            normalize_option_id(require_non_empty_str(meta, "raw_option_id", ctx))
            if "raw_option_id" in meta and meta["raw_option_id"] is not None
            else option_id
        )
        capability_tier = normalize_capability_tier(meta.get("capability_tier"), ctx)
        validated[lbl] = {
            "advisor_id": require_non_empty_str(meta, "advisor_id", ctx),
            "provider": provider,
            "family": expected_family,
            "model": model,
            "capability_tier": capability_tier,
            "raw_option_id": raw_option_id,
            "option_id": option_id,
            "door_type": door,
            "actions": actions,
        }
    anon_raw = bundle.get("anonymized_proposals")
    if anon_raw is None:
        raise CouncilInputError("Bundle requires 'anonymized_proposals' for integrity cross-check")
    if not isinstance(anon_raw, list):
        raise CouncilInputError("Bundle 'anonymized_proposals' must be a list")
    anon_by_lbl: dict[str, dict[str, Any]] = {}
    for idx, prop in enumerate(anon_raw):
        if not isinstance(prop, dict):
            raise CouncilInputError(f"bundle.anonymized_proposals[{idx}] must be an object")
        lbl = require_non_empty_str(prop, "label", f"bundle.anonymized_proposals[{idx}]")
        if lbl in anon_by_lbl:
            raise CouncilInputError(f"Duplicate label in anonymized_proposals: '{lbl}'")
        anon_by_lbl[lbl] = prop
    if set(anon_by_lbl.keys()) != set(validated.keys()):
        raise CouncilInputError("Bundle key_map labels do not match anonymized_proposals")
    for lbl, meta in validated.items():
        anon = anon_by_lbl[lbl]
        leaked_fields = sorted(_find_leaked_fields(anon))
        if leaked_fields:
            raise CouncilInputError(
                f"Bundle anonymized_proposals['{lbl}'] leaked metadata field(s): {', '.join(leaked_fields)}"
            )
        anon_option = normalize_option_id(require_non_empty_str(anon, "option_id", f"bundle.anonymized_proposals['{lbl}']"))
        if anon_option != meta["option_id"]:
            raise CouncilInputError(f"Bundle option_id mismatch for '{lbl}' between key_map and anonymized_proposals")
        anon_door = require_non_empty_str(anon, "door_type", f"bundle.anonymized_proposals['{lbl}']").lower()
        if anon_door != meta["door_type"]:
            raise CouncilInputError(f"Bundle door_type mismatch for '{lbl}' between key_map and anonymized_proposals")
        anon_acts = validate_actions(
            anon.get("actions"), anon_door, f"bundle.anonymized_proposals['{lbl}']", required=(raw_version == 2)
        )
        if exact_action_signature(anon_acts) != exact_action_signature(meta["actions"]):
            raise CouncilInputError(f"Bundle actions mismatch for '{lbl}' between key_map and anonymized_proposals")
    packets_raw = bundle.get("reviewer_packets")
    if packets_raw is not None:
        if not isinstance(packets_raw, dict):
            raise CouncilInputError("Bundle 'reviewer_packets' must be an object when present")
        for adv_id, packet in packets_raw.items():
            if not isinstance(packet, list):
                raise CouncilInputError(f"Bundle reviewer_packets['{adv_id}'] must be a list")
            for p_idx, entry in enumerate(packet):
                if not isinstance(entry, dict):
                    raise CouncilInputError(f"Bundle reviewer_packets['{adv_id}'][{p_idx}] must be an object")
                leaked = sorted(_find_leaked_fields(entry))
                if leaked:
                    raise CouncilInputError(
                        f"Bundle reviewer_packets['{adv_id}'][{p_idx}] leaked metadata field(s): {', '.join(leaked)}"
                    )
    return validated, raw_version


def validate_bundle_fatal_risks(
    bundle: dict[str, Any],
    key_map: dict[str, dict[str, Any]],
    label_set: set[str],
) -> list[dict[str, str]]:
    """Validate and carry Stage 1 fatal risks forward to the Stage 3 safety gate."""
    raw_risks = bundle.get("fatal_risks")
    if raw_risks is not None and not isinstance(raw_risks, list):
        raise CouncilInputError("Bundle 'fatal_risks' must be a list")
    validated: list[dict[str, str]] = []
    seen_keys: set[tuple[str, str, str]] = set()
    for idx, risk in enumerate(raw_risks or []):
        ctx = f"bundle.fatal_risks[{idx}]"
        if not isinstance(risk, dict):
            raise CouncilInputError(f"{ctx} must be an object")
        lbl = require_non_empty_str(risk, "label", ctx)
        if lbl not in label_set:
            raise CouncilInputError(f"{ctx}: unknown label '{lbl}'")
        detail = risk.get("detail") if isinstance(risk.get("detail"), str) and risk.get("detail", "").strip() else risk.get("reason")
        if not isinstance(detail, str) or not detail.strip():
            raise CouncilInputError(f"{ctx}: 'detail' must be a non-empty string")
        action_id = optional_action_id(risk, key_map[lbl], ctx)
        key = (lbl, detail.strip(), action_id)
        seen_keys.add(key)
        validated.append({
            "source": "stage1_risk",
            "reviewer_id": key_map[lbl]["advisor_id"],
            "label": lbl,
            "option_id": key_map[lbl]["option_id"],
            "reason": detail.strip(),
            "evidence": "stage1_fatal_risk",
            "action_id": action_id,
            **action_op_target(key_map[lbl], action_id),
        })
    anon_raw = bundle.get("anonymized_proposals")
    if isinstance(anon_raw, list):
        for p_idx, prop in enumerate(anon_raw):
            if not isinstance(prop, dict):
                continue
            lbl = prop.get("label")
            if lbl not in label_set:
                continue
            raw_prop_risks = prop.get("risks")
            if not isinstance(raw_prop_risks, list):
                continue
            for r_idx, risk in enumerate(raw_prop_risks):
                if not isinstance(risk, dict) or str(risk.get("severity", "")).strip().lower() != "fatal":
                    continue
                detail = str(risk.get("detail", "")).strip()
                if not detail:
                    continue
                action_id = optional_action_id(risk, key_map[lbl], f"bundle.anonymized_proposals[{p_idx}].risks[{r_idx}]")
                key = (lbl, detail, action_id)
                if key not in seen_keys:
                    seen_keys.add(key)
                    validated.append({
                        "source": "stage1_risk",
                        "reviewer_id": key_map[lbl]["advisor_id"],
                        "label": lbl,
                        "option_id": key_map[lbl]["option_id"],
                        "reason": detail,
                        "evidence": "stage1_fatal_risk",
                        "action_id": action_id,
                        **action_op_target(key_map[lbl], action_id),
                    })
    return validated


def filter_candidate_entries(
    entries: list[dict[str, str]],
    candidate_set: set[str],
    candidate_options: set[str],
    key_map: dict[str, dict[str, Any]],
) -> list[dict[str, str]]:
    """Filter door/fatal entries so sibling options with distinct action DAGs never poison candidates."""
    candidate_actions = [act for c in candidate_set for act in key_map[c].get("actions", [])]
    if not candidate_actions:
        return [e for e in entries if e["label"] in candidate_set or e["option_id"] in candidate_options]

    def _matches(entry: dict[str, str]) -> bool:
        if entry["label"] in candidate_set:
            return True
        if entry["option_id"] not in candidate_options:
            return False
        foreign_meta = key_map[entry["label"]]
        foreign_actions = foreign_meta.get("actions", [])
        aid = entry.get("action_id", "")
        if aid:
            op = entry.get("operation", "")
            target = entry.get("target", "")
            if not op or not target:
                resolved = action_op_target(foreign_meta, aid)
                op = op or resolved.get("operation", "")
                target = target or resolved.get("target", "")
            return any(
                matching_action_ids(key_map[c].get("actions", []), op, target, foreign_actions)
                for c in candidate_set
                if key_map[c]["option_id"] == entry["option_id"]
            )
        if not foreign_actions:
            return True
        foreign_sig = canonical_action_signature(foreign_actions)
        return any(
            key_map[c]["option_id"] == entry["option_id"]
            and key_map[c].get("actions")
            and canonical_action_signature(key_map[c]["actions"]) == foreign_sig
            for c in candidate_set
        )

    return [e for e in entries if _matches(e)]


def format_action_disposition_markdown(result: dict[str, Any]) -> list[str]:
    """Render Markdown subsections for split-door action disposition buckets."""
    buckets = (
        ("Tier 1 Execute Now", result.get("tier1_execute_now", [])),
        ("Tier 2 Authorized Execute Now", result.get("tier2_authorized_execute_now", [])),
        ("Tier 2 Require Approval", result.get("tier2_require_approval", [])),
        ("Blocked Actions", result.get("blocked", [])),
    )
    if not any(rows for _, rows in buckets):
        return []
    lines = ["", "### Action Disposition"]
    for heading, rows in buckets:
        if not rows:
            continue
        lines.append(f"#### {heading}")
        for row in rows:
            ref = row.get("authority_ref")
            auth = f" (grant: {ref['user_message_ref']})" if isinstance(ref, dict) else ""
            lines.append(
                f"- `{row['action_id']}`: `{row['operation']}` on `{row['target']}` "
                f"[{row['status']}: {row['reason']}]{auth}"
            )
    if result.get("execute_ready_actions"):
        lines.extend([
            "",
            "### Execution Receipt (Parent Next Step)",
            "Execute ready actions in dependency order and record one row per action (`id | operation and target | authority | outcome | evidence`).",
        ])
    return lines


def format_markdown_receipt(result: dict[str, Any]) -> str:
    """Render a compact, plain-punctuation Markdown Decision Receipt."""
    echo_note = " (single-family echo; independent Chairman verification required)" if result.get("echo_consensus_warning") else ""
    decision_status = result.get("decision_status")
    if decision_status and decision_status != result["verdict_status"]:
        verdict_line = f"- **Verdict:** `{result['verdict_status']}` (decision: `{decision_status}`; {result['door_tier']})"
    else:
        verdict_line = f"- **Verdict:** `{result['verdict_status']}` ({result['door_tier']})"
    lines = [
        "## Council Decision Receipt",
        "",
        f"- **Question:** {result.get('question') or 'Unspecified'}",
        verdict_line,
        f"- **Leading option:** `{result['leading_option_id']}` ({result['leading_label']})",
        f"- **Panel heterogeneity:** `{result['heterogeneity']}` ({', '.join(result.get('distinct_families', [])) or 'none'}){echo_note}",
        f"- **Quorum and mode:** `{result['ballots_counted']}/{result['panel_size']}` ballots (`{result['scoring_mode']}`)",
        f"- **Condorcet winner:** `{result['condorcet_winner'] or 'none'}` (cycle: `{result['condorcet_cycle']}`)",
    ]
    if result.get("tier_parity") and result["tier_parity"] != "unspecified":
        tiers = ", ".join(result.get("distinct_tiers", [])) or "none"
        mismatch_note = " (capability tier mismatch; Chairman verification required)" if result.get("tier_mismatch_warning") else ""
        lines.append(f"- **Capability tier parity:** `{result['tier_parity']}` ({tiers}){mismatch_note}")
    if result.get("subject_digest"):
        digest_state = "verified" if result.get("subject_digest_verified") else "unverified"
        lines.append(f"- **Subject digest:** `{result['subject_digest']}` ({digest_state})")
    applied_aliases = result.get("applied_option_aliases")
    if isinstance(applied_aliases, dict) and applied_aliases:
        pairs = ", ".join(f"`{k}` -> `{v}`" for k, v in sorted(applied_aliases.items()))
        lines.append(f"- **Option aliases applied:** {pairs}")
    lines.extend([
        "",
        "| Label | Option | Advisor (Family / Model) | Borda | Raw | Self Bias | Rubric |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ])
    for row in result["standings"]:
        mean = row["rubric_average"].get("overall_mean", "-")
        bias = "-" if row["self_bias_delta"] is None else f"{row['self_bias_delta']:+.3f}"
        tier_suffix = f" [{row['capability_tier']}]" if row.get("capability_tier") else ""
        lines.append(
            f"| {row['label']} | `{row['option_id']}` | {row['advisor_id']} ({row['family']} / {row['model']}{tier_suffix}) "
            f"| {row['borda_score']} | {row['raw_borda_score']} | {bias} | {mean} |"
        )
    if result["one_way_flags"]:
        lines.extend(["", "### One-Way Door Flags"])
        for flag in result["one_way_flags"]:
            act = f", action `{flag['action_id']}`" if flag.get("action_id") else ""
            extra = f" ({flag['reason']})" if flag.get("reason") else ""
            lines.append(f"- `{flag['label']}` (`{flag['option_id']}`{act}, {flag['source']} by {flag['advisor_id']}){extra}")
    if result.get("stage1_fatal_risks"):
        lines.extend(["", "### Stage 1 Fatal Risks"])
        for risk in result["stage1_fatal_risks"]:
            act = f" action `{risk['action_id']}`" if risk.get("action_id") else ""
            lines.append(f"- On `{risk['label']}` (`{risk['option_id']}`{act}) from {risk['reviewer_id']}: {risk['reason']}")
    peer_fatal = [o for o in result["fatal_objections"] if o.get("source") != "stage1_risk"]
    if peer_fatal:
        lines.extend(["", "### Fatal Objections"])
        for obj in peer_fatal:
            act = f" action `{obj['action_id']}`" if obj.get("action_id") else ""
            ev = f" (evidence: {obj['evidence']})" if obj["evidence"] else ""
            lines.append(f"- On `{obj['label']}` (`{obj['option_id']}`{act}) from {obj['reviewer_id']}: {obj['reason']}{ev}")
    if result["dissents"]:
        lines.extend(["", "### Preserved Minority Dissent"])
        for item in result["dissents"]:
            lines.append(f"- {item['reviewer_id']}: {item['detail']}")
    lines.extend(format_action_disposition_markdown(result))
    return "\n".join(lines) + "\n"
