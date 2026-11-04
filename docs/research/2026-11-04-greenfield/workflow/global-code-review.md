# global-code-review

**REFINE · P1 · high confidence.**

The independently requestable job is reviewing against a named personal standards file plus project rules, followed by a simplicity pass. It is not source-wide audit, integration contract review or spec review. It ships guidance only, including classification and gates checks.

Local evidence: `skills/global-code-review/SKILL.md:45-83`, `skills/global-code-review/SKILL.md:85-125`, `skills/global-code-review/references/gates.md:1`.

Alternatives:

- [anthropics contributors](https://github.com/anthropics/claude-plugins-official/tree/fa4eb54397ee2faccb6940512a19c017cb1337f3): Official code-review dispatches independent compliance and bug passes, validates candidates and avoids unsolicited comments. Limit: It narrows to CLAUDE.md and selected high-signal bugs, hardcodes models and excludes significant input-dependent failures.

- [warpdotdev contributors](https://github.com/warpdotdev/common-skills/tree/8792394ff1b655e0af451b8fabb68ef0cfcbd208): Structured PR review has a companion-local specialization contract and a fixed JSON output schema. Limit: Its comment severity/testing conventions and GitHub publishing schema are not a global personal-standards contract.

**Greenfield design.** Build a thin standards-review owner: exact diff plus applicable user/project rules in, evidenced violations/simplicity/judgment and limits out. Keep native diff scope collection outside its reasoning rubric. Resolve instruction priority explicitly rather than declaring every repository file superior.

**Decision.** Refine the unconditional repo-wins precedence statement. This is a real instruction conflict risk, and a pending correction already exists. Keep the skill separate from broad PR review because the request and verdict differ.

**Counterargument.** A standards pass is a natural mode of review-pr, so a separate description may compete for selection. There is no measured trigger-confusion evidence here to justify retirement.

**Keep and migrate.** Higher-priority instructions and explicit user overrides; Judgment stays distinct from rule violation; No edits or spec-conformance claim.

**Acceptance trial.** Explicit user task override survives conflicting lower-priority repository text; Repo-specific refinement applies when not conflicting; A simplicity concern cites an actual unnecessary owner/layer.

**Next action.** Review and integrate the existing pending precedence fix instead of inventing another standards hierarchy.

**Excluded pending work.** Pending global-code-review already replaces unconditional repo precedence with instruction-aware resolution and unresolved-conflict reporting.

[Lane method and source ledger](../workflow.md).
