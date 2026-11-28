# Choose a workflow

Start with the outcome below. See the [alphabetical catalog](catalog.md) for all skills and
invocation modes. This map suggests a shortest path; it does not invoke skills or grant permission.

| Outcome | Start here | Continue when needed | Completion evidence |
| --- | --- | --- | --- |
| Turn a conversation into buildable work | [to-spec](../skills/to-spec/SKILL.md) | Repo implementation and checks | Spec (local path or tracker URL) with scope, choices, Further Notes, and acceptance criteria |
| Prepare a repository for agent work | [agent-readiness](../skills/agent-readiness/SKILL.md) | Project owners and native gates | Evidenced plan, local edits, existing work kept, independent check |
| Assess codebase quality | [codebase-metrics](../skills/codebase-metrics/SKILL.md) | Implement selected fix in owner | Fixed profile scores with source evidence and comparable measurements |
| Understand and review a change | [guided-review](../skills/guided-review/SKILL.md) | [global-code-review](../skills/global-code-review/SKILL.md), or specialized review | Reading order tied to exact revision and independent findings |
| Model threats, review a model change, audit security or SARIF | [security-audit](../skills/security-audit/SKILL.md) | Repo remediation workflow if asked | Source reproduction or proof with open limits stated |
| Audit recurring cloud alerts, spend, or migration costs | [cloud-ops-audit](../skills/cloud-ops-audit/SKILL.md) | Explicit [iac-teardown](../skills/iac-teardown/SKILL.md), [security-audit](../skills/security-audit/SKILL.md), [docs-sync](../skills/docs-sync/SKILL.md) | Alerts traced to source, cliff/untagged spend reconciled, parity checked |
| Diagnose database behavior | [postgres-investigate](../skills/postgres-investigate/SKILL.md) | [reconcile-metric](../skills/reconcile-metric/SKILL.md) for disputed totals | Plans, locks, or source rows explaining symptom |
| Find related confirmed bugs | [find-bug-variants](../skills/find-bug-variants/SKILL.md) | Fix each confirmed owner | Bounded search, classified candidates, existing behavior kept |
| Audit a whole repository for deletions | [delete-first](../skills/delete-first/SKILL.md) | Repository checks | Refuted candidates, verified cuts applied on request, owners cited |
| Simplify code/comments, delete dead code, stop repeats | [delete-first](../skills/delete-first/SKILL.md), [audit-ai-code](../skills/audit-ai-code/SKILL.md), [simplify-code](../skills/simplify-code/SKILL.md), [encode-correction](../skills/encode-correction/SKILL.md) | Existing checks and blind refutation | Dead code removed safely, behavior unchanged, or checked guardrail |
| Audit or update project docs | [docs-sync](../skills/docs-sync/SKILL.md) | Repository doc gates | Claims verified against source, stale docs fixed |
| Review current source without edits | [review-source](../skills/review-source/SKILL.md) | Stack contract refs (`java.md`, `react.md`) | Evidenced findings for current source and open limits stated |
| Audit, speed up, or prune tests | [tune-tests](../skills/tune-tests/SKILL.md) | Target suite and gates | Timings and medians (`timing_budget.py`), coverage kept, prunes checked |
| Find an offline design reference or color pair | [web-app-design](../skills/web-app-design/SKILL.md), [reference tool](../skills/web-app-design/references/design-reference-tool.md) | Design owners and rendered checks | Source-traced draft (or no-match), contrast computed, rules kept |
| Build or improve a web surface | [web-app-design](../skills/web-app-design/SKILL.md) | [fit-surface](../skills/fit-surface/SKILL.md), [deslop-ui](../skills/deslop-ui/SKILL.md) | Layout, focus, accessibility, key actions checked in running app |
| Align dual client surfaces | [client-parity](../skills/client-parity/SKILL.md) | [fit-surface](../skills/fit-surface/SKILL.md), contract tests | Search scoring, gates, shortcuts, races, refresh aligned |
| Let a model arrange trusted results | [bounded-generative-ui](../skills/bounded-generative-ui/SKILL.md) | UI components and fixed view | Validated layout with source, keyboard, fallback checks |
| Verify a native iOS interface | [ios-ui-check](../skills/ios-ui-check/SKILL.md) | [write-swift](../skills/write-swift/SKILL.md) for fixes | Native actions, accessibility states, assistive use checked |
| Establish app verification | [app-verifier](../skills/app-verifier/SKILL.md) | Relevant design or behavior skill | Launch and feature checks rerun from saved record |
| Cut cold-launch time on a macOS app | [half-bounce-launch](../skills/half-bounce-launch/SKILL.md) | [compare-experiments](../skills/compare-experiments/SKILL.md), [write-swift](../skills/write-swift/SKILL.md) | Run 1 and warm median timings, Mach-O/dyld checks, A/B deltas |
| Choose and build interface motion | [find-animation-opportunities](../skills/find-animation-opportunities/SKILL.md), [animate](../skills/animate/SKILL.md) | [review-animations](../skills/review-animations/SKILL.md) | Motion tested with real triggers, interruption, reduced motion, cost |
| Fix existing interface motion | [ui-motion](../skills/ui-motion/SKILL.md) | [review-animations](../skills/review-animations/SKILL.md) | Continuous states in running app ending cleanly |
| Make film thumbnails or social covers | [thumbnail-production](../skills/thumbnail-production/SKILL.md) | Image tools; film production if asked | Checked exports, editable source, private asset record |
| Diverge on creative direction or write a brand spec | [creative-direction](../skills/creative-direction/SKILL.md) | [svg-illustration](../skills/svg-illustration/SKILL.md) or [web-app-design](../skills/web-app-design/SKILL.md) | Ranked exclusive directions, 3-6 role-tagged references, hex/type spec |
| Grade video, build .cube LUTs, or match look references | [video-color-grade](../skills/video-color-grade/SKILL.md) | [motion-film](../skills/motion-film/SKILL.md) | Baked .cube LUTs, 3x3 look grid, BT.709 grade and wipe showreel |
| Render crisp text overlays and multi-format compositions | [text-overlay](../skills/text-overlay/SKILL.md) | [thumbnail-production](../skills/thumbnail-production/SKILL.md) or [motion-film](../skills/motion-film/SKILL.md) | Transparent PNGs with embedded payload JSON, ffmpeg composite, safe-zone check |
| Build 3D assets in Blender | [blender-scene](../skills/blender-scene/SKILL.md) | [motion-film](../skills/motion-film/SKILL.md) or [web-app-design](../skills/web-app-design/SKILL.md) | Linted bpy script, grounded imports, turnarounds, export |
| Create or animate SVG art | [svg-illustration](../skills/svg-illustration/SKILL.md) | [motion-film](../skills/motion-film/SKILL.md) or [web-app-design](../skills/web-app-design/SKILL.md) | Passing SVG/palette lint, scoped IDs, zoomed review, reduced-motion check |
| Make a film | [motion-film](../skills/motion-film/SKILL.md) | Production and export refs | Full render, freeze/seam checks, audio pass, checked exports |
| Trace impact of a repository change | [graph-engineering](../skills/graph-engineering/SKILL.md) | Index/source checks; [diagram-design](../skills/diagram-design/SKILL.md) | Dependency paths tied to source, uncertainty stated, graph synced |
| Onboard onto new domain data | [onboard-data](../skills/onboard-data/SKILL.md), by name | [learn-domain](../skills/learn-domain/SKILL.md), [map-data-source](../skills/map-data-source/SKILL.md) | Primer/glossary, typed dictionary, re-checkable claims, ranked questions |
| Learn an unfamiliar domain or industry | [learn-domain](../skills/learn-domain/SKILL.md) | [extract-documents](../skills/extract-documents/SKILL.md) for corpora | Cited primer and glossary, SME questions tied to evidence |
| Understand an unfamiliar dataset or database | [map-data-source](../skills/map-data-source/SKILL.md) | [telemetry-contract](../skills/telemetry-contract/SKILL.md) for contract sensors | Exact-count grain, scored joins, dictionary without guesses |
| Plan, rehearse, or audit a data migration | [reconcile-migration](../skills/reconcile-migration/SKILL.md) | Migration runner, [postgres-investigate](../skills/postgres-investigate/SKILL.md) | Tables, columns, drop rules, cutoff, key hashes reconciled without leaks |
| Check sensor telemetry before analysis | [telemetry-contract](../skills/telemetry-contract/SKILL.md) | [telemetry-anomalies](../skills/telemetry-anomalies/SKILL.md) once valid | Channels checked for units, rate, range, saturation, time; no silent repair |
| Find faults in sensor telemetry | [telemetry-anomalies](../skills/telemetry-anomalies/SKILL.md) | [telemetry-contract](../skills/telemetry-contract/SKILL.md) first if unchecked | Events in alarm budget, scored event-level vs baseline, never point-adjusted |
| Validate a model on time-ordered/grouped data | [temporal-validation](../skills/temporal-validation/SKILL.md) | [compare-experiments](../skills/compare-experiments/SKILL.md) | Temporal contract, zero leakage findings, baseline on same folds |
| Compare noisy experiment evidence | [compare-experiments](../skills/compare-experiments/SKILL.md) | Measurement collector; [loop-engineering](../skills/loop-engineering/SKILL.md) | Paired results with failures, fresh confirmation, descriptive limits |
| Carry a verified lesson into future work | [learn-taste](../skills/learn-taste/SKILL.md) | Owning skill and project guidance | Targeted owner update with evidence and scope |
| Run a general retro on recent work | [retro](../skills/retro/SKILL.md) | Selected focused retro skills | Triage scores, two full focuses, owned action items |
| Find what agents read and get wrong | [retro-agent-context](../skills/retro-agent-context/SKILL.md) | [docs-sync](../skills/docs-sync/SKILL.md), [agent-readiness](../skills/agent-readiness/SKILL.md) | Measured budgets, `missing_commands`, `antigravity_rules`, drift, owners |
| Find wasted agent turns and tokens | [retro-agent-friction](../skills/retro-agent-friction/SKILL.md) | Harness settings (`update-config`, `fewer-permission-prompts`), [encode-correction](../skills/encode-correction/SKILL.md) | Text-free friction counts, verified records, fix owners |
| Audit harness hooks, links, MCPs, and LSPs | [harness-health](../skills/harness-health/SKILL.md) | [retro-agent-context](../skills/retro-agent-context/SKILL.md), [retro-agent-friction](../skills/retro-agent-friction/SKILL.md) | Hooks, broken links, rule bytes, MCP counts, LSP bins checked |
| Offload heavy reads/logs/diffs to local models | [local-offload](../skills/local-offload/SKILL.md) | Disk-first local MCP workers and target checks | Cited `path:line` packets under budget, VRAM capped, parent checks run |
| Find checks that let defects escape | [retro-verification](../skills/retro-verification/SKILL.md) | Suite owner or [encode-correction](../skills/encode-correction/SKILL.md) | Traced escapes, passed layer per escape, fix per layer |
| Find recurring recent mistakes | [retro-guardrails](../skills/retro-guardrails/SKILL.md) | [encode-correction](../skills/encode-correction/SKILL.md) for controls | Coverage, evidenced findings, earlier controls checked, marker state |
| Find repeated feedback in agent sessions | [analyze-agent-history](../skills/analyze-agent-history/SKILL.md) | [encode-correction](../skills/encode-correction/SKILL.md) after verifying | Text-free counts, excluded sources named, honest coverage |
| Coordinate a requested swarm across models | [orchestrate-agents](../skills/orchestrate-agents/SKILL.md) | Native delegation or cross-provider runner | Distinct owners, confirmed runs, reviewed changes, integrated checks |
| Improve through repeated feedback | [loop-engineering](../skills/loop-engineering/SKILL.md) | Repo checks/review; [codebase-metrics](../skills/codebase-metrics/SKILL.md) | Fixed criteria, checks tied to exact content, clear stop decision |
| Audit an implicit state machine or event order | [state-machine-audit](../skills/state-machine-audit/SKILL.md) | Closest test or model checker when needed | Source-backed transitions, scoped result, matching chart |
| Explain a system visually | [diagram-design](../skills/diagram-design/SKILL.md) (diagrams/maps); [system-anatomy](../skills/system-anatomy/SKILL.md) (spatial) | Source, interaction, render checks | Accurate relationships, working trace/compare, checked exports |
| Explain a moving physical mechanism | [system-anatomy](../skills/system-anatomy/SKILL.md), [mechanism branch](../skills/system-anatomy/references/mechanisms.md) | Project renderer or bundled slider-crank; film if asked | Declared inputs/units, numerical checks, accessible controls, checked artifact |
| Prepare source-backed writing | [extract-documents](../skills/extract-documents/SKILL.md), then [deslop](../skills/deslop/SKILL.md) | Explicit distribution workflow for social drafts | Traceable claims, verified locators, input/output accounted |
| Promote owned work and review traffic | [content-marketing](../skills/content-marketing/SKILL.md) | [thumbnail-production](../skills/thumbnail-production/SKILL.md), film, explicit drafting | Sourced briefs, checked links, preset rules, matched-window review |
| Learn what works for peers and audiences | [social-research](../skills/social-research/SKILL.md) | [content-marketing](../skills/content-marketing/SKILL.md) | Peer lift with raw numbers, quoted audience claims, or thin-evidence note |
| Cut short clips from a long video | [repurpose-long-video](../skills/repurpose-long-video/SKILL.md) | [Local export](../skills/repurpose-long-video/references/clip-export.md), [motion-film](../skills/motion-film/SKILL.md) | Confirmed rights, context check, frame review, clip edit list |
| Retrieve exact technical documentation | [find-docs](../skills/find-docs/SKILL.md) | Current repository implementation | Primary documentation for the exact version in use |
| Resume or reassess existing PR work | [continue-pr](../skills/continue-pr/SKILL.md) | Delivery plus optional [monitor-pr](../skills/monitor-pr/SKILL.md) | Recovered intent, architecture check, contributor credit, verification |
| Plan dependencies across several PRs | [plan-pr-stack](../skills/plan-pr-stack/SKILL.md) | Delivery plus [monitor-pr](../skills/monitor-pr/SKILL.md) per PR | Snapshot merge waves, open dependencies, overlap decisions |
| Watch CI and review on a PR | [monitor-pr](../skills/monitor-pr/SKILL.md) | Authorized fixes and delivery gates | Resumable events, independent readiness, watcher stopped |
| Clean stale branches, PRs, and worktrees | [repository-cleanup](../skills/repository-cleanup/SKILL.md) | Delegated recovery and safe cleanup | Branches/worktrees/stashes accounted, work landed, recovery proof |
| Assess and refresh worktrees | [refresh-worktrees](../skills/refresh-worktrees/SKILL.md) | Repository setup and checks | Local work kept, worktrees confirmed on base and revision |
| Write or revise Swift code | [write-swift](../skills/write-swift/SKILL.md) | Target build/tests and UI guidance | Toolchain and isolation checked, errors preserved, device state separate |

