# AI for UI skill corrections

November 13, 2026, Pacific time. Focused URL assessment and local harvest by Codex.
Catalog base: `main` at `33a46c9003841db0135297b4929d495924806d94`. Window: from the
[November 9 gesture review](2026-11-09-ai-for-ui.md) through the announcement. The prior
gesture changes were already in this base via #82. Untracked `.claude/` and the old
November 9 scratch clone were left alone.

## Source coverage

| Source | What was checked | Limits |
| --- | --- | --- |
| [Emil Kowalski's X post](https://x.com/emilkowalski/status/2121299549939437897), November 13, 17:49:59 UTC | Official X oEmbed returned the complete short post. FxEmbed public extraction corroborated identity, date and text and resolved `https://t.co/wSHp04WM3s` to the author site. No Article, quoted post or attached media in the recovered record. | Direct web reader returned 403. Exact-ID search returned no independent body; later search surfaced mirrors of the same post. Browser recovery unnecessary. The preview card image was not inspected. Post and site reuse rights unestablished. |
| [AI Skills for UI](https://aiforui.dev/skills), observed November 13 | The overview was labeled updated November 12 and listed 18 skills. The repository also includes Write Swift. Followed the repository for the November 13 edits. | Demo playback, secondary skill pages, course and directory were deferred. They do not establish the release contents or effectiveness. The promotional newsletter URL was unavailable to the web reader. |
| [Upstream commit](https://github.com/emilkowalski/skills/commit/0f2e23b32bb1265e84cff8d3e75785fec953fb1b) and [PR #51](https://github.com/emilkowalski/skills/pull/51) | Read all 28 changed-file diffs, root MIT license (copyright 2026 Emil Kowalski), tree, PR account and README delta since `715c1807`. The November 12 Learn Taste addition was reviewed separately on [November 12](2026-11-12-learn-taste.md). | The announcement's 19 skills are corroborated by the tree and changed folders. Git reports 219 inserted and 200 deleted lines; the author's 185-change count has no stated counting method. No install or upstream execution. |

The PR describes a useful source review. Its reviewer scores do not establish that the
revised skills outperform the old skills or a no-skill control. No comparable benchmark
was published with the release.

## Claims, capability and decisions

| Outcome and source locator | Checked evidence and local coverage | Decision |
| --- | --- | --- |
| One release animation controls a custom swipe or drawer (Gestures, Linked values). | [Motion drag docs](https://motion.dev/docs/react-drag#momentum) document its default release momentum. The [v14.9.1 controller](https://github.com/motiondivision/motion/blob/v14.9.1/packages/motion-dom/src/gestures/drag/VisualElementDragControls.ts#L535) starts release work before calling the user handler. Its momentum flag zeros velocity, while constraint rebound and origin snap still have their own inputs. The [Pointer Events spec](https://www.w3.org/TR/pointerevents/#the-touch-action-css-property) also distinguishes cancellation and scroll behavior from release. Local `animate` only named competing inertia for position-only snaps. Both sides supply guidance; upstream also has a Motion snippet. | **Adopt.** Give one owner the release, including when the custom animation uses velocity. Check overshoot and re-grab in the owning app. |
| A copied Swift value stays independent (Write Swift, value semantics). | [Swift's guide](https://www.swift.org/documentation/articles/value-and-reference-types.html) distinguishes copied values from shared references. A forwarding setter can expose shared mutation even through a private field. The local skill preferred value types but did not say how to recognize this failure. Neither catalog delivers application storage. | **Adopt.** Trace nested storage before treating a type as independently copied; prefer value storage or immutable backing. |
| Native gesture handoff, press feedback, haptics and reduced motion (Animate Expo). | `animate/references/native-motion.md` already requires cancel or retarget on activation, handles semantic events and separates existing runtimes and device checks. Upstream has Expo snippets; local guidance does not ship a native demo. | **Retain** the procedure. |
| Motion timing, layout properties, compositor limits, group order, and audits (Animate, Choreograph, Animation Performance, Apple Design, Design Engineering, Find, Improve, Remove, Review, Animation Vocabulary). | Local `animate` defaults/choreography, `ui-motion` and `review-animations` already prefer project tokens, measure render cost, allow necessary layout changes and keep controls usable during animation. These owners do not contain the upstream glossary error, fixed reviewer quotas or the same repeated exception tables. | **Retain** current ownership and evidence requirements. |
| Fixture data and mobile layout (Break UI and Mobile Native). | `fit-surface` distinguishes unknown limits from unbounded inputs and ships a geometry collector. Its measurement and fit rules cover data constraints and device variation. Upstream ships source fixture examples and browser recipes, without a geometry runner. | **Retain** for layout diagnosis. |
| Compare live variants (Prototype, Picker). | Upstream provides picker markup and a bounded URL index example to adapt. Local `web-app-design` already gives unknown values a baseline, scopes key handling, and checks production exposure. The bundled screenshot board only compares stills. Live comparison remains a project recipe, without a standalone live picker. | **Retain** the current split. The revision adds no runnable generator. |
| Capture design corrections (Learn Taste). | Local `learn-taste` already binds evidence, scope, generalization, confidence, routing and follow-up; current invocation policy is deliberate. | **Retain** the November 12 implementation. |
| Version-specific Sonner API table, Vaul selectors, and other dependency prescriptions (Ask Sonner, Pick UI Library, Gestures). | Local owners consult installed versions and existing primitives; none embeds the broken calls or selectors. [Vaul's README](https://github.com/emilkowalski/vaul#readme) labels it unmaintained. | **Reject** an API mirror or catalog-wide dependency default without a target project. |
| Universal motion defaults and remaining Swift API tables. | Fixed durations, mandatory shrinking gaps and a universal spring policy would override local product decisions. The local Swift skill binds compiler, language mode and SDK and does not repeat the fixed macro, task group or version claims. | **Reject** a catalog-wide style or API table. |
| Reproduce drag comparisons in a running fixture. | Upstream examples still require a host; neither bundle supplies a portable replay harness. | **Gap, carried forward.** On the next app with repeated gesture tuning, use its existing browser rig with one synthetic drawer. Replay a flick, an overshoot-release and re-grab; record position, backdrop alignment and final state. Add a shared tool only if multiple projects need it. |

The fresh catalog would use the same owners: one drag recipe and its rendered check, and
one Swift implementation skill that follows the target. No upstream text, code, assets
or runtime was copied.

## Validation and limits

- **PASS** `sh scripts/verify.sh`, catalog, installer, maintainer and bundled suites.
- **PASS** `git diff --check`; the optional `quick_validate.py` passed for `animate` and
  `ui-motion`.
- **FAIL** The optional `quick_validate.py` rejects the existing `compatibility` field
  in `write-swift`. The same field is on the base revision and the catalog supports it.
- **PASS** A disposable Swift 6.3.3 fixture reproduced shared mutation through a forwarding
  setter and verified that a copy with value storage stays independent.
- **NOT RUN** A rendered drag trial, blind runs with a no-skill control and native skill
  selection. For behavioral evaluation, invoke `$harden-skill skills/animate` or
  `$harden-skill skills/write-swift` with an independently judged fixture.

## Process lessons and rechecks

The website timestamp did not identify the shipped diff. Starting with its repository link
and the prior pin separated the release from README and newsletter updates. Context7 found
version-specific planning notes with the drag controller's former path. The release tree
located the actual controller under `motion-dom`; that source separated the velocity flag
from the remaining rebound and snap logic. Recheck when the installed gesture primitive or
Swift backing storage changes. No commit, push, install or publication.

## Source registry

| Author or maintainer | Drawn on and rights boundary | Recheck trigger |
| --- | --- | --- |
| Emil Kowalski | Announcement and overview for discovery; MIT pin `0f2e23b` for drag and Swift ideas, restated in original words | New source, behavior or license |
| Motion contributors | Public v14.9.1 drag controller, no code copied | Installed release or gesture-owner change |
| Swift project contributors | Official value and reference guide and language guide, no code copied | Storage contract, compiler or language-mode change |
| W3C Pointer Events Working Group | Public specification for pointer cancellation and scroll ownership, no text copied | Input or browser support changes |
