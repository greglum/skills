# Skills catalog public release audit

Initial source assessment. The [final adversarial review and implementation](2026-10-26-catalog-final-review.md)
supersedes its retirement priorities and records what was actually changed.

Recommend retiring seven standalone entry points after preserving their useful rules in
existing owners. Three more are conditional consolidation candidates. Keep the database,
verification, security, extraction, and measurement methods. Broaden their framing only
where the underlying procedure transfers and its original guarantees remain testable.

This would take the catalog from 45 to 38 entry points in a first pass, or 35 if the three
conditional mergers also prove useful. Those counts describe the proposals, not a target
or permission to delete skills. No skill was changed or removed during this audit.

## Scope and evidence

Observed October 26, 2026 at `cc63e26579301ef13a33ae2ffe4950ddda5fa17b`.
The checkout began clean. Scope is the 45 bundles in this repository's `skills/`, not all
installed personal skills or vendor plugins. There are 30 automatic and 15 explicit-only
skills. Their entry points total 4,399 lines and 273,675 characters. These are source-size
measurements, not loaded-context or provider-token measurements.

Read all 45 entry points, the README, workflow map, curation and authoring rules, PR lifecycle
guide, installer, and checker. Inventoried the 249 non-cache bundle files. Read targeted
references for review attribution, motion standards and performance, integration boundaries,
database provenance, and skill evaluation. Supporting code and remaining references were
inventoried, not exhaustively audited line by line. This is a portfolio assessment, not a
security certification or a behavioral benchmark of every bundle.

The existing [content evaluation record](2026-10-25-content-skills.md) supplies limited paired
evidence for two skills. Other retain/merge judgments below are source-based recommendations.
Skill age and organic invocation frequency were not established. Recent import dates do not
prove original authorship dates, and an unused skill was not inferred from an absent trace.

## The public value test

A skill should supply at least one of these:

- A procedure with consequential decisions a capable agent might otherwise miss.
- A repeatable tool, asset, or artifact contract that avoids rebuilding machinery.
- A verification method that distinguishes a plausible answer from a supported result.
- Domain expertise whose details affect correctness, safety, or the delivered artifact.

Generic reminders to inspect code, handle errors, and follow conventions rarely justify
another public entry point. Mandatory preservation and authority boundaries still belong
where they are needed. They must work for users who do not have the author's global rules.

Public usefulness does not require every skill to serve every user. A deep SQL investigation
method can serve many database users. A broadly named skill can still contain a private
workflow. Evaluate the method and finish line before its label.

