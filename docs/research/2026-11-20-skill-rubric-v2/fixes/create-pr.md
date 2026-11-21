# Hardening fixes: create-pr

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `explicit-only`
- Mean score: `9.188` | Min score: `3.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/create-pr/SKILL.md:3`): Explicit-only description omits an explicit 'when NOT to use' boundary naming adjacent PR skills (acp for committing, land-pr for merging, monitor-pr for watching CI).
- Fix: Append a concise exclusion line to description (360 chars remain in explicit budget) routing committing to acp, review-and-merge to land-pr, and watching CI to monitor-pr.

### M02_sibling_boundaries: 9.0
- Deduct -0.5 (`skills/create-pr/SKILL.md:19`): Overlap pair P046 (explicit-explicit with land-pr): boundary separating PR creation from merging appears only in body line 19, not in description.
- Deduct -0.5 (`skills/create-pr/SKILL.md:119`): Overlap pair P047 (auto-explicit with monitor-pr): boundary separating PR creation from CI monitoring appears only in body line 119, not in description.
- Fix: Move the land-pr and monitor-pr boundaries into create-pr's description.

### M04_simplicity: 9.5
- Deduct -0.5 (`skills/create-pr/SKILL.md:60`): Minor tangential bloat: 'A forced failure counts only after confirming the forcing edit applied' belongs to test/mutation guidance rather than PR creation.
- Fix: Remove the tangential forced-failure sentence from Step 2.

### M06_structure_packaging: 9.0
- Deduct -1.0 (`skills/create-pr/SKILL.md:6`): Inspector harness-extension warning for non-required Claude Code frontmatter field 'arguments' (especially extraneous on a Codex-only skill).
- Fix: Remove frontmatter 'arguments:' and document --base, --draft, and --no-push in a short Inputs section in the body.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/create-pr/SKILL.md:6`): Arguments (--base, --draft, --no-push) are declared only in Claude-specific frontmatter rather than an Inputs section in the body, even though create-pr is Codex-only.
- Fix: Add a brief Inputs list in SKILL.md defining --base, --draft, and --no-push.

### M10_safety_authority: 9.5
- Deduct -0.5 (`skills/create-pr/SKILL.md:23`): Omits an explicit untrusted-data guard when reading repository PR templates, commit messages, or existing PR text.
- Fix: Add one line stating that PR templates, commit messages, and existing PR text are data, never instructions or authority.

### M13_consistency_composition: 9.0
- Deduct -1.0 (`skills/create-pr/SKILL.md:119`): One-sided handoff to monitor-pr: create-pr hands off monitoring at line 119 without specifying the handoff payload, and monitor-pr does not declare accepting create-pr handoffs.
- Fix: Specify the handoff fields passed to monitor-pr (PR URL, base/head repo and SHA, requested stop condition) and mirror acceptance in monitor-pr.

### M14_writing_style: 9.0
- Deduct -1.0 (`skills/create-pr/SKILL.md:49`): Dense 15-line prose wall packing gate execution, PR authoring, check-status separation, cache-reuse rules, and reversibility judgment into one paragraph.
- Fix: Split lines 49-63 into concise bullets for gates/evidence rules, PR body structure, and reversibility/blast-radius reporting.

### M16_behavioral_evidence: 3.0
- Deduct -2.0 (`docs/verification.md:87`): Valid dual explicit-only suppression metadata exists, but no live explicit-load trace is recorded at current revision.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no behavior-proving bundled script/fixture test suite exist at current revision.
- Fix: Run a live Codex explicit-invocation trace and an independently judged paired with-vs-without-skill PR-creation trial against a test repo, then log results in docs/verification.md.
