# create-pr

**REFINE · P2 · high confidence.**

The owner resolves base and head repositories independently, pins the remote base, uses merge-base scope, avoids duplicate PRs and reads creation back. It has no special publisher implementation; native Git and the forge client execute the operation.

Local evidence: `skills/create-pr/SKILL.md:22-46`, `skills/create-pr/SKILL.md:67-108`.

Alternatives:

- [anthropics contributors](https://github.com/anthropics/claude-plugins-official/tree/fa4eb54397ee2faccb6940512a19c017cb1337f3): commit-push-pr performs a compact branch/commit/push/create sequence. Limit: Assumes origin and blends committing with publication, unlike this committed-change-only contract.

- [warpdotdev contributors](https://github.com/warpdotdev/common-skills/tree/8792394ff1b655e0af451b8fabb68ef0cfcbd208): create-pr encodes repository templates, targeted validation and task links. Limit: Warp-specific master, scripts and tests cannot become global policy; it merges the base as part of preparation.

**Greenfield design.** Build a concise committed-head publisher with a private receipt of target tuple, reviewed head/base, validation and created/existing outcome. Use the native client; retain retries as idempotent lookup of that exact tuple. Keep fork and draft refusal details conditional.

**Decision.** Refine metadata and evidence reuse rather than merge this into acp. A PR can be requested from already committed work and can finish independently of committing.

**Counterargument.** The common one-repository happy path is overexplained. A short native command may already cover users who never work with forks or ambiguous bases.

**Keep and migrate.** No implicit commit of dirty work; Fork/base/head identity and duplicate handling; No review requests, merge or history rewrite implied.

**Acceptance trial.** An existing matching fork PR is returned without duplication; Uncertain create timeout resolves by lookup; Recorded remote head differs: creation stops before publishing wrong content.

**Next action.** Integrate pending broad-tool-grant removal and cached-evidence clarification; compare a shorter common path on fork and timeout cases.

**Excluded pending work.** Pending create-pr already removes allowed-tools and repairs cached-result wording; preserve those improvements.

[Lane method and source ledger](../workflow.md).
