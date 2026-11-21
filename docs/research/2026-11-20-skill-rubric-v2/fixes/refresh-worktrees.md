# Hardening fixes: refresh-worktrees

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.844` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 8.5
- Deduct -1.5 (`skills/refresh-worktrees/SKILL.md:3`): Automatic skill description omits a 'when NOT to use' boundary despite 73 characters of unused budget.
- Fix: Add a concise negative boundary in description routing stale-branch/worktree recovery sweeps to repository-cleanup.

### M02_sibling_boundaries: 7.0
- Deduct -1.5 (`skills/refresh-worktrees/SKILL.md:3`): P112 auto-auto overlap with repository-cleanup is disambiguated only in repository-cleanup's description; refresh-worktrees omits it.
- Deduct -1.5 (`skills/refresh-worktrees/SKILL.md:96`): Body duplicates repository-cleanup's completed-PR verification and expected-tip-lease remote branch deletion workflow without handing off to repository-cleanup.
- Fix: Exclude repository-cleanup in description and hand completed-PR/remote-branch cleanup to repository-cleanup instead of duplicating its procedure.

### M04_simplicity: 9.5
- Deduct -0.5 (`skills/refresh-worktrees/SKILL.md:77`): Minor repetition of session-authority reuse (lines 72 and 77) and plan invalidation on changed evidence (lines 90 and 97).
- Fix: State session-authority reuse and pre-write recheck invalidation once each.

### M06_structure_packaging: 9.5
- Deduct -0.5 (`skills/refresh-worktrees/SKILL.md:4`): compatibility mentions Git 2.x and remote access, but omits the optional PR-hosting connector (for example gh) required to verify merged PR state in step 2/step 4.
- Fix: Note in compatibility that completed-PR cleanup checks also require a PR connector (such as gh) and remain unverified without it.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/refresh-worktrees/SKILL.md:102`): Step 4 instructs deleting remote branches 'with an expected-tip lease' without showing the exact Git flag syntax (unlike the explicit merge --ff-only command in line 93).
- Fix: Show the exact command pattern (`git push --force-with-lease=refs/heads/<branch>:<expected-sha> <remote> :<branch>`) so mid-tier models do not use an unsafe delete form.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/refresh-worktrees/SKILL.md:112`): Steps 1-4 lack phase-level checks and step 5 does not explicitly require command/exit receipts for git and setup operations.
- Fix: Require command/exit receipts in step 5 and add brief readiness checks before step 4 executes writes.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/refresh-worktrees/SKILL.md:14`): No explicit stop/refusal path when run outside a Git repository, when requested worktree paths do not exist, or when PR-hosting access is unavailable for completed-PR checks.
- Fix: Add a brief refusal/fallback line in step 1/step 2 for non-Git targets, missing worktree paths, and unavailable PR metadata.

### M11_bundled_code: 9.0
- Deduct -1.0 (`skills/refresh-worktrees/SKILL.md:25`): Branch B: asks the LLM to manually run partial-clone, clean/process filter, attribute, and submodule preflight across worktrees without a deterministic read-only inventory script.
- Fix: Bundle a read-only worktree inventory/preflight helper (or share repository-cleanup's inventory.py via test_shared_copies.py) with planted-defect tests.

### M13_consistency_composition: 9.0
- Deduct -1.0 (`skills/refresh-worktrees/SKILL.md:72`): One-sided handoff: repository-cleanup:132 hands routine worktree updates to refresh-worktrees, while refresh-worktrees never names repository-cleanup or states an accepted handoff contract.
- Fix: Add a two-sided handoff noting inputs accepted from repository-cleanup and routing stale-work/PR cleanup back to repository-cleanup.

### M14_writing_style: 9.5
- Deduct -0.5 (`skills/refresh-worktrees/SKILL.md:72`): Lines 72-75 pack multiple nested clauses and conditions into one dense four-line sentence.
- Fix: Split lines 72-76 into two short sentences separating worktree removal eligibility from branch deletion.

### M16_behavioral_evidence: 1.0
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has no observable should-trigger or should-not-trigger invocation trace at the current revision.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no bundled script/fixture test suite recorded at the current revision.
- Fix: Run and record native trigger traces and an independently judged paired with-vs-without-skill eval (dirty worktree preservation, squash-merged branch check, fast-forward refusal) in docs/verification.md.