Explicit workflows require a named invocation (`/name` in Claude Code or `$name` in Codex)
and respect harness restrictions.

| Explicit request | Skill |
| --- | --- |
| Vet linked sources or research the catalog | [skill-research](../skills/skill-research/SKILL.md), with URLs for focused assessment |
| Sequence domain learning and data mapping for a project | [onboard-data](../skills/onboard-data/SKILL.md) |
| Audit and behavior-test an existing skill | [harden-skill](../skills/harden-skill/SKILL.md) |
| Preflight and run a safe IaC stack teardown | [iac-teardown](../skills/iac-teardown/SKILL.md) |
| Review client/API integration | [review-integration](../skills/review-integration/SKILL.md) |
| Clean comments, extract ADRs, draft issues, install ratchet | [delete-comment](../skills/delete-comment/SKILL.md) |
| Run the full delegated animation loop | [polish-animations](../skills/polish-animations/SKILL.md) |
| Coordinate film production end to end | [produce-film](../skills/produce-film/SKILL.md) |
| Take branch work (or scoped dirty paths) to merged | [land-pr](../skills/land-pr/SKILL.md) |
| Review, revise, and land dirty worktrees or default-branch edits | [land-dirty-work](../skills/land-dirty-work/SKILL.md) |
| Coordinate multi-wave repo housekeeping in verifiable PRs | [repo-housekeeping](../skills/repo-housekeeping/SKILL.md) |
| Prepare social drafts | [distribution-draft](../skills/distribution-draft/SKILL.md) |
| Review pending changes, commits, or a PR in Codex | [review-pending-changes](../skills/review-pending-changes/SKILL.md), [review-recent-commits](../skills/review-recent-commits/SKILL.md), [review-pr](../skills/review-pr/SKILL.md) |
| Commit/push or create a PR in Codex | [acp](../skills/acp/SKILL.md), [create-pr](../skills/create-pr/SKILL.md), with destination authority |

