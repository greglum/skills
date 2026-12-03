# Source index

Dated sections, newest first. Each links its round report.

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

## Earlier reviews

[Earlier entries (through 2026-11-09)](sources-archive-2026-10.md).
