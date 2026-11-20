# Fixes for land-pr

Mean 9.03, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 7: Add one sibling-routing sentence to the description and a short 'Not for' list in the body: uncommitted work -> acp; a stale or old PR -> continue-pr first; watching only -> monitor-pr; stack ordering -> plan-pr-stack; review only -> review-pr or global-code-review.
- **simplicity** 8.5: Without ship or merge authority, stop at once and tell the user to run review-pr (or to give authority), instead of keeping a read-only review mode.
- **procedural_clarity** 8.5: State that an adopted PR's baseRefName sets <base>, and that a mismatch with the default base stops the run. Say plainly whether REPORT items block the merge, for example 'REPORT items never block; list them in the output'.
- **completion_verification** 8: Add a 'Stopped' or 'Review only' template that shows the ledger, the failed condition and the next command. Add a merge condition that every PR check on headRefOid passed, or is reported with its status.
- **failure_handling** 9: Add a fallback for an unset remote HEAD: use the PR's baseRefName or gh repo view --json defaultBranchRef, and stop only if both fail.
- **evaluation_readiness** 6.5: Add evals, for example no authority leading to no writes, a high-risk surface pausing before merge, a draft or multiple PRs stopping, a headRefOid mismatch blocking merge, an unavailable gate blocking merge, and a third revision cycle handing back. Each needs assertions on commands run and on the output fields.
