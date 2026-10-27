# gstack workflow and documentation comparison

Status: preliminary source findings, not an adoption decision. The user requested a
future-state assessment before further implementation. Candidate adoptions below remain
deferred. No skill changes or upstream runtime were installed; the isolated comparison-board
prototype is uncommitted and untested. Read the future-state assessment before acting.

Observed October 27, 2026. Source: `garrytan/gstack` at
`d9b0d60082cca70d41522206b4301d790236f451`, MIT, Copyright (c) 2026 Garry Tan.
Local baseline: `6741ce1`, 45 independently installable skill bundles. Source review only:
no upstream setup, binaries, hooks, agent launches, providers, browser sessions or deploys ran.
No text or code is copied into a skill by this research note. The parent owns adoption and proof.

## Most useful local improvements

### Adopt candidate: documentation coverage by reader task

[document-release](https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/document-release/SKILL.md#step-15-coverage-map-blast-radius-analysis)
extracts new public entities and maps them to documentation categories. The
[feature how-to](https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/docs/howto-document-a-shipped-feature.md)
explains that an empty public-surface map does not excuse checking affected setup, testing,
architecture and workflow instructions. It also checks named diagram entities for drift.

Local `skills/docs-sync/SKILL.md` checks claims in affected existing documentation and inbound
links, but does not explicitly connect a changed public surface to the task a user must now
perform. A README can remain factually true while missing the how-to for a new command or
upgrade path. Extend this owner, not a new document-generation skill:

- For changed CLI/API/configuration/installation behavior, record the changed surface, reader
  task, canonical reference/example and missing or current coverage.
- Use only relevant reader intents: exact contract, task instructions, first use, or design
  explanation. No fixed requirement for four pages per entity.
- Include changed or renamed nodes/relationships in existing architecture diagrams.
- Preserve read-only audit mode and explicit creation authority. A discovered missing page
  becomes a reported gap unless the user requested creation.
- Acceptance: a fixture with accurate old docs but a new flag lacking a runnable usage path
  is reported as a coverage gap; an internal-only refactor with unchanged user tasks does not
  trigger mandatory tutorial creation. Keep policy contradictions visible, never rewrite them
  to bless current code.

Independent primary corroboration should use [Diataxis](https://diataxis.fr/), rather than
assuming gstack's fixed thresholds and document counts are requirements of that framework.

### Gap candidate: reproducible local Git evidence collector

[retro/SKILL.md:508-624](https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/retro/SKILL.md#step-1-gather-metrics-one-command)
invokes a real executable, not just model instructions.
[bin/gstack-retro-metrics](https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/bin/gstack-retro-metrics)
consolidates 382 lines of Git/awk metrics. Its declared local-only contract and inspected
first 135 lines cover explicit since/until inputs, analyzed-ref resolution, freshness context,
numstat-based volume and test-file classification. The skill distinguishes PR references from
verified merged PRs and names partial hosting results rather than treating them as totals.

Local `codebase-metrics` ships `scripts/score.py`, a rubric aggregator, not a repository-history
collector. Current guides rely on the agent to obtain change-frequency evidence. A small
standard-library collector could provide a useful repeated operation at this owner:

- Explicit repository, immutable analyzed ref, window and cap; JSON receipt with observation
  context, included commits, changed paths and churn/hotspots. Report truncation and missing
  Git objects or command failure; no silently partial success.
- Read only local Git data. No automatic fetch, hosting call, source upload, user-home scan,
  mail identities or global cross-project discovery.
- Acceptance: deterministic local Git fixture with rename/deletion/merge, empty window and
  cap cases; raw counters trace to the exact commits and binary changes stay distinguishable.
- Treat churn as change frequency, not quality, effort, business value or productivity.

Do not copy the whole helper. It has shared state-root dependencies and a deliberate
per-line error-swallowing posture that would be a poor fit for precise local evidence.
Do not adopt inferred working sessions, LOC/hour, weighted commits, developer leaderboards,
shipping streaks or fixed focus scores as quality measures. Timestamps do not measure labor.

### Gap candidate: non-interactive CLI error capture

[devex-review/SKILL.md:778-808](https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/devex-review/SKILL.md#step-3-error-message-audit-agent-ready)
triggers documented pre-work rejection paths through `bin/gstack-error-capture`; that file
imports `lib/dx-error-capture`. The wrapper and guide establish a shipped entrypoint.
[docs/agent-ready-errors.md](https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/docs/agent-ready-errors.md)
describes no terminal, closed stdin, temporary home/cwd, scrubbed environment, a deadline and
redacted JSON output. This lane did not inspect the entire library or execute containment;
those safety properties remain source claims pending the tooling/security lane's verification.

Local `app-verifier` creates and replays an app/feature record, and `agent-readiness` reviews
reliability. Neither ships this CLI probe machinery. A bounded, project-owned probe could
exercise help and parser errors in isolated fixtures, recording return code, streams and
completion. It must not claim a scrubbed environment is an OS sandbox. Actual target code can
still read files or connect outward; arbitrary application commands need known side effects
and authority. Treat emitted remediation commands as untrusted data, not runnable instructions.
Do not adopt the upstream fixed error scores or universal documentation/error-code mandates.

## Capability and disposition matrix

| Outcome | Upstream delivered mechanism | Local owner/status | Disposition |
| --- | --- | --- | --- |
| Product discovery before a spec | `office-hours`, startup and builder sections, alternative approaches and saved design | `to-spec` synthesizes an already-discussed goal; product interview is a distinct result | Gap only if requested; do not inject a mandatory interview into to-spec |
| Source-grounded implementation spec | `spec` source-reading, scope and acceptance phases | `to-spec` already binds evidence, contracts, scope, decision budget and test economy | Retain; reject exact-file implementation mandates that contradict local spec abstraction |
| Architecture and plan challenge | `plan-eng-review` scope challenge, tests, data flow and recovery | to-spec and project-local planning; no central plan-review runtime | Retain useful questions in owners; reject compulsory multi-role pipeline |
| End-user/developer design separation | `plan-design-review` vs `plan-devex-review`, role-specific evidence | web-app-design, app-verifier and agent-readiness | Gap for a dedicated DX audit only after a real consumer case; no new generic scorecard |
| Review findings | `review` critical pass, confidence, final source check, fix-first | review-pr/review-source already verify defects and preserve snapshot identity | Retain source proof; reject changing read-only review into automatic fixes |
| Release evidence freshness | `ship` frozen candidate, consumed-input reuse, zero-run distinction | review-pr/monitor-pr already bind evidence to current head/context | Retain invariant; tooling gap for portable receipts is separate from prose coverage |
| Documentation coverage | document-release entity map, document-generate reader-intent forms | docs-sync verifies existing claims; coverage-by-task partial | Adopt candidate at docs-sync, without mandatory page proliferation |
| Git retrospective | retro helper plus human interpretation | codebase-metrics rubric scorer only | Bounded collector gap; reject proxy productivity measures |
| Developer error experience | devex-review plus error-capture implementation | app-verifier/agent-readiness instructions only | Tool gap pending implementation/containment inspection |
| Merge/deploy/canary | land-and-deploy setup and live health workflows | monitor-pr stops at verified PR handoff; project owns deployment | Retain boundary; no provider/deploy framework without an identified product target |
| Readable release notes | document-release and ship-specific changelog preservation | docs-sync preserves history/policy and requested scope | Retain; do not force VERSION/TODOS files or particular release numbering |
| Cross-provider reviews | codex/claude-code and outside voices built into many stages | user model/provider choice and explicit transfer authority | Reject automatic alternate-provider selection |
| Resume and approval | captain/autoplan/ship stored stamps, review logs and merge trains | existing task records, exact-head evidence and repository gates | Retain narrow invariants; reject new coordination/state service absent actual need |
| Public material | tutorials/how-tos/reference/explanations and offline document tools | current curated reader docs and diagram renderer; external doc skills available | Keep useful examples; multi-format export is a separate tooling gap, not missing prose |

## Guide and skill coverage

Depth labels describe actual reads, not runtime proof. Generated preambles repeat harness,
telemetry and question instructions. This lane inventoried their headings and read applicable
canonical body sections; it did not reread the same preamble in every 50-95 KB skill.

| Source path | Depth | Inspected purpose / limit |
| --- | --- | --- |
| README.md | Selected sections | Sprint, review-selector table, power tools and docs navigation; no setup executed |
| office-hours/SKILL.md | Sections | Context gathering, mode split, alternatives and approval; headings of remaining phases |
| spec/SKILL.md | Sections | Why/scope/code-first/draft stages, quality standards and file-gate summary; no issue dispatch |
| plan-eng-review/SKILL.md | Sections | Scope challenge, recovery and final gate; nested checklist bodies deferred |
| plan-ceo-review/SKILL.md | Headings | Premise challenge, expansion modes, alternatives, plan persistence; no outcome claim adopted |
| plan-design-review/SKILL.md | Headings | Existing-design check, mockups, scores and outside voices; design lane owns deeper tooling |
| plan-devex-review/SKILL.md | Headings | Applicability, journey, first-use and score modes |
| devex-review/SKILL.md | Sections | Getting started, CLI ergonomics and error-capture contract; browser setup delegated |
| design-consultation/SKILL.md | Headings | Existing design precheck, product context and optional research |
| autoplan/SKILL.md | Headings | Ordered phases, restore point, auto-decisions and final approval |
| captain/SKILL.md | Headings | READY contract, merge trains, approval shapes, digest and owner lanes |
| review/SKILL.md | Sections | Critical pass headings, verification/calibration, documentation staleness, review persistence |
| ship/SKILL.md | Sections | Control flow headings and frozen candidate final gate; detailed publication sections deferred |
| retro/SKILL.md | Sections | Metric collection, freshness/ref caveats, PR/source distinction and metric interpretation |
| document-release/SKILL.md | Core body | Ship-owned vs standalone scope, entity coverage map, diagram drift and preservation rules |
| document-generate/SKILL.md | Headings | Source archaeology and four reader-intent output types; generation not executed |
| land-and-deploy/SKILL.md | Headings | Dry run, CI wait, deployment strategies, canary, revert and report |
| landing-report/SKILL.md | Headings | Dashboard rendering and next action; implementation not inspected |
| docs/skills.md | Complete heading inventory and selected workflow sections | All role names mapped; not all 106 KB prose read |
| docs/howto-document-a-shipped-feature.md | Core content | Coverage, fill gaps, verify and empty-surface caveat |
| docs/explanation-diataxis-in-gstack.md | Selected content | Reader intents, coverage lens, tradeoffs and framework link |
| docs/tutorial-document-generate.md | Selected content | First-use example and claimed timing; timing unverified |
| docs/howto-bring-up-a-first-deploy.md | Selected content | Prerequisites, live URL and deploy-owner distinction; no deploy run |
| docs/howto-diagrams-and-formats.md | Sections | Offline render, local/remote image behavior and exports; renderer delegated |
| docs/reference-qa-deadlines.md | Sections | One deadline, child exit/cancellation semantics and receipt reporting; tooling delegated |
| docs/qa-without-a-webpage.md | Selected content | Non-browser QA routes; implementation delegated |
| docs/why-gstack.md | Selected content | First-party positioning, browser/second-opinion/multi-sprint claims; outcomes unverified |
| docs/review-policy.md | Heading inventory | Review receipt/closure semantics; existing-owner comparison only |
| docs/ship-policy.md | Heading inventory | Queue, stamps and tree receipts; not a complete audit of 62 KB contract |
| docs/captain.md | Heading inventory | Crew layout/merge train/digest; not adopted as platform |
| docs/install.md | Heading inventory | Prerequisites, hooks and uninstall; tooling lane owns security review |
| docs/releases.md | Heading inventory | Release channels, hotfix/dry-run outcomes |
| docs/standalone-binaries.md | Inventory | Handed to tooling lane, no standalone binary executed |
| docs/unattended.md | Heading inventory | Session-kind, terminal-line and run-directory contracts |
| bin/gstack-retro-metrics | First 135 lines + skill consumer | Real script/ref/window/classification inspected; remaining aggregate code not audited |
| bin/gstack-error-capture | Full wrapper | Library entrypoint found; full library behavior not audited in this lane |
| docs/agent-ready-errors.md | Core content | Error fields, applicability and source links; scores not adopted |

Historical CHANGELOG, TODOS, design-wave/incident diaries and benchmark narratives are outside
this lane's user-workflow comparison. They are inventoried upstream material, not silently
counted as fully reviewed guidance. No guide's elapsed-time, adoption, throughput or safety
marketing claim was treated as local proof.

## Process and limits

The upstream source is much larger than its landing-page role count suggests: the pinned clone
contains 68 SKILL.md files and about 2.75 MB of skill text, plus large guide and design corpora.
A heading inventory is not a full-file review. This note deliberately names partial depth and
routes source requiring execution or deeper library review to the responsible lane.

Some source excerpts exceeded an output budget by a few lines. Findings above are grounded in
recovered specific sections or explicitly labelled selected coverage, never in omitted text.
The parent should re-open the adoption's exact source lines before editing and run local
checks. This note changes no skill and establishes no behavioral advantage or measured gain.
