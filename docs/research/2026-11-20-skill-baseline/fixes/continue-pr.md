# Fixes for continue-pr

Mean 9.19, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 5: Add a not-for clause to the description, for example: 'One PR or branch at a time; for ordering several PRs use plan-pr-stack, for sweeping stale branches use repository-cleanup, for routine worktree refreshes use refresh-worktrees, for watching CI use monitor-pr.' Add reciprocal routing lines to repository-cleanup and refresh-worktrees.
- **evaluation_readiness** 6: Add a few eval cases with assertions: a stale PR superseded by a merged replacement (expect Superseded, no close), a clean rebase that resurrects deliberately removed behavior (expect Rework), and a shared-branch rewrite without authority (expect no force push). Add should and should-not trigger queries against monitor-pr, refresh-worktrees and repository-cleanup.
