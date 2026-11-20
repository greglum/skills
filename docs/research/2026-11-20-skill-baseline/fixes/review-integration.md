# Fixes for review-integration

Mean 9.38, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 8.5: Add to the description and body: 'Not for general defect review of a feature (use review-source) or auth and trust-boundary security review (use security-audit); request ordering and lifecycle races go to state-machine-audit.'
- **procedural_clarity** 9: Place the ledger after step 2 as the record that step fills, and add a short report skeleton: scope dispositions, ledger, findings, checks run/failed/unrun.
- **evaluation_readiness** 6.5: Add an evals file with a small client/server fixture that plants one real wire mismatch (for example an omitted-null key the client schema requires) and one intentional transformation that must not be reported, with assertions on the expected finding and non-finding.
