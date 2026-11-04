### agent-readiness

**refine**, P1, confidence medium. Local evidence: `skills/agent-readiness/SKILL.md:24`, `skills/agent-readiness/SKILL.md:78`, `skills/agent-readiness/references/reliability.md:7`.

**Fresh design.** Trigger on a requested repository-readiness assessment or improvement. Accept a repo revision, intended workflows and authority. Produce a small capability map with observed cold launch, targeted feedback, source ownership and open gaps. Use existing repository commands as collectors; attach a versioned adapter only where it removes repeated discovery. Hand app recipes to app-verifier and incident prevention to encode-correction. Keep the readiness owner as the integrator rather than a second task runner.

**Reason and distinct value.** The current skill already separates evidence from scoring and uses meaningful bounded workers. A fresh design would make its output smaller and more machine-checkable. OpenAI proves a deterministic scanner can gather repo-visible signals, but installing its seven-metric score system would duplicate the local quality owner and could confuse file presence with readiness. Missing machinery should be described as a collector gap, not silently replaced with another rubric.

**Alternatives checked.** [OpenAI agentic-legibility](https://github.com/openai/build-hours/blob/6ada288c768249573c6770e1b7983de29690bcf5/24-api-codex/skills/agentic-legibility/SKILL.md): An actual repository scanner reports seven legibility heuristics, selected scope and evidence. Static scanner source excerpts inspected; its scores do not establish runtime readiness. [Matt Pocock architecture review](https://github.com/mattpocock/skills/blob/4ae2317ddb22b046e26455e4f9c9b3aaaf62212d/skills/engineering/improve-codebase-architecture/SKILL.md): Architecture-friction exploration and before/after design candidates. Deep-module advice and HTML report are not bootstrap or check execution.

**Strongest counterargument.** This owner has unusually complete preservation and integration contracts. Refactoring the procedure without an observed task failure could reduce clarity and add a schema that nobody consumes.

**Preserve.** Assessment-only stays read-only; One integration owner and disjoint workers; Actual checks retain failure/unavailable states; No new provider or instruction framework.

**Acceptance trial.** Use one small and one monorepo fixture with misleading README commands; A cold independent run must find actual launch and focused checks; Keep evidence gaps visible and compare against a no-skill control.

**Next step.** Pilot one repo-owned readiness record before changing the global entrypoint.

**Pending-work boundary.** No relevant pending entrypoint change found.
