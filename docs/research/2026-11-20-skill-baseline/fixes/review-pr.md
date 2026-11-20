# Fixes for review-pr

Mean 9.03, scored at 2ee9068. Back to the [index](../fixes.md).

- **trigger_precision** 9: Rewrite the description to start with 'Use when asked to review a PR or branch diff, including a re-review after fixes', keeping the verdict and read-only clause.
- **boundary_clarity** 6.5: Add to the description: 'Not for uncommitted work (review-pending-changes), named commits (review-recent-commits), merging (land-pr), a reading guide (guided-review), a review against a named standards file (global-code-review), or AI-authoring defect audits (audit-ai-code).' Extend the Scope section at SKILL.md:32 with the same routes, including security-audit and monitor-pr.
- **token_economy** 8.5: Delete the no-op sentences at SKILL.md:23-26 and re-review.md:27, cut checklist.md:8-9 to the 'explicitly addresses' rule, and keep each repeated rule in one owner (re-review.md for reopening; resolving.md for historical freshness).
- **procedural_clarity** 8: Name the read-only commands for the filter check, list the identity fields to record (owner/repo for base and head), and state that the review always prints to the terminal and --comment additionally posts it.
- **completion_verification** 9: Add explicit Coverage, Freshness, Instructions, Unrun gates and Preservation sections to the template, with verified, failed and unverified states.
- **evaluation_readiness** 6.5: Add an evals file with should/should-not invocation prompts and 3-5 fixture comparisons (planted bug, credential literal, stale head, missing object, clean PR), each with assertions on verdict, disclosure order and coverage fields.
- **writing_clarity** 9: Rewrite SKILL.md:34 as 'Report a security, data-loss or credential finding as soon as you find it.' and split SKILL.md:56 and :80 into short one-rule sentences.
