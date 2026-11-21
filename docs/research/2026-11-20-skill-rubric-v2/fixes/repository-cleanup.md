# Hardening fixes: repository-cleanup

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `9.062` | Min score: `2.5`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/repository-cleanup/SKILL.md:3`): Description omits pull requests even though auditing open, merged, and closed PRs is a central part of the workflow.
- Fix: Mention stale/open/closed PRs alongside branches, worktrees, and stashes in the description within the 360-character budget.

### M02_sibling_boundaries: 6.5
- Deduct -3.0 (`skills/repository-cleanup/SKILL.md:3`): P044 auto-auto overlap with continue-pr has no tie-breaker in either description or body.
- Deduct -0.5 (`skills/repository-cleanup/SKILL.md:3`): P112 auto-auto overlap with refresh-worktrees is disambiguated only in repository-cleanup's description.
- Fix: Add a tie-breaker in description separating multi-resource cleanup sweeps from resuming a single PR (continue-pr), and add reciprocal exclusions in continue-pr and refresh-worktrees.

### M05_token_cost: 9.5
- Deduct -0.5 (`skills/repository-cleanup/SKILL.md:41`): Specialized Git edge cases (object-store lender/borrower dissociation, filter attributes, third-parent stashes) add ~12.6KB inline when they could live in a conditional reference.
- Fix: Move rare Git storage edge cases (alternates/lenders, submodules, filter attributes) into a conditional reference loaded only when inventory.py flags them.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/repository-cleanup/SKILL.md:34`): Unnumbered H2 phases and a 25-line unbroken reconciliation paragraph reduce step scannability for mid-tier models.
- Fix: Number the top-level phases (1 to 5) and split the inventory reconciliation checklist into concise bullet points.

### M13_consistency_composition: 9.0
- Deduct -1.0 (`skills/repository-cleanup/SKILL.md:132`): One-sided handoff to refresh-worktrees (line 132) with no handoff contract or reciprocal route in refresh-worktrees.
- Fix: Define the handoff inputs passed to refresh-worktrees (base SHA, target paths, preservation notes) and reciprocate in refresh-worktrees.

### M14_writing_style: 9.0
- Deduct -1.0 (`skills/repository-cleanup/SKILL.md:34`): Dense 25-line unbroken prose wall covering PR reconciliation, hidden worktrees, submodules, filters, and object alternates.
- Fix: Break lines 34-58 into short focused bullet groups (PR reconciliation, hidden/nested checkouts, filters/submodules, object alternates).

### M15_freshness_provenance: 9.5
- Deduct -0.5 (`skills/repository-cleanup/SKILL.md:46`): External Git doc links sit directly in SKILL.md, with only one dated (Nov 5, 2026) and none carrying a recheck trigger.
- Fix: Move external Git documentation citations and their observation date + recheck trigger into a brief dated reference.

### M16_behavioral_evidence: 2.5
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has no observable should-trigger or near-miss should-not-trigger trace at the current revision.
- Deduct -3.5 (`docs/verification.md:87`): Bundled inventory.py regression tests pass against real disposable Git repos, but no paired with-vs-without-skill evaluation graded by a separate judge exists at the current revision.
- Fix: Run fresh-session trigger traces and a paired with-vs-without-skill cleanup evaluation graded by a separate judge, and record in docs/verification.md.
