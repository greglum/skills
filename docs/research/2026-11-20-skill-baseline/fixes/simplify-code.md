# Fixes for simplify-code

Mean 9.16, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 6.5: Add to the description: 'Not for removing dead code or layers (delete-first), defect review (review-source, audit-ai-code), or review-only over-engineering verdicts (global-code-review).'
- **procedural_clarity** 9: Reword line 29 to 'When reading history, ignore bulk commits such as formatting or renames'; add a short report template with per-file status and passed/failed/unrun checks, and give a batch rule (e.g. one batch per directory or N files).
- **failure_handling** 8.5: In step 1 record the baseline status of the closest checks; in step 4 say: if a check that passed at baseline fails, revert that simplification or fix it, and report pre-existing failures separately.
- **evaluation_readiness** 6: Add an evals file with should/should-not trigger queries (including the delete-first, global-code-review and review-source boundaries) and two or three small fixtures: one where a tempting simplification changes behavior and must be rejected or reported unverified, and one clean file that must finish with no changes.
- **writing_clarity** 9: Rewrite line 37-39 as 'If you break code on purpose to prove a test catches it, confirm the break was applied before trusting the failure'; change 'This branch' to 'This comment mode'.
