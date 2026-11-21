# Hardening fixes: encode-correction

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.562` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 8.0
- Deduct -1.5 (`skills/encode-correction/SKILL.md:3`): Automatic skill description lacks a clear 'when NOT to use' boundary separating implementation from report-only retros, count-only history analysis, and style-guide updates.
- Deduct -0.5 (`skills/encode-correction/SKILL.md:3`): Uses niche phrasing 'requests inspired by pstack /correct' where plain terms like 'add a guardrail' or 'prevent recurrence' are clearer.
- Fix: Replace 'requests inspired by pstack /correct' with plain guardrail phrasing and add a negative boundary excluding report-only retros, count-only analysis, and taste/prose guides.

### M02_sibling_boundaries: 1.0
- Deduct -2.0 (`skills/encode-correction/SKILL.md:3`): Overlap pair P007 (agent-readiness vs encode-correction, auto-auto): boundary exists only in agent-readiness body, not in either description.
- Deduct -1.5 (`skills/encode-correction/SKILL.md:3`): Overlap pair P010 (analyze-agent-history vs encode-correction, auto-auto): only analyze-agent-history description disambiguates; encode-correction omits it.
- Deduct -2.0 (`skills/encode-correction/SKILL.md:10`): Overlap pair P065 (encode-correction vs learn-taste, auto-auto): boundary exists only in bodies, not in descriptions.
- Deduct -1.5 (`skills/encode-correction/SKILL.md:3`): Overlap pair P066 (encode-correction vs retro-agent-context, auto-auto): only retro-agent-context description disambiguates; encode-correction omits it.
- Deduct -2.0 (`skills/encode-correction/SKILL.md:3`): Overlap pair P067 (encode-correction vs retro-agent-friction, auto-auto): boundary exists only in retro-agent-friction body, not in descriptions.
- Deduct -1.5 (`skills/encode-correction/SKILL.md:3`): Overlap pair P068 (encode-correction vs retro-guardrails, auto-auto): only retro-guardrails description disambiguates; encode-correction omits it.
- Deduct -2.0 (`skills/encode-correction/SKILL.md:3`): Overlap pair P069 (encode-correction vs retro-verification, auto-auto): boundary exists only in retro-verification body, not in descriptions.
- Fix: Rewrite encode-correction's description to exclude report-only retrospectives (retro-*), count-only session analysis (analyze-agent-history), taste/prose guides (learn-taste), and broad repo readiness (agent-readiness), and coordinate mutual description updates.

### M05_token_cost: 9.5
- Deduct -0.5 (`skills/encode-correction/SKILL.md:106`): Link to references/provenance.md lacks a conditional trigger ('read only when...').
- Fix: Label line 106 so the agent reads references/provenance.md only when checking upstream provenance or departures.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/encode-correction/SKILL.md:90`): Step 4 directs recording multi-run progress 'in the existing task record' without stating where to record progress if no task record exists.
- Fix: Specify falling back to the final report or session scratch notes when no existing task record is present.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/encode-correction/SKILL.md:104`): Report section asks for 'required check results' without explicitly requiring the exact commands and exit codes.
- Fix: Require exact check commands, exit statuses, and FAIL/UNAVAILABLE/NOT RUN distinctions in the Report section.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/encode-correction/SKILL.md:21`): Step 1 does not state an explicit stop/refusal path when invoked outside a repository or with neither incident history nor an explicit user rule.
- Fix: Add a one-line stop rule in step 1: when neither repository history/incidents nor an explicit user rule is supplied, stop without editing and report the missing evidence.

### M13_consistency_composition: 9.0
- Deduct -1.0 (`skills/encode-correction/SKILL.md:21`): One-sided handoff: retro-guardrails, retro-verification, retro-agent-friction, retro-agent-context, and analyze-agent-history route into encode-correction (docs/workflows.md:40-43), but encode-correction never names those senders or the handoff fields it accepts.
- Fix: State in step 1 that encode-correction accepts finding handoffs from retro-* and analyze-agent-history carrying source revision, finding ID, verified incidents, owner, and unresolved limits.

### M16_behavioral_evidence: 1.0
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has no observable should/should-not trigger trace at the current revision in docs/verification.md.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no bundled script/fixture test suite at the current revision.
- Fix: Run a 5+ positive / 5+ near-miss negative trigger trace on target harnesses and an independently judged paired behavioral evaluation, then record receipts in docs/verification.md.
