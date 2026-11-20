# Fixes for acp

Mean 9.28, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 8.5: Add to the acp description: 'Does not open or merge PRs (use create-pr or land-pr) or give a defect verdict (use review-pending-changes).'
- **procedural_clarity** 9: State plainly that the agent proceeds without waiting unless scope is unresolved, and give a short report template (commits table, publication rows, preserved work, checks by status).
- **calibrated_freedom** 8.5: Add an exact isolated-index recipe to staging.md (copy the index, set GIT_INDEX_FILE, stage the reviewed hunks, commit, verify that the original index is unchanged), plus its verification command.
- **evaluation_readiness** 6: Add evals/ cases with fixture repos (unrelated staged hunk, split staged/unstaged path, rejected push, subtree without authority) and named assertions on the final index, commits and report.
