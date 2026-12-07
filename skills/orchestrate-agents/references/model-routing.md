# Model routing

These role defaults were checked against one local T3 catalog on 2026-12-06. Resolve these display labels to exact IDs. Recheck the active runner before assignment and after quota, catalog, account or permission changes.

| Work | Preferred models when available |
| --- | --- |
| Parent integration and broad advice | Codex Sol 6.2 for implementation and checks. Astra 6.2 for a read-only cross-workstream advisor. |
| Deep architecture and correctness | Claude Opus 5.5 or Claude Fable 5.2, spread across available accounts. |
| Fast parallel implementation and prototyping | Grok Build (formerly Cursor: Grok 4.7, Composer 2.5, or its pooled catalog), Gemini 4 Hydrogen, Claude Sonnet 5.5, or Codex Sol 6.2. |
| Independent review and evidence reconciliation | Rotate across Gemini 4 Neon, Grok Build (Grok 4.7 or pooled models), Claude Sonnet 5.5 or Opus 5.5, and Codex Sol 6.2, distinct from the implementation owner. |
| Adversarial verification and difficult tradeoffs | Gemini 4 Carbon, Claude Opus 5.5, or Codex Astra 6.2, distinct from the author. Give it the failure hypothesis and checkable acceptance conditions. |
| Small source inventories, bounded triage, and low-risk mechanical edits | Local Ollama models first (disk-first local model workers for log/diff/multi-file/UI triage, bounded supplied-text local workers for quick summaries, or a local Claude-compatible Ollama runner for low-risk edits verified by repo gates), or Codex Luna if callable. |

1. **Resolve the provider ID from the active runner:** Confirm exact provider instance IDs, model IDs, allowed effort options, and permission modes before delegating (display labels can differ from instance IDs when an older integration is retired). In T3 Code, call `orchestrator_capabilities` before the first delegation in a thread, then pass the advertised selections. On 2026-11-24, requesting `runtimeMode: "full-access"` from an `auto` parent failed with `runtime_mode_escalation_denied`; omitting `runtimeMode` launched. Recheck when the runner's permission model changes. Other harnesses use their native selection mechanisms.
2. **Rotate authorized work across eligible accounts:** Spread parallel lanes round-robin across available accounts for the same provider rather than stacking one account, and include Grok Build and local Ollama runners in eligible implementation, triage, or review lanes. On a quota or rate-limit failure, limit automatic failover to sibling accounts or alternatives already authorized by the task and permitted by the runner; otherwise report the blocked route and ask before switching. Never swap out a model or provider the user named explicitly.
3. Record requested and executed models separately for every lane, the parent included, with isolation and permission mode. The 2026-11-24 catalog listed `gpt-6-luna` and did not expose Luna 6.2. A similar name is insufficient evidence for an exact version. Credits and authentication can differ across accounts offering the same model.
4. Propose routing corrections from fresh observations and edit this reference only when catalog maintenance is authorized. Record quota details, account identifiers and temporary receipts in the task’s local work record. A successful run confirms availability for that run. Compare matched work and checkable results before changing a default on performance grounds.
