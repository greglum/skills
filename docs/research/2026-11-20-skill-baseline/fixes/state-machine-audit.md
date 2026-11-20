# Fixes for state-machine-audit

Mean 9.16, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 6.5: Add a 'not for' clause to the description: 'Not for fixing code (write-swift, ui-motion), general defect review (review-source), or finding variants of a known bug (find-bug-variants).' Add one routing line to the body as well.
- **procedural_clarity** 8.5: Add a decision rule: by default, model the subsystem that owns the named user outcome. List the other subsystems as unmodeled with a reason, and model more only when the user asks or a found invariant crosses into them.
- **completion_verification** 8.5: Define the final report shape with an explicit verified / reproduced failure / unverified-or-blocked split. Add a Ready line to the 'Show the flow and hand off' section, for example 'chart transitions match ledger rows; omitted transitions listed'.
- **failure_handling** 9: Add one line: with no checker or runnable code, fall back to a source trace, label the result as source evidence only, and name the missing tool. Add another: if no state owner controls the named outcome, report that with the searched locations and stop.
- **safety_authority** 8.5: Add: 'Run code only against local or stubbed storage, network and queues; ask before any run that could write durable data or call an external service.'
- **portability** 9: Add compatibility: 'Needs file read and search; running code or a model checker is optional; without them, report source-trace evidence only.' Add agents/openai.yaml with policy.allow_implicit_invocation: true.
- **evaluation_readiness** 8: Add an evals file to the bundle, or a linked repo eval, with the six judge criteria as assertions: owner/source accuracy, invariant, event/guard coverage, evidence and limits, chart fidelity, scope. Include one small fixture with a planted stale-callback guard defect and a should-not-trigger query set covering the five confusable pairs.
