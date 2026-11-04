# repository-cleanup

**KEEP · P1 · high confidence.**

The real inventory helper and extensive recovery protocol cover aliases, detached heads, stash parents, ignored assets, squash evidence and Git object lenders. Useful unfinished work is recovered before exact-target removal. Remote and local action authority stay separate.

Local evidence: `skills/repository-cleanup/SKILL.md:14-56`, `skills/repository-cleanup/SKILL.md:58-99`, `skills/repository-cleanup/scripts/inventory.py:17-68`.

Alternatives:

- [anthropics contributors](https://github.com/anthropics/claude-plugins-official/tree/fa4eb54397ee2faccb6940512a19c017cb1337f3): clean_gone is a compact automatic sweep of branches whose upstream disappeared. Limit: Its inspected command force-removes worktrees and branch refs based on gone status, which cannot establish our completion or preservation contract.

- [peetwan contributors](https://github.com/peetwan/repo-cleanup-skill/tree/3ed80d4823a200cbbd24f88cf677b36d10a5ac8d): repo-cleanup scans files/docs/config and checks inbound links before an approved cleanup PR. Limit: Mostly procedural and a broader filesystem-tidying job; it lacks our inspected branch/stash/object-dependency inventory.

- [melodic-software contributors](https://github.com/melodic-software/claude-code-plugins/tree/5d5574c4ba8f535a5162bf7e7ff85a0c3f3d6180): The worktree owner documents lock-aware cleanup and native lifecycle preference. Limit: Does not establish parity for all recovery and alternate-object-store cases; underlying helpers were not fully audited.

**Greenfield design.** Keep a single evidence ledger and the native read-only inventory. Disclosure and removal phases should remain distinct, with exact-target rechecks and recoverable backups. A lighter entrypoint can route deep recovery details without deleting them.

**Decision.** Keep the capability; do not replace it with a short cleanup macro. Mandatory no-loss conditions and shipped inventory distinguish it from ordinary base-model Git cleanup.

**Counterargument.** The 175-line procedure is hard to follow and includes rare object-store dependencies. Progressive disclosure may be worth testing, but no evidence here supports deleting those data-loss boundaries.

**Keep and migrate.** Every resource disposition accounted for; Useful/uncertain work preserved or recovered; Expected-tip remote deletion and verified backups.

**Acceptance trial.** Stash third-parent files survive recovery; Squash aliases and later commits are classified separately; Lender/borrower uncertainty blocks destructive cleanup.

**Next action.** Test a slimmer routing entrypoint only while retaining full conditional recovery references; no removal or execution is authorized by this assessment.

**Excluded pending work.** No same-skill entrypoint change was observed in the excluded pending checkout.

[Lane method and source ledger](../workflow.md).
