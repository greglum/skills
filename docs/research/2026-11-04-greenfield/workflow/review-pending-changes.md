# review-pending-changes

**REFINE · P1 · high confidence.**

The distinctive scope is all three states: HEAD, index and worktree, including untracked files, modes and conflicts. Attribution and preservation differ materially from a committed PR. It supplies no custom review runtime; it is an explicit assessment contract.

Local evidence: `skills/review-pending-changes/SKILL.md:8-14`, `skills/review-pending-changes/SKILL.md:22-54`.

Alternatives:

- [anthropics contributors](https://github.com/anthropics/claude-plugins-official/tree/fa4eb54397ee2faccb6940512a19c017cb1337f3): Official code review supplies an independent candidate-validation pattern. Limit: It is PR-focused, not a complete pending-state adapter, and it excludes many input-dependent concerns.

- [warpdotdev contributors](https://github.com/warpdotdev/common-skills/tree/8792394ff1b655e0af451b8fabb68ef0cfcbd208): Structured review.json and its validator make findings machine-consumable and check line references. Limit: The inspected validator expects an annotated PR diff, not staged/unstaged same-path state.

**Greenfield design.** Keep a focused pending adapter with a minimal snapshot ledger, then use a common conceptual defect rubric where appropriate. Prefer native scope collection and case-specific source investigation over inventing a shared review service.

**Decision.** Refine native read safety and coverage evidence; do not retire the command just to reduce names. Configured diff/textconv/fsmonitor hooks can execute even when the skill promises a read-only review, and a pending correction already addresses this.

**Counterargument.** A single review-changes skill with modes could reduce repeated prose. That is a migration experiment, not evidence of superiority: it must preserve pending-state semantics and standalone installation.

**Keep and migrate.** No staging or target-controlled execution; Three states and untracked files covered; Preservation hashes and nonapproval for incomplete coverage.

**Acceptance trial.** Configured external diff/textconv/fsmonitor programs are not invoked; Mixed same-path index/worktree changes remain distinguishable; New untracked content is reviewed without git add -N.

**Next action.** Integrate the already drafted safe-Git read correction, then test a shorter scope adapter against the current one.

**Excluded pending work.** Pending owner already adds no-pager/no-ext-diff/no-textconv and core.fsmonitor=false reads; do not duplicate those edits.

[Lane method and source ledger](../workflow.md).
