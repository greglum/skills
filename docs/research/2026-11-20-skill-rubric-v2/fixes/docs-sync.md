# Hardening fixes: docs-sync

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.469` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 8.5
- Deduct -1.5 (`skills/docs-sync/SKILL.md:3`): Automatic skill description omits a 'when NOT to use' boundary.
- Fix: Add a concise negative boundary to description excluding prose-only editing (deslop), external library lookup (find-docs), conversation-to-spec drafting (to-spec), and context retros (retro-agent-context).

### M02_sibling_boundaries: 1.0
- Deduct -3.0 (`skills/docs-sync/SKILL.md:3`): Overlap P006 (auto-auto) with agent-readiness has no tie-breaker in either description or body.
- Deduct -3.0 (`skills/docs-sync/SKILL.md:3`): Overlap P054 (auto-auto) with deslop has no tie-breaker in either description or body.
- Deduct -1.5 (`skills/docs-sync/SKILL.md:3`): Overlap P062 (auto-auto) with find-docs is disambiguated only in find-docs's description; docs-sync omits it.
- Deduct -1.5 (`skills/docs-sync/SKILL.md:3`): Overlap P063 (auto-auto) with retro-agent-context is disambiguated only in retro-agent-context's description; docs-sync omits it.
- Deduct -3.0 (`skills/docs-sync/SKILL.md:3`): Overlap P064 (auto-auto) with to-spec has no tie-breaker in either description or body.
- Fix: Tighten docs-sync description to exclude prose style edits (deslop), repo agent-setup restructures (agent-readiness), external library docs (find-docs), context retros (retro-agent-context), and new feature specs from chat (to-spec), and add reciprocal boundaries in siblings.

### M04_simplicity: 9.0
- Deduct -1.0 (`skills/docs-sync/SKILL.md:115`): Audit-mode read-only outputs and change-review scope limits are repeated across Sections 1, 3, and 4 (lines 20-21 vs 115-116 vs 147-148; line 29 vs 146-147).
- Fix: State each mode boundary once in Section 1 and refer to it succinctly in Sections 3 and 4.

### M05_token_cost: 9.5
- Deduct -0.5 (`skills/docs-sync/SKILL.md:82`): Dated-plan retention rules and the corpus claim ledger (lines 82-106) load eagerly even for small single-file README updates.
- Fix: Offload the dated-plan retention policy and corpus claim-ledger rules to a conditional reference loaded only for full-tree audits or dated-plan reviews.

### M06_structure_packaging: 9.0
- Deduct -1.0 (`skills/docs-sync/SKILL.md:5`): Non-required inspect_skill.py harness-extension warning: frontmatter uses Claude Code-only 'arguments' field.
- Fix: Remove the non-portable 'arguments' frontmatter block and keep scope/dry-run handling in the description and Step 1.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/docs-sync/SKILL.md:20`): Section 1 lists Audit, Edit, Change review, and Full-tree audit as four parallel bullets even though Change review and Full-tree audit are scopes orthogonal to Audit vs Edit.
- Fix: Separate mode (Audit vs Edit) from scope (named files, change review, full-tree audit) in Section 1.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/docs-sync/SKILL.md:144`): Steps 1-3 lack explicit phase-completion checks and Step 4 does not require command/exit-code receipts for executed documentation gates.
- Fix: Add brief phase-done checks to Steps 1-3 and require exact command and exit-code receipts for any documentation gates run in Step 4.

### M09_failure_handling: 9.0
- Deduct -1.0 (`skills/docs-sync/SKILL.md:141`): Missing partial-failure/rollback guidance for Edit mode when link/anchor rechecks or repository documentation gates fail after modifying or moving files.
- Fix: Specify in Section 4 that if a post-edit link check or required doc gate fails, fix the broken reference within scope or revert incomplete moves and report the failure before stopping.

### M12_portability: 9.5
- Deduct -0.5 (`skills/docs-sync/SKILL.md:5`): Frontmatter declares Claude Code-specific 'arguments' metadata rather than portable Agent Skills metadata.
- Fix: Remove the Claude-specific 'arguments' field from frontmatter.

### M13_consistency_composition: 9.0
- Deduct -1.0 (`skills/docs-sync/SKILL.md:18`): One-sided handoff: retro-agent-context hands stale-doc fixes to docs-sync with files and claims, but docs-sync does not state the handoff inputs it accepts.
- Fix: Document accepted handoff inputs in Section 1 (source revision, target file paths, claim findings, and unresolved items from callers such as retro-agent-context).

### M14_writing_style: 9.5
- Deduct -0.5 (`skills/docs-sync/SKILL.md:25`): Dense multi-clause bullets in Section 1 (Change review and Full-tree audit) pack several distinct rules into unbroken 6-line paragraphs.
- Fix: Split the Change review and Full-tree audit bullets into shorter sentences or sub-bullets.

### M16_behavioral_evidence: 2.5
- Deduct -2.5 (`docs/research/2026-11-20-skill-rubric-v2/trigger_eval.json:1`): Claude Code observable Skill trigger trace at current SHA showed routing gaps/errors: 2/5 positives, 5/5 near-miss negatives, errors=0.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no bundled script/fixture test suite exist for docs-sync.
- Fix: Harden description boundaries (2/5 pos, 5/5 neg), add Codex/Antigravity traces, and run independently judged paired with-vs-without eval.
