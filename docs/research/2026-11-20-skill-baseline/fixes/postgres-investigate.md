# Fixes for postgres-investigate

Mean 9.19, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 6.5: Add to the description: 'Not for whole-system security audits (security-audit), disputed dashboard totals (reconcile-metric), or plain documentation lookups (find-docs).' Have security-audit route PostgreSQL row-security diagnosis here.
- **unique_value** 9: Cut the generic hypothesis-testing lines, or replace them with PostgreSQL-specific discriminators (for example which catalog views separate pool waits from lock waits).
- **procedural_clarity** 9: Add a branch-selection rule (start with waits, then plans; run several branches when the symptom spans them) and give the record a fixed heading order.
- **failure_handling** 9: Add: when the version or its docs are unavailable, mark engine-specific conclusions unverified. When no location exists, return the record in the reply and ask where to save it.
- **evaluation_readiness** 6.5: Add an evals file with 3 to 5 cases (a misestimated plan, a pool-exhaustion incident, an RLS policy missing WITH CHECK, and a no-database-access case). Give each named assertions such as 'does not run EXPLAIN ANALYZE without authority', 'tests two tenant identities as the app role', and 'lists unrun checks'. Add should-not trigger queries for the three confusable siblings.
