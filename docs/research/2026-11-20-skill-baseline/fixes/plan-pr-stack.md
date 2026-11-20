# Fixes for plan-pr-stack

Mean 9.19, scored at 2ee9068. Back to the [index](../fixes.md).

- **trigger_precision** 8.5: Rewrite the description front-loaded in request words, e.g. 'Work out the merge order for several open PRs: which depend on which, which touch the same files, and what is still unknown. Use when asked to order or untangle a PR stack.' Keep the read-only and not-merge-readiness clause.
- **boundary_clarity** 7: Add a not-for clause to the description ('Not for walking through a diff (guided-review), watching PR status (monitor-pr), resuming one PR (continue-pr), splitting future work into PRs (to-spec), or merging (land-pr)') and name land-pr/monitor-pr in the step 5 handoff.
- **procedural_clarity** 8.5: Give a short report skeleton (Waves, Edges with reasons, Blocked and why, Unknowns, Decisions needed) and name the snapshot location (e.g. a scratch path, not the repo). Define 'requested finish' or drop it.
- **failure_handling** 8.5: Add: 'On exit 2, fix the field named in stderr and rerun; if Python 3.10+ is unavailable, report that waves could not be computed and deliver the snapshot plus manual edge list marked unverified.'
- **resource_integrity** 9: Either link it from SKILL.md step 2 ('copy assets/example-snapshot.json as a starting shape') and add a test that runs the planner on it with expected waves, or delete it.
- **evaluation_readiness** 8.5: Add an evals file with should-trigger and should-not-trigger queries (including the five overlap.json requests) and one or two end-to-end cases with gradable assertions, e.g. 'no ordering derived from PR number', 'unknown file coverage reported'.
- **writing_clarity** 8.5: Rewrite steps 1 and 5 in short concrete sentences ('Record the repository, PR numbers and the time you looked'), and rejoin snapshot.md lines 83-84.
