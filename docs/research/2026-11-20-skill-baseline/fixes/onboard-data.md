# Fixes for onboard-data

Mean 9.25, scored at b59c6a0. Back to the [index](../fixes.md).

- **boundary_clarity** 7: Add 'Not for a single data dictionary (map-data-source) or a primer alone (learn-domain); run extract-documents first for PDF/Word sources; contract, validation or reconciliation work goes to telemetry-contract, temporal-validation or reconcile-metric' to the description. Add a line to the learn-domain and map-data-source descriptions naming onboard-data for full project onboarding.
- **token_economy** 9: Keep the input lists only in references/handoff.md and have each step say 'pass the inputs for this pass from the handoff contract'. State the status vocabulary once.
- **procedural_clarity** 8: Name the file (for example docs/onboarding/questions.md) and say it uses learn-domain's Questions columns plus a Sources column. Add a time-box rule: when time runs out, stop at the current step's Done condition and record the remaining steps as not run.
- **completion_verification** 9: Add 'every child question appears exactly once' and 'every README link resolves' to Finish. Require the primer's claim-status counts in the index.
- **evaluation_readiness** 7: Add an evals/ case with a small SQLite or CSV drop plus a short spec document. Include a planted doc-versus-data conflict and a duplicate question raised by both children. Add assertions: the conflict is kept with both sources, the duplicate is merged with both IDs listed, the counts match the dictionaries, and missing-child runs report 'not run'.
