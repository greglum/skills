# analyze-agent-history

**REFINE · P2 · medium confidence.**

This is one of the lane's actual tools: explicit native Codex/Copilot files become bounded text-free correction candidates, with deduplication and source exclusions. Four English lexical cues are deliberately not diagnosis. It has no Claude history adapter, semantic analyzer or store discovery.

Local evidence: `skills/analyze-agent-history/SKILL.md:13-55`, `skills/analyze-agent-history/scripts/analyze_history.py:42-116`, `skills/analyze-agent-history/references/formats.md:1-61`.

Alternatives:

- [jlreyes contributors](https://github.com/jlreyes/agent-history-skills/tree/493c49665ade4762aed523451020101b662742e6): Read-only session discovery and schema-era recipes cover native APIs and additional rollout variants. Limit: Recipes and schema statements were inspected, not tested against our parser or independently certified as current.

- [anthropics contributors](https://github.com/anthropics/claude-plugins-official/tree/fa4eb54397ee2faccb6940512a19c017cb1337f3): session-report ships a Claude JSONL analyzer with replay/token deduplication and an HTML report. Limit: It discovers a private default store and reports usage, not our aggregate correction boundary.

- [ohad6k contributors](https://github.com/ohad6k/ditto/tree/5b6745f0ecbb11027d5dfdc3c97778b0fbd273fe): A profile skill uses local repeated-ask reports and a separately approved mining phase. Limit: Actual emulo miner was not inspected; quotes, models and profile installation widen data scope.

**Greenfield design.** Keep explicit exports and text-free output. Extend the existing small format module with independently versioned native adapters only for verified formats, including a selected Claude export if needed. Emit per-era coverage and unsupported-source reasons; keep semantic incident verification a separate handoff.

**Decision.** Refine the existing format dispatch only when a selected export establishes a missing format. Its native_messages/codex_messages/copilot_messages boundary already exists; no architectural failure was demonstrated. Extend the closest adapter and fixtures while retaining privacy and explicit unsupported-format reporting.

**Review correction CW1.** The first-pass rebuild/P1 label was too broad. Independent review and parent source inspection narrowed it to demand-dependent refinement/P2.

**Counterargument.** The current narrow parser is honest and cheap. A speculative compatibility layer could be worse than refusing new schemas until a user supplies representative exports.

**Keep and migrate.** No private-store crawl; No raw text or IDs in aggregate output; No automatic memory changes or new provider calls.

**Acceptance trial.** Legacy and current selected-export fixtures are classified without duplicate user messages; Delegated/inherited records remain excluded; Unknown schema produces partial coverage rather than zero-correction success.

**Next action.** Obtain synthetic or explicitly supplied supported export shapes, verify them against current native documentation, then add only the closest missing adapter.

**Excluded pending work.** No same-skill entrypoint change was observed in the excluded pending checkout.

[Lane method and source ledger](../workflow.md).
