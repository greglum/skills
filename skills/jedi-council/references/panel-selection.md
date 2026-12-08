# Panel selection, capability bands, and quota-aware routing

Use this reference to assign models to `jedi-council` seats without hardcoding provider snapshots or mixing mismatched capability tiers on one panel.

## 1. Council classes and capability bands

Classify the decision before dispatching Stage 1 and assign every Stage 1 seat from the **same capability band**:

| Council class | When to use | Capability band (`capability_tier`) | Panel size | Effort policy |
| --- | --- | --- | --- | --- |
| **Standard Council** | Routine Tier 1 forks: milestone sequencing, local module seams (`<= 5` files), library or pattern choices | `workhorse` (daily-driver frontier workhorse per family) | 3 distinct families | Stage 1: medium/high; Stage 2: medium; Stage 3: parent |
| **Deep Council** | Complex Tier 1 architecture, stuck refactor loops (`>= 2` failed attempts), cross-module or API/DB contracts | `flagship` (top coding and reasoning flagship per family) | 3 distinct families (optional 4th) | Stage 1: high; Stage 2: medium/high; Stage 3: parent or flagship |
| **Apex Council** | Tier 2 One-Way Doors, security/IAM/auth boundaries, irreversible migrations, high-blast-radius rewrites | `apex` (strongest reasoning and security model per family) | 3 to 5 seats (4 distinct families preferred) | Stage 1: high/xhigh; Stage 2: high; Stage 3: apex (distinct from winning family when possible) |

### Parity and exclusion rules

1. **Same-band parity:** Keep all Stage 1 seats in the same `capability_tier` (adjacent tiers such as `apex` + `flagship` are acceptable during failover; never mix `apex` with `workhorse` on one panel). Record `capability_tier` on each Stage 1 proposal so `council_tally.py` audits `tier_parity`, raises `tier_mismatch_warning` (disabling fast-path, capping `decision_status` and pure Tier 1 `verdict_status` at `PROCEED_CHAIRMAN_TIEBREAK`, and requiring Chairman verification) whenever a panel spans `apex` and `workhorse`, even if another seat omitted `capability_tier`.
2. **Stage 2 reviewer parity and accounting:** Stage 2 peer reviewers must also share a uniform capability band with each other to avoid mixed-tier judging. When Stage 2 routes to a different model or sibling account than Stage 1 (for example stepping down to `workhorse` during tight quota or failing over), record Stage 2 executed `provider/model` and `capability_tier` on the Council Decision Receipt.
3. **Exclude non-frontier tiers:** Keep small, ultra-fast, autocomplete, and local triage models off frontier councils. Use them for pre-council log/diff triage or mechanical scaffolding instead.
4. **Stage 2 effort economy:** Empirical judge benchmarks (`JudgeBench`, `CodeJudgeBench`, `AgentJudgeBench`) show structured rubrics and cross-family diversity outperform brute-force test-time compute on peer judging. When quota is tight on a Deep Council, Stage 2 blind review may run uniformly at `workhorse` or `medium` effort while Stage 1 proposers and Stage 3 Chairman stay at `flagship`.

## 2. Trait-based role affinity

When assigning optional Stage 1 analytical lenses or selecting a Stage 3 Chairman, map roles to model traits rather than hardcoded model IDs:

- **Simplicity and Contracts lens:** Prefer the family strongest at minimal diffs, strict schema compliance, and clean API contracts.
- **Failure Modes and Security lens:** Prefer the family strongest at whole-repository context tracing, data-flow audits, and adversarial security review.
- **Architecture and Operations lens:** Prefer the family strongest at long-horizon multi-file persistence and maintainability.
- **Stage 3 Chairman:** Use the parent agent when it operates at the council's band (or higher); otherwise delegate synthesis to a distinct-family model at the council's band, preferring a family other than the winning proposer's.

## 3. Live catalog resolution and quota-adaptive failover

Keep concrete model IDs out of this skill so new provider releases require updating only one local routing table:

1. **Discover live callable models and handle catalog release drift:** Query the active harness catalog (`orchestrator_capabilities` in T3 Code, or native model discovery) and resolve each band (`workhorse`, `flagship`, `apex`) against your local provider routing guide (such as a workstation provider routing file or local role-routing defaults). When a runner advertises a newer model release not yet listed in the local routing table, map the newest equivalent family model into its matching band (`workhorse`, `flagship`, or `apex`) and note the catalog drift in the Decision Receipt rather than falling back to a stale tier.
2. **Smooth daily and weekly quota across accounts and families:**
   - Honor explicit user or session budget overrides uniformly across all seats instead of cherry-picking one high-cost seat.
   - Maintain a session-scoped sticky circuit breaker: once a provider account or hosted model hits a rate limit, quota cap, or verification block, route Stage 2 and subsequent councils around it for the rest of the session instead of re-hammering the failing endpoint.
   - Pace council intensity across the day and week: skip trivial choices (`Tier 0`), default routine reversible forks to `Standard` (`workhorse`), and reserve single-account flagships and `Deep`/`Apex` councils for cross-module contracts, stuck loops, security boundaries, and One-Way Doors.
   - Round-robin seats across authorized sibling accounts within a family instead of stacking all councils on one account.
   - Rotate a 4th frontier family or an authorized multi-vendor proxy host into `Standard` councils when a single-account quota tightens mid-week.
   - Verify canonical model families when routing through multi-vendor proxies (`council_tally.py` resolves canonical families across host tokens and shorthand model prefixes so two proxy seats from the same underlying family never count as cross-family heterogeneity).
3. **Band-preserving failover ladder:** When a chosen seat hits a rate limit, quota cap, or verification block:
   1. Fail over to an authorized sibling account offering the same model.
   2. Fail over to an authorized proxy host offering the same model or another unused frontier family in the **same band**.
   3. If no replacement exists in the same band, **step the entire panel down one band together** (for example `apex` -> `flagship`) rather than diluting an `apex` panel with a `workhorse` seat.
   4. Record requested vs. executed `provider/model` and `capability_tier` in the Council Decision Receipt.
