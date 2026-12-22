# Choose a workflow

[Repo README](../README.md) · [Docs hub](README.md) · [Skill catalog](catalog.md) · [greglum.com/learn/skills](https://greglum.com/learn/skills)

Find your outcome below. The map suggests a shortest path; it does not invoke skills or grant permission.

| Outcome | Start here | Continue when needed | Completion evidence |
| --- | --- | --- | --- |
| Turn conversation into work | [to-spec](../skills/to-spec/SKILL.md) | Repo checks and [domain-modeling](../skills/domain-modeling/SKILL.md) | Spec with scope, choices, Further Notes, acceptance checks |
| Prepare a repo for agents | [agent-readiness](../skills/agent-readiness/SKILL.md) | Project owners and native gates | Evidenced plan, local edits, existing work kept, checks |
| Build, isolate, or calibrate AI agent evals | [agent-evals](../skills/agent-evals/SKILL.md) | [loop-engineering](../skills/loop-engineering/SKILL.md), [compare-experiments](../skills/compare-experiments/SKILL.md), [jedi-council](../skills/jedi-council/SKILL.md) for pre-lock eval-architecture forks | Binary rubric, clean isolation audit, calibrated judge, pass@k/pass^k, feature map |
| Assess codebase quality | [codebase-metrics](../skills/codebase-metrics/SKILL.md) | Implement selected fix in owner | Fixed profile scores, source evidence, matched measures |
| Check architectural coupling via Axiomatic Design | [axiomatic-design](../skills/axiomatic-design/SKILL.md) | [graph-engineering](../skills/graph-engineering/SKILL.md), [simplify-code](../skills/simplify-code/SKILL.md) | FR/DP tables, filled matrix, shape verdict, above-diagonal coupling ledger, ranked refactors |
| Understand and review a diff | [guided-review](../skills/guided-review/SKILL.md) | explicit [global-code-review](../skills/global-code-review/SKILL.md), specialized review | Reading order tied to revision and independent findings |
| Audit security or threats | [security-audit](../skills/security-audit/SKILL.md) | Repo remediation workflow | Source reproduction or proof with open limits stated |
| Audit cloud alerts or spend | [cloud-ops-audit](../skills/cloud-ops-audit/SKILL.md) | [iac-teardown](../skills/iac-teardown/SKILL.md), [security-audit](../skills/security-audit/SKILL.md), [docs-sync](../skills/docs-sync/SKILL.md) | Traced alerts, reconciled spend/cliffs, parity checked |
| Diagnose database behavior | [postgres-investigate](../skills/postgres-investigate/SKILL.md) | [reconcile-metric](../skills/reconcile-metric/SKILL.md) | Plans, locks, or source rows explaining symptom |
| Audit repo for dead code | [delete-first](../skills/delete-first/SKILL.md) | Repository checks | Refuted candidates, verified cuts, cited owners |
| Simplify or stop repeats | [simplify-code](../skills/simplify-code/SKILL.md), [encode-correction](../skills/encode-correction/SKILL.md) | Explicit [audit-ai-code](../skills/audit-ai-code/SKILL.md), existing checks and blind refutation | Clean code, behavior kept, or checked guardrail |
| Audit or update docs | [docs-sync](../skills/docs-sync/SKILL.md) | Repository doc gates | Source-checked claims, stale docs fixed |
| Review current source | [review-source](../skills/review-source/SKILL.md) | Stack contract refs | Evidenced findings and open limits |
| Find other instances of a confirmed defect | [find-bug-variants](../skills/find-bug-variants/SKILL.md) | Check each candidate against the original cause | Verified matches and ruled-out cases |
| Verify domain invariants & mutants | [property-testing](../skills/property-testing/SKILL.md) | [tdd](../skills/tdd/SKILL.md), [tune-tests](../skills/tune-tests/SKILL.md) | Constructive generators, non-vacuous checks, scoped mutants |
| Port legacy code to Rust | [migrate-to-rust](../skills/migrate-to-rust/SKILL.md) | Cargo, clippy, PGO gates | Safe build, A/B parity, bounded ledger |
| Shape domain terms and types | [domain-modeling](../skills/domain-modeling/SKILL.md) | [to-spec](../skills/to-spec/SKILL.md) | Updated glossary, type invariants, selective ADRs |
| Design APIs and idempotency | [api-and-interface-design](../skills/api-and-interface-design/SKILL.md) | [domain-modeling](../skills/domain-modeling/SKILL.md), contract tests | Schema, error envelope, boundary, and retry rules checked |
| Retire systems or evolve schemas | [deprecation-and-migration](../skills/deprecation-and-migration/SKILL.md) | [reconcile-migration](../skills/reconcile-migration/SKILL.md) or target tests | Consumer exit or expand/backfill/contract checks |
| Instrument logs, metrics, traces | [observability-and-instrumentation](../skills/observability-and-instrumentation/SKILL.md) | [diagnosing-bugs](../skills/diagnosing-bugs/SKILL.md) on live incidents | On-call questions mapped, bounded labels, runbook tested |
| Audit or speed up tests | [tune-tests](../skills/tune-tests/SKILL.md) | Target suite and gates | Timings/medians (`timing_budget.py`), coverage kept |
| Find design/color references | [web-app-design](../skills/web-app-design/SKILL.md), [reference tool](../skills/web-app-design/references/design-reference-tool.md) | Design owners and rendered checks | Source-traced draft, contrast computed, rules kept |
| Build a portable palette, typeface, or theme | [design-system-craft](../skills/design-system-craft/SKILL.md) | [web-app-design](../skills/web-app-design/SKILL.md) | Measured color roles, font proof, matching public exports |
| Build or improve a web UI | [web-app-design](../skills/web-app-design/SKILL.md) | [fit-surface](../skills/fit-surface/SKILL.md) for layout, [deslop-ui](../skills/deslop-ui/SKILL.md) for polish, or name [audit-web-ui](../skills/audit-web-ui/SKILL.md) for defects across routes | Layout, focus, accessibility, actions checked live |
| Cut UI noise and redundant navigation | [declutter-ui](../skills/declutter-ui/SKILL.md) | [deslop-ui](../skills/deslop-ui/SKILL.md) for visual polish, [fit-surface](../skills/fit-surface/SKILL.md) for layout | Navigation map, per-screen ledger, parity checklist, before and after captures |
| Improve an app's charts and dashboards | [refine-dataviz](../skills/refine-dataviz/SKILL.md) | [declutter-ui](../skills/declutter-ui/SKILL.md) or [deslop-ui](../skills/deslop-ui/SKILL.md) for the rest of the screen, [fit-surface](../skills/fit-surface/SKILL.md) for layout | Chart ledger, palette check per theme, before and after captures in light, dark, and narrow |
| Build a 2.5D scroll parallax story | [parallax-story](../skills/parallax-story/SKILL.md) | [web-app-design](../skills/web-app-design/SKILL.md), [deslop-ui](../skills/deslop-ui/SKILL.md), [ui-motion](../skills/ui-motion/SKILL.md) | Anchored RGBA borders, wipe spines, viewport/boundary captures, pixel-contrast QA |
| Stress-test UI edge states | [break-ui](../skills/break-ui/SKILL.md) | [fit-surface](../skills/fit-surface/SKILL.md) for responsive layout sweeps | Schema worst-case toggle, empty/one/1k states, fix report |
| Fuzz UI action sequences for state bugs | [ui-property-fuzz](../skills/ui-property-fuzz/SKILL.md) | [diagnosing-bugs](../skills/diagnosing-bugs/SKILL.md), [tdd](../skills/tdd/SKILL.md) | Property specs, 1-minimal failing trace (`shrink_trace.py`), repro handoff |
| Align dual client surfaces | [client-parity](../skills/client-parity/SKILL.md) | [fit-surface](../skills/fit-surface/SKILL.md), contract tests | Ranking, gates, shortcuts, races, refresh aligned |
| Render model-arranged UI | [bounded-generative-ui](../skills/bounded-generative-ui/SKILL.md) | UI components and fixed view | Validated layout, keyboard, fallback checks |
| Verify native iOS UI | [ios-ui-check](../skills/ios-ui-check/SKILL.md) | [write-swift](../skills/write-swift/SKILL.md) | Native actions, accessibility, assistive evidence |
| Establish app verification | [app-verifier](../skills/app-verifier/SKILL.md) | Design or behavior skill | Launch and feature checks rerun from saved record |
| Speed up macOS cold launch | [half-bounce-launch](../skills/half-bounce-launch/SKILL.md) | [compare-experiments](../skills/compare-experiments/SKILL.md), [write-swift](../skills/write-swift/SKILL.md) | Cold and warm medians, Mach-O/dyld checks, A/B deltas |
| Choose and build UI motion | [find-animation-opportunities](../skills/find-animation-opportunities/SKILL.md), [animate](../skills/animate/SKILL.md) | [review-animations](../skills/review-animations/SKILL.md) | Real triggers, interruption, reduced motion, cost |
| Fix existing UI motion | [ui-motion](../skills/ui-motion/SKILL.md) | [review-animations](../skills/review-animations/SKILL.md) | Continuous states ending cleanly in running app |
| Make thumbnails or covers | [thumbnail-production](../skills/thumbnail-production/SKILL.md) | Image tools or film skill | Checked exports, editable source, private asset record |
| Set creative direction | [creative-direction](../skills/creative-direction/SKILL.md) | [svg-illustration](../skills/svg-illustration/SKILL.md), [web-app-design](../skills/web-app-design/SKILL.md) | Ranked concepts, tagged references, hex/type spec |
| Grade video and LUTs | [video-color-grade](../skills/video-color-grade/SKILL.md) | [motion-film](../skills/motion-film/SKILL.md) | Baked .cube LUTs, 3x3 grid, Rec.709 wipe showreel |
| Render text overlays | [text-overlay](../skills/text-overlay/SKILL.md) | [thumbnail-production](../skills/thumbnail-production/SKILL.md), [motion-film](../skills/motion-film/SKILL.md) | Transparent PNGs with metadata, ffmpeg safe-zone check |
| Build 3D assets in Blender | [blender-scene](../skills/blender-scene/SKILL.md) | [interactive-3d](../skills/interactive-3d/SKILL.md), [motion-film](../skills/motion-film/SKILL.md), [web-app-design](../skills/web-app-design/SKILL.md) | Linted bpy script, material/UV/skin gates, turnarounds, verified export |
| Build real-time WebGL/WebGPU or Mac 3D | [interactive-3d](../skills/interactive-3d/SKILL.md) | [write-swift](../skills/write-swift/SKILL.md), [match-visual-target](../skills/match-visual-target/SKILL.md), [sound-design](../skills/sound-design/SKILL.md) | Zero settled idle frames, WebGL/WebKit checks, offline bundle/bridge verified |
| Converge UI or 3D scene to a target image | [match-visual-target](../skills/match-visual-target/SKILL.md) | [web-app-design](../skills/web-app-design/SKILL.md), [interactive-3d](../skills/interactive-3d/SKILL.md) | Locked viewport/state manifest, blind dual-judge scorecard, plateau receipt |
| Design or audit sound effects and UI earcons | [sound-design](../skills/sound-design/SKILL.md) | [animate](../skills/animate/SKILL.md), [interactive-3d](../skills/interactive-3d/SKILL.md), [motion-film](../skills/motion-film/SKILL.md) | Cleared sources/`CREDITS.md`, `audit_audio.py` peak/LUFS/cue check, spectrogram |
| Search, compose, or loop background music | [music-production](../skills/music-production/SKILL.md) | [sound-design](../skills/sound-design/SKILL.md), [motion-film](../skills/motion-film/SKILL.md) | Portable UCS/FLAC library search first, LUFS/peak/seam QA, verified provenance |
| Create or animate SVG art | [svg-illustration](../skills/svg-illustration/SKILL.md) | [motion-film](../skills/motion-film/SKILL.md), [web-app-design](../skills/web-app-design/SKILL.md) | SVG/palette lint, scoped IDs, zoom and reduced motion |
| Make a film | [motion-film](../skills/motion-film/SKILL.md) | [music-production](../skills/music-production/SKILL.md), [sound-design](../skills/sound-design/SKILL.md), production and export refs | Full render, freeze/seam/cadence/faststart checks, audio, checked exports |
| Trace change blast radius | [graph-engineering](../skills/graph-engineering/SKILL.md) | Source checks; [diagram-design](../skills/diagram-design/SKILL.md) | Source-tied dependency paths, gaps, graph synced |
| Learn an unfamiliar industry | [learn-domain](../skills/learn-domain/SKILL.md) | [extract-documents](../skills/extract-documents/SKILL.md) | Cited primer and glossary, evidenced SME questions |
| Profile dataset or database | [map-data-source](../skills/map-data-source/SKILL.md) | [telemetry-contract](../skills/telemetry-contract/SKILL.md) | Exact-count grain, scored joins, grounded dictionary |
| Reconcile a data migration | [reconcile-migration](../skills/reconcile-migration/SKILL.md) | Migration runner, [postgres-investigate](../skills/postgres-investigate/SKILL.md) | Tables, columns, drop rules, cutoff, key hashes checked |
| Check sensor contracts | [telemetry-contract](../skills/telemetry-contract/SKILL.md) | [telemetry-anomalies](../skills/telemetry-anomalies/SKILL.md) | Units, rates, ranges, saturation, time checked |
| Detect sensor faults | [telemetry-anomalies](../skills/telemetry-anomalies/SKILL.md) | [telemetry-contract](../skills/telemetry-contract/SKILL.md) | Budgeted event-level scoring vs baseline |
| Validate time-ordered data | [temporal-validation](../skills/temporal-validation/SKILL.md) | [compare-experiments](../skills/compare-experiments/SKILL.md) | Temporal contract, zero leakage, same-fold baseline |
| Compare noisy experiments | [compare-experiments](../skills/compare-experiments/SKILL.md) | [loop-engineering](../skills/loop-engineering/SKILL.md) | Paired results with failures, fresh confirmation |
| Save verified lessons | [learn-taste](../skills/learn-taste/SKILL.md) | Owning skill and project rules | Targeted owner update with evidence and scope |
| Run general retro | [retro](../skills/retro/SKILL.md) | Selected focused retro skills | Triage scores, two focuses, owned actions |
| Audit agent context | [retro-agent-context](../skills/retro-agent-context/SKILL.md) | [docs-sync](../skills/docs-sync/SKILL.md), [agent-readiness](../skills/agent-readiness/SKILL.md) | Measured budgets, missing commands, rules, drift |
| Measure wasted turns | [retro-agent-friction](../skills/retro-agent-friction/SKILL.md) | [encode-correction](../skills/encode-correction/SKILL.md) | Text-free friction counts, verified records, owners |
| Audit harness config | [harness-health](../skills/harness-health/SKILL.md) | [retro-agent-context](../skills/retro-agent-context/SKILL.md), [retro-agent-friction](../skills/retro-agent-friction/SKILL.md) | Hooks, links, rule bytes, MCP counts, LSP bins |
| Offload heavy reads to local | [local-offload](../skills/local-offload/SKILL.md) | Disk-first local MCP workers | Cited path:line packets under budget, parent checks |
| Trace verification escapes | [retro-verification](../skills/retro-verification/SKILL.md) | Suite owner, [encode-correction](../skills/encode-correction/SKILL.md), or [agent-evals](../skills/agent-evals/SKILL.md) for escaped agent/tool defects | Traced escapes, passed layer, fix per layer |
| Find recurring mistakes | [retro-guardrails](../skills/retro-guardrails/SKILL.md) | [encode-correction](../skills/encode-correction/SKILL.md) | Coverage, findings, prior controls, marker state |
| Count session feedback | [analyze-agent-history](../skills/analyze-agent-history/SKILL.md) | [encode-correction](../skills/encode-correction/SKILL.md) | Text-free counts, excluded sources, coverage |
| Run requested swarm | [orchestrate-agents](../skills/orchestrate-agents/SKILL.md) | Native or cross-provider runner | Distinct owners, confirmed runs, integrated checks |
| Settle decisions and proceed under approval | [jedi-council](../skills/jedi-council/SKILL.md) | [orchestrate-agents](../skills/orchestrate-agents/SKILL.md) for parallel edits; [agent-evals](../skills/agent-evals/SKILL.md) for empirical agent performance | Blinded Condorcet/Borda receipt, dissent checked, Tier 1 implemented or Tier 2 packet |
| Iterate against criteria | [loop-engineering](../skills/loop-engineering/SKILL.md) | Repo checks; [codebase-metrics](../skills/codebase-metrics/SKILL.md) | Fixed criteria, exact checks, clear stop |
| Audit implicit state machine | [state-machine-audit](../skills/state-machine-audit/SKILL.md) | Closest test or model checker | Source-backed transitions, scoped check, statechart |
| Explain systems or mechanisms | [diagram-design](../skills/diagram-design/SKILL.md), [system-anatomy](../skills/system-anatomy/SKILL.md), [mechanism branch](../skills/system-anatomy/references/mechanisms.md) | Export checks | Verified nodes/inputs, numerical/render/control checks |
| Write from source docs | [extract-documents](../skills/extract-documents/SKILL.md), then [deslop](../skills/deslop/SKILL.md) | Distribution skill if asked | Traceable claims, verified locators, coverage |
| Promote work and review traffic | [content-marketing](../skills/content-marketing/SKILL.md) | [thumbnail-production](../skills/thumbnail-production/SKILL.md), film, explicit drafting | Sourced briefs, checked links, matched-window review |
| Research peer social posts | [social-research](../skills/social-research/SKILL.md) | [content-marketing](../skills/content-marketing/SKILL.md) | Peer lift with raw numbers and quoted questions |
| Cut short clips from video | [repurpose-long-video](../skills/repurpose-long-video/SKILL.md) | [Local export](../skills/repurpose-long-video/references/clip-export.md), [motion-film](../skills/motion-film/SKILL.md) | Confirmed rights, context, frame check, edit list |
| Look up exact docs | [find-docs](../skills/find-docs/SKILL.md) | Current repo implementation | Primary docs matching exact version in use |
| Research a broad topic across primary sources | [deep-research](../skills/deep-research/SKILL.md) | [find-docs](../skills/find-docs/SKILL.md) or [learn-domain](../skills/learn-domain/SKILL.md) if narrower scope fits | 2-sentence summary, cited primary-source report, conflicts and unresolved gaps |
| Resume or reassess a PR | [continue-pr](../skills/continue-pr/SKILL.md) | Delivery plus [monitor-pr](../skills/monitor-pr/SKILL.md) | Intent, architecture fit, credit, verification |
| Find and ship performance fixes | [performance-prs](../skills/performance-prs/SKILL.md) | [monitor-pr](../skills/monitor-pr/SKILL.md) for follow-up | Measured gains and separate PRs, or reasons to skip |
| Plan PR stack merge order | [plan-pr-stack](../skills/plan-pr-stack/SKILL.md) | Delivery plus [monitor-pr](../skills/monitor-pr/SKILL.md) | Snapshot waves, open deps, overlap decisions |
| Watch CI and PR reviews | [monitor-pr](../skills/monitor-pr/SKILL.md) | Authorized fixes and gates | Resumable events, independent readiness, stopped |
| Triage failing PR CI checks | [diagnose-ci-failures](../skills/diagnose-ci-failures/SKILL.md) | [monitor-pr](../skills/monitor-pr/SKILL.md), [diagnosing-bugs](../skills/diagnosing-bugs/SKILL.md) | Categorized logs, file:line causes, ordered fix plan |
| Resolve Git merge conflicts | [resolve-merge-conflicts](../skills/resolve-merge-conflicts/SKILL.md) | Target tests and linters | Summary, compact hunks/stages, zero markers remaining |
| Plan tomorrow or resume the day | [dream-queue](../skills/dream-queue/SKILL.md) | [continue-pr](../skills/continue-pr/SKILL.md), [resolve-merge-conflicts](../skills/resolve-merge-conflicts/SKILL.md) | Evidence-backed .dreams plan, risks, max 3 priorities |
| Clean stale branches/worktrees | [repository-cleanup](../skills/repository-cleanup/SKILL.md) | Delegated recovery and cleanup | Work landed, cleanup and recovery proof |
| Refresh active worktrees | [refresh-worktrees](../skills/refresh-worktrees/SKILL.md) | Repo setup and checks | Local work kept, base and revision confirmed |
| Write or revise Swift code | [write-swift](../skills/write-swift/SKILL.md) | Target build/tests and UI guide | Toolchain, isolation, errors kept, device separate |

Explicit workflows require a named invocation (`/name` in Claude Code, `$name` in Codex,
or naming the skill in Antigravity) and respect harness restrictions.

| Explicit request | Skill |
| --- | --- |
| Build or fix test-first | [tdd](../skills/tdd/SKILL.md) |
| Isolate hard bugs | [diagnosing-bugs](../skills/diagnosing-bugs/SKILL.md) |
| Vet linked sources or research catalog | [skill-research](../skills/skill-research/SKILL.md) |
| Frame vague build ideas in expert terms | [reframe](../skills/reframe/SKILL.md) |
| Run pre-spec requirements or design-tree interview | [design-interview](../skills/design-interview/SKILL.md) |
| Design deep modules or audit shallow seams | [architect-modules](../skills/architect-modules/SKILL.md) |
| Find evidence-backed feature opportunities in an existing codebase | [find-feature-opportunities](../skills/find-feature-opportunities/SKILL.md) |
| Audit an existing web UI for defects and verify requested fixes | [audit-web-ui](../skills/audit-web-ui/SKILL.md) |
| Run a first-principles semantic and minimal-redesign audit | [first-principles-audit](../skills/first-principles-audit/SKILL.md) |
| Build throwaway UI variants or logic sandbox | [prototype](../skills/prototype/SKILL.md) |
| Break a spec into vertical-slice tickets | [to-tickets](../skills/to-tickets/SKILL.md) |
| Write portable session handoff notes | [handoff](../skills/handoff/SKILL.md) |
| Sequence domain learning and data mapping | [onboard-data](../skills/onboard-data/SKILL.md) |
| Audit and behavior-test an existing skill | [harden-skill](../skills/harden-skill/SKILL.md) |
| Prune agent-facing text to code and prove remaining prose via blinded ablation | [prune-agent-context](../skills/prune-agent-context/SKILL.md) |
| Preflight and run safe IaC stack teardown | [iac-teardown](../skills/iac-teardown/SKILL.md) |
| Review client/API integration contracts | [review-integration](../skills/review-integration/SKILL.md) |
| Review a diff against user and repo coding standards | [global-code-review](../skills/global-code-review/SKILL.md) |
| Audit AI-assisted changes for AI-authoring defects | [audit-ai-code](../skills/audit-ai-code/SKILL.md) |
| Clean comments, ADRs, ratchets | [delete-comment](../skills/delete-comment/SKILL.md) |
| Run full delegated animation loop | [polish-animations](../skills/polish-animations/SKILL.md) |
| Coordinate film production end to end | [produce-film](../skills/produce-film/SKILL.md) |
| Contribute to a repository you do not maintain | [contribute-upstream](../skills/contribute-upstream/SKILL.md) |
| Take branch work or dirty paths to merged | [land-pr](../skills/land-pr/SKILL.md) |
| Recover and land dirty work across worktrees | [land-dirty-work](../skills/land-dirty-work/SKILL.md) |
| Coordinate multi-wave housekeeping PRs | [repo-housekeeping](../skills/repo-housekeeping/SKILL.md) |
| Run continuous day-one architectural convergence rounds in a worktree | [converge-architecture](../skills/converge-architecture/SKILL.md) |
| Run advisor-led continuous improvement waves across cleanup, optimization, and enhancements | [improvement-waves](../skills/improvement-waves/SKILL.md) |
| Collect a design or motion reference | [collect-reference](../skills/collect-reference/SKILL.md) |
| Prepare social drafts | [distribution-draft](../skills/distribution-draft/SKILL.md) |
| Review changes, commits, or PR in Codex | [review-pending-changes](../skills/review-pending-changes/SKILL.md), [review-recent-commits](../skills/review-recent-commits/SKILL.md), [review-pr](../skills/review-pr/SKILL.md) |
| Commit/push or create a PR in Codex | [acp](../skills/acp/SKILL.md), [create-pr](../skills/create-pr/SKILL.md) |

## Media and 3D routing

Pick the primary owner by deliverable, then pull in specialists only for secondary layers:

| Deliverable / job | Primary skill | Optional specialists |
| --- | --- | --- |
| Live interactive 3D web app or Three.js scroll world | [interactive-3d](../skills/interactive-3d/SKILL.md) | [blender-scene](../skills/blender-scene/SKILL.md) (`.glb` props), [sound-design](../skills/sound-design/SKILL.md) (audio cues), [match-visual-target](../skills/match-visual-target/SKILL.md) (look-dev iteration) |
| Native macOS SwiftUI + WKWebView 3D shell | [interactive-3d](../skills/interactive-3d/SKILL.md) | [write-swift](../skills/write-swift/SKILL.md) (actors/bridge), [half-bounce-launch](../skills/half-bounce-launch/SKILL.md) (cold start), [sound-design](../skills/sound-design/SKILL.md) |
| Authored 3D meshes, rigs, PBR/UVs, look-dev, or GLB/FBX/USDZ | [blender-scene](../skills/blender-scene/SKILL.md) | [creative-direction](../skills/creative-direction/SKILL.md) (palette/lighting), [interactive-3d](../skills/interactive-3d/SKILL.md) (web integration) |
| Encoded film, launch video, narrated demo, or loop export | [motion-film](../skills/motion-film/SKILL.md) or explicit [produce-film](../skills/produce-film/SKILL.md) | [code-film](../skills/code-film/SKILL.md), [music-production](../skills/music-production/SKILL.md), [sound-design](../skills/sound-design/SKILL.md), [video-color-grade](../skills/video-color-grade/SKILL.md), [text-overlay](../skills/text-overlay/SKILL.md), [repurpose-long-video](../skills/repurpose-long-video/SKILL.md), [thumbnail-production](../skills/thumbnail-production/SKILL.md) |
| Deterministic code-driven HTML/Canvas/WebGL explainer export | [code-film](../skills/code-film/SKILL.md) | [motion-film](../skills/motion-film/SKILL.md) (audio mix and post-encode QA), [interactive-3d](../skills/interactive-3d/SKILL.md) (Three.js scene patterns), [text-overlay](../skills/text-overlay/SKILL.md) |
| Visual refinement loop against a locked target image | [match-visual-target](../skills/match-visual-target/SKILL.md) | [web-app-design](../skills/web-app-design/SKILL.md), [interactive-3d](../skills/interactive-3d/SKILL.md), [thumbnail-production](../skills/thumbnail-production/SKILL.md) |
| Background music bed, lo-fi/reggae track, or loop library lookup | [music-production](../skills/music-production/SKILL.md) | [sound-design](../skills/sound-design/SKILL.md), [motion-film](../skills/motion-film/SKILL.md) |
| UI earcons, 3D audio cues, or standalone SFX kit | [sound-design](../skills/sound-design/SKILL.md) | [animate](../skills/animate/SKILL.md), [interactive-3d](../skills/interactive-3d/SKILL.md), [motion-film](../skills/motion-film/SKILL.md) |

See [workflow composition and lifecycle](workflow-composition.md) for combining multi-stage workflows, the self-improving skill loop, and PR lifecycle handoffs.
