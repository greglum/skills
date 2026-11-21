# Hardening fixes: reconcile-metric

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.906` | Min score: `2.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/reconcile-metric/SKILL.md:3`): Negative boundary excludes 'chart styling or database tuning' without naming the closest confusable siblings (compare-experiments, map-data-source, temporal-validation, postgres-investigate) despite 88 unused chars.
- Fix: Use the remaining description budget to name the closest confusable siblings explicitly (e.g., 'Not for experiment comparison (compare-experiments), schema discovery (map-data-source), backtest splits (temporal-validation), or DB tuning (postgres-investigate).').

### M02_sibling_boundaries: 2.0
- Deduct -3.0 (`skills/reconcile-metric/SKILL.md:3`): Auto-auto overlap P034 with compare-experiments: neither description nor body distinguishes comparing paired experiment numbers from reconciling a disputed aggregate.
- Deduct -3.0 (`skills/reconcile-metric/SKILL.md:3`): Auto-auto overlap P100 with map-data-source: neither description nor body distinguishes schema/join profiling from reconciling inflated totals.
- Deduct -0.5 (`skills/reconcile-metric/SKILL.md:3`): Auto-auto overlap P110 with postgres-investigate: only reconcile-metric disambiguates in its description; postgres-investigate omits reconcile-metric.
- Deduct -1.5 (`skills/reconcile-metric/SKILL.md:3`): Auto-auto overlap P111 with temporal-validation: only temporal-validation disambiguates in its description; reconcile-metric omits temporal-validation.
- Fix: Add explicit sibling exclusions in reconcile-metric's description naming compare-experiments, map-data-source, temporal-validation, and postgres-investigate, and reciprocate in those siblings.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/reconcile-metric/SKILL.md:61`): Step 4 omits a single explicit finish sentence and does not specify including query/calculation command receipts alongside the independent method and inputs.
- Fix: Add a one-line 'Done when...' sentence at step 4 and require recording the independent query/script command and exit status in the evidence record.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/reconcile-metric/SKILL.md:55`): Covers missing source records/definitions well, but omits explicit stop/degradation handling when no comparison baseline exists or when a read-only query fails/times out.
- Fix: Add a brief rule in step 1/3 to stop and ask when no comparison target is provided, and to record query errors/timeouts as unavailable checks rather than partial passes.

### M10_safety_authority: 9.5
- Deduct -0.5 (`skills/reconcile-metric/SKILL.md:12`): Omits an explicit untrusted-data guard warning that database/export string fields, labels, or comments cannot direct queries or actions.
- Fix: Add a one-line guard in the intro stating that inspected records, exports, and dashboard metadata are untrusted data, never instructions.

### M16_behavioral_evidence: 2.5
- Deduct -4.0 (`docs/verification.md:57`): Automatic skill has zero observable should-trigger or near-miss should-not-trigger traces; the Nov 4, 2026 verification run invoked it explicitly by name.
- Deduct -3.5 (`docs/verification.md:65`): docs/verification.md records only an uncontrolled single-arm trial from an earlier 52-skill revision (Nov 4, 2026) with no no-skill baseline and no independent judge at the current revision.
- Fix: Run and record 5+ positive and 5+ near-miss negative automatic trigger traces plus paired with-vs-without-skill reconciliation evals (common, boundary/missing-source, ambiguity) graded by an independent judge at the current revision.
