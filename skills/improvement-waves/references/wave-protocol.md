# Wave protocol, materiality rubric, and ledger schema

Use this reference before Wave 1 to enforce consistent candidate filtering, clean-wave lens rotation, companion skill routing, and deterministic wave recording via `scripts/wave_state.py`.

## 1. Materiality Bar (four improvement axes)

Every proposed item must cite concrete `path:line` evidence, an owning layer, a verification method, and belong to at least one axis:

| Axis | Qualifying material improvements | Reject as non-qualifying churn |
| --- | --- | --- |
| **cleanup** | Proven dead code or unused exports (`delete-first`), stale/misleading comments or drifted docs (`docs-sync`), orphaned configs, resource-lifetime leaks (open handles, timers, temp files), duplicate helpers beside canonical owners. | Formatting-only diffs, moving files without reducing coupling, deleting code with unproven external/dynamic callers. |
| **simplification** | Removing redundant abstractions, single-caller seams, duplicated logic (3+ real call sites or clear single-owner consolidation via `simplify-code`), or shallow pass-through wrappers. | Splitting code just to shrink line counts without hiding complexity, speculative generic factories, preference-only renames. |
| **optimization** | Eliminating N+1 queries, unbounded scans, redundant allocations/renders, cold-start/runtime bottlenecks, user-visible latency or slow/flaky test suites (`tune-tests`, `compare-experiments`) backed by matched measurements. | Micro-optimizations on cold paths without measurement, speculative caching that adds stale-state risk, skipping required checks. |
| **enhancement** | High-leverage user-requested capabilities, dormant half-built workflows (`find-feature-opportunities` when invoked explicitly), missing failure-path resilience, trust-boundary validation, liveness/deadlock fixes, or high-value non-vacuous test coverage clearing the repository's test-economy bar (`tdd`, `review-source`). | Unrequested scope creep, speculative flags ahead of a second value, low-value snapshot/mock-behavior tests, vacuous assertions. |

Do not re-propose an item ID already in `rejected_ids` unless concrete new evidence justifies setting `reopened_reason` on the Wave Record.

## 2. Clean-wave audit lens rotation

To prevent an advisor from rubber-stamping repeated clean waves, `scripts/wave_state.py` enforces unique `audit_lens` values across the active `clean_streak_lenses` sequence. Rotate across orthogonal lenses:

| Suggested `audit_lens` | Primary focus when checking for missed opportunities |
| --- | --- |
| `correctness-and-simplification` | Unreachable branches, error-handling leaks, single-caller seams, duplicated owners, stale comments/docs, resource hygiene. |
| `architecture-and-contracts` | Module boundaries, trust boundaries, coupling cycles, API/schema parity, hidden state duplication, missing boundary validation. |
| `performance-and-reliability` | Asymptotic or N+1 hotspots, liveness and deadlock freedom, concurrency ordering races, non-vacuous CI/test suites, UI/CLI perceived latency. |
| `enhancements-and-verification` | High-value feature gaps within scope, failure-path test gaps, unguarded invariants, progressive disclosure/clarity, missing deterministic checks. |

## 3. Companion skill routing

Delegate specialized inspections and fixes to their owning catalog skills rather than duplicating rubrics inside wave briefs:

| Wave step or finding type | Owning skill | Role |
| --- | --- | --- |
| Swarm dispatch & live routing | `orchestrate-agents` | Disjoint path ownership, account rotation, failover, lane receipts |
| Tier 1 forks & Tier 2 packets | `jedi-council` | Multi-family isolated proposals, blind peer review, Condorcet/Borda tally |
| Dead code & overbuilt layers | `delete-first` | Blind refutation before deleting code or unused layers |
| Behavior-preserving cleanup | `simplify-code` | Consolidate owners and clarify control flow without breaking contracts |
| Unchanged source & AI diff audit | `review-source`, `audit-ai-code`, `global-code-review` | Defect discovery, AI tendency checks (`T1`-`T11`), standards compliance |
| Enhancement discovery (read-only) | `find-feature-opportunities` | Explicit-only sweep of dormant data, half-built flows, and role gaps |
| Concurrency & security boundaries | `state-machine-audit`, `security-audit` | Lifecycle/async race modeling and trust-boundary threat checks |
| Optimization & metric loops | `loop-engineering`, `compare-experiments` | Fixed contracts and matched-condition measurement |
| Test quality & feature delivery | `tune-tests`, `tdd`, `docs-sync` | Non-vacuous harness fidelity, test-first slices, doc-vs-code parity |
| Heavy reading / repo persistence | `local-offload`, `learn-taste` | Noisy log/diff triage and capturing durable lessons after convergence |

## 4. Wave Record JSON schema (`scripts/wave_state.py`)

Pass one JSON file per wave to `python3 -B -I <skill-dir>/scripts/wave_state.py record --state <state.json> --input <wave-N.json>`.

Required keys and invariants enforced by `wave_state.py`:

- `wave` (int): 1-based sequential wave index (`len(waves) + 1`).
- `base_rev`, `end_rev` (non-empty strings): git revisions or content digests before and after the wave. Wave 1 `base_rev` must equal `state.base_rev`; Wave `N > 1` `base_rev` must equal Wave `N - 1`'s `end_rev`. Clean waves require `base_rev == end_rev`.
- `audit_lens` (non-empty string): orthogonal focus used by the Advisor (must be distinct from every prior lens in `clean_streak_lenses`).
- `advisor` (object): `{ "fresh": true, "capability_tier": "flagship|apex", "effort": "medium", "requested_model": "...", "executed_model": "..." }`. `fresh` must be `true` on clean waves.
- `gates_passed` (bool): `true` only when every required repository gate passed on the wave's resulting state.
- `blind_review_passed` (bool): `true` when independent blind reviewers approved all landed items (required `true` whenever `items_implemented` is non-empty).
- `items_implemented` (list of objects): `{ "id": "w1-...", "axis": "cleanup|simplification|optimization|enhancement", "summary": "...", "door_type": "tier0|tier1|tier2_authorized", "reopened_reason": "optional" }`. Item IDs must be unique across all recorded waves.
- `items_reverted` (list of strings or objects with `id`): slices reverted during the wave.
- `items_rejected` (list of objects): `{ "id": "...", "reason": "..." }` (added to `rejected_ids` to prevent oscillation).
- `pending_tier2` (list of objects): `{ "id": "...", "summary": "..." }` (unapproved One-Way Doors parked for user decision).
- Optional: `council_runs` (list of objects/strings summarizing `jedi-council` invocations), `hard_blocker` (string or `null`).
- Terminal lock: once `state.verdict` leaves `CONTINUE` (`CONVERGED`, `CONVERGED_WITH_PENDING_DECISIONS`, `STALLED`, `BUDGET_REACHED`, or `BLOCKED`), further `record` calls fail closed.

Example clean-wave payload:

```json
{
  "wave": 2,
  "base_rev": "abc1234",
  "end_rev": "abc1234",
  "audit_lens": "architecture-and-contracts",
  "advisor": {
    "fresh": true,
    "capability_tier": "flagship",
    "effort": "medium",
    "requested_model": "flagship-default",
    "executed_model": "flagship-default"
  },
  "gates_passed": true,
  "blind_review_passed": true,
  "items_implemented": [],
  "items_reverted": [],
  "items_rejected": [],
  "pending_tier2": [],
  "council_runs": [],
  "hard_blocker": null
}
```
