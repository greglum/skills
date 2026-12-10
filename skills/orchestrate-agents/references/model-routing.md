# Model routing

Assign worker, advisor, and reviewer roles by capability band and trait affinity rather than hardcoding model vendors or snapshot versions. Resolve capability bands against the active runner's live catalog before assignment, and recheck after quota, catalog, account, or permission changes.

| Role and work type | Capability band and default effort | Trait affinity and isolation |
| --- | --- | --- |
| Parent integration and wave/task ownership | `flagship` or `workhorse` (active host model) | Owns task ledger, `occupied_paths`, integration, native gates, and final report. |
| Read-only cross-workstream advisor | `flagship` or `apex` at **medium** effort | Fresh read-only context each wave or checkpoint; synthesizes evidence, ranks priorities, and gates clean waves without editing files. |
| Deep architecture and complex implementation | `flagship` (or `apex` on high-blast-radius changes) | Strong at whole-repo tracing and invariant integrity; spread across available authorized accounts. |
| Parallel discovery and implementation workers | `workhorse` (or `flagship` for complex slices) | Fast, contract-compliant execution on strictly disjoint `owned_paths` or isolated worktrees, rotated across authorized providers and accounts. |
| Independent blind review and evidence reconciliation | `workhorse` or `flagship` (**distinct family** from implementer) | Fresh read-only context with zero author rationales; verifies diff, contracts, tests, and regressions. |
| Adversarial verification and difficult tradeoffs | `apex` or `flagship` (**distinct family** from author) | Given failure hypotheses and checkable acceptance criteria to falsify claims or test edge cases. |
| Small source inventories, noisy-log triage, and mechanical offload | `local-triage` (`local-offload` workers first) | Disk-first local triage and bounded summaries verified by repo gates; never used for architectural verdicts or final sign-off. |

See `jedi-council` (`references/panel-selection.md`) for full band definitions (`workhorse`, `flagship`, `apex`), same-band parity rules, and band-preserving failover ladders.

1. **Resolve provider and model IDs from the active runner:** Query the live runner catalog (`orchestrator_capabilities` before the first delegation in T3 Code, or native model discovery in other hosts) to confirm exact provider instance IDs, model IDs, allowed effort options, and permission ceilings before dispatching. Do not escalate above the parent's permission mode; omit `runtimeMode` or match the parent ceiling when a runner rejects escalation.
2. **Rotate authorized work across eligible accounts and providers:** Spread parallel lanes round-robin across authorized providers and sibling accounts instead of stacking one quota pool, and include local triage runners where bounded read/inventory offload fits. On a quota, rate-limit, or verification block, fail over only across sibling accounts or same-band models already authorized for the task and meeting the same brief; otherwise report the blocked route and ask before switching. Never silently swap a provider or model the user explicitly named.
3. **Record requested vs. executed lanes cleanly:** Record requested and executed provider, model, capability band, effort, isolation, and permission mode separately for every lane, the parent included. Do not infer exact model version IDs from display labels; read exact IDs from the live catalog, as credits and limits can differ across accounts exposing similar labels.
4. **Update routing defaults only from verified evidence:** Keep concrete vendor/account overrides in a workstation routing guide outside portable skill bundles, and edit this reference only when catalog maintenance is authorized. Compare matched work and checkable results before shifting a capability band default on performance grounds.
