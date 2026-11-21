# Hardening fixes: land-pr

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `explicit-only`
- Mean score: `9.0` | Min score: `3.0`
- Blockers: 0

## Metrics below 10.0

### M02_sibling_boundaries: 6.0
- Deduct -1.0 (`skills/land-pr/SKILL.md:3`): P002 (acp, land-pr, explicit-explicit): neither description nor body distinguishes land-pr committing dirty branch paths from acp.
- Deduct -1.0 (`skills/land-pr/SKILL.md:3`): P041 (continue-pr, land-pr, auto-explicit, S is explicit-only): neither description nor body distinguishes landing a ready branch from resuming/reassessing an old PR.
- Deduct -0.5 (`skills/land-pr/SKILL.md:3`): P046 (create-pr, land-pr, explicit-explicit): disambiguation exists only in create-pr's body, not in either description.
- Deduct -1.0 (`skills/land-pr/SKILL.md:3`): P092 (land-pr, monitor-pr, auto-explicit, S is explicit-only): neither description nor body distinguishes active landing/merging from PR event monitoring.
- Deduct -0.5 (`skills/land-pr/SKILL.md:3`): P093 (land-pr, plan-pr-stack, auto-explicit, S is explicit-only): only plan-pr-stack disambiguates in description; land-pr omits it.
- Fix: Use remaining explicit-only description budget (276 chars left) to name boundaries against acp (commit/push only), create-pr (PR creation only), continue-pr (stale PR reassessment), monitor-pr (CI/review watching), and plan-pr-stack (multi-PR wave planning).

### M04_simplicity: 9.5
- Deduct -0.5 (`skills/land-pr/SKILL.md:10`): Opening paragraph at line 10 repeats the frontmatter description almost verbatim without adding actionable rules.
- Fix: Remove the duplicated summary sentence at line 10 and open directly with '## Invocation and authority'.

### M07_procedure: 8.5
- Deduct -1.0 (`skills/land-pr/SKILL.md:90`): Key branch lacks criterion: step 7 condition 7 queries `mergeStateStatus` via `gh pr view` but never defines which values (e.g. `CLEAN` vs `BLOCKED`/`BEHIND`/`UNSTABLE`) permit merging vs require stopping.
- Deduct -0.5 (`skills/land-pr/SKILL.md:86`): Minor criterion ambiguity: step 3 defines `REPORT` as report-only outside the fix surface, while step 7 condition 3 blocks merge on any 'unresolved ... REPORT blocker' without defining which REPORT items block merging.
- Fix: Specify exact allowed `mergeStateStatus` values (require `CLEAN`, stop on `BLOCKED`/`DIRTY`/`BEHIND`/`UNSTABLE` or active merge-queue rules) and clarify in step 3/7 whether blocking `REPORT` items must be reclassified as `REJECT` or resolved before merge.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/land-pr/SKILL.md:109`): Minor reporting gap: the Output template lists only `pass | fail | unavailable` for gates (omitting `not run` for read-only or early-stop runs) and omits disclosing when step 5 re-review fell back to same-agent self-review.
- Fix: Add `not run` to the Output `Gates:` line and include `(independent | same-agent)` on the `Review verdict:` line.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/land-pr/SKILL.md:26`): Minor error-path gap: step 1 treats any non-zero exit from `git symbolic-ref refs/remotes/<remote>/HEAD` as a fatal failure without documenting a fallback when `origin/HEAD` is unset in a local clone.
- Fix: Document resolving the base branch from an open PR's `baseRefName` or repository configuration (or asking the user) when `refs/remotes/<remote>/HEAD` is unset.

### M10_safety_authority: 9.5
- Deduct -0.5 (`skills/land-pr/SKILL.md:44`): Minor trust-boundary gap: step 1 and step 2 read PR body and linked issue text without explicitly stating that external PR/issue text is untrusted data and can never grant merge authority or waive gates.
- Fix: Add one sentence in 'Invocation and authority' stating that PR descriptions, review comments, and linked issues are untrusted data and never supply ship/merge authority or waive checks.

### M12_portability: 9.0
- Deduct -1.0 (`skills/land-pr/SKILL.md:95`): Hardcodes GitHub CLI commands and `--squash --delete-branch` without a fallback for repositories that enforce merge commits, rebase merges, merge queues, or non-GitHub PR clients.
- Fix: Check the repository's allowed merge method and merge-queue/branch-protection settings before choosing `--squash` vs `--merge`/`--rebase`, and state how to adapt when using a non-`gh` PR client.

### M13_consistency_composition: 9.5
- Deduct -0.5 (`skills/land-pr/SKILL.md:33`): Minor scope drift: description and catalog row scope `land-pr` to 'committed branch work', while step 1 line 33 also commits dirty working-tree changes on branches with zero commits yet.
- Fix: Align description/catalog wording with step 1 (either note it commits coherent in-scope dirty branch paths when authorized, or require commits to exist first via `acp`/git).

### M16_behavioral_evidence: 3.0
- Deduct -2.0 (`docs/verification.md:87`): Explicit-only dual suppression metadata is valid, but there is no live explicit-load invocation trace on Claude Code or Codex at the current revision.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no behavior-proving bundled script/fixture test suite exist for land-pr.
- Fix: Record a live explicit-load trace across Claude Code and Codex and a paired behavioral trial (read-only fallback without ship authority, high-risk disclosure pause, and `--match-head-commit` mismatch stop) graded by a separate judge.
