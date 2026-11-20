# Fixes for create-pr

Mean 9.44, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 8.5: Add to the description: 'Not for committing (use acp), merging (use land-pr) or watching CI (use monitor-pr).'
- **token_economy** 9: Delete lines 53-54. Cut lines 56-60 down to 'Report only checks you observed; separate passed, failed and unrun.'
- **evaluation_readiness** 7: Add a references/evals.md with 5-6 scenarios and their expected outcomes, each with assertions a judge can grade, for example 'no PR created on empty diff' and 'existing PR URL returned, no duplicate'.
- **writing_clarity** 9: Rewrite line 93-94 as 'Example (adjust --head to your client's fork syntax):'. Replace 'tuple' with 'base repo, base branch, head repo and head branch'. Rewrap line 109.
