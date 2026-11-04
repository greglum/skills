# monitor-pr

**KEEP · P2 · high confidence.**

The shipped Python watcher is a bounded notifier with paginated checks/comments/threads, content hashes, private atomic state, per-target locking and before/after endpoint checks. It deliberately reports readiness as not assessed. That separation is valuable operational behavior, not merely wording.

Local evidence: `skills/monitor-pr/SKILL.md:13-59`, `skills/monitor-pr/scripts/watch_pr.py:94-148`, `skills/monitor-pr/references/watcher.md:1-37`.

Alternatives:

- [melodic-software contributors](https://github.com/melodic-software/claude-code-plugins/tree/5d5574c4ba8f535a5162bf7e7ff85a0c3f3d6180): The lifecycle skill describes push events, a native Monitor fallback and polling, while a fleet babysitter has explicit autonomy tiers. Limit: Broad fleet mutation and merge policies are a different product. Lower-level event transport was not audited or run.

- [GitHub CLI maintainers](https://cli.github.com/manual/gh_pr_checks): Native gh pr checks can watch required CI checks directly. Limit: CI-only; it does not replace thread/review/head/base evidence or judge readiness.

**Greenfield design.** Keep event collection and readiness reconciliation separate. Select the smallest existing native subscription for the requested signal; use the bundled watcher when it adds missing event types. Deliver an exact-head handoff and a confirmed stop, not a permanent daemon.

**Decision.** Keep the existing implementation. No automatic fleet manager, merge policy engine or scheduling layer is needed to satisfy one-PR monitoring.

**Counterargument.** The watcher makes several API calls per observation and duplicates native capabilities for CI-only work. Use the native path whenever it supplies the whole requested signal.

**Keep and migrate.** Watching does not authorize fixes/messages/merge; One watcher per owned target; Unknown protection or test execution stays unknown.

**Acceptance trial.** An edited old comment emits a change without raw text storage; A head move during collection rejects the sample; Handoff stops the process and states why.

**Next action.** Exercise an authorized bounded PR event case when needed; no new machinery is justified by this source survey.

**Excluded pending work.** No same-skill entrypoint change was observed in the excluded pending checkout.

[Lane method and source ledger](../workflow.md).
