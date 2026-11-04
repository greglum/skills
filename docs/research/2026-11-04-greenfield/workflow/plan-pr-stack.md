# plan-pr-stack

**REFINE · P2 · high confidence.**

The bundled offline planner is real, small tooling: explicit repository/head/base identities and dependency evidence become waves, unknowns and cycle witnesses. It performs no Git/network mutation and does not infer semantic ordering from file overlap.

Local evidence: `skills/plan-pr-stack/SKILL.md:10-34`, `skills/plan-pr-stack/scripts/plan_stack.py:52-144`.

Alternatives:

- [AlisinaDevelo contributors](https://github.com/AlisinaDevelo/md-files/tree/c38b6d25964295fe05395357f666957fdbe5bc87): The stacked-changes bundle ships a manifest validator and actual Git ancestry inspection, and documents provider/native submission and landing adapters. Limit: Merge adapter was only retrieved, not fully audited. GitHub private-preview/native availability and safe landing behavior are unverified.

- [melodic-software contributors](https://github.com/melodic-software/claude-code-plugins/tree/5d5574c4ba8f535a5162bf7e7ff85a0c3f3d6180): PR lifecycle has a conditional stacked-PR integration branch. Limit: Inspected top-level routing only; not a comparable offline dependency planner or independently tested native-stack implementation.

**Greenfield design.** Keep the offline graph algorithm. Add a narrowly scoped read-only collector only if users repeatedly need live PR sets; retain supplied snapshots as a first-class input. Separate branch ancestry, semantic dependency and merge readiness in the output contract.

**Decision.** Refine input collection rather than import a stack manager. The Greenfield product is a trustworthy ordering artifact, not restacking, queueing and landing with a hidden policy layer.

**Counterargument.** The planner may be less useful than a native stack tool for a single linear branch stack. A collector has ongoing forge-schema cost, and semantic dependencies still require human/source judgment.

**Keep and migrate.** Read-only planning; Unknown and external dependencies visible; Waves never imply safe parallel merges.

**Acceptance trial.** Cross-repository dependencies stay unresolved until evidenced; Overlap has no invented direction; Snapshot movement invalidates prior ordering.

**Next action.** Pilot one read-only collection adapter against the existing snapshot schema, only after a selected multi-PR planning need.

**Excluded pending work.** No same-skill entrypoint change was observed in the excluded pending checkout.

[Lane method and source ledger](../workflow.md).
