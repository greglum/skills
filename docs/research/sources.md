# Source index

Dated sections, newest first. Each links its round report.

## 2026-11-26: November 2026 agent-skills ecosystem survey

[Assessment](2026-11-26-november-ecosystem-survey.md). Surveyed 13 active agent-skill
repositories and platform standards in November 2026 (`vercel-labs/skills`,
`obra/superpowers`, `mattpocock/skills`, `trailofbits/skills`, `mvanhorn/last30days-skill`,
`cathrynlavery/diagram-design`, `agentskills/agentskills`, `addyosmani/agent-skills`,
`anthropics/skills`, `affaan-m/ECC`, `garrytan/gstack`, `coreyhaines31/marketingskills`,
`morluto/rea`). Fixed symlinked harness directory installs in `scripts/install.py`, added a
20,000-character `SKILL.md` compaction guard in `scripts/check.py`, updated maintainer
authoring/curation guidance with AAIF/LF and multi-harness packaging notes, and refined
`security-audit` (ideas-only from CC-BY-SA-4.0 `trailofbits/skills`) and `learn-domain`.
Behavioral evals remain unrun.

## 2026-11-25: Agent-ready catalogs, harnesses, and evaluators

[Loop record](2026-11-25-agent-ready-catalogs-loop.md). Multi-model research and audit loop
verifying Agent Skills specs, linters (`agnix`, `skill-validator`, `skill-lint`, `SkillSpector`),
installers (`gh skill`, `vercel-labs/skills`, `openskills`), `google/skill-reach`, `agentslint`,
`ctxlint`, `agent-delivery-gates`, `agent-validator`, `architect`, `skills-eval-sdk`,
`AgentSkill-scan`, canonical harness docs (`learn.chatgpt.com`, `code.claude.com`,
`antigravity.google`), and catalog verification, containment, routing, and headroom hardening.

## 2026-11-25: Marek Kirejczyk and peer skill repos

[Assessment](2026-11-25-marek-and-peer-skills.md). Vetted `marekkirejczyk/skills` and peer
repositories at pinned revisions. Extended `tune-tests` (including `timing_budget.py`),
`simplify-code`, `guided-review`, `security-audit`, `audit-ai-code`, `app-verifier`,
`docs-sync`, `learn-taste`, `harden-skill` validators, and `scripts/check.py`. Deferred slide/video
deck builders, product A/B readout, and UX flow-budget skills as documented gaps.

## 2026-11-25: Five anti-slop UI skills

