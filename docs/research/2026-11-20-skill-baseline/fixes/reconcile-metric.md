# Fixes for reconcile-metric

Mean 9.16, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 4.5: Replace the generic not-for clause in the description with named siblings, e.g. 'Not for comparing paired run samples (compare-experiments), checking sensor data against a contract (telemetry-contract), campaign planning (content-marketing), model validation splits (temporal-validation) or slow queries (postgres-investigate).' Keep within 360 characters, or move the lower-risk routes to a short 'Not for' line in the body.
- **unique_value** 9: Add one small planted-defect fixture (e.g. a join-fanout and average-of-rates case with its expected residual) that the procedure must expose, giving the skill something beyond a checklist.
- **procedural_clarity** 9: In step 1 state the branch: when definitions differ, report the mismatch as the first finding and trace each side under its own definition. In step 4 give a short fixed outline for the record.
- **evaluation_readiness** 6.5: Add a references/evals.md (or evals/ folder) with 2 to 3 should-trigger and should-not-trigger queries plus one fixture case (e.g. join inflation and a weighted-rate mismatch) with named assertions: residual stated with units, independent path used, confirmed causes separated from hypotheses.
