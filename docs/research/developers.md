# Author registry

Record reviewed maintainers, adopted ideas, and recheck triggers. Update the relevant entry
when new evidence changes its disposition.

## kaomei/explainer-video (Code Film, Foley, and Timeline Audio), December 12, 2026

[Assessment](2026-12-12-kaomei-explainer-video.md). Original wording, Python stdlib helpers, and Node/Canvas stage, layout QA, and export scripts only; zero upstream prose, code, or media bundled.

| Author or maintainer | Drawn on and rights boundary | Recheck trigger |
| --- | --- | --- |
| [`kaomei/explainer-video`](https://github.com/kaomei/explainer-video) | MIT pin `dde4483be8b1` (2026-12-06); clean-room synthesis in `code-film`, `motion-film` (`mix_timeline_audio.py`), `sound-design` (`synth_foley.py`), `creative-direction`, `interactive-3d`, `text-overlay`, `system-anatomy`, and `produce-film`; Chrome-first discovery, single-pass `loudnorm`, fabricated ingest taglines and missing BGM keys, native plugin manifests, and `ui://` MCP Apps rejected | New commits past `dde4483be8b1` or FFmpeg/Chromium headless capture contract changes |

## Motion, Design, Audio, and 3D Suite, December 9, 2026

[Assessment](2026-12-09-motion-design-3d-suite.md). Original wording, Playwright verifier, and Python stdlib helpers only; zero external prose or code bundled.

| Author or maintainer | Drawn on and rights boundary | Recheck trigger |
| --- | --- | --- |
| Meng To (`MengTo/Skills`, `threeui.com`, `youtu.be/aSYzO2FGMpU`) | MIT pin `6f5ed48224e2` (Dec 8, 2026); SwiftUI/WKWebView bridge reference, idle-frame invariant (`interactive-3d`), word-anchor retiming (`retime_words.py`), decoded cadence/faststart (`probe_export.py`), 3-state progress captures (`web-app-design`); external demo media/fonts/GSAP excluded | New commits past `6f5ed48224e2` or Three.js WebGPU/WebKit shifts |
| `achimala/dream-loop` | MIT pin `9bddb901f7d0` (Sep 9, 2026); locked-capture target convergence, blind dual judge & plateau loop (`match-visual-target`); `preview-server.py` and `fal-batch.mjs` rejected | Commits past `9bddb901f7d0` |
| `EL4CTEO/blender-skills` & `rust-blender-mcp` | MIT pin `6a3a46fe136f` (`v1.4.3`, Dec 7, 2026) and Apache-2.0 `a54655ba1d94` (`v0.5.5`, evaluated only); Blender 5.x AST rules, material/skin/UV gates, look-dev reference, export guards (`blender-scene`) | Commits past `6a3a46fe136f` or Blender 5.3+ release changes |
| `Leonxlnx/earshot` & `deeplethe/solid-glass` | MIT pins `7a7f7c5c70d4` (`v1.0.0`, Nov 20, 2026) and `6e8903e494a1` (Oct 16, 2026); `sound-design` (`audit_audio.py`, PyPI collision warning), opt-in film audio bounds (`check_motion.py`), smoky HUD glass legibility (`resource-index.md`) | Commits past `7a7f7c5c70d4` or `6e8903e494a1` |

## Google Gemini DemoLab (`google-gemini/demolab`), December 8, 2026

[Assessment](2026-12-08-google-gemini-demolab.md). Original wording and Python stdlib tooling in `web-app-design`. The standalone
`parallax-story` bundle carries Apache-2.0 notices for its adapted prompt reference and Node scripts.

| Author or maintainer | Drawn on and rights boundary | Recheck trigger |
| --- | --- | --- |
| Google Gemini (`google-gemini/demolab`) | Apache-2.0 pin `482f4ef` (2026-12-08); `check_pixel_contrast.py` + `layered-parallax.md` + opening-format / 3-step type / non-button selection / CSS Color 4 canvas probing / second-order slop (`web-app-design`, `deslop-ui`), copyright-safe Style Anchor intake (`creative-direction`), retained `deep-research` (`6a5e364`); gaps recorded for vendor Nano Banana 3 API generator and multi-harness plugin manifests | Commits past `482f4ef` or native plugin-manifest schema alignment for multi-pack `codex_only` isolation |

## Design skills tier list (8 repositories), December 6, 2026

[Assessment](2026-12-06-design-skills-tier-list.md). Original wording only; no upstream text or code copied.

| Author or maintainer | Drawn on and rights boundary | Recheck trigger |
| --- | --- | --- |
| Emil Kowalski (`emilkowalski/skills`) | MIT pin `f2a50de0df80` (2026-12-02); `fix-layout-shift` cold-cache/Slow 4G, post-interaction shifts, LayoutShift API blind spots, fix-cause-not-symptom, and selector-only reports adopted in `fit-surface/references/measuring.md`; throttled CLS video-diff runner recorded as gap | New commits past `f2a50de0df80` or decision to build CLS video-diff runner |
| Paul Bakaus (`pbakaus/impeccable`), Leon (`Leonxlnx/taste-skill`), `nextlevelbuilder/ui-ux-pro-max-skill`, Anthropic (`anthropics/skills`), Google Labs (`google-labs-code/stitch-skills`), and Dammyjay93 (`Dammyjay93/interface-design`) | Pinned live HEADs (`2c8eadfe116f` Apache-2.0, `952435f63ace` MIT, `9b553f6f9ae6` MIT, `c82f95bc9d46`/`41bbe19d` Apache-2.0, `7a82e1be1659` Apache-2.0, `2f9be3206855` MIT); comparative tier-list audit and watchlist refresh | Watchlist drift or Stitch MCP adoption |

## ibelick/skills (Julien Thibeaut), December 6, 2026

[Assessment](2026-12-06-ibelick-skills.md). Original wording and Python stdlib implementations only; no upstream text or code copied.

| Author or maintainer | Drawn on and rights boundary | Recheck trigger |
| --- | --- | --- |
| Julien Thibeaut (`ibelick/skills` & `ibelick/ui-skills`) | MIT pins `aa3806d98178` (`ibelick/skills`, 2026-12-04) and `c15ee7ffda94` (`ibelick/ui-skills`, 2026-12-05; skills moved to `ibelick/skills`); `check_motion.py --check-cut-blinks` and scroll-capture guards (`filming-software`), 3-proof URL `DESIGN.md` & reference-study rules (`create-design-md`, `extract-taste`), public metadata checks (`fixing-metadata`), non-invasive pan/zoom showcase contracts (`create-canvas`, `component-canvas`), runtime-path falsification (`improve-ui`), View Transitions/blur/scroll-timeline bounds (`fixing-motion-performance`), 3D UI-screen emissive/neutral-tonemap rules (`photographing-software`), and private localhost server / pre-truncation redaction / review-hash gates (`session-reels`); 4 runnable tooling gaps recorded | New commits past `aa3806d98178`, `@google/design.md` 1.0, or owner decision on recorded gaps |

## Vercel UI SDK and shadcn, December 2, 2026

[Assessment](2026-12-02-vercel-ui-sdk-and-shadcn.md). Original wording and Python/shell implementations only; no upstream text or code copied.

| Author or maintainer | Drawn on and rights boundary | Recheck trigger |
| --- | --- | --- |
| Vercel Labs UI SDK (`vercel-labs/ui`) | Apache-2.0 repo pin `aba5a0ef85cc`, skill subpath `e60608700278` (2026-12-02); WAI-ARIA `checkPattern`, revert-to-prove fixture discipline, bundled package `llms.txt`/`skills/` routing, per-domain `decisions.md` review ledgers, agent action safety boundaries (`data-agent-confirm`), `data-starting-style`/`data-ending-style` mount-until-exit semantics, and style-layer isolation (`@layer ui-sdk`) | Watchlist subpath drift, stable WebMCP rollout, or `0.1.0-beta.x` graduation to `1.0` |
| shadcn/ui (`shadcn-ui/ui`) & `@shadcn/lint` (`shadcn-ui/lint`) | MIT skill subpath `4233ed1caded` (`c1ead5c92572`) and MIT lint pin `529de36e1852` (2026-12-02); vendor `Trace`/`CodeBlock`/`MessageScroller` (`base`, `radix`, `aria`), `showcase-coverage.mjs`, and agent-first Tailwind token/primitive lint contract guidance | Vendor skill refresh, `@shadcn/lint` 1.0 release, or new `shadcn` CLI preset/registry schema changes |

[November 26 agent-skills ecosystem survey](2026-11-26-november-ecosystem-survey.md#source-registry):
`vercel-labs/skills` (`57217cf86ba3`, MIT), `obra/superpowers` (`22f0b463e7a5`, MIT),
`mattpocock/skills` (`6f7f7831a625`, MIT), `trailofbits/skills` (`149d7b21f406`, CC-BY-SA-4.0,
ideas only with zero text copied), `mvanhorn/last30days-skill` (`ed7ec6752b76`, MIT),
`cathrynlavery/diagram-design` (`1164be7d2751`, MIT), `agentskills/agentskills`
(`83021e2be457`, Apache-2.0/CC-BY-4.0), `addyosmani/agent-skills` (`e997ac5b9a74`, MIT),
`anthropics/skills` (`e4bb5d960d87`), `affaan-m/ECC` (`4adeee6732a1`, MIT),
`garrytan/gstack` (`be64b102975a`, MIT), `coreyhaines31/marketingskills` (`2bf95edb4ebd`,
MIT), and `morluto/rea` (`548fc2c811ee`, MIT). Original code and prose only.

## Agent-ready catalogs and harnesses loop, November 25, 2026

[Assessment](2026-11-25-agent-ready-catalogs-loop.md). Original wording and Python stdlib implementations only; no upstream text or code copied.

| Author or maintainer | Drawn on and rights boundary | Recheck trigger |
| --- | --- | --- |
| Agent Skills / AAIF (`agentskills/agentskills`) | Apache-2.0 pin `83021e2be457a9b6679148719c1f6074f0ad975e` (2026-11-04); field type rules, blank description rejection, Unicode/NFKC generic name rules | Spec updates under AAIF |
| `google/skill-reach` & `wduqu001/skill-creator-evals` | Apache-2.0 pins `6568a121` (2026-11-20) and `5c87938d` (2026-10-05); probe `error`/`inconclusive` states, rival attribution, lexical overlap ranking | Trigger evaluation or routing runner changes |
| `agent-sh/agnix`, `agent-ecosystem/skill-validator`, `himself65/skill-lint` | `8c680ad4` (MIT/Apache-2.0), `899dba96` (MIT), `eacd56e4` (MIT); expanded text hygiene suffixes, CommonMark fenced link extraction, absolute link checks | Skill linter or bundle hygiene changes |
| GitHub `cli/cli`, Vercel `skills`, `numman-ali/openskills` | `b546819f` (MIT), `57217cf8` (MIT), `57d933a4` (Apache-2.0); symlink safety, physical mirror parent resolution, executable-bit tree parity, lockfile hash semantics | Installer or public sync updates |
| `jyablonski/agentslint` & `YawLabs/ctxlint` | MIT pins `ae268a4c` (2026-07-29) and `59bca943` (2026-11-23); static Make/package command validation (`context_commands.py`); staleness/contradiction queued | Context-inventory command checks |
| `nanzhi84/dead-code-cleanup`, `Yevanchen/reclaim-code-entropy`, `gitleaks` | MIT pins `96adafb9`, `9e6482e4`, `5f6ec56c`; refuter red-line list + callee rescan; distinct `--exit-code 2` scan signal | `delete-first` or `local-ci.py` changes |
| Context & harness researchers (`arXiv:2606.15828v5`, `2607.27250v1`, `2610.30571`, `2605.10039`, `2608.13867v1`, `2610.14224v1`, `2611.30932v1`, `2605.11418v1`) | arXiv non-exclusive / CC BY 4.0; configuration smells, ablation limits, stale-rule override, session decay, shared artifact concurrency, Harness2 license, skill & indirect rule smuggling threats | Harness limit docs or paper revisions |
| `emiquelito/agent-delivery-gates` (`9927851e`), `Codagent-AI/agent-validator` (`24e6f3e8`), `pavangupta352/stalegreen` (`9e4cbca4`), `Bentrex95/agent-guard-hook` (`5a8e1c6f`) | Apache-2.0 / MIT / MIT / MIT; diff test-weakening signals + base replay, temp-index tree identity (`commit-tree`), unreadable-input unmeasured gate | `audit-ai-code` or `loop-engineering` gate changes |
| `alexei-led/architect` (`9fdf57fe`) & `GeneralR3d/skills-eval-sdk` (`87ad5c5e`) | MIT / Apache-2.0; strict report-comparability contract (`score.py compare`), per-assertion discrimination classes (`evaluation.md`) | `codebase-metrics` or `harden-skill` eval changes |
| `NVIDIA/SkillSpector` (`96d91984`), `openai/codex` (`3d86e43b`), `gitleaks/gitleaks` (`83d9cd68`) | Apache-2.0 / Apache-2.0 / MIT; Unicode Tags + rule-file smuggling, `agents_md.rs` (`project_doc_max_bytes=0`) & full `openai.yaml` metadata validation, `--ignore-gitleaks-allow` + isolated config | Hygiene, Codex context/policy, or `local-ci.py` changes |
| `YawLabs/ctxlint` (`59bca943` deep-inspected R2), `mjenkinsx9/skill-testing` (`84a1f9a5`), `89jobrien/agentlint` (`385c0c24`), `dzhng/skills` (`c363ed38`) | MIT / MIT / Cargo MIT OR Apache-2.0 / MIT; scoped superset contradictions adopted; staleness/masked status deferred; hook/executable/decision gaps retained | Context rules, hooks, or eval skills |
| `Trapa-Eureka/AgentSkill-scan` (`ca581e1f`), SafeDep (`miasma` Nov 9 advisory), Anthropic (`GHSA-5xjx-9qx6-jcrv`) | MIT pin `ca581e1f` (2026-11-18) + vendor/security advisories (2026-11-09 / 2026-10-26); committed MCP launcher/credential checklist, `.gemini/settings.json` & `.vscode/tasks.json` control surfaces, descriptor-held mutations | Security audit, repo controls, or containment changes |
| Claude Code (`context-window`, `sub-agents`), Git (`a0189536`), MCP (`GHSA-w766-5x43-whvw`) | Vendor docs (verified 2026-11-25) + GPL-2.0-only `gitattributes` ref + maintainer advisory (`ef9808f7`, MIT/Apache-2.0); compaction retention rules & `.claude/agents/**/*.md` control surface, `^{tree}` archive without `export-subst` interpolation | Harness limits, `repo_controls.py`, or `sync_public.py` changes |

## Marek Kirejczyk and peer engineering skill repos, November 25, 2026

[Assessment](2026-11-25-marek-and-peer-skills.md). Original wording and Python stdlib implementations only; no upstream text or code copied.

| Author or maintainer | Drawn on and rights boundary | Recheck trigger |
| --- | --- | --- |
| Marek Kirejczyk (`marekkirejczyk/skills`) | MIT pin `0d977fe33af334385d781767db0b1b5757ec3446` (2026-11-09); test push-down ladder, contract fakes, Run/File/Test budgets and 3x rerun median aggregation (`timing_budget.py`), semantic-equivalence dedup + high-stakes gate, vocabulary/dictionary sync + contract freeze, PR description-vs-diff mismatch check | Test-strategy or PR-walkthrough requests, or upstream deck/video changes |
| Sentry (`getsentry/skills`) | Apache-2.0 pin `a582c51ee29d0f35e6ac321340796f77d43da733` (2026-11-14); two-sided secret serialization leaks, GitHub Actions exploitation checks, enforced-vs-monitored controls, `SECURITY_MODEL.md` vs. `SECURITY.md` separation | New security audit lanes or recurring `SECURITY_MODEL.md` CLI demand |
| `amElnagdy/guard-skills` | MIT pin `95a54f2e366aafa0c2fd5fb7ee7e9c18e6779bee` (2026-11-24); MC/DC pairs, match-anything and DTO-mock bans, sacred incident regressions, simplicity floor, stubbed production returns, failure-path doc samples | Changes to code/test/docs guard rules |
| Eoghan Henn and contributors (`one-skill-to-rule-them-all`) | CC-BY-4.0 pin `49d3c488af6311963e18e1a4fd9c309ff3c61b80` (2026-11-25); ideas only (second-violation deterministic escalation, sibling check, conflict/script hygiene checks); no text or code copied | Meta-skill or bundle-hygiene changes |
| Michael Shimeles (`rstack`) | Pin `8ad39442fd64cf2b407249024c5310dda90f6283` (2026-11-24), no root license; port listener PID/command check and pre-fix failure capture ideas only (`before-and-after` PolyForm Shield and `greploop` rejected) | Shared-host server capture issues |
| Matt Pocock (`mattpocock/skills`) | MIT commit `37209058e45b7c60b36218b7392df0ebcceb247a` (2026-11-19); plain YAML indicator scalar validation in `skill_frontmatter.py` | Frontmatter spec or installer parser updates |
| `agent-sh/agnix` & `Berserk-hub150/skillhawk` | MIT OR Apache-2.0 `8c680ad4` (2026-11-24) and MIT `dc178666` (2026-11-25), Round 0 README-checked (`agnix` `portable.rs` inspected Round 1); LSP integration deferred | Harness linting or static scanner updates |
| Trystan (`Trystan-SA/product-engineer-skills`) | MIT pin `5e0534c97f29b82a5e2077000eb1cb8732f03296` (2026-11-22); recorded as gaps for product A/B SRM/CI readout and Playwright UX click-budget auditing | Request for product experimentation or UX click-budget skills |
| CodeRabbit (`coderabbitai/skills`) & Addy Osmani (`addyosmani/agent-skills`) | MIT `4baf5ada` (2026-11-23) and MIT `e997ac5b` (2026-11-24); retained existing catalog owners | Antigravity wrapper or eval runner changes |

## Earlier source registries

[November 25 five anti-slop UI skills](2026-11-25-dionis-five-anti-slop-skills.md#source-registry).

[November 25 UI and motion libraries](2026-11-25-neropursue-ui-libraries.md#sources-and-capability-comparison):
Nero (`@neropursue`), `Jakubantalik/transitions.dev` (`ec4d48f5aa`, custom Transitions.dev
license for recipes/skills + MIT tooling), `flohoeller/affectui` (`f5cced0134`, MIT free tier),
`BoardUI/boardui` (`c87984b6bb`, MIT free tier), `starc007/ui-components` (`1d7fd24337`, MIT)
and `starc007/beui-native` (`ab3e58aa75`, MIT), `cabralorenzo/bencho` (`84dfcee170`, MIT code),
`vellum-ai/originkit` (`d27526a2e2`, MIT MCP), plus commercial `horizonx.so`. Original
synthesis only; no upstream recipes, token tables, components, or prose copied.

[November 25 animation, video, and design stack](2026-11-25-flxrnc-animation-stack.md#sources-and-capability-comparison):
Florence (`@flxrnc`), `JDhruv14/line-art-animation` (`c43d698913`, MIT), `finktheartist/sakuga-vfx`
(`c3dabb1739`, MIT), `rough-stuff/rough` (`56a2762171`, MIT), `Forward-Future/scarlet`
(`fcb077e0ee`, MIT), `xinntao/Real-ESRGAN` (`a4abfb2979`, BSD-3-Clause),
`ahujasid/mcp-for-blender` (`a5a8acf2c6`, MIT), `MengTo/Skills` (`a5b1d3d28b`, MIT),
`pbakaus/impeccable` (`2fc5e1459e`, Apache-2.0), `Nutlope/hallmark` (`04977e15f3`, MIT),
`heygen-com/hyperframes` (`c143250d6d`, Apache-2.0), `remotion-dev/remotion` (`c1de64d7e2`),
`mrdoob/three.js` (`47b80abe3e`, MIT), `FFmpeg/FFmpeg` (`17de9f8597`), plus unchanged pins for
`motion-canvas/motion-canvas` (`7b91435c30`) and `browser-use/video-use` (`43cfc56683`). Original
implementations and synthesis only; no upstream text, prompts, or code copied.

[November 23 Stageshow and Limora source registry](2026-11-23-stageshow-limora.md#source-registry).

[November 20 hardening and data onboarding](2026-11-20-hardening-and-data-onboarding.md#data-onboarding-research).

[November 14 Google Agent Skills](2026-11-14-google-agent-skills.md#source-registry).

[November 14 motion and campaigns](2026-11-14-eigen-motion-library.md#source-registry)
and [November 13 AI for UI](2026-11-13-emil-skill-corrections.md#source-registry).

[Learn Taste source registry](2026-11-12-learn-taste.md#source-registry).

[November 8–11 source registry](2026-11-08-to-11-developers.md).

[November 8 Pstack and state machines](2026-11-08-state-machine-developers.md).

[November 7](2026-11-07-scenario-developers.md).
[November 6 video and web](2026-11-06-source-registry.md).
[November 5](2026-11-05-developers.md).

## Earlier reviews

[Reviews from October 29 to November 4, 2026](developers-through-2026-11-04.md) and [reviews through October 30, 2026](developers-through-2026-10-30.md).
