# Hardening fixes: retro

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.719` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 8.5
- Deduct -1.5 (`skills/retro/SKILL.md:3`): Automatic skill description has no explicit 'when NOT to use' boundary naming excluded siblings (such as single-focus retros, analyze-agent-history, or learn-taste) despite 64 unused characters.
- Fix: Use the remaining budget in description to add an explicit negative boundary routing single-focus retros to their focus skill, session-correction mining to analyze-agent-history, and encoding lessons to learn-taste.

### M02_sibling_boundaries: 2.5
- Deduct -3.0 (`skills/retro/SKILL.md:3`): P011 (auto-auto) with analyze-agent-history: neither description nor body distinguishes repository retrospectives from session-correction retrospectives.
- Deduct -3.0 (`skills/retro/SKILL.md:3`): P097 (auto-auto) with learn-taste: neither description nor body distinguishes report-only 'lessons learned' retrospectives from persisting durable lessons.
- Deduct -0.5 (`skills/retro/SKILL.md:3`): P114 (auto-auto) with retro-agent-context: retro scopes to 'when no single focus is named', but retro-agent-context omits routing general retros back to retro.
- Deduct -0.5 (`skills/retro/SKILL.md:3`): P115 (auto-auto) with retro-agent-friction: retro scopes to 'when no single focus is named', but retro-agent-friction omits routing general retros back to retro.
- Deduct -0.5 (`skills/retro/SKILL.md:3`): P117 (auto-auto) with retro-verification: retro scopes to 'when no single focus is named', but retro-verification omits routing general retros back to retro.
- Fix: Exclude analyze-agent-history and learn-taste in retro's description and add reciprocal exclusions in analyze-agent-history, learn-taste, retro-agent-context, retro-agent-friction, and retro-verification.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/retro/SKILL.md:57`): Step 2 scores all four focuses 'by distinct incidents' without explaining how static-state signals (e.g., retro-agent-context instruction chains near a limit) compare against event-based incident counts.
- Fix: Clarify in step 2 how state-based context issues count as distinct items alongside commit/session incidents when ranking focuses.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/retro/SKILL.md:79`): Step 4 requires reporting coverage and gaps but does not explicitly require collector command/exit receipts or distinct failed/unavailable/unrun status labels.
- Fix: Require step 4's coverage block to record each focus collector's status (ran, git-only fallback, unavailable, or not run) with exit status.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/retro/SKILL.md:28`): Step 1 lacks an explicit stop path when the target directory is not a Git repository or has zero commits in the requested window.
- Fix: Add a brief stop rule in step 1 when Git history is absent or the window contains no commits.

### M13_consistency_composition: 9.0
- Deduct -1.0 (`skills/retro/SKILL.md:41`): One-sided handoff on 3 of 4 children: retro invokes subset triage sections of retro-verification, retro-agent-context, and retro-agent-friction, none of which acknowledge retro or a caller-triage contract.
- Fix: Add a brief reciprocal caller-triage note and general-retro pointer to retro in retro-verification, retro-agent-context, and retro-agent-friction.

### M16_behavioral_evidence: 1.0
- Deduct -4.0 (`docs/verification.md:87`): No observable should-trigger or should-not-trigger invocation trace recorded for this automatic skill at the current revision.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial, paired with-vs-without-skill evaluation, or bundled test suite exists.
- Fix: Run and record real-harness trigger traces (distinguishing general retros from single-focus retros) and a paired behavioral eval verifying triage-only non-mutation and top-2 dispatch in docs/verification.md.
