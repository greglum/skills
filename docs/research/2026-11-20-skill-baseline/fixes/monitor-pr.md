# Fixes for monitor-pr

Mean 9.38, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 6.5: Add a 'Not for' clause to the description: 'Not for creating (create-pr), merging to completion (land-pr), resuming or rescoping (continue-pr), code review verdicts (review-pr) or multi-PR stack plans (plan-pr-stack).' Repeat the routing in the body.
- **procedural_clarity** 8.5: Add one explicit loop step: run the watcher; on exit 0, reconcile the event; on exit 3, rerun unless the stop condition is met; on exit 1 or 2, stop and report. Name where delivery rules usually live.
- **evaluation_readiness** 8.5: Add evals (for example evals/cases.json) with should and should-not trigger prompts against the sibling skills. Add gradable assertions for the handoff report: PR URL, exact head and base, one status from the allowed set, watcher exit reason, and no write without authority.
- **writing_clarity** 9: Rewrite with concrete verbs: 'After a push, rerun checks and re-read reviews tied to the new head SHA.' 'Do not end your turn expecting to be woken; if you cannot wait, report a handoff.'
