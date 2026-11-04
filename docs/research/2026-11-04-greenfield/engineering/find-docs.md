### find-docs

**keep**, P2, confidence high. Local evidence: `skills/find-docs/SKILL.md:13`, `skills/find-docs/SKILL.md:28`, `skills/find-docs/SKILL.md:42`.

**Fresh design.** Keep this as a minimal uncertainty resolver. Accept one material API or configuration question plus installed version; return an exact source, applicability and any inference. Prefer local dependency source when it settles the question, otherwise an existing exact-ID docs service, then primary versioned web material. The output should be usable by any implementation skill without loading a second general research process. No source crawler or model-backed wrapper is needed.

**Reason and distinct value.** The current 50-line owner has a clear stop condition and distinguishes current docs from installed compatibility. It is narrower than Context7 upstream, whose discovery trigger can fire on almost every library mention. The value is avoiding unnecessary retrieval while preserving exact-version evidence. The refinement pass found no supported need to widen triggers or add another reference. A new wrapper would mostly rename a tool that already exists.

**Alternatives checked.** [Context7 Codex skill](https://github.com/upstash/context7/blob/1496b428efb35acb7bd6a1da98e50fd1d3dccdcc/plugins/codex/context7/skills/context7-mcp/SKILL.md): Provides a current resolve-library-ID then query-docs skill for Codex. Broader trigger and service coverage are not guaranteed for every version. [Superpowers systematic-debugging](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/systematic-debugging/SKILL.md): Requires framework/API evidence while tracing a diagnosis. Adjacent debugging procedure, not a versioned documentation retrieval tool.

**Strongest counterargument.** The owner is largely process around existing documentation tools, and a capable model with the global documentation rule may behave the same. That is a reason to test marginal value, not to remove a useful routing entry without native selection evidence.

**Preserve.** No installation or credentials workaround; Public narrow queries only; Version mismatch explicit; Stop once uncertainty is resolved.

**Acceptance trial.** Compare a question answered by checked-out dependency source with one needing a versioned remote page; Ensure no redundant lookup in the first case; Retain unresolved version limits in the second.

**Next step.** Keep; collect invocation evidence before considering retirement.

**Pending-work boundary.** No relevant pending entrypoint change found.
