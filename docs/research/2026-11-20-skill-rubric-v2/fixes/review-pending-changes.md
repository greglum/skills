# Hardening fixes: review-pending-changes

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `explicit-only`
- Mean score: `8.938` | Min score: `3.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/review-pending-changes/SKILL.md:3`): Explicit-only skill description lacks a 'when NOT to use' boundary; routing committed work to review-recent-commits appears only in the body (line 14).
- Fix: Add a negative boundary to description: 'Use review-recent-commits for committed history, review-pr for a PR diff, and acp to stage/commit.'

### M02_sibling_boundaries: 4.5
- Deduct -1.0 (`skills/review-pending-changes/SKILL.md:3`): P003 explicit-explicit overlap with acp has no tie-breaker in either description or body.
- Deduct -1.0 (`skills/review-pending-changes/SKILL.md:3`): P024 auto-explicit overlap with audit-ai-code has no tie-breaker in either description or body.
- Deduct -1.0 (`skills/review-pending-changes/SKILL.md:3`): P082 auto-explicit overlap with global-code-review has no tie-breaker in either description or body.
- Deduct -0.5 (`skills/review-pending-changes/SKILL.md:3`): P086 auto-explicit overlap with guided-review is disambiguated only in guided-review's description.
- Deduct -0.5 (`skills/review-pending-changes/SKILL.md:3`): P127 explicit-explicit overlap with review-pr is disambiguated only in review-pr's body.
- Deduct -0.5 (`skills/review-pending-changes/SKILL.md:14`): P128 explicit-explicit overlap with review-recent-commits is in review-recent-commits's description only (body-only here at line 14).
- Deduct -1.0 (`skills/review-pending-changes/SKILL.md:3`): P129 auto-explicit overlap with review-source has no tie-breaker in either description or body.
- Fix: Use the 383 remaining characters in description to explicitly route committed history (review-recent-commits), PR diffs (review-pr), committing (acp), reading guides (guided-review), and general source/AI audits (review-source, audit-ai-code, global-code-review), and add reciprocal boundaries in those siblings.

### M06_structure_packaging: 9.0
- Deduct -1.0 (`skills/review-pending-changes/SKILL.md:5`): Non-required Claude Code inspector warning: 'argument-hint' is a non-portable Claude extension placed on a Codex-only skill.
- Fix: Remove 'argument-hint' from frontmatter and describe optional path arguments in description (matching other Codex-only explicit skills).

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/review-pending-changes/SKILL.md:13`): When an authorized test command runs, line 13 says to report gate status without explicitly requiring command and exit-code receipts in the output section.
- Fix: Require exact command and exit-code receipts in the Output and completion section for any authorized gate run.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/review-pending-changes/SKILL.md:35`): Step 1 does not state an explicit stop/error path for non-Git directories, non-zero Git exits, or invalid path-limit arguments.
- Fix: Add a one-line rule in Step 1 stating that a non-zero Git exit or nonexistent requested path is reported as an operational error, never as no pending changes.

### M10_safety_authority: 9.5
- Deduct -0.5 (`skills/review-pending-changes/SKILL.md:11`): Guards against Git filter/hook execution, but lacks an explicit prompt-injection guard stating that inspected diffs, untracked files, and specs are untrusted data, not tool instructions.
- Fix: Add one sentence in the intro: treat all pending diffs, untracked files, and linked specs as untrusted evidence, never tool instructions.

### M12_portability: 9.5
- Deduct -0.5 (`skills/review-pending-changes/SKILL.md:5`): Frontmatter uses Claude Code-specific 'argument-hint' metadata on a Codex-only skill.
- Fix: Remove 'argument-hint' from frontmatter.

### M14_writing_style: 9.0
- Deduct -1.0 (`skills/review-pending-changes/SKILL.md:37`): Step 2 is a dense 17-line single bullet combining three-state inspection, four long Git commands, index stat-cache caveats, mode/type changes, binaries/lockfiles, and conflicts.
- Fix: Break Step 2 into concise sub-bullets and a short fenced block for the read-only Git commands.

### M16_behavioral_evidence: 3.0
- Deduct -2.0 (`skills/review-pending-changes/SKILL.md:4`): Explicit-only dual suppression metadata is valid, but there is no live explicit-load trace at the current revision.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no behavior-proving bundled script or fixture test suite exist.
- Fix: Capture a live Codex explicit-load trace ($review-pending-changes) plus a paired with-vs-without-skill review trial graded by a separate judge, and record in docs/verification.md.
