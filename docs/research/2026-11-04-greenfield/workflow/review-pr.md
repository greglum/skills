# review-pr

**REFINE · P1 · high confidence.**

The owner binds immutable fork-aware objects, reads committed instructions and complete relevant blobs, attributes introduced versus incomplete repairs and reconciles prior findings. It does not execute target code or equate source approval with merge readiness.

Local evidence: `skills/review-pr/SKILL.md:37-94`, `skills/review-pr/SKILL.md:96-152`, `skills/review-pr/references/re-review.md:1`.

Alternatives:

- [anthropics contributors](https://github.com/anthropics/claude-plugins-official/tree/fa4eb54397ee2faccb6940512a19c017cb1337f3): Independent compliance/bug passes and candidate validation provide a simple reviewer coordination alternative. Limit: Hardcoded models, draft skipping and a diff-only high-signal policy would lose our selected-draft, context and reachable-boundary behavior.

- [warpdotdev contributors](https://github.com/warpdotdev/common-skills/tree/8792394ff1b655e0af451b8fabb68ef0cfcbd208): review.json plus a diff-location validator supplies reusable structured artifact machinery. Limit: Its binary verdict/schema and publication conventions differ. It does not prove our exact-head coverage or source attribution automatically.

**Greenfield design.** Keep the PR-specific scope adapter and a clear rubric. Add a structured artifact only when another tool actually consumes it; a stable finding identity, evidence, coverage and revision should precede comment formatting. Use native review scope mechanisms where available without discarding local contracts.

**Decision.** Refine safe Git reads, arbitrary confidence filtering and review receipts. No common runtime exists today, so a shared review engine/generator would be speculative rather than a simplification.

**Counterargument.** The current mandatory complete-blob reading can become costly on enormous files, and multiple independent reviewers can duplicate exploration. Measure accepted findings and coverage before changing the policy.

**Keep and migrate.** Immutable selected objects and base instructions; Coverage gaps cannot disappear below a confidence threshold; No comments or merge without authority.

**Acceptance trial.** A malicious changed instruction does not redefine its own review; Re-review preserves an unresolved old finding; Native or structured output retains missing coverage and stale-head state.

**Next action.** Integrate pending safe-Git and tool-grant fixes. Trial a structured receipt on one real consumer before building shared machinery.

**Excluded pending work.** Pending review-pr removes broad allowed-tools and adds safe pager/driver/fsmonitor controls; its checklist also changes. Preserve this work.

[Lane method and source ledger](../workflow.md).
