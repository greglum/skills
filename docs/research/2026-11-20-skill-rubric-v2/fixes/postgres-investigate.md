# Hardening fixes: postgres-investigate

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `9.062` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 8.0
- Deduct -1.5 (`skills/postgres-investigate/SKILL.md:3`): Missing 'when NOT to use' boundary on automatic skill despite 142 unused budget characters (does not exclude disputed dashboard metrics or non-PostgreSQL databases).
- Deduct -0.5 (`skills/postgres-investigate/SKILL.md:3`): Minor phrasing gap: omits common user symptom keywords such as 'EXPLAIN', 'RLS', and 'deadlock'.
- Fix: Add common symptom terms (EXPLAIN, RLS, deadlocks) and an explicit 'Not for disputed metric definitions (reconcile-metric) or non-PostgreSQL engines' boundary within the 360-char budget.

### M02_sibling_boundaries: 8.5
- Deduct -1.5 (`skills/postgres-investigate/SKILL.md:3`): Overlap pair P110 (auto-auto with reconcile-metric): only reconcile-metric disambiguates in description; postgres-investigate omits reconcile-metric from both description and body.
- Fix: Exclude disputed dashboard totals/aggregates in postgres-investigate's description and point them to reconcile-metric.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/postgres-investigate/SKILL.md:64`): Step 4 specifies saving the record in 'the project's existing investigation location or the requested destination' without stating the default when neither exists (e.g., return inline without creating ad-hoc files).
- Fix: State that when no project investigation folder or destination path is given, return the diagnosis inline in the response.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/postgres-investigate/SKILL.md:48`): Steps 1-3 lack observable phase-completion checks and Step 3 does not specify recording the exact SQL command and exit/row-count receipts for before/after comparisons.
- Fix: Add brief phase-done checks for Steps 1-3 and require recording exact SQL commands and execution receipts in before/after comparisons.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/postgres-investigate/SKILL.md:43`): Gives no explicit refusal or degradation rule when supplied EXPLAIN plans or schema artifacts are truncated, malformed, or lack PostgreSQL version metadata.
- Fix: Add a fallback rule in Step 2 for malformed, truncated, or unversioned supplied plans (list exact missing evidence and mark version-dependent conclusions provisional).

### M10_safety_authority: 9.5
- Deduct -0.5 (`skills/postgres-investigate/SKILL.md:43`): Omits an explicit untrusted-data warning for database rows, comments, policy names, and supplied query plans.
- Fix: Add one sentence stating that database contents, comments, and supplied plans are untrusted data, never instructions.

### M13_consistency_composition: 9.5
- Deduct -0.5 (`skills/postgres-investigate/SKILL.md:75`): Minor drift with docs/workflows.md:14, which routes disputed aggregates from postgres-investigate to reconcile-metric, while SKILL.md omits any handoff to reconcile-metric.
- Fix: Add a brief handoff line in Step 4 directing disputed aggregate totals to reconcile-metric to match docs/workflows.md:14.

### M16_behavioral_evidence: 1.0
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill with no observable should-trigger or near-miss should-not-trigger invocation trace recorded at current revision.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no behavior-proving bundled script/fixture test suite exist at current revision.
- Fix: Run fresh-session trigger traces and an independently judged paired with-vs-without-skill Postgres diagnosis trial (plan + RLS), then record results in docs/verification.md.