[Assessment](2026-11-25-dionis-five-anti-slop-skills.md). Recovered Dionis's X post (noting
undisclosed self-promotion of `@tryUizze`) and vetted ThinkUI, UIZZE `anti-ui-slop` v1.4.0,
Taste Skill v2.5.1, Emil Kowalski's `/ask-emil`, and Vercel's bundled `web-design-guidelines`
(PR #358). Extended `deslop-ui/scripts/ui-tells.sh` with inert-control, missing data-view state,
and conflicting CTA-label checks; refined `web-app-design` MCP query craft, narrow-viewport
emulation, and form validation recovery. Four capability gaps and untested behavioral runs remain.

## 2026-11-25: Seven UI and motion libraries (neropursue)

[Assessment](2026-11-25-neropursue-ui-libraries.md). Recovered Nero's X post and inspected
all 7 homepages plus 7 pinned GitHub repositories across 6 libraries (`transitions.dev`,
`affectUI`, `BoardUI`, `beUI`, `Bencho`, `OriginKit`, plus commercial `HorizonX`). Refined
`review-animations` (`SKILL.md`, `standards.md`), `ui-motion` (`sources.md`), and
`web-app-design` (`design-synthesis.md`, `resource-index.md`) in original prose without
importing upstream recipes, tokens, or hosted fix services. Behavioral evals remain unrun.

## 2026-11-25: Animation, video, and design stack (flxrnc)

[Assessment](2026-11-25-flxrnc-animation-stack.md). Recovered Florence's X post and quoted
Fable 5.2 Motion Playbook Article and inspected all 15 linked GitHub repositories at pinned
revisions. Added `svg-illustration` (with `lint_svg.py`), `blender-scene` (with AST
`lint_bpy.py`), and the explicit-only `produce-film` orchestrator; added `check_motion.py`
(freeze, loop-seam, and post-encode audio peak checks) to `motion-film`; and refined
`motion-film`, `deslop-ui`, `web-app-design`, and `animate`. Behavioral evals remain unrun.

## 2026-11-23: Stageshow and Limora Skills

[Assessment](2026-11-23-stageshow-limora.md). Recovered Adrien Ninet's post, inspected
Stageshow's React kit and Limora's hosted skill workflow, and added product illustration
guidance to `web-app-design`.

## 2026-11-20: Skill quality baselines

[First baseline](2026-11-20-skill-baseline/README.md) and
[independent rubric v2 baseline](2026-11-20-skill-rubric-v2/README.md). Two separately built
rubrics scored all 69 skills from agent-skill authoring guides, skill-evaluation guides and
recent skill-benchmark papers. The second run compares its scores with the first and plans
hardening batches. Both are audits: neither changed a skill.

## 2026-11-20: Hardening and data onboarding

[Assessment](2026-11-20-hardening-and-data-onboarding.md). Hardened the three data skills and
`skill-research` against no-skill controls, then reviewed existing data-onboarding skills and
methods. Added `map-data-source`, `learn-domain` and the `onboard-data` orchestrator.

## 2026-11-20: Racing data science and catalog structure

[Assessment](2026-11-20-racing-data-science.md). Reviewed vendor and community data science
skills, motorsport strategy and anomaly-detection literature, current Google Cloud and Python
tool versions, and skill-suite practice. Added three data skills, install packs, a drift check
for shared files, a lessons ledger and `skill-research` presets.

## 2026-11-14: Google Agent Skills

[Assessment](2026-11-14-google-agent-skills.md). Reviewed the catalog index and four
selected skill bundles. Added an optional Google documentation route and tightened
the policy simulation evidence check.

## 2026-11-14: Motion references and reusable campaigns

[Assessment](2026-11-14-eigen-motion-library.md). Reviewed eigen's motion roundup and
linked campaign article. Routed design and motion skills to the reference library and refined
variant preflight in motion-film.

## 2026-11-13: AI for UI skill corrections

[Assessment](2026-11-13-emil-skill-corrections.md). Checked the changes across all 19
upstream skills. Refined drag release ownership and Swift value semantics.

## 2026-11-12: Learn Taste

[Assessment](2026-11-12-learn-taste.md). Added an automatically selectable skill for
carrying verified lessons into the guidance future work uses.

## 2026-11-11: Modern Web Guidance 1.0

[Assessment](2026-11-11-modern-web-guidance.md). Extended the browser support check in
web-app-design. Recorded guide lookup and legacy scanning as tooling gaps.

## 2026-11-09: AI for UI gestures

[Assessment](2026-11-09-ai-for-ui.md). Extended the drag recipe and rendered review for
backdrops and other visuals that follow a gesture. Includes the source delta, accessibility
checks and limits of the website examples.

## 2026-11-08: Five agent-skills repositories

[Assessment](2026-11-08-brucky-agent-skills.md). Checked the five repositories linked
by Brucky and added a spec handoff check to `to-spec`. Recorded separate gaps for
structured audit validation and repeatable skill-routing fixtures.

## 2026-11-08: Opening questions

[Assessment](2026-11-08-opening-questions.md). Added a fresh-reader check for
question-led openings. The studies describe specific attention and curiosity
tasks. Effects on feed performance remain unmeasured.

## 2026-11-08: Implicit state machines and Pstack

[Assessment and website trial](2026-11-08-state-machine-audit.md). Added a portable state-machine audit
with source-backed transitions, bounded checks and a user-flow statechart.

## 2026-11-07: Scenario Content Engine

[Assessment](2026-11-07-scenario-content-engine.md). Added a storyboard handoff for adapting
a reference's story structure. The downloadable bundle also measures references and renders
episodes; neither tool was imported or run.

## 2026-11-06: Video editing and web tools

[Video editing tools](2026-11-06-video-editing-tools.md) informed listening checks for proposed
cuts and approval tied to a saved edit. [Web development tools](2026-11-06-seven-web-development-tools.md)
clarified which 21st.dev requests run on its hosted service.

## 2026-11-05: Catalog sweep

[Assessment](2026-11-05-catalog-sweep.md). Reviewed all 52 owners with primary web
sources. Refined 20 owners, including two bundled tool fixes. Kept the existing bundles
and separated fixture proof from behavioral and native harness evidence.

## 2026-11-05: untangle-codebase

[Assessment](2026-11-05-untangle-codebase.md). Added a conditional Git history check to
simplify-code. The review covers repeated edits, ownership and the limits of a one-pass
rewrite. Behavioral comparison remains unrun.

## 2026-11-04: Skill gaps and branch recovery

[Implementation and cleanup](2026-11-04-skill-gaps-cleanup.md). Added Swift and native-motion
coverage, refined live replay, and recovered useful unfinished source and dated research.
Final source gates and exact-head delivery precede recovery-backed branch cleanup.
Behavioral benefit, native selection, app/device proof and public sync remain unrun.

## 2026-11-03: Film craft recovery

[Historical assessment](2026-11-03-film-craft.md). Recovers the dated source and license
record. Its source changes were already merged; no new film or provider claim follows.

## 2026-11-03: Harness2 and task/harness engineering

[Research and pilot](2026-11-03-harness2.md). Added a fixed task-harness scoring profile and
contrastive harness trials, with user-authorized full-access execution and retained host limits.
Project runtime proof and skill-effectiveness evidence remain separate.


## 2026-10-29: X source-recovery correction

[Correction and live checks](2026-10-29-x-source-recovery.md). Added public embed and optional
secondary extraction machinery, full Article/entity/link checks and a route ledger before
calling a source blocked. Four live cases and seven offline regressions cover short posts,
truncation and two Articles. Canonical integration is checked separately from worktree proof.

## 2026-11-04: Emil skills refresh

[Assessment](2026-11-04-emil-skills-refresh.md). Reviewed the current 17-skill tree. Extended animate with group
choreography and conditional overlapping removal, and ui-motion with safe motion retirement.
Native Expo/Swift and live replay remain gaps. Behavioral comparison unrun; shared integration pending.


## 2026-11-04: Validated implementation and toolkit sync

[Implementation](2026-11-04-validated-implementation.md). Revalidated51 skills:32 refined,15 retained,4 extensions deferred. Added local clip export, extraction reconciliation and runtime-receipt import; preserved scoring/evidence guards and fixed four reviewer-reproduced boundaries. Private exact-head delivery precedes a one-way public snapshot. Native selection and general benefit remain unrun.

## 2026-11-04: Greenfield review of all 51 skills

[Assessment and decisions](2026-11-04-greenfield-catalog.md). Three research lanes completed 51 tailored searches and 105 comparison rows, then cross-reviewed each other. Final proposals: 15 keep, 30 refine and 6 bounded rebuild candidates. Native feature overlap, real tooling gaps, source rights and pending work are separated from unrun task-outcome proof. No skill removal, migration, installation or assessment publication.

## 2026-11-04: HyperFrames skills refresh

[Assessment](2026-11-04-hyperframes-refresh.md). Recovered the official post body and
inspected a pinned reverse/media implementation. Refined reconstruction scope and visible
caption/text matching in motion-film. Three tooling gaps remain. No installation, paid
operation or upstream runtime trial. Private delivery is tracked by the exact-head receipt.

## 2026-11-02: Scenario media and Blender skills

[Assessment and capability comparison](2026-11-02-scenario-skills.md). Inspected the pinned
catalog and selected media/Blender paths, with a 196-destination coverage ledger. Added an
offline GLB inventory and refined reference contributions and draft finalization. Hosted
generation and Blender audit/export machinery remain gaps. Synthetic checks ran; provider,
engine and blind/control trials did not. Authorized private delivery follows exact-head local
CI and guarded merge; public snapshot publication and installation remain separate.

## 2026-10-30: Teardown mechanism implementation

[Implementation and review](2026-10-30-teardown-implementation.md). Extended system-anatomy
with a conditional modeling guide and an original offline slider-crank builder. Numerical
invariants, output preservation and installed-path portability have automated checks.
Rendered interaction and accessibility evidence remains separate from skill-selection proof.

## 2026-10-30: Teardown and skill boundaries

[Assessment](2026-10-30-teardown-boundaries.md). Recovered the article and inspected pinned
simulator, model, bundler and capture paths. Recommend a focused extension of system-anatomy;
retain separate film and graph owners. Three actionable gaps remain. New-skill creation and
physical extraction are deferred; no skill behavior, upstream runtime or installation changed.

## 2026-10-29: Eval claims and a sponsored harness case

[Assessment](2026-10-29-evals-harness.md). Recovered both X bodies through Safari.
Separated supported evaluation practices from numerical and sponsored outcome claims.
Refined regression/capability case grouping and contract-based process grading in
harden-skill. Media and source deliverables remain unverified; behavioral comparison unrun.

## 2026-10-29: Lever capability build and iteration

[Build record](2026-10-29-lever-capability-build.md). Three research/refinement rounds added
compare-experiments, plan-pr-stack and analyze-agent-history with runnable offline tools,
synthetic CLI tests and independent review. Revised loop acceptance and dependency handoffs.
Live collectors, private-store access and recurring deployment remain outside the built slice.

## 2026-10-29: GitHub Lever

[Assessment](2026-10-29-lever.md). Checked a pinned Copilot plugin, experiment scripts,
landing planner, history miner and automation recipes. Refined noisy-measurement acceptance
and final confirmation in loop-engineering. The initial four gaps are reassessed in the follow-up build record above; upstream runtime
and installed-state checks remain unrun.

## 2026-10-29: Four AI video repositories

[Assessment](2026-10-29-ai-video-four-repos.md). Recovered Shoumya's post through Safari;
checked four pinned repositories and the LTX-2 successor/license mismatch. Refined source/mask
alignment and preservation checks in motion-film. Generation tooling remains a gap; no
inference, installation or blind/control evaluation ran.

## 2026-10-29: Security-audit repository trial

[Run and refinements](2026-10-29-security-audit-run-lessons.md). A supplied-skill source audit
reproduced a conditional response-privacy defect and verified a bounded fix in the existing
project harness. Refined failure-state response checks, preserved detection and historical
evidence handling. Blind/control benefit and live enforcement remain unverified.

## 2026-10-29: Asteri OpenFilm

[Assessment](2026-10-29-openfilm.md). Recovered the full post through Safari and inspected
pinned OpenFilm persistence, frame checks and render paths. Refined saved edit-target
preservation in motion-film. The default check samples 12 times, not every output frame.
Visual-editor and capture-orchestration gaps remain; no upstream execution or installation.

## 2026-10-29: Grim Prompter threat modeling

[Assessment](2026-10-29-grim-prompter.md). Recovered the full Roundtable post through Safari,
verified the MIT source pin and prompt counts, and checked independent method and tool-security
evidence. Extended security-audit with control evidence states, effective tool authority and
baseline-model review. Two broader capability gaps remain; behavior comparison is unrun.

## 2026-10-28: Asteri MotionClone and browser recovery

[Assessment and recovery](2026-10-28-asteri-source-access.md). Native Safari recovered the
post after the in-app browser failed. Inspected pinned MotionClone reconstruction,
comparison and export paths. Refined browser fallback and truncated-text recovery in
skill-research. Two functional film-tooling gaps remain; no upstream execution or copying.

## 2026-10-27: Tobia Donadon Video Editor V2

[Assessment](2026-10-27-tobi-video-editor.md). Recovered the full article and both public
product pages; checked independent speech-transcription and frame-comparison evidence.
Refined verbatim cut evidence and matched-source color review in motion-film. Packages,
masterclass, automatic editing quality and business claims remain unverified. No purchase,
email delivery, installation or runtime trial.

## 2026-10-27: Hi3D geometry release

[Assessment](2026-10-27-hi3d.md). Recovered the full X article and official release page;
checked pinned code, model-license scope, report limitations and independent glTF/OSI
references. Refined coarse-input preservation and mesh-cost checks in motion-film. Local
generation and hosted MCP remain gaps; no runtime, installation or behavioral proof.
The follow-up re-review clarifies same-object inputs and controlled refinement comparisons.

## 2026-10-27: gstack, pstack and release architecture

Read-only notes for the public-release decision: [gstack browser and QA](2026-10-27-gstack-browser.md),
[gstack evaluation and safety](2026-10-27-gstack-evaluation.md),
[gstack workflows](2026-10-27-gstack-workflows.md),
[pstack architecture](2026-10-27-pstack-architecture.md),
[agent layers](2026-10-27-agent-layer-guidance.md) and
[skill collection landscape](2026-10-27-skill-collection-landscape.md). Candidate adoptions
stay deferred; no upstream setup ran and no skill changed.

## 2026-10-27: Faceless 3D Shorts stack

[Assessment](2026-10-27-faceless-video-stack.md). Recovered the post and quoted article; checked twelve pinned repository
destinations and independent primary evidence. Refined caption timing coverage and imported
mesh qualification in motion-film. Three execution gaps remain; no install, runtime trial,
channel results or paired behavioral proof.

## Earlier reviews

[Reviews through October 26, 2026](sources-through-2026-10-26.md).
