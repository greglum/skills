# acp

**REFINE · P2 · high confidence.**

The owner is a procedural publication workflow with scoped staging, cohesive groups, target verification and subtree branches; it ships no commit planner or mutating helper. Its distinctive value is preserving another task's index and verifying the outgoing destination, which a brief commit prompt can miss.

Local evidence: `skills/acp/SKILL.md:27-43`, `skills/acp/SKILL.md:57-98`, `skills/acp/references/staging.md:9-24`.

Alternatives:

- [anthropics contributors](https://github.com/anthropics/claude-plugins-official/tree/fa4eb54397ee2faccb6940512a19c017cb1337f3): The official commit and commit-push-pr commands are much shorter and cover the common single-commit path. Limit: The latter assumes origin and one commit. Neither inspected command supplies our task-ownership and unrelated-index protocol.

- [melodic-software contributors](https://github.com/melodic-software/claude-code-plugins/tree/5d5574c4ba8f535a5162bf7e7ff85a0c3f3d6180): Separates committing, one-shot PR and the wider PR lifecycle through action routing. Limit: Large plugin fleet; not a portable drop-in and lower-level commit code was not audited.

**Greenfield design.** Build a short publication decision path: identify task-owned content and destination, choose one or several cohesive commits, apply native Git with exact pre/post identities. Keep subtree edge cases conditional. Start with commands and a minimal receipt rather than an invented planner.

**Decision.** Refine evidence wording and shorten the common path; retain the named outcome. Replacing the whole owner with the official concise command would drop established preservation behavior.

**Counterargument.** Most ordinary commits need only native Git and user context. A 112-line recipe can add more friction than value if it always reads rare staging and subtree branches.

**Keep and migrate.** Explicit publication target and authority; Unrelated staged/unstaged split and hooks; No history rewrite or attribution invention.

**Acceptance trial.** Mixed staged/unstaged same-path fixture preserves excluded hunks; Clean worktree with outgoing commits is pushed when authorized; Fork/non-origin remote identity is confirmed.

**Next action.** Deliberately integrate the existing pending cached-evidence correction, then trial a slimmer common path without adding code.

**Excluded pending work.** Pending acp edit already distinguishes permitted cached evidence from skipped or unrun checks; do not duplicate it.

[Lane method and source ledger](../workflow.md).
