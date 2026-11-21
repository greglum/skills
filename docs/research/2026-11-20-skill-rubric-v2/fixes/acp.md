# Hardening fixes: acp

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `explicit-only`
- Mean score: `9.062` | Min score: `3.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/acp/SKILL.md:3`): Explicit-only description omits a 'when NOT to use' boundary excluding PR creation, branch merging, or read-only pre-commit review.
- Fix: Append a short exclusion to description: 'Not for read-only pre-commit review (review-pending-changes), opening PRs (create-pr), or merging branches (land-pr).'

### M02_sibling_boundaries: 7.5
- Deduct -0.5 (`skills/acp/SKILL.md:3`): Overlap pair P001 (acp vs create-pr, explicit-explicit): only create-pr disambiguates in its description; acp omits PR creation boundary.
- Deduct -1.0 (`skills/acp/SKILL.md:3`): Overlap pair P002 (acp vs land-pr, explicit-explicit): neither description nor body distinguishes acp from land-pr.
- Deduct -1.0 (`skills/acp/SKILL.md:3`): Overlap pair P003 (acp vs review-pending-changes, explicit-explicit): neither description nor body distinguishes acp's review-and-commit step from read-only review-pending-changes.
- Fix: Add explicit exclusions naming create-pr, land-pr, and review-pending-changes to acp's description (within its 600-character budget).

### M03_unique_value: 9.5
- Deduct -0.5 (`skills/acp/SKILL.md:82`): Isolated generic verification paragraph includes advice ('A forced failure counts only after confirming the forcing edit applied') unrelated to add/commit/push.
- Fix: Trim line 85-86's forced-failure sentence and keep only fresh-vs-cached gate reuse rules relevant to commit/push.

### M04_simplicity: 9.5
- Deduct -0.5 (`skills/acp/SKILL.md:6`): Claude Code arguments frontmatter block duplicates flag definitions also documented in references/grouping.md and steps 4-5 while being unused on Codex.
- Fix: Remove the non-portable arguments frontmatter block and state supported options once in SKILL.md or references/grouping.md.

### M06_structure_packaging: 9.0
- Deduct -1.0 (`skills/acp/SKILL.md:6`): Non-required inspect_skill.py warning: 'arguments' is a non-portable Claude Code extension (disable-model-invocation on line 5 is required by check.py and not penalized).
- Fix: Remove the 'arguments' frontmatter field so inspect_skill.py emits no non-required harness-extension warning.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/acp/SKILL.md:78`): Step 3 directs writing the commit message to a temporary file without specifying placement outside the repo or cleanup, risking an untracked file in the worktree.
- Fix: Specify creating the temporary message file outside the repository (such as OS temp dir) and removing it after committing.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/acp/SKILL.md:111`): Step 6 requires reporting 'required checks' without explicitly requiring command strings and exit-code receipts for fresh runs.
- Fix: Update step 6 to require the exact command and exit status for every required check run or reused.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/acp/SKILL.md:29`): No explicit refusal or stop path for malformed/out-of-scope inputs such as a non-Git directory, nonexistent --files target, or conflicting flags (--split with --no-split).
- Fix: Add a one-line guard in step 1 to stop and report when the target is not a Git repository, named files do not exist, or flags conflict.

### M12_portability: 9.0
- Deduct -1.0 (`skills/acp/SKILL.md:6`): Declares Claude Code's non-portable 'arguments' frontmatter block on a Codex-only skill without documenting how options are passed in plain prompt text.
- Fix: Replace the Claude-only arguments YAML block with concise plain-prompt option guidance in the body.

### M13_consistency_composition: 9.5
- Deduct -0.5 (`skills/acp/SKILL.md:6`): SKILL.md declares Claude-specific 'arguments' frontmatter while harnesses.json and docs/catalog.md declare acp as Codex-only.
- Fix: Remove the Claude-only arguments field to align SKILL.md metadata with its Codex-only target in harnesses.json and docs/catalog.md.

### M16_behavioral_evidence: 3.0
- Deduct -2.0 (`docs/verification.md:52`): Explicit-only skill has valid dual suppression metadata, but no live explicit-load trace at the current revision in docs/verification.md.
- Deduct -5.0 (`docs/verification.md:87`): No paired with-vs-without-skill behavioral trial and no bundled script/fixture test suite at the current revision.
- Fix: Record a live explicit $acp load trace on Codex and run an independently judged paired behavioral trial (unrelated-index preservation, rejected push, subtree gating) in docs/verification.md.
