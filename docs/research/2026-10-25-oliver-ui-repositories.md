# Oliver Prompts: twelve UI entries, eleven destinations

Observed October 25, 2026, Pacific/Honolulu, October 26 UTC. Focused local harvest from
[the supplied post](https://x.com/oliviscusai/status/2114309145939640810?s=46).
Base `main` at `a0c71527b340e548661c7c7200f8f1754d346f32`, initially clean.
Branch `research/oliver-ui-20261025`, isolated worktree; the current session owns integration
there. Other worktrees and the canonical checkout are untouched. Initial scope was local
harvest; the user authorized review, refinement and PR merge on October 26. Installation
and upstream runtime trials remain outside scope. No catalog-wide lanes ran.

The list is useful discovery, with two qualifications. Entry 6, “React Bits”, actually links
to Emil Kowalski's skills, the same destination as entry 7. The post therefore supplies
eleven distinct repositories. Scroll World supplies a generated-video scroll experience,
rather than an inspected runtime 3D world. Two small procedural refinements were applied.
The larger functional gaps below remain open; these edits do not establish feature parity.

## Method, coverage and rights

The web reader failed with a cache miss. The in-app browser recovered the full post,
from its opening through “What would you add?”, all twelve numbered links and its displayed
date, October 25, 2026, 12:52 AM. Display timezone unknown. Author: Oliver Prompts,
`oliviscusAI`; profile advertises collaborations. Post rights are unknown.
Its attached image, replies and recommendations were not inspected for evidence.

Every substantive seed destination was inspected at the pins below through the GitHub
connector. Trees and selected README sections identified capabilities; selected code reads
checked mechanisms. This is neither a full review of each repository nor a runtime trial.
Newer heads are current observations, not a reconstruction of the post's publication state.

| Repository | Pinned revision | Head commit date UTC | Root license inspected |
| --- | --- | --- | --- |
| [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/1f8857914da3c723d58dab1d609dd0d55a86bf51) | 1f8857914da3 | 2026-10-26 | MIT |
| [VoltAgent/awesome-design-md](https://github.com/VoltAgent/awesome-design-md/tree/3b605329240ce735b510037cca322f1831fdd7f8) | 3b605329240c | 2026-10-14 | MIT |
| [nexu-io/open-design](https://github.com/nexu-io/open-design/tree/26d60298f8129e229a1c10aab4df7ca25b1e9ad3) | 26d60298f812 | 2026-10-26 | Apache-2.0 |
| [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill/tree/12af471f627f866411b4bd785b19646d3672784c) | 12af471f627f | 2026-10-24 | MIT |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable/tree/e38dfd464bea8cd8ce565f8661fcc43a3bb1b2c5) | e38dfd464bea | 2026-10-26 | Apache-2.0 |
| [emilkowalski/skills](https://github.com/emilkowalski/skills/tree/2d228630ba1446365f614a108cb8252f1feda202) | 2d228630ba14 | 2026-10-11 | MIT |
| [Nutlope/hallmark](https://github.com/Nutlope/hallmark/tree/7ec868225c6caa040558c321ee0fefa0e73f83a8) | 7ec868225c6c | 2026-10-22 | MIT |
| [google-labs-code/design.md](https://github.com/google-labs-code/design.md/tree/6e5da5382f41edbba9d73b2c62f33f32e9971f15) | 6e5da5382f41 | 2026-10-16 | Apache-2.0 |
| [greensock/gsap-skills](https://github.com/greensock/gsap-skills/tree/aed9cfd3277740755f6bfc1155c7aa645403b760) | aed9cfd32777 | 2026-04-21 | MIT |
| [oso95/scroll-world](https://github.com/oso95/scroll-world/tree/71cc36d3bb150248ae36a2c552f9cbf88802a79c) | 71cc36d3bb15 | 2026-07-29 | MIT |
| [DavidHDev/canvas-ui](https://github.com/DavidHDev/canvas-ui/tree/a04a99b235299ee79a123a16ccb2e6cf9da74b6b) | a04a99b23529 | 2026-10-03 | MIT + Commons Clause |

License scope matters. Canvas UI's [actual license](https://github.com/DavidHDev/canvas-ui/blob/a04a99b235299ee79a123a16ccb2e6cf9da74b6b/LICENSE.md) restricts selling, sublicensing or
redistributing the components themselves, including bundles and ports; the README's
short summary is not the full restriction. No components were copied. Root licenses do
not settle rights for brand assets, fonts, linked media, generated outputs, bundled
third-party templates or individual photographs. All procedural edits use original wording.

| Destination / post entry | Inspected content and boundary |
| --- | --- |
| UI UX Pro Max / 1 | README generation sections; search CLI header/imports, domains and persistence options. Current pin differs from the earlier ten-design review; generator internals and datasets were not re-audited |
| Awesome DESIGN.md / 2 | README concept/collection sections, tree and opening of the Linear design analysis. Collection entries are third-party reconstructions, not first-party product contracts. Remaining gallery entries deferred |
| OpenDesign / 3 | README workspace, prototype, slide, image, HyperFrames and runtime-adapter sections; complete PRIVACY.md. Recursive-tree retrieval unavailable through the connector; daemon, export and sharing implementations not reviewed |
| Taste Skill / 4 | README workflow/app-screen/media sections; inspect.mjs browser setup, width loop, measurements, reduced-motion and result sections. Theme corpus, asset search, linked study and launch film deferred |
| Impeccable / 5 | README command/detector/live overview and current Rust detector CLI imports/options. Other engine paths retain the earlier dated review's limits; no fresh 62-rule or live-engine audit |
| Emil skills / 6 and 7 | README and unchanged head identity. Earlier reviewed motion/mobile bodies are the same revision. No animated-component implementation is established by the mislabeled link |
| Hallmark / 8 | Complete README; sloplint.mjs option dispatch, renderer handoff and before/kept snapshot sections. Themes, photo manifest, eval results and full detector behavior deferred |
| Google DESIGN.md / 9 | README format/CLI/status, complete export.ts, lint.ts and diff.ts command implementations. Spec generator, parser and emitter internals not reviewed |
| GSAP Skills / 10 | README overview/examples/structure and React skill setup, scope and cleanup sections. These are procedures and examples, not a bundled animation runtime; plugin implementations deferred |
| Scroll World / 11 | Complete README; scrub-engine.js configuration, video seeking and reduced-motion still branch. Paid generation pipeline and example film not run or visually reviewed |
| Canvas UI / 12 | Complete README and license; complete html-in-canvas.ts and fallback browser test; selected ParticleScroll.tsx native/fallback branches. Other components, generated registry and demonstrations deferred |

Navigation, sponsorship, install instructions, badges and profile links were excluded from
the evidence crawl. Further links were followed only where they could change an adoption.
The body image and upstream showcase media remain unreviewed, so no appearance or
demonstrated-quality judgment follows from their text descriptions.

Authoring, curation, workflow map, indices, checker and newest Osmani report were read.
The earlier [ten-design assessment](2026-10-25-ten-design-skills.md) supplies the inherited
corpus and detector gaps; its source/runtime limits were preserved. Osmani's behavioral and
hosted-review trials remain outside this round. Resumable source and decision state lives
outside the repository.

## Claims and independent checks

| Claim or proposed lesson | Evidence, verdict and local consequence |
| --- | --- |
| These repositories improve UI quality | Their own descriptions establish intent and selected machinery. Searches for independent Taste/Hallmark comparisons found no usable controlled comparison. Better-looking output remains unverified; no quality or token-saving promise adopted |
| Twelve entries are twelve different repos | Rendered post destinations contradict this: entries 6 and 7 are identical. Record the error rather than silently treating an unlinked React Bits project as reviewed |
| Design documents provide consistent direction | Plausible mechanism, not an effectiveness measurement. Google supplies real parsing/lint/diff/export entrypoints; VoltAgent supplies analyzed reference documents. Neither automatically establishes the destination product's accepted design intent |
| Export success means a clean design document | Contradicted by Google's pinned [export command](https://github.com/google-labs-code/design.md/blob/6e5da5382f41edbba9d73b2c62f33f32e9971f15/packages/cli/src/commands/export.ts): successful emission sets exit 0 regardless of lint findings. The [lint command](https://github.com/google-labs-code/design.md/blob/6e5da5382f41edbba9d73b2c62f33f32e9971f15/packages/cli/src/commands/lint.ts) fails only on errors, while diff.ts uses aggregate error/warning changes. Adopt separate finding inspection and token review |
| HTML effects preserve interaction everywhere | Selected Canvas UI code has native and fallback paths. Independent browser-vendor documentation describes changing hit-test geometry requirements. Supported as a conditional implementation, not a universal browser guarantee. Adopt explicit capability-unavailable and interaction checks |
| Local-first means no external data | Not claimed in that absolute form by the post. OpenDesign's own privacy document describes opt-out analytics/content traces, a separately enabled safety channel and selected model-provider calls. Reject an all-local inference; no connection or tool trial |
| Scroll World is a live 3D landing-page renderer | The README and engine instead describe generated video clips, posters and scroll-driven seeking. Useful expressive capability, with paid-generation prerequisites. No provider, cost estimate or default backend adopted |

Independent research beyond the list included experimental canvas compatibility/fallback,
keyboard and zoom requirements, design-token export limitations, and comparative design-skill
evidence. Third-party design-md directories and mirrored skill descriptions were leads only.
Google's implementation is independent of the curator, but not independent evidence of
Google's comparative effectiveness.

Read [Chrome's HTML-in-Canvas updates](https://developer.chrome.com/blog/html-in-canvas-ot-changes),
hit-testing synchronization and cross-version compatibility. It explains why a captured
appearance can require separate geometry synchronization. Read WAI's
[Keyboard](https://www.w3.org/WAI/WCAG22/Understanding/keyboard.html), criterion/intent, and
[Resize Text](https://www.w3.org/WAI/WCAG22/Understanding/resize-text.html), criterion/intent.
These independent sources support access and enlargement checks, not certification of Canvas UI.
Living pages observed this round; rights not assumed, no prose copied. No destination API
integration or new CLI recipe was authored, so no library installation or version selection
was needed.

## Capability comparison and decisions

A procedural skill is not a replacement for a database, browser runner or editor.

| Candidate / outcome | Source mechanism | Local owner and delivered coverage | Disposition |
| --- | --- | --- | --- |
| A1: usable experimental effects | Canvas helper, ParticleScroll fallback and browser tests | web-app-design already checks component fit and fallback; it lacked explicit unavailable-capability and post-scroll/zoom input probes | Adopt the conditional probes |
| A2: trustworthy design-document checks | Google's distinct export/lint/diff commands | web-app-design derives and applies design records, but its export wording could imply source validity | Adopt separate lint findings, export and actual token review |
| G1: searchable style/theme corpus | Pro Max query CLI; VoltAgent analyses; Hallmark theme files | web-app-design has a reference index and synthesis procedure, not the datasets or search/generation machinery | Gap, extends prior G1 |
| G2: structured browser design inspection | Taste browser measurement/judgment; Impeccable detector; Hallmark rendered/preservation dispatch | deslop-ui ships a source-pattern scanner; fit-surface/web-app-design describe browser checks. No bundled equivalent browser finding engine | Gap, extends prior G2 |
| G3: collaborative design workspace | OpenDesign documents project studio, preview, agent adapters, media and exports | prototype and web-app-design guide artifacts; no equivalent workspace. Source implementation remains unverified in this round | Gap, documented capability only |
| G4: design-format interoperability | Google's command implementations dispatch to parsers and emitters | web-app-design has no Google-format linter, diff or exporter. Procedures do not supply one | Gap |
| G5: expressive playback/effect library | Scroll World's video seek engine; Canvas UI component wrappers and capture helper | animate/ui-motion guide integration and lifecycle; no equivalent clip-chain player or shader component library | Gap |
| T1: motion craft | Emil procedural collection at unchanged pin | animate, ui-motion, review-animations and fit-surface own purpose, interruption, mobile input and reduced motion | Retain after owner refinement pass; no additional rule justified |
| T2: product-specific direction | Taste and Hallmark workflow advice | web-app-design already ties direction to real content, preserves tokens and verifies the primary journey | Retain that method; their tooling remains G1/G2 |
| T3: scoped animation lifecycle | GSAP React guidance | animate and ui-motion already require the existing runtime and lifecycle cleanup | Retain lifecycle rule without forcing GSAP or copying API examples |
| R1: blanket installs/style bans | External install lists and categorical aesthetic defaults | Project primitives, tokens and task authority govern local design | Reject automatic installs and universal style bans |
| R2: “React Bits” capability attribution | Mislabeled entry 6 | Same repository as entry 7; no separate component source reviewed | Reject attribution; actual React Bits review deferred |
| R3: provider/runtime defaults and fixed benefits | GSAP recommendation default; Scroll World paid-backend defaults; author cost/time estimates | Existing runtime and provider authority remain with user/project; no matched trial | Reject defaults and transferable numerical promises |

Totals: 2 adoptions, 5 functional gaps, 3 retains, 3 rejects. Rows are decision units,
not repository counts; one source can support a refinement while retaining a larger gap.

### Applied changes and next actions

Both edits are in `web-app-design/references/design-synthesis.md`. A1 extends component
adoption checks; A2 replaces the misleading export implication in design-record derivation.
Existing routing reaches both branches. The change preserves project formats, authority,
accepted tokens, accessibility and runtime ownership. No second skill, schema or dependency.
A fresh catalog would use the same owners. Maintenance is one conditional paragraph and
one revised validation paragraph. These are procedural improvements only, behaviorally untested.

- **G1, web-app-design:** choose a real palette/font or reference-query task, then trial a
  rights-traced corpus with relevant/no-match queries and token-preservation checks.
  Data curation and asset rights are the ongoing cost; a list of links cannot close it.
- **G2, deslop-ui and web-app-design:** choose a confirmed defect beyond the current scanner,
  then implement structured findings and a scoped browser probe in the existing rig.
  Acceptance needs good/bad fixtures, approved-brand false-positive checks, explicit failures
  and preservation of real controls. Framework adapters and browser maintenance make a
  complete engine substantially wider than these refinements.
- **G3, prototype/web-app-design, with film owners for media:** first select a named workspace
  workflow and inspect the daemon, sharing, provider and export boundaries. Acceptance needs
  save/reopen, preview, rejected-edit recovery and an export that matches the saved source.
  A separate application, storage and collaboration lifecycle is not a bounded catalog edit.
- **G4, web-app-design:** first identify a project that actually uses this alpha format.
  Prefer its existing installed validator/exporter; an owned adapter needs valid/invalid,
  broken-alias, warning-only and round-trip fixtures, plus reviewable token diffs and no
  overwrite of accepted tokens. No current consumer justifies adding a converter here.
- **G5, animate/ui-motion, motion-film for generated assets:** select a requested expressive
  journey and rights-compatible engine before implementation. Verify seek/reverse, loading
  failure, normal-browser fallback, reduced motion, scroll/zoom input and teardown on supported
  devices. Generative media also needs provider/data/budget authority. A new runtime and media
  pipeline or restricted component port is not justified by this discovery list.

No decision blocks the two local refinements. The gaps need an identified consumer and
acceptance fixture; provider, billing and installation actions would need their own authority.

## Validation and publication

PASS: catalog checker, 43 skills and zero errors; all nine bundled Python suites,
115 tests; changed-file Markdown links and heading anchors; 5,000 estimated-token file
limit; Gitleaks directory scan, no leaks. The diagram Python suite also
exercises its bundled Node checks; no standalone test_*.mjs files matched the workflow.
These are initial harvest checks; delivery checks below supersede them after revision.
No tests were added for prose. Blind evaluation with a no-skill control,
automatic selection, installed-state checks, upstream runtimes and app rendering are NOT RUN.
Use `/harden-skill skills/web-app-design` in Claude Code or
`$harden-skill skills/web-app-design` in Codex to request paired behavioral evaluation.
The explicit-only audit was not invoked.

## Delivery review, October 26

Reviewed all six changed files against the initial base and current main at
`cc63e26579301ef13a33ae2ffe4950ddda5fa17b`, including source/rights claims and owner routing.
Rechecked Google's pinned export/lint commands and Canvas UI's license. Refined export
wording, added direct source links and corrected the stale publication scope. No new
capability, installation or behavioral-success claim. The full commit-diff check caught
blank EOF lines in both new reports; corrected before publication. Local 45-skill checker, all 121
tests, links, size, whitespace and secret checks passed after integration. GitHub jobs did
not start because the Actions budget blocks execution: CI is UNAVAILABLE, not passed. Main
has no required status checks. The authorized merge proceeds with local proof and this limit
explicit; the PR records the final head and verified merge outcome.

## Process lessons and recheck triggers

The browser recovered the post after the reader failed, as the existing intake already
requires. A curated label was wrong even though its link worked. Some repository responses
were much larger than the inspected question needed; selected code ranges and stored results
bounded the later reads. No new research-workflow rule is justified: source intake already
requires deduplicating destinations, bounded coverage and primary-source checks.

Recheck A1 when the candidate browser API, supported versions or effect changes; do not turn
this snapshot into fixed browser-version guidance. Recheck A2 against the destination's
actual installed format/tool version and project warning policy. Recheck reuse rights before
any component, dataset, photo or template adaptation. Remaining media, full repository
coverage, comparative visual quality, installed behavior and runtime proof remain unverified.