This framing agrees with [Anthropic's authoring guidance](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
on adding missing knowledge and matching control to task fragility, and the
[Agent Skills guidance](https://agentskills.io/skill-creation/best-practices) on coherent scope,
execution evidence, and no-skill comparisons. Neither source proves these particular mergers
will improve outcomes. Stronger models make a fresh control comparison more useful; they do
not establish that every older skill is obsolete.

## Seven strong retirement candidates

Retirement here means removing an independent catalog entry after its replacement is proven.
It does not mean discarding the useful procedure or deleting installed copies immediately.

| Entry point | Why reconsider it | Preserve in the replacement |
| --- | --- | --- |
| [review-java](https://github.com/greglum/skills/blob/cc63e26579301ef13a33ae2ffe4950ddda5fa17b/skills/review-java/SKILL.md) | Most of its four-step review is ordinary source review with a Java label. Its correctness and ownership questions transfer across languages. | Runtime/version discovery, borrowed-resource ownership, transaction and concurrency checks as conditional review references. |
| [review-react](https://github.com/greglum/skills/blob/cc63e26579301ef13a33ae2ffe4950ddda5fa17b/skills/review-react/SKILL.md) | Repeats the Java skill's scope, trace, evidence, and report structure. A separate language skill multiplies entry points without a different result. | React identity, state, async races, focus and accessibility checks in a conditional frontend reference. |
| [review-pending-changes](../../skills/review-pending-changes/SKILL.md) | Same defect-review result as PR review, with a different input snapshot. | Three-state index/worktree/HEAD inspection, untracked files, preservation, and concurrent-change checks. |
| [review-recent-commits](../../skills/review-recent-commits/SKILL.md) | Same core review with commit-series attribution. Its special cases belong in a history input mode. | Root/merge commits, per-commit and net effects, resolved later fixes, current-state reconciliation, and history quality. |
| [global-code-review](../../skills/global-code-review/SKILL.md) | Repeats diff resolution and compliance already in review-pr, then excludes correctness and spec review. Users must combine reviews for a complete assessment. | User/repo standards resolution, explicit overrides, simplicity pass, and distinct violations versus judgment calls. Offer a standards-only scope. |
| [prune-comments](https://github.com/greglum/skills/blob/cc63e26579301ef13a33ae2ffe4950ddda5fa17b/skills/prune-comments/SKILL.md) | Comment cleanup is a bounded code simplification task. Most of the procedure duplicates scope, owner tracing, and preservation work. | A comment-only mode of simplify-code, including directives, licenses, tool consumers, unresolved rationale, and token/AST preservation. |
| [polish-animations](../../skills/polish-animations/SKILL.md) | A separate orchestrator fixes a specific find/build/review sequence and worker policy around skills that can compose directly. It adds three required sibling installs. | Bounded rounds, resumable row state, non-overlapping ownership, shared tokens, independent review when available, and integrated rendering. Keep as an optional motion workflow recipe. |

The review replacement should extend `review-pr` before considering a new public name.
Use an explicit scope selector: working changes, selected history, committed range/PR, or
named-source audit. These select different evidence, not interchangeable Git commands.
For a PR use pinned committed blobs; for pending work include staged, unstaged, and untracked
content; for a source audit do not claim a defect was introduced by a diff. Keep language
detail conditional. Keep `guided-review`, security auditing, and contract auditing distinct
because they answer different questions.

A later rename such as `review-changes` is a proposal, subject to installed-name and bundled
skill collision checks. It is not necessary to add a second canonical reviewer. Preserve
explicit invocation for the consolidated workflow; do not silently enable an old publication
or comment action through a new automatic trigger.

### A concrete portability defect in Java review

The transactions row at `review-java/SKILL.md:40` says a failed statement outside autocommit
leaves a shared connection's transaction aborted for later callers. That is too broad as a
Java rule. PostgreSQL describes recovery from an aborted transaction through rollback or a
savepoint in its [transaction documentation](https://www.postgresql.org/docs/current/tutorial-transactions.html).
MySQL InnoDB instead documents statement-only rollback for duplicate-key errors and several
other failures, and transaction rollback for deadlocks in its
[error handling reference](https://dev.mysql.com/doc/refman/8.4/en/innodb-error-handling.html).

Preserve the resource-ownership invariant, but discover the engine, driver, transaction
manager, failure class, and savepoint behavior before prescribing recovery. Do not tell a
borrower to roll back its owner's whole transaction unconditionally. This rule needs a
correction whether the Java entry point is retained or merged.

## Three conditional mergers

| Entry point | Proposed owner | Condition before retirement |
| --- | --- | --- |
| [animate](../../skills/animate/SKILL.md) | ui-motion | Generalize ui-motion to create and repair interaction motion. Preserve animate's native-tool ladder, recipes, timing defaults, interruption, exit, and checks. |
| [find-animation-opportunities](../../skills/find-animation-opportunities/SKILL.md) | ui-motion | Add an audit/planning path that returns opportunities and justified rejections without editing. Keep this separate from implementation authority. |
| [distribution-draft](../../skills/distribution-draft/SKILL.md) | content-marketing | Support a small source-to-draft request without requiring a whole campaign. Preserve factual trace, private details, repeat-use detection, counting, and requested human decisions. |

For motion, two public owners are sufficient in principle: `ui-motion` builds, repairs, or
plans; `review-animations` supplies a deliberately read-only assessment. A review by the same
agent is not independent merely because another skill was loaded. Do not retain five entry
points only to simulate stages a harness already supports. Conversely, do not collapse their
procedures into one body that loads every stage for a small task.

The current frequency tiers and fixed bands are product heuristics. Preserve non-blocking
feedback, reduced motion, focus, lifecycle, and real-state ownership as invariants. Treat
frequency counts, particular curves, and a blanket keyboard-motion ban as conditional design
guidance, with product contracts taking priority. The current references already qualify
some defaults; keep that distinction consistent across entry points.

`distribution-draft` currently requires an exact invocation spelling, LinkedIn then X, a
ledger, and accept/edit/revise/drop decisions before completion. That suits a particular
publishing practice. A public default should deliver reviewable drafts for the requested
channels, while keeping the approval ledger available when requested. Drafting never grants
posting authority. If the campaign owner becomes cumbersome for this smaller job, retain the
separate drafting skill and simplify its policy instead of forcing the merger.

## Database investigation should broaden carefully

Keep [postgres-investigate](../../skills/postgres-investigate/SKILL.md). Its actual-role checks,
plan interpretation, pool-versus-query distinction, falsifiable diagnosis, and execution
hazards are substantial. The useful redesign is a relational SQL investigation procedure
with engine-specific references, potentially named `sql-investigate` after migration review.

The shared entry point should:

1. Bind the operation, symptom, engine/version, connection path, application identity, and
   allowed observations. Read the existing SQL, migration, and pool owners.
2. Route to plans/cardinality, waits/transactions, pool saturation, or access-policy behavior.
3. Collect the smallest evidence that separates competing causes. Preserve representative
   parameters, data distribution, expected results, and observation conditions.
4. Consult only the affected engine's reference and current versioned documentation before
   engine-specific execution or recommendations.
5. Compare semantics and access behavior before latency. Deliver a supported cause, remedy,
   rejected alternatives, uncertainty, and rollback/verification handoff.

Move PostgreSQL policy combination, `USING`/`WITH CHECK`, bypass roles, security-definer
search paths, and planning/execution hazards into a directly linked PostgreSQL reference.
Keep every existing PostgreSQL guard reachable. Do not translate catalog queries or policy
semantics by renaming identifiers. Add another engine's reference only after using and
verifying that engine's real procedure. Unsupported engines can yield a qualified diagnosis
from supplied evidence, not a fabricated tuning recipe.

Do not broaden to document stores, search engines, and distributed caches just to claim
database coverage. Those may need different evidence and failure models. Keep
`reconcile-metric` separate: a wrong total and a slow query have different finish lines.

## Complete disposition ledger

The [45-skill ledger](2026-10-26-public-catalog-dispositions.md) assigns every entry point
one disposition, with its public value and proposed change. It preserves 35 owners if all
ten retirement proposals pass their comparison and migration checks.

## Evidence against deleting useful specialists

The [October 25 content evaluation](2026-10-25-content-skills.md#validation) records one
`social-research` run and one control on 19 synthetic posts and two threads. The control
mixed formats, included the candidate in its own baseline, and called a below-threshold item
a standout. The skill retained cohort and threshold discipline. This is useful retention
evidence for the method, although a single synthetic run does not establish a pass rate or
real campaign results.

The same record reports only modest gain for `repurpose-long-video`; no actual render or
reframe trial ran. Its selection script and editing contract still supply a distinct job.
Require an owned recording trial before promoting claims about complete production quality.

The catalog also ships real machinery in diagram-design, monitor-pr, harden-skill,
codebase-metrics, and content-marketing. Listing scripts does not prove quality, but deleting
these on the theory that they are merely prompts would miss their actual deliverables.

## Public framing and safe migration

A fresh catalog would organize discovery around outcomes and evidence, keeping technical
depth behind direct conditional references. Retain the flat self-contained bundle contract
in [curation](../curation.md); do not replace it with a general-purpose orchestration layer.
Separate primary workflows, specialist capabilities, maintainer tools, and optional Git
utilities in documentation. These are navigation choices, not new runtime dependencies or
an install-profile system. The installer already supports selecting names.

Before each approved retirement:

1. Map every old requirement to its surviving owner or an explicit rejected rule. Keep
   source/license notices. Move specialized detail before removing its entry point.
2. Compare the current skill, replacement, and no-skill control on fixed tasks under the
   same harness/model/tools. Judge artifacts and actions, including false alarms, missing
   evidence, and unnecessary work. A shorter result alone is not a win.
3. Cover the original focused use case and one genuinely different stack or engine. For
   reviews include correct code, a verified defect, dirty-index preservation, history and PR
   attribution. For SQL include supplied plans, caller-role policy checks, unsafe execution,
   and another engine's different transaction behavior. For motion include plan-only,
   interrupted transitions, focus, reduced motion, and measured rendering.
4. Update README, workflows, harnesses.json, name references, installer tests where affected,
   and known required-skill consumers. Document the rename/removal and rollback revision.
   Self-contained installs must still work. Do not add cross-bundle reference imports merely
   to reduce duplicated safety text.
5. Inventory installed links and local modifications. A checked personal review-java link
   currently points into this catalog. Folder deletion would break it. Use an announced
   migration or temporary explicit referral only where needed; preserve unrelated installs.
   The installer reports stale links and removes them only with `--prune-stale`.
6. Run static checks, affected bundled tests, isolated installation/conflict/rollback checks,
   and observable trigger tests on final source. Publish only under separately supplied
   authority for that release. Do not prune user installations during a source-only change.

Start with the reviewer consolidation and Java transaction correction. Then generalize the
SQL entry point without weakening PostgreSQL. Follow with comment cleanup and the motion
recipe. Evaluate the three conditional mergers separately. Thin public framing and add
worked examples after the ownership changes settle. No numerical reduction quota is needed.

## Checks and limits

- PASS: baseline catalog checker, `45 skills checked, 0 errors`.
- PASS: final catalog checker, report link/anchor and 45-row coverage checks, unchanged
  bundle fingerprint comparison, and `git diff --check`.
- NOT RUN: new baseline/replacement/no-skill behavioral trials, automatic trigger tests,
  real database observations, app rendering, video production, and public-user trials.
- NOT RUN: full bundled-code test suites. This audit changes only documentation and makes
  no new executable-code claim.
- No catalog rewrite, installation, account configuration, deletion, commit, push, or public
  release was performed. Existing example evaluations are dated records, not fresh trials.

A local Ollama `gemma4:31b-mlx` worker supplied a bounded critique of the Java and PostgreSQL
texts. Parent review retained its warning about losing engine-specific detail, but corrected
its treatment of the shared-transaction rule as Java-specific. Its JSON used a string where
an array was requested, so it was not accepted as a validated structured result. This was an
advisory reading aid, not a skill behavior test or evidence of model improvement.
