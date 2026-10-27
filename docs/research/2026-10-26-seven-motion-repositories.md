# Seven motion repositories: roles, reusable craft and imported clocks

Observed October 26, 2026, Pacific/Honolulu. Focused local harvest from the complete text
supplied by the user, not a catalog-wide sweep. Base `cc63e26579301ef13a33ae2ffe4950ddda5fa17b`,
branch `research/seven-motion-repos-20261026`. The current session chose the changes.

Useful as a map of components, with corrections: HyperFrames is a separate HTML-based
renderer, not a layer built on Remotion. LottieFiles supplies UI-oriented design guidance,
not a video renderer or demonstrated guarantee of taste. One procedural refinement is applied
to motion-film: make imported players' time mapping and seek callback behavior explicit.
No renderer, editor, player or asset catalog was built or installed.

## Scope, ownership and coverage

No original post URL, author, date or article URL was provided. The pasted body is fully
available; the unseen article, its setup, demos and outbound links are **UNAVAILABLE**.
An exact search for the quoted total and HyperFrames did not recover an attributable
original. Repository identities below were resolved from their names and primary READMEs.
Derivative roundups were discovery only.

The shared checkout had unrelated changes to the source index and two untracked public
catalog audit files. Other active research worktrees were present. A normal worktree creation
failed because the shared Git refs are read-only in this sandbox. A separate local clone at
the same base preserves the shared checkout, index and branches. This session owns only that
clone and its patch. The shared integration owner is unknown, so integration remains pending.
The external scratch state records ownership, sources, candidate decisions and checks.

Read authoring, curation, workflow map, research/report guidance, checker, CI and hooks;
reviewed the preceding twenty-repository report and current public catalog audit for overlap.
Inherited open items are actual renderer/editor/ASR machinery and paired/runtime proof.
They remain open. A fresh catalog would retain one film owner, separate live UI motion
owners, and project-owned renderers. Seven new wrapper skills would duplicate that structure.

Source scope: Remotion, Motion, GSAP, Remotion skills and LottieFiles READMEs were read in full.
For lottie-web, inspected README through the start of contributors, including controls,
events, assets, renderer settings and support limits; funding and contributor lists deferred.
For HyperFrames, inspected README through the start of the Frame.md gallery; later gallery,
deployment and marketing branches deferred. Inspected adoption-relevant source:
lottie-web AnimationItem.js method ranges, HyperFrames GSAP adapter and Lottie readiness
helper, Remotion Lottie.tsx and utils.ts, GSAP core seek method/header. Also read LottieFiles'
full skill entrypoint and its MIT license; its linked director/pattern library is deferred.
Read the Remotion markup entrypoint through its visual-effects section; later recipes deferred.
No whole-repository, media, security, dependency or rendered audit is claimed.

## Source ledger and rights

Each pin is a repository commit from the connected GitHub API, not a README blob hash.
Dates are commit dates, not release or post dates. Star counts are a changing API snapshot.
No upstream code, prompts, presets, media or prose were copied.

