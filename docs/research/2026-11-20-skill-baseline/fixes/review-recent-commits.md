# Fixes for review-recent-commits

Mean 9.31, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 7.5: Add 'For a review against a named standards file use global-code-review; for AI-authoring defect patterns use audit-ai-code' to the description or Input and boundaries section, and add a reciprocal 'Use review-recent-commits for committed history' clause to the review-pr and review-pending-changes descriptions.
- **procedural_clarity** 8: Add the concrete filter check (for example, read .gitattributes and `git config --get-regexp '^filter\.'` for each path and submodule) and a pass/fail rule; state whether unrelated named commits get per-commit verdicts plus an overall one.
- **evaluation_readiness** 7: Add an evals file with a few fixture repositories (planted bug in a commit, bug fixed by a later commit, merge with conflict resolution, commit editing AGENTS.md) and expected verdicts and attribution assertions, plus a read-only assertion.
