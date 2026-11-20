# Fixes for refresh-worktrees

Mean 9.09, scored at 2ee9068. Back to the [index](../fixes.md).

- **trigger_precision** 9: Rewrite the description's second sentence to list distinct triggers, for example "after a PR merges, to fast-forward clean worktrees to main, or to recreate an approved worktree". Leave the authority rules in the body.
- **boundary_clarity** 8: Add to the description: "Not for stale-work sweeps or branch cleanup (use repository-cleanup) or for rebasing and resuming a branch (use continue-pr)." Remove or narrow the cleanup-request clause at lines 72-79 to removing a worktree only after an approved recreation.
- **procedural_clarity** 7.5: Add concrete activity checks with fallback wording, add a table row for detached HEADs (preserve, or check out the base SHA only when authorized), and give a one-line report template with per-target columns.
- **failure_handling** 9: Add: without PR access, mark the target unverified and preserve it. Without the harness lifecycle tools, preserve the managed worktree and report it rather than removing it raw.
- **currency_consistency** 8.5: Keep the cleanup and deletion rules only in repository-cleanup. In refresh-worktrees, replace lines 72-79 and 100-103 with a one-line route to repository-cleanup.
- **evaluation_readiness** 6.5: Add evals with a few fixture repositories (clean ff-able, dirty, locked, squash-merged, detached, divergent base), each with assertions on the final HEAD and preserved files, plus trigger queries against repository-cleanup and continue-pr.
- **writing_clarity** 9: Split lines 72-77 into short sentences or a bullet list of covered actions, and replace the slash compounds with "and" or "or".