| Maintainer / source | Commit and date | Stars | Rights and observed role |
| --- | --- | ---: | --- |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/tree/165744edc07447aea6f6f93aaeb48abc965e5212) | `165744edc07447aea6f6f93aaeb48abc965e5212`, 2026-10-26 | 73,042 | Apache-2.0; HTML/media and seekable animation to MP4; CLI, Studio and skills |
| [remotion-dev/remotion](https://github.com/remotion-dev/remotion/tree/1c5244bde079a3e399e287f369e6fb807dbae598) | `1c5244bde079a3e399e287f369e6fb807dbae598`, 2026-10-26 | 67,897 | Remotion License; React compositions and render/editor tooling |
| [motiondivision/motion](https://github.com/motiondivision/motion/tree/136f854291ad3c325dfa257d28912c4849ba2e9b) | `136f854291ad3c325dfa257d28912c4849ba2e9b`, 2026-10-26 | 34,567 | MIT per repository metadata/README; live JS, React and Vue motion; separate paid offerings |
| [airbnb/lottie-web](https://github.com/airbnb/lottie-web/tree/bede03d25d232826e0c9dca1733d542d8a7754fb) | `bede03d25d232826e0c9dca1733d542d8a7754fb`, 2024-11-19 | 32,284 | MIT license read; JSON animation playback, not a film encoder |
| [greensock/GSAP](https://github.com/greensock/GSAP/tree/13e2b790546426a1a2e0e9b409f3f8dc6d6611f2) | `13e2b790546426a1a2e0e9b409f3f8dc6d6611f2`, 2026-04-13 | 29,778 | Custom standard no-charge license; header and linked terms inspected; timeline library |
| [remotion-dev/skills](https://github.com/remotion-dev/skills/tree/30d4553ecd46fbc5212fd0ff006ae43af522158b) | `30d4553ecd46fbc5212fd0ff006ae43af522158b`, 2026-10-26 | 5,748 | No root license in inspected tree; do not assume redistribution rights; creation, markup, Studio and render guidance |
| [LottieFiles/motion-design-skill](https://github.com/LottieFiles/motion-design-skill/tree/f9a8a041b85185ee4881b3471d3415e939aac772) | `f9a8a041b85185ee4881b3471d3415e939aac772`, 2026-05-18 | 2,534 | MIT license read; UI motion direction, timing, choreography and recipes |

The pasted figures sum correctly to **245,166**. The fetched counts sum to **245,850**.
No historical star snapshot was verified; the difference does not refute the supplied total.
Popularity is not comparative evidence for production quality.

GSAP's [linked standard terms](https://gsap.com/community/standard-license/), observed today,
include restrictions involving competing visual animation builders. Remotion's pinned root
license distinguishes free eligibility from company licensing and restricts derivative resale.
This is a source classification, not clearance for a particular product. HyperFrames' root
license does not replace dependency, asset or service terms. Remotion skills' root listing
contains no license file; no wider legal conclusion is inferred from that bounded inspection.

## Claims and independent research

Searches covered the exact quoted total, the named skill, HyperFrames/Remotion architecture,
GSAP seeking, Remotion/Lottie integration and contrary accessibility guidance. Read primary
repositories through the connected GitHub tool; shell GitHub API access failed, so no retry
with the same transport. Context7 resolved `/airbnb/lottie-web` with no version-specific
identifier available; its query was discovery only. Exact semantics use pinned 5.13.0 source.

| Consequential claim | Evidence and limitation | Verdict / consequence |
| --- | --- | --- |
| AI video does not require a video model | The two renderer READMEs and HyperFrames comparison describe browser frames encoded to video; this does not cover every desired shot or generated asset | Supported for programmatic motion graphics; retain project renderer selection |
| Remotion is the engine everything else sits on | HyperFrames README and [comparison implementation](https://github.com/heygen-com/hyperframes/blob/165744edc07447aea6f6f93aaeb48abc965e5212/docs/guides/hyperframes-vs-remotion.mdx) distinguish HTML/GSAP seeking from React frames; Motion, GSAP and Lottie are independent libraries | Contradicted as a dependency claim; reject a mandatory combined stack |
| Music-synced promos are a ready outcome | HyperFrames README lists media/audio production and rendering; no supplied demo or rendered trial inspected | Documented capability, audiovisual quality unverified; local render/editor gaps remain |
| Skills take an empty project to a finished render | Remotion skills README names create, Studio and render paths; markup guidance does not itself supply the runtime | Supported workflow scope, no guarantee every run completes; retain routing |
| The smallest repo matters most and guarantees good taste | LottieFiles entrypoint is inspectable guidance, with no controlled comparison of this stack | Opinion / unverified causal claim; reject popularity as quality evidence |
| All taste prescriptions should transfer | LottieFiles requires ambient/secondary layers and disallows opacity-only important changes; existing UI owner preserves reduced-motion alternatives. [W3C 2.3.3](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions) supports disabling nonessential interaction motion | Mixed; retain useful role-based craft, reject blanket ambient/travel requirements |
| A working imported player will capture correctly | lottie-web distinguishes frame/time seeks and optional subframes; GSAP suppresses seek callbacks by default. HyperFrames adapter explicitly enables them. Remotion's [flickering guide](https://www.remotion.dev/docs/flickering) independently requires frame-order independence | Unsupported inference; A1 makes the boundary concrete |

GSAP's [seek manual](https://gsap.com/docs/v3/GSAP/Timeline/seek%28%29/) corroborates its pinned
core method; the HyperFrames adapter shows a different callback choice in a real consumer.
Remotion's independently maintained Lottie integration disables autoplay, gates loading,
seeks explicit frames and destroys instances. These observations support the invariant;
they do not prove our edit changes model behavior. Vendor comparison timing is one run per
tool and is not adopted as a speed or quality result.

## Capability comparison and decisions

| ID / user outcome | External mechanism | Local owner, implementation and status | Disposition |
| --- | --- | --- | --- |
| A1 Capture an imported animation at the intended time | Lottie explicit seeks; GSAP callback policy; HyperFrames and Remotion adapters | motion-film step 4 had general time/readiness rules, without imported unit/segment/callback checks | **Adopt:** conditional reference plus route; procedural refinement only |
| T1 Direct a coherent film | LottieFiles role-based easing, entry order and stagger | motion-film direction/timing/production and animate defaults, instructions only | **Retain:** already adapted at the same LottieFiles revision; no duplicate taste layer |
| T2 Choose a creation path | Remotion create/markup/render skills; HyperFrames HTML path | motion-film brief, renderer choice, Remotion reference and export procedure, instructions only | **Retain:** existing project owner and version-matched docs |
| T3 Build live UI motion | Motion and GSAP animation runtimes | animate, ui-motion and review-animations, procedures only | **Retain:** lifecycle, real triggers, interruption and reduced motion; no local runtime parity claimed |
| T4 Inspect an encoded output | Rendered video metadata | motion-film `scripts/probe_export.py` CLI and existing tests, implemented | **Retain:** metadata checks only; not encoding, listening or visual-quality proof |
| G1 Render frames, compose audio and encode an actual film | Remotion/HyperFrames runtime and tooling | motion-film uses the target project's renderer; no bundled renderer/encoder orchestration | **Gap:** larger production machinery |
| G2 Edit a saved timeline and reuse a visual asset catalog | External Studio workflows and HyperFrames registry | production handoff procedures; no bundled editor or asset catalog | **Gap:** authoring machinery |
| R1 Install seven repos or require Remotion underneath all of them | Promotional stack inference | Existing responsible-layer selection | **Reject:** dependencies do not form the claimed mandatory stack |
| R2 Use stars, model brand or repo size as the quality gate | Pasted popularity/taste framing | Rendered comprehension and export checks | **Reject:** no comparative evidence; inherit the user's model/harness |
| R3 Require ambient layers or travel for all important state changes | LottieFiles critical rules | Existing purpose/reduced-motion/readability contracts | **Reject:** adds unnecessary motion and overrides owner decisions |

Totals: **1 adopt, 4 retain, 2 gap, 3 reject**, counted by candidate, not by repo.

G1 belongs to motion-film's project integration. Smallest complete next step: name one real
film and reuse one maintained renderer with cleared inputs; add only the missing adapter.
Acceptance: fresh and reordered frame captures agree within a declared tolerance, a required
asset failure blocks replacement, and the encoded picture/audio meet the brief. Browser,
renderer and encoder maintenance is substantial; the missing input is a concrete film and its
environment, not authorization to install a whole stack.

G2 also belongs to the film project's existing authoring owner. Use a maintained editor and
cleared asset set when editable delivery is actually needed. Acceptance: change one asset,
save, close, reopen from persisted source and reproduce the edit in export. A generic editor,
catalog scraper or redistributed preset library is not justified by this request. Dependency,
license and UI maintenance are substantial.

## Applied refinement and proof boundary

Added `references/imported-animations.md` under motion-film and linked it from step 4.
The change prevents an independently playing child, mistaken frame units, inherited
callback state or a falsely complete asset load from being accepted as a reproducible frame.
It directs reuse of an existing integration, not a new adapter, and includes segment,
loop/final-hold and differing-fps checks only when relevant. Two files, no runtime dependency.

Refinement checked motion-film entrypoint, direction, timing, Remotion, simulation/source
routing and existing production/export rules, plus animate and ui-motion ownership.
Useful LottieFiles craft is already present. No additional personality palette, universal
duration table, provider choice or overlapping skill is justified.

No tests were added for this prose change. Static checks do not prove agent behavior.
Blind paired evaluation, automatic selection, upstream runtime, render, playback and
installation are **NOT RUN**. To evaluate the skill with a no-skill control, invoke
`/harden-skill skills/motion-film` in Claude Code or
`$harden-skill skills/motion-film` in Codex.

## Validation and publication

Single local runs against the isolated content:

| Check | Result |
| --- | --- |
| Catalog checker | PASS: 45 skills, zero errors |
| Catalog and all bundled Python suites required by CI | PASS: 121 tests across 10 suites; diagram test also invokes Node contracts |
| Standalone CI-pattern JavaScript test discovery | NOT RUN: no matching test_*.mjs files exist |
| Whitespace | PASS |
| Changed Markdown links, anchors and 20,000-byte hand-written file cap | PASS: all six changed files |
| Gitleaks current-file scan | PASS: no leaks found |
| Blind/control, automatic selection, runtime, render/playback | NOT RUN |
| Unseen original article and demos | UNAVAILABLE |
At the initial assessment, no commit, push, PR, merge, installation or publication was
authorized. The follow-up explicitly authorizes review, additional research, revision and
merge. See the [follow-up record](2026-10-26-motion-verification-followup.md) for current
changes and delivery evidence; the earlier test counts above describe the initial snapshot.

## Process lessons and recheck triggers

Large combined reads clipped useful output. Subsequent reads used smaller ranges and fetched
source results were retained in session scratch; source coverage above states the exact limits.
A guessed GSAP/Remotion-skills LICENSE path returned 404; root listings and linked licensing
were checked instead. No worker lane or comparative runtime claim was used.
Earlier reports already own intake, capability comparison and output budgeting; this round
adds no duplicate research policy.

Recheck pins and terms before reuse; time mapping after fps, trim, rate, segment or adapter
changes; readiness after asset changes; and callback behavior after seek/runtime changes.
Recover the original article only if supplied later. The two production gaps need a concrete
delivery brief. Paired evaluation remains the next evidence step for the procedural edit.
