# Source index

Dated sections, newest first. Each links its round report.

## 2026-12-12: kaomei/explainer-video (Code Film, Foley, and Timeline Audio)

[Assessment](2026-12-12-kaomei-explainer-video.md) and [specialist watchlist](upstream-watchlist-specialists.json). Inspected [`kaomei/explainer-video`](https://github.com/kaomei/explainer-video) (`dde4483be8b1276cc06ebeeaae5a454604dfe6f8`, 2026-12-06, MIT) under clean-room `original-synthesis` with zero upstream prose, code, fonts, or media bundled. Added offline stdlib Foley synthesis (`synth_foley.py`) in `sound-design`, two-pass EBU R128 ducked timeline mixing (`mix_timeline_audio.py`) in `motion-film`, editorial and spatial refinements across seven media/3D skills (`sound-design`, `motion-film`, `creative-direction`, `interactive-3d`, `text-overlay`, `system-anatomy`, and `produce-film`), and new automatic specialist `code-film` (`design-and-motion` + `film-and-content`, bringing the catalog from `124` to `125` skills and tracked watchlist repos to `77`) with deterministic Canvas/DOM/Three.js stage templates, CTM/safe-zone/seek QA (`check_layout.mjs`), CFR BT.709 H.264 + 3-act WebP rendering (`render_code_film.mjs`), and external per-UID locked transactional publishing (`publish_lock.mjs`, `publish_io.mjs`, `stage_io.mjs`), plus ADR 0010 browser checks in `scripts/test_browser_checks.py`. Kept Chrome-first browser discovery, single-pass `loudnorm`, fabricated ingest taglines and missing BGM keys, native plugin manifests breaking `codex_only` isolation, and `ui://` MCP Apps explicitly NO-GO. Behavioral `/harden-skill` A/B evals and native Windows publish-lock tests remain unrun.

## 2026-12-09: 3D and Motion Toolchain Upgrade (Wave 1-2)

[Report](2026-12-09-3d-motion-toolchain-upgrade.md) and [watchlist](upstream-watchlist.json). Benchmarked `vork 0.6.3` vs `vork 0.9.1` (`vork-next`) and `Blender 5.2.3 LTS` (`EEVEE` / `Cycles`), verified `@gltf-transform/cli 4.5.1` (`meshopt` compression) and `agentcad v0.8.5`, completed a read-only DMG audit of `Angelo 2.3.0` (GPL-3.0), validated local `HyperFrames 0.10.29` (Apache-2.0) bit-exact determinism outside nested `sandbox-exec`, and completed `TRELLIS.2` Stage 0 Metal builds via `sanchez-kim/trellis-silicon` (`152` passing tests; Stage 1 weights/auth gated). Kept `vork 0.6.3` as default after `vork 0.9.1` missed speed flip gates (`+37.6%` on `std/final`, `+143.0%` on 48f MP4) and rejected `EXT_meshopt_compression` / `KHR_mesh_quantization` (exit `3`), exposing `0.9.1` as `vork-next`. Added clean-room MIT stdlib scene-contract and silhouette scripts (`check_scene_contract.py`, `dump_scene_contract.py`, `silhouette_holes.py`) and tool-neutral handoff guidance in `interactive-3d`, `match-visual-target`, and `produce-film` with zero bundled third-party or GPL code; added `sanchez-kim/trellis-silicon` to ignored tooling repos (`76` tracked skill repos, `69` ignored).

## 2026-12-09: Motion, Design, Audio, and 3D Suite Expansion

[Assessment](2026-12-09-motion-design-3d-suite.md) and [specialist watchlist](upstream-watchlist-specialists.json). Inspected `MengTo/Skills` (`6f5ed48224e2`, MIT, 277 skills), `achimala/dream-loop` (`9bddb901f7d0`, MIT), `EL4CTEO/blender-skills` (`6a3a46fe136f`, MIT, `v1.4.3`), `EL4CTEO/rust-blender-mcp` (`a54655ba1d94`, Apache-2.0), `Leonxlnx/earshot` (`7a7f7c5c70d4`, MIT), `deeplethe/solid-glass` (`6e8903e494a1`, MIT), `morluto/rea` (`2cf101c41413`, MIT, rejected), `youtu.be/aSYzO2FGMpU`, `mobbin.com`, `mesh3d.gallery`, and `threeui.com` (`68802d542807`). Guided by 3-family Jedi Council convergence (`focused-specialists-no-router`), added automatic `interactive-3d`, `match-visual-target`, and `sound-design` (bringing the catalog from 115 to 118 skills); fixed `blender-scene` runtime/export/5.x AST and material/skin/UV gates; added opt-in loudness/LRA/silence, decoded PTS cadence, faststart, and word-anchor retiming (`retime_words.py`) to `motion-film`; wired optional `creative-direction`, `sound-design`, `video-color-grade`, and `text-overlay` stages into `produce-film`; updated `web-app-design`, `write-swift`, `animate`, `loop-engineering`, and descriptions on the 10 affected media/loop skills; refreshed watchlist (`76` tracked repos). Unreal FBX scale testing and live multi-harness routing `/harden-skill` evals remain unrun.

## 2026-12-08: Google Gemini DemoLab (`google-gemini/demolab`)

[Assessment](2026-12-08-google-gemini-demolab.md) and [watchlist](upstream-watchlist.json). Inspected `google-gemini/demolab` (`482f4ef`, Apache-2.0): `deep-research` (`6a5e364`), `gemini-frontend-design` (`cd0c1f8`), `nano-banana-parallax` (`482f4ef`, scripts `layer_pipeline.mjs` and `qa_capture.mjs`), and multi-harness plugin manifests. Adopted pure-stdlib WCAG pixel-contrast & RGBA alpha-bounds auditor (`web-app-design/scripts/check_pixel_contrast.py` + 6 tests), `web-app-design/references/layered-parallax.md`, opening-format / 3-step type / non-button control / second-order slop refinements (`web-app-design`, `deslop-ui`), and copyright-safe Style Anchor moodboard intake (`creative-direction`). Retained `deep-research`; recorded gaps for vendor `@google/genai` Nano Banana 3 asset generation and multi-harness plugin manifests preserving `codex_only` isolation; refreshed watchlist (`71` repos). PR #7 adds `parallax-story` with licensed RGBA preparation and Playwright capture tooling,
plus focused guidance in `ui-motion`, `motion-film`, `animate`, and `system-anatomy`.
Behavioral A/B evals via `/harden-skill` remain unrun.

## 2026-12-06: Design skills tier list (8 repositories)

[Assessment](2026-12-06-design-skills-tier-list.md) and [watchlist](upstream-watchlist.json). Vetted all 8 repositories in a public design-skills tier list at live pinned HEADs (`pbakaus/impeccable` `2c8eadfe116f`, `Leonxlnx/taste-skill` `952435f63ace`, `nextlevelbuilder/ui-ux-pro-max-skill` `9b553f6f9ae6`, `anthropics/skills` `c82f95bc9d46` / `frontend-design` `41bbe19d`, `emilkowalski/skills` `f2a50de0df80`, `google-labs-code/stitch-skills` `7a82e1be1659`, `ibelick/ui-skills` `c15ee7ffda94` -> `ibelick/skills` `aa3806d98178`, `Dammyjay93/interface-design` `2f9be3206855`). Adopted cold-cache/Slow 4G, post-interaction layout-shift, LayoutShift API blind-spot, and selector-only report rules from Emil Kowalski's new `fix-layout-shift` skill into `fit-surface/references/measuring.md`, recorded a throttled CLS video-diff runner gap, and refreshed watchlist pins (70 tracked repos). Behavioral A/B evals via `/harden-skill` remain unrun.

## 2026-12-06: ibelick/skills (Julien Thibeaut)

[Assessment](2026-12-06-ibelick-skills.md) and [specialist watchlist](upstream-watchlist-specialists.json). Inspected all 14 skills and bundled scripts in `ibelick/skills` (`aa3806d98178`, MIT) and confirmed `ibelick/ui-skills` (`c15ee7ffda94`, MIT) moved its skills there while retaining the web registry, CLI, and MCP endpoint. Added `--check-cut-blinks` (`signalstats` 1-2 frame transient blink detection plus planted-defect tests) and scroll-capture rules to `motion-film`; refined `web-app-design` (3-proof URL `DESIGN.md` extraction, export category verification, reference-study guards, public metadata/share-card checks, and pan/zoom canvas contracts), `design-system-craft`, `deslop-ui` (runtime-path trace and pre-report falsification), `ui-motion` (blur ceiling, Scroll/View Timelines, View Transitions limits), `blender-scene` (3D emissive UI-screen tone mapping and pitch math), and `security-audit` (private localhost UI server, pre-truncation redaction, and review-hash gates). Recorded 4 runnable tooling gaps (`extract-taste` CDP extractor/canvas, multi-harness `session-reels`, `device-frames`/`photographing-software`, and spatial pan/zoom canvas runtime) and archived older Oct 29 to Nov 4 `developers.md` rows to `developers-through-2026-11-04.md`. Behavioral A/B evals via `/harden-skill` remain unrun.

## 2026-12-02: Vercel UI SDK, shadcn skills, and @shadcn/lint

[Assessment](2026-12-02-vercel-ui-sdk-and-shadcn.md) and [watchlist](upstream-watchlist.json). Added `vercel-labs/ui` (`aba5a0ef85cc` / subpath `e60608700278`, Apache-2.0), `shadcn-ui/ui` (`c1ead5c92572` / subpath `4233ed1caded`, MIT), and `shadcn-ui/lint` (`529de36e1852`, MIT) to the Tier 1-2 watchlist. Refined `deslop-ui` (added `S12` hand-rolled widget role and `S13` custom chat scroll-follow tells plus planted tests), `audit-ai-code` (`T2` reinvented UI primitives), `break-ui` (nested interaction stress and revert-to-prove check), `agent-readiness` (incremental domain `decisions.md` ledgers and `scripts/check_package_docs.py` for bundled `llms.txt` / `skills/` routing), `bounded-generative-ui` (`references/agent-actions.md`), `design-system-craft` (showcase coverage and Tailwind lint links), `ui-motion`, and `web-app-design`. Kept vendor `ui-sdk` and `shadcn` outside the owned catalog, deferred `prove-widget` for a two-stack product pilot, and left behavioral A/B evals via `/harden-skill` unrun.

## 2026-11-27: Upstream gaps campaign (Rounds 1-3)

[Implementation report](2026-11-27-upstream-gaps-implementation.md) and [watchlist](upstream-watchlist.json). Implemented Priority 3 refinements (Round 1, `97f76ab`), 8 Priority 1 core engineering skills (Round 2, `d1d545c`), and 9 Priority 2 specialist and workflow skills (Round 3), bringing the catalog to 104 skills across `docs/catalog.md`, `docs/workflows.md`, and `packs.json`. Refreshed reviewed pins across 12 inspected watchlist repositories (`google/skills`, `mattpocock/skills`, `cursor/plugins`, `emilkowalski/skills`, `obra/superpowers`, `vercel-labs/skills`, `addyosmani/agent-skills`, `marekkirejczyk/skills`, `trailofbits/skills`, `warpdotdev/common-skills`, `ibelick/ui-skills`, and `jakubkrehel/skills`), preserving strict `ideas-only` clean-room boundaries on `trailofbits/skills` (CC-BY-SA-4.0). Behavioral A/B evaluations via `/harden-skill` remain unrun.

## 2026-11-27: Historical upstream watchlist, drift baseline, and gap analysis

[Report](2026-11-27-upstream-watchlist-and-gaps.md) and [watchlist](upstream-watchlist.json). Indexed 63 inspiration repositories across 3 tiers (plus 68 ignored tooling repos), added `check_upstream_watchlist.py` and tests, ran a live Tier 1/2/3 baseline check, and mapped missing toolbox skills including `migrate-to-rust`, `reframe`, `tdd`, and `diagnosing-bugs`.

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

## Earlier reviews

[Earlier entries (through 2026-11-09)](sources-archive-2026-10.md).
