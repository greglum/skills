# refresh-worktrees

**KEEP · P2 · high confidence.**

This is a narrow maintenance procedure, not a cleanup clone. It resolves a base, checks active/dirty/locked/unique resources, updates only authorized clean fast-forwardable worktrees and accounts for preserved targets. It ships no mutating wrapper.

Local evidence: `skills/refresh-worktrees/SKILL.md:12-60`, `skills/refresh-worktrees/SKILL.md:80-110`.

Alternatives:

- [obra contributors](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7): using-git-worktrees recognizes existing isolation, native lifecycle tools and manual fallbacks. Limit: Its project-setup installs and permission-error in-place fallback do not fit this refresh-only authority boundary.

- [melodic-software contributors](https://github.com/melodic-software/claude-code-plugins/tree/5d5574c4ba8f535a5162bf7e7ff85a0c3f3d6180): A larger worktree lifecycle owner covers create/status/cleanup/audit with ownership conventions. Limit: Plugin-specific state, helpers and native-tool assumptions bring substantially greater packaging and host coupling.

**Greenfield design.** Build one refresh decision record per exact target and reuse native Git fast-forward. Keep creation/removal with lifecycle or cleanup owners. A new implementation would make preservation evidence easy to report, not broaden the action set.

**Decision.** Keep the small independent outcome. Its most important instructions are mandatory preservation failures that a normal git update command can miss.

**Counterargument.** Much of the preservation guidance overlaps repository-cleanup. For routine one-tree updates it can feel heavier than the operation. Conditional loading, not a merger, is the first simplification to test.

**Keep and migrate.** Clean does not mean disposable; Dirty/active/unique resources remain in place; No reset/rebase/force fallback after failure.

**Acceptance trial.** Dirty and locked trees are preserved; A clean ancestor fast-forwards to the exact base; Repeating the same refresh is a no-op.

**Next action.** Keep the current owner; a behavioral trial should prove the no-loss and repeatability contract before any condensing edit.

**Excluded pending work.** No same-skill entrypoint change was observed in the excluded pending checkout.

[Lane method and source ledger](../workflow.md).
