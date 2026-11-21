# Hardening fixes: review-integration

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `explicit-only`
- Mean score: `9.125` | Min score: `3.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/review-integration/SKILL.md:3`): Explicit-only skill description omits a 'when NOT to use' boundary despite 386 characters of unused budget.
- Fix: Add a brief negative boundary in description distinguishing client-API integration audits from general source audits (review-source) and PR diff reviews (review-pr).

### M02_sibling_boundaries: 8.0
- Deduct -1.0 (`skills/review-integration/SKILL.md:3`): P125 (review-pr, explicit-explicit): neither description nor body distinguishes client-API integration audits from committed PR diff reviews.
- Deduct -1.0 (`skills/review-integration/SKILL.md:3`): P126 (review-source, auto-explicit, S is explicit-only): neither description nor body distinguishes client-API contract reviews from general read-only source audits.
- Fix: Distinguish review-integration from review-source and review-pr in review-integration's description and add a reciprocal note in review-source.

### M04_simplicity: 9.5
- Deduct -0.5 (`skills/review-integration/SKILL.md:84`): Report schema mandates eight fixed table fields (including generic Effort and Value columns) and repeats the full 8-row table in the example.
- Fix: Trim generic Effort/Value columns unless requested, keeping Location, Evidence, Category, Issue/Impact, and Owning Fix.

### M05_token_cost: 9.5
- Deduct -0.5 (`skills/review-integration/SKILL.md:69`): references/focus-areas.md (13 lines) is loaded unconditionally in step 2 (default layer is all) without a conditional skip trigger, adding an extra hop for minimal token savings.
- Fix: Either inline the compact 6-row focus-areas table into SKILL.md or make loading conditional on a narrowed layer focus.

### M06_structure_packaging: 9.0
- Deduct -1.0 (`skills/review-integration/SKILL.md:6`): Non-required inspector harness-extension warning: frontmatter declares Claude Code-specific 'arguments' field (disable-model-invocation is required by check.py and not penalized).
- Fix: Remove the non-portable 'arguments' frontmatter block and state optional entity and layer scope filters in the SKILL.md body.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/review-integration/SKILL.md:21`): Input contract references 'entity' and 'layer' argument names from Claude-only frontmatter without showing how they are supplied in plain prompts or Codex.
- Fix: Document optional entity and layer scope filters as plain prompt inputs in the procedure intro.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/review-integration/SKILL.md:40`): Steps 1 and 2 omit explicit phase-completion checks (only the final Completion section states exit criteria).
- Fix: Add brief observable readiness lines at the end of steps 1 and 2.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/review-integration/SKILL.md:21`): No explicit refusal/stop path for invalid layer names, nonexistent entity targets, or repositories with no client-API integration boundary.
- Fix: Add a brief stop rule in step 1 for unrecognized layer filters, missing entity targets, or non-API repositories.

### M12_portability: 9.0
- Deduct -1.0 (`skills/review-integration/SKILL.md:6`): Relies on Claude Code's non-portable 'arguments' frontmatter extension without a cross-harness input fallback.
- Fix: Drop 'arguments' frontmatter and accept optional entity/layer narrowing directly from the user's invocation text across all harnesses.

### M16_behavioral_evidence: 3.0
- Deduct -2.0 (`docs/verification.md:87`): Explicit-only skill has valid dual suppression metadata (check.py clean), but no live explicit-load trace at the current revision.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no bundled script/fixture test suite recorded at the current revision.
- Fix: Run and record live explicit-invocation traces (/review-integration and $review-integration) and an independently judged paired with-vs-without-skill eval on a seeded client-API mismatch fixture in docs/verification.md.
