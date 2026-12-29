# Assessment of `okwasniewski/skills`

Date: 2026-12-29
Source repository: [`okwasniewski/skills`](https://github.com/okwasniewski/skills) (MIT license, Copyright 2026 Oskar Kwasniewski)
Pinned commit: `15eb7be9c60a955424d3ab7642eecc2e9bf88d3f` (pushed `2026-12-25T13:46:10Z`)
Destination branch: `feat/okwasniewski-skills-refinements` (base `origin/main` `f1e0c9475bb5fba1ddcdc56c0da00d216b081cbf`)

## Swarm lanes

All 11 skills in `okwasniewski/skills` (plus `scripts/ready-prs.mjs`, `references/template.html`, and all `agents/openai.yaml` files) were assessed by four independent read-only swarm lanes across distinct model families and accounts. The parent read all 11 upstream skills, supporting assets, and all 10 edited owner files directly, verifying lane citations for every adopted refinement before editing.

| Lane | Assigned source skills | Model family / model | Effort | Outcome |
| --- | --- | --- | --- | --- |
| Lane A | `swarm-review`, `review-loop`, `thermo-nuclear-code-quality-review` | xAI / `grok-4.7` | `high` | Completed |
| Lane B | `babysit-pr`, `pr-walkthrough`, `ready-prs` (`scripts/ready-prs.mjs`) | Google / `gemini-4-neon` | `high` | Completed |
| Lane C | `blast-radius`, `orchestrate` | Google / `gemini-4-neon` | `high` | Completed |
| Lane D | `explain`, `unslop`, `html-plans` (`references/template.html`) | OpenAI / `gpt-6.2-sol` | `high` | Completed |

## Skill-by-skill disposition

| Source skill | Primary catalog owner(s) | Disposition | Summary of decision |
| --- | --- | --- | --- |
| `swarm-review` | `review-pr`, `land-pr`, `orchestrate-agents` | Adopt mechanisms; reject standalone skill | Adopted seam-aware architectural slicing, over-engineering checklist items, caller/real-usage self-disproof, deletion-over-patch reporting, agreement-is-priority rule, and merge-blocker vs. follow-up PR triage. Rejected hardcoded models, live target-code execution inside `review-pr`, and universal 1000-line blocker. |
| `review-loop` | `land-pr`, `loop-engineering`, `orchestrate-agents` | Adopt mechanisms; reject standalone skill | Adopted parent-restated failing scenario gate, reject-if-fix-costs-more-than-bug rule, rejected/deferred list carry across fresh re-reviews, and agreement-is-priority rule. Rejected T3-only mechanics, hardcoded model panels, silent `git fetch`, and default dirty-tree review in `review-pr`. |
| `thermo-nuclear-code-quality-review` | `global-code-review`, `review-pr`, `simplify-code` | Adopt mechanisms; reject standalone skill | Adopted weak type-boundary checks and unnecessary serialization in `global-code-review`, plus partial-update defect checks and ad-hoc control-flow sprawl checks in `review-pr`. Rejected universal 1000-line blocker and read-only restructuring. |
| `babysit-pr` | `monitor-pr`, `diagnose-ci-failures`, `continue-pr` | Adopt mechanisms; retain tooling advantage | Adopted verified transient infra-flake rerun rule (authority-gated, retry-bounded, no code edits), concrete bot scope-creep refusal examples, and base-movement obsolescence stop rule in `monitor-pr`. Rejected `<push-iso>` filtering that drops older unresolved threads, hardcoded reply banners, unpinned force-push rebases, and harness-specific loops. |
| `pr-walkthrough` | `guided-review`, `review-pr` | Adopt mechanisms; reject standalone skill | Adopted compact executive walkthrough option in `guided-review` (preserving no-approval-verdict and coverage/evidence limits) and caller self-disproof + architectural slicing in `review-pr`. Rejected hardcoded models and `/tmp` worktree execution inside read-only reviews. |
| `ready-prs` | `review-pr`, `land-pr` (gap: maintainer queue triage) | Adopt test-proof and agreement rules; record queue collector as gap | Adopted mocked-away test-proof check in `review-pr` and agreement-is-priority rule in `land-pr`. Recorded maintainer-side multi-PR merge-queue triage (`ready-prs` collector + dual-lens triage) as an explicit catalog gap. Rejected hardcoded Codex/Cubic bot parsing, unguarded GraphQL truncation, `UNSTABLE` as clean, and `committedDate` staleness checks. |
| `blast-radius` | `graph-engineering`, `review-pr` | Adopt mechanisms; reject standalone skill | Adopted load-bearing safety-invariant isolation, authorization-aware 5-rung safety proof ladder (capped at rung 3 for strict read-only runs), expanded off-graph breakage checklist (pinned library source/local patches, timing/teardown/concurrency, wire/JSON/DB shapes, feature flags, multi-hop consumers), and Confirmed Risks vs. Cleared Checks vs. Unproven vs. Cheapest Pre-Merge Check output in `graph-engineering`. Generalized pinned-dependency source inspection in `review-pr`. |
| `orchestrate` | `orchestrate-agents` | Adopt mechanisms; reject standalone skill | Adopted anti-over-delegation and clean-split gate, portable asymmetric worker lifecycle (reuse healthy implementer for slice follow-ups; fresh reviewer per round), naming applicable installed skills in briefs, out-of-scope review-fix guard, and final-review check for user-facing tests/docs without implementation details or contrived scenarios. Rejected hardcoded model tables and mandatory prose-agent delegation. |
| `explain` | `guided-review`, `reframe`, `learn-domain` | Adopt worked case; reject standalone skill | Adopted short worked concrete case in `guided-review` Step 3 whenever a change hinges on a guard, ordering rule, or state transition (labeled illustrative unless observed). Rejected fixed word-count cap and general-purpose standalone skill. |
| `unslop` | `deslop`, `deslop-ui` | Adopt condition/action check; retain rest | Adopted explicit comparison of condition, actor, action, and prerequisite order on consequential instructions in `deslop` Step 4 (motivated by an in-memory probe showing `preserve.py` passes swapped condition clauses). Rejected always-on trigger, categorical technical-word bans, and mandatory Diataxis splitting. |
| `html-plans` | `to-spec` (gap: standalone plan HTML export) | Adopt opt-in export guard; record standalone renderer as gap | Adopted opt-in offline HTML reading-copy rule in `to-spec` Step 3 (Markdown stays authoritative, single derivative path, offline/no remote fonts, accessible text/semantics and contrast, source parity check). Rejected upstream `template.html` due to remote Google Fonts `@import`, CSS-only task checkmarks, and failing light-theme contrast (3.53:1 status, 4.33:1 muted), plus hardcoded `postplan` upload. |

## Applied changes

Refined 10 existing owner skills in original, vendor-agnostic prose (zero upstream wording, scripts, or HTML templates copied):

- `skills/review-pr/SKILL.md` and `skills/review-pr/references/checklist.md`: package/layer-aligned slicing with cross-slice caller checks, caller/environment reachability disproof, pinned dependency source/local patch inspection (source tracing by default, live reproduction only when separately authorized), partial-update torn-state defect checks, mocked-away test-proof check, operationalized over-engineering and architecture-fit checklist, coordinator verification (consensus never substitutes for source checks), and simplification-over-workaround reporting.
- `skills/land-pr/SKILL.md` and `skills/land-pr/references/merge-edge-cases.md`: source-verified trigger gate, rejecting overbuilt patch designs while keeping confirmed defects open, safe-to-defer follow-up PR bucket inside `REPORT` with reconciled verdict handling, passing the complete prior findings ledger to fresh re-reviewers so `APPLY` repairs are verified while dismissed/deferred items reopen only on new evidence, and consensus-is-not-proof rule.
- `skills/global-code-review/SKILL.md`: weak type-boundary checks and unnecessary serialization of independent operations in Pass 2.
- `skills/loop-engineering/SKILL.md`: multi-reviewer agreement is priority rather than certainty in Step 5.
- `skills/monitor-pr/SKILL.md`: authority-gated, retry-bounded transient infra-flake reruns without code edits, concrete bot scope-creep examples with authorized reply refusals, and base-movement obsolescence stop rule.
- `skills/guided-review/SKILL.md`: worked concrete case for guard/ordering/state-transition changes and compact executive walkthrough option for medium/large PRs.
- `skills/graph-engineering/SKILL.md`: load-bearing safety-invariant isolation, authorization-aware 5-rung safety proof ladder, expanded off-graph breakage checklist, and structured Confirmed Risks / Cleared Checks / Unproven / Cheapest Pre-Merge Check output.
- `skills/orchestrate-agents/SKILL.md`: anti-over-delegation and clean-split gate, portable asymmetric worker lifecycle, installed-skill brief hints, out-of-scope review-fix guard, and final-review check for user-facing tests/docs and contrived scenarios.
- `skills/deslop/SKILL.md`: explicit condition/actor/action/order verification for consequential instructions in Step 4.
- `skills/to-spec/SKILL.md`: opt-in offline, accessible, Markdown-authoritative HTML export rule after Step 3.
- `docs/sources-and-credits.md`, `docs/research/sources.md`, `docs/research/developers.md`, and `docs/research/lessons.md`: added provenance, author registry row, source index entry, and round lesson.

## Explicit gaps (deferred)

1. **Maintainer multi-PR merge-queue triage (`ready-prs`):** No existing skill discovers and partitions all open non-draft PRs across a repository into `Ready` vs. `One step away` with lazy `mergeStateStatus` refresh, verified head identity at labeling time (marking freshness unknown when unavailable, rather than relying on unsupported GraphQL `pushedDate`), lockfile-aware overlap checks, and capped dual-lens diff audits. Deferred to keep the catalog lean unless maintainer queue triage is explicitly requested; if built later, implement a zero-dependency tested collector without vendor bot hardcoding, with GraphQL `totalCount`/pagination guards, `commit.oid == headRefOid` verification, explicit `UNSTABLE` handling, and `<untrusted_pr_data>` framing.
2. **Standalone implementation-plan HTML renderer (`html-plans`):** Rendering arbitrary existing Markdown plans outside `to-spec` remains uncovered; deferred unless recurring standalone export demand warrants an explicit-only skill with an accessible, offline template.

## Validation and limits

- Working-tree verification (`sh scripts/verify.sh`, including `scripts/check.py`, `scripts/check_comments.py`, and all unit tests) passed before review; two rounds of independent pre-push review (`gpt-6.3-astra`) caught and resolved disposition, scope, provenance, and phrasing blockers before committing.
- Final-commit verification (`sh scripts/verify.sh` and pre-commit `gitleaks` hooks) and fresh re-review are recorded at commit and PR delivery rather than claimed ahead of execution.
- Behavioral comparison evals (`/harden-skill` / `$harden-skill`) remain unrun for the refined skills.

## Process lessons

- Empirically probing existing local checkers and upstream templates paid off immediately: an in-memory probe confirmed `deslop/scripts/preserve.py` passes swapped condition clauses (justifying a targeted semantic rule in `deslop/SKILL.md`), and a static contrast and network check caught WCAG contrast failures (3.53:1 and 4.33:1), CSS-only task state checkmarks, and remote Google Fonts `@import` in `html-plans/references/template.html` before any reuse.

## Recheck triggers

- Recheck when `okwasniewski/skills` advances past `15eb7be9c60a955424d3ab7642eecc2e9bf88d3f`, changes license terms, or if maintainer multi-PR merge-queue triage becomes a recurring workflow for this catalog.