## Combine only the steps the task needs

For a web page, use `web-app-design` for direction, `fit-surface` for layout and focus, and
`review-animations` for motion review. A layout audit can finish without a redesign. Use
[the portfolio example](examples/portfolio-improvement.md) for a bounded sequence.

For a film and cover, `motion-film` owns the film and `thumbnail-production` owns the cover.
Share the approved brief and assets, and check each export separately. Creating one does not
authorize producing or publishing the other.

Carry task, source revision, artifact paths, decisions, and open findings between stages.
Follow the destination project's checks and report missing source, rendered, or deploy evidence.
Worker support depends on the harness and task.

See [verification](verification.md) for the catalog's automated checks.

## Self-improving skill loop

When runs surface repeatable gaps, fold portable fixes back via
[learn-taste](../skills/learn-taste/SKILL.md) ([protocol](../skills/learn-taste/references/skill-refinement.md)):
strip repo-local details, update `SKILL.md`, `references/`, or `scripts/` with planted-defect
tests, run `sh scripts/verify.sh`, and run `/harden-skill` or `$harden-skill` on major edits.

## PR lifecycle

Use [the PR lifecycle guide](pr-lifecycle.md) for continuation, push, watch, and merge handoffs.
It connects owners and finish lines without granting authority or invoking explicit workflows.
