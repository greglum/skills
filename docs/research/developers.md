# Author registry

Record reviewed maintainers, adopted ideas, and recheck triggers. Update the relevant entry
when new evidence changes its disposition.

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

[November 20 racing data science](2026-11-20-racing-data-science.md#sources).

[November 14 Google Agent Skills](2026-11-14-google-agent-skills.md#source-registry).

[November 14 motion and campaigns](2026-11-14-eigen-motion-library.md#source-registry)
and [November 13 AI for UI](2026-11-13-emil-skill-corrections.md#source-registry).

[Learn Taste source registry](2026-11-12-learn-taste.md#source-registry).

[November 8–11 source registry](2026-11-08-to-11-developers.md).

[November 8 Pstack and state machines](2026-11-08-state-machine-developers.md).

[November 7](2026-11-07-scenario-developers.md).
[November 6 video and web](2026-11-06-source-registry.md).
[November 5](2026-11-05-developers.md).

## Native motion and Swift gap implementation, November 4, 2026

[Implementation and cleanup](2026-11-04-skill-gaps-cleanup.md). Original procedures;
no upstream code, prompts or version tables copied.

| Author or maintainer | Drawn on and rights boundary | Recheck trigger |
| --- | --- | --- |
| Swift project contributors | Official concurrency/task-group/testing source; living references, no copied implementation | Toolchain, isolation, SDK or runner changes |
| Meta / React Native contributors | Native driver and accessibility event contracts; official living docs | Native driver or supported platform changes |
| Expo contributors | SDK-specific setup constraints; official living docs | SDK, architecture or native build changes |
| Software Mansion contributors | Reanimated compatibility, shared values, worklet scope and reduced motion; official living docs | Installed runtime or architecture changes |

## Harness2, November 3, 2026

[Assessment](2026-11-03-harness2.md). Original implementation and paraphrase; no upstream prompts copied.

| Author or maintainer | Drawn on and rights boundary | Recheck trigger |
| --- | --- | --- |
| Google Research / Harness2 contributors | Apache-2.0 core at 6868817518876de8fd170c6a8354daca273b6191; candidate contrasts, budget and library mechanisms; benchmark assets retain own terms | Selection, budget, executor or library changes |
| Ruiyao Xu and coauthors | Harness2 paper methods and limitations, CC-BY-4.0; no local effectiveness inference | Replication or conflicting project trial |
| Wenxuan Ding and coauthors | Independent Harness-Delta Attribution, CC-BY-4.0; compute and overfitting attribution, not a Harness2 replication | New attribution evidence |
| Anthropic engineering | Living evaluation guidance; rights unestablished, original synthesis only | Evaluation method changes |
| OpenAI Codex documentation | Supported user-selected full-access mode; living documentation, rights unestablished | CLI or managed permission changes |


## X source-recovery correction, October 29, 2026

[Correction record](2026-10-29-x-source-recovery.md). Original helper and fixtures; no copied
source bodies or implementation.

| Author or maintainer | Drawn on and rights boundary | Recheck trigger |
| --- | --- | --- |
| X Corp. | Official public embed and Article documentation; living-page rights unestablished, original procedure/code | Endpoint, completeness or audience changes |
| FxEmbed contributors | Documented optional secondary public extraction, verified post/Article envelopes; separate from first-party X evidence; no upstream code copied | Schema or provenance change |
| Bessi S, RoundtableSpace, Hi3D and Tobia Donadon | Public source URLs used as retrieval regressions; content/media rights unknown, no bundled bodies or new topic endorsements | Changed identity, body or audience |

## Emil Kowalski, November 4, 2026

[Assessment](2026-11-04-emil-skills-refresh.md). All ideas restated; no recipe or media copied.

| Author or maintainer | Drawn on and rights boundary | Recheck trigger |
| --- | --- | --- |
| Emil Kowalski | MIT pin c8a79627; group relationships and removal hazards | Source, product motion policy or lifecycle changes |
| Motion maintainers | Official presence-mode mechanisms; current docs and exact Context7 retrieval distinguished | Installed runtime or geometry changes |
| MDN contributors | Completion-event cancellation conditions; original synthesis | Driver or lifecycle changes |
| W3C WAI contributors | Disabling nonessential interaction movement; no fade mandate | Product accessibility contract changes |
| Aurora Harley / Nielsen Norman Group | Usability observations about purpose and repetition; no skill-effectiveness inference | Contrary target-user evidence |


## Validated implementation, November4,2026

[Implementation and source boundaries](2026-11-04-validated-implementation.md) revalidates the Greenfield registry. Original code/procedures only; bundle notes retain primary pins, rights and recheck triggers. No upstream implementation adopted.

## Greenfield catalog review, November 4, 2026

[Assessment](2026-11-04-greenfield-catalog.md) and [reviewed author registry](2026-11-04-greenfield-developers.md) cover all 51 skills and bounded comparisons across 41 pinned repositories. Original designs and source comparisons only; no upstream material adopted or installed. Recheck before any selected pilot or migration.

## HyperFrames refresh, November 4, 2026

[Assessment](2026-11-04-hyperframes-refresh.md). Original procedural refinements only.

| Author or maintainer | Drawn on and rights boundary | Recheck trigger |
| --- | --- | --- |
| HeyGen / HyperFrames maintainers | Apache-2.0 source at 73e65e2c7826ba1e33382f1f09d66f4e115e3aaa; reverse/matching and bounded measure/media paths; no copied code or media | CLI, billing, provider, timing or license change |
| FFmpeg contributors | Official ffprobe documentation and scene detector implementation; timing and heuristic limits, no copied code | Decoder or timestamp mapping change |
| Holly Xiao / HeyGen | July 2026 update, media-library section; same vendor evidence chain, living-page rights unknown | Catalog or service terms change |

## Scenario media and Blender review, November 2, 2026

[Assessment](2026-11-02-scenario-skills.md) records the immutable pin, capability matrix,
link coverage, local departures and unrun checks. No upstream text, code or media copied.

| Author or maintainer | Drawn on and rights boundary | Recheck trigger |
| --- | --- | --- |
| Scenario Inc. / scenario-labs | MIT snapshot `7f4b801c7248d51b093ec365aceb114bd06139e6`; reference contributions, draft identity and GLB inventory; hosted services and model/media rights separate | Relevant bundle, schema, pricing or wrapper deadline changes |
| Naina Raisinghani / Google DeepMind | August 26, 2025 composition/style examples; living-page rights not assessed, original synthesis | Input controls, contrary evaluation or reference-fidelity failure |
| BytePlus ModelArk documentation maintainers | Draft identity and creation-time expiry in current primary docs; no copied payload or API invocation, page rights unassessed | Selected provider, draft deadline or billing changes |
| Khronos glTF and validator maintainers | GLB container, required extensions, external resources and validation boundaries; original local implementation, page rights unassessed | Container format, target loader or inventory contract changes |

## Earlier reviews

[Reviews through October 30, 2026](developers-through-2026-10-30.md).
