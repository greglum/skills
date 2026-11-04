# review-recent-commits

**REFINE · P1 · high confidence.**

The unique job is commit-by-commit attribution plus the selected series's net effect, with root/merge history handling and reconciliation against current state. A local historical verdict differs from a live PR verdict and can recommend revert without executing one.

Local evidence: `skills/review-recent-commits/SKILL.md:22-71`, `skills/review-recent-commits/SKILL.md:73-106`, `skills/review-recent-commits/references/inspection.md:1`.

Alternatives:

- [obra contributors](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7): requesting-code-review provides an exact base/head reviewer brief and requirements handoff. Limit: It describes one range and recurring review, not a root/merge/nonlinear history-attribution engine.

- [anthropics contributors](https://github.com/anthropics/claude-plugins-official/tree/fa4eb54397ee2faccb6940512a19c017cb1337f3): The official PR review has candidate validation and introduced-code focus. Limit: Its open-PR assumptions do not cover historical selected commits or a later commit resolving an earlier defect.

**Greenfield design.** Keep a focused immutable-history adapter that emits selected SHAs, parent relationships, per-commit attribution and net-series coverage. Reuse a conceptual review rubric, but do not confuse that with a shared implemented engine.

**Decision.** Refine native read safety and metadata while preserving history semantics. A three-mode review command is plausible, but should not replace this entrypoint before migration and trigger tests show a concrete benefit.

**Counterargument.** Users may prefer one review command with pending/PR/commits modes. Keeping several explicit names has discovery cost; no usage or selection evidence was collected here to settle that tradeoff.

**Keep and migrate.** No fetch, checkout, revert or code execution implied; Resolved-in-series findings do not block net result; Exact named revisions survive moving HEAD.

**Acceptance trial.** Root and merge commits get complete correct parent scope; Later fixes are marked resolved rather than repeated; Pending work remains unchanged and not used for attribution.

**Next action.** Integrate existing pending compatibility and safe-Git inspection changes, then compare a thinner adapter against current cases.

**Excluded pending work.** Pending recent-commits removes tool grants, adds compatibility, hardens status and inspection reads. These are existing work, not new recommendations.

[Lane method and source ledger](../workflow.md).
