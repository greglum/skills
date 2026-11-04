# docs-sync

**REFINE · P2 · medium confidence.**

The portable value is claim truth, canonical ownership and audit/edit distinction. It ships no document impact mapper, claim ledger validator or execution harness. It already distinguishes history and policy from a false current claim, which a code-is-truth shortcut can lose.

Local evidence: `skills/docs-sync/SKILL.md:18-37`, `skills/docs-sync/SKILL.md:39-60`, `skills/docs-sync/SKILL.md:62-88`.

Alternatives:

- [microsoft contributors](https://github.com/microsoft/apm/tree/2920043258932f0f67e6f01df7b9047eb42f358c): APM supplies a no-change/in-place/structural impact classifier, schema-bounded panel returns and claim-extraction/evidence scripts. Limit: Actual scripts are present, but APM path conventions and panel economics are repository-specific; advertised hit rate is not independently established.

- [warpdotdev contributors](https://github.com/warpdotdev/common-skills/tree/8792394ff1b655e0af451b8fabb68ef0cfcbd208): PR creation explicitly reuses still-valid implementation validation instead of rerunning a full gate by default. Limit: Related workflow evidence, not a general docs synchronizer; its project-specific test exemptions are not transferable.

**Greenfield design.** Keep one docs owner with explicit scopes. For a large corpus, add a small claim ledger using the existing docs map and source locations, separating extraction, evidence and disposition. Use deterministic link/command checks where an owner already supplies them.

**Decision.** Refine scope input and reusable claim evidence first. Do not import a CDO/editorial/growth panel or create three new global docs skills from a project-specific topology.

**Counterargument.** Plain prose plus source reads can be enough for a few files; maintaining a claim index could create a second stale source of truth.

**Keep and migrate.** Audit writes nothing; Historical/required policy is not erased to match code; Commands execute only within authority.

**Acceptance trial.** A changed CLI flag finds affected inbound docs; A historical result remains dated rather than rewritten; Unsupported command execution is reported unrun.

**Next action.** Use the pending compatibility clarification, then pilot a claim table on a bounded docs change before building an index.

**Excluded pending work.** Pending docs-sync adds only a compatibility/fallback statement. No claim-mapping machinery is already pending.

[Lane method and source ledger](../workflow.md).
