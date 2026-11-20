# Fixes for delete-first

Mean 9.06, scored at 2ee9068. Back to the [index](../fixes.md).

- **trigger_precision** 9: Make the contrast concrete: 'Use delete-first to remove code or layers; to rewrite remaining code more simply without deleting features, use simplify-code.'
- **boundary_clarity** 3: Add to delete-first's description: 'Not for branches, worktrees or stashes (repository-cleanup), test-suite pruning (tune-tests), or standards review of a diff (global-code-review / audit-ai-code).' Add reciprocal 'to remove dead code use delete-first' clauses to the simplify-code, review-source, global-code-review, audit-ai-code, tune-tests and repository-cleanup descriptions. Budget: delete-first is at 315/360 characters, so shorten the existing text to make room.
- **procedural_clarity** 8.5: Change line 59 to 'Map every tracked path in the target scope to one partition; a touched-scope run may be a single partition.' Merge the two ledger-location rules into one rule at step 1.6 with the audit-only exception stated there.
- **evaluation_readiness** 7: Add an evals file with should and should-not trigger queries (including the six confusable requests) and graded assertions. Examples: an audit-only run makes no edits; a test covering live code is classified Decide; a cut without a failing-check control becomes Decide; a refuter never receives evidence or confidence. Add a small fixture repository with planted dead code and a hidden string-built consumer.
