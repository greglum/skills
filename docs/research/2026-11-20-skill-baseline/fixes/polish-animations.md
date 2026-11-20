# Fixes for polish-animations

Mean 9.12, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 7.5: Add to the description: 'Not for one element (use animate), a read-only ledger (use find-animation-opportunities), grading existing motion (use review-animations) or fixing existing stutter or handoffs (use ui-motion).' Add the reverse pointer to /polish-animations in the animate and review-animations descriptions or bodies.
- **simplicity** 8.5: Reduce resume.md to base commit, per-row owned paths, a diff hash, and a shared-token/primitive list; invalidate rows whose inputs changed
- **token_economy** 8.5: State plan-only once under Arguments (what runs, what is skipped, what is reported), and refer to it in one line elsewhere; keep the companion rule in one place
- **procedural_clarity** 8.5: Define the preflight branch step concretely (e.g. work on the current branch; isolate only for parallel builders; never pull without authority) and state the rule for deferring a Fix finding
- **evaluation_readiness** 6: Add an eval case: a small fixture app with known motion opportunities, plus a planted Block-level defect. Add assertions: plan-only makes no edits, no commits, blocked rows keep a saved patch, and the report separates passed/failed/not-run checks. Record one with/without comparison.
- **writing_clarity** 9: Say 'Without worktree isolation, build one group at a time in the current checkout', and break preflight into a short bulleted checklist
