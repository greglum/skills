# Sources and adaptation

## January 1, 2027 consolidation

`ui-motion` absorbed `review-animations`, `find-animation-opportunities`, and
`polish-animations`. The mode table, and the idea of one rule file behind every mode, follow
`improve-animations` in [emilkowalski/skills](https://github.com/emilkowalski/skills) at
`68bb9f8` (v2.1.0, MIT License, Copyright 2026 Emil Kowalski). `remove.md`, the interruption
checks and symptom table in `fix.md`, and the "work as written" checks in `review.md` adapt its
`REMOVE.md`, `INTERRUPT.md`, and `REVIEW.md`. The `[open]` note restates an idea from its open
pull request 86.

Local departures: project tokens outrank fixed values, `fix` covers loading continuity and
performance in one mode, no plan files, and the whole-app pass edits only when the request asked
for changes. The [Motion changelog](https://github.com/motiondivision/motion/blob/main/CHANGELOG.md)
confirms accelerated independent transforms in 14.2.0 (October 13, 2026). Recheck when those
upstream files or Motion's accelerated properties change.

## October 27 visibility timing correction

[MDN Page Visibility API](https://github.com/mdn/content/blob/21ed9a1338b207e8a39064583c19d9f720235235/files/en-us/web/api/page_visibility_api/index.md)
describes browser policies that suspend background animation-frame callbacks and throttle
timers. Observed October 27, 2026; the linked file revision was verified. This is a technical
reference, with no upstream prose or code copied. Departure: inspect actual visibility and
timeline progress rather than assume that every hidden animation is at time zero. Keep
normal-speed and lifecycle checks. Recheck when the browser, animation driver, visibility
policy or observed timing changes. This guidance does not prove frame delivery or smoothness.

## Earlier reviews

Reviewed September 29, 2026. This skill is original guidance. No upstream prose, code, asset,
or design system is bundled. Read these sources when reviewing provenance or adapting an
upstream change; project design and accessibility policy remain the authority.

- Original working rules: settle geometry before motion, show truthful operation state, and
  reuse the tokens and primitives the project already owns. Repository paths, fixed
  durations, component libraries, and library bans stay with each project.

## October 11 performance review

Cross-checked [Motion's performance guide](https://motion.dev/docs/performance) and
[MDN opacity](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/opacity)
on October 11, 2026. These are mutable technical references, not bundled text or code.
Departure: acceleration depends on the browser and actual driver; transforms cannot replace
required layout, and transparency cannot replace hiding semantics. No fixed blur budget,
universal property ban, runtime install, or blanket compositor guarantee was adopted.

Recheck when a source revision, project policy, rendering mechanism, or observed defect changes
the applicable rule. Source reading is not execution or proof of performance.

## October 7 UTC, October 6 Pacific, 2026 supplement

[Motion Prompts](https://motionprompts.dev/developers/) informs the reference's mechanics
and conflict questions. Its [distribution license](https://github.com/VanguardiaAI/motionprompts-mcp/blob/main/LICENSE)
is PolyForm Noncommercial plus attribution. This skill links to the source without copying
its prompts, components, metadata, rules, or MCP. Gallery and asset links are optional discovery
routes with item-specific rights and access checks. No upstream bundle or installer was run.
Observed October 7, 2026; recheck when selecting an upstream pattern or when runtime or
license terms change.

## October 15 effect lifecycle review

[Paper Shaders shader mount](https://github.com/paper-design/shaders/blob/43cd68db79fa0b1759f72ffc941b3238e2a3954c/packages/shaders/src/shader-mount.ts)
(Apache-2.0) supplies concrete examples of offscreen/hidden-document suspension and explicit
frame, observer, listener, texture and program cleanup. Adapted the lifecycle questions in
original prose; no runtime or source copied. Local departure: visual suspension cannot stop
the application's durable operation, and rendering failure retains usable content. Recheck
on changes to the rendering owner or observed lifecycle defects; source reading is not a
performance benchmark.

## November 4 motion-removal review

[MDN
transitionend](https://developer.mozilla.org/en-US/docs/Web/API/Element/transitionend_event) and
[animationend](https://developer.mozilla.org/en-US/docs/Web/API/Element/animationend_event),
observed November 4, 2026, explain missing completion events after removal or cancellation.
Departure: preserve necessary callback work in its semantic owner, rather than moving every exit
callback blindly to close time. No upstream code copied. Living-page publication dates and reuse
rights were not established. Recheck when lifecycle ownership or driver changes.

## Review standards

The standards adapt the review bar in Emil Kowalski's `review-animations`
([emilkowalski/skills](https://github.com/emilkowalski/skills/blob/2d228630ba1446365f614a108cb8252f1feda202/skills/review-animations/SKILL.md),
MIT License, Copyright 2026 Emil Kowalski; observed October 11, 2026, verified against the
catalog notice on November 20, 2026) in original prose, with fallback bands aligned to the
same revision. Local departures: acceleration is conditional on driver and browser; scale
cannot replace layout; opacity cannot replace hiding semantics; the project's motion system
outranks fixed values; lifecycle ownership is a standard of its own. Recheck when the
project's motion standards or upstream skill revisions change.

The gesture distinction was checked against [Motion's drag guide](https://motion.dev/docs/react-drag),
observed October 23, 2026. No outside code, thresholds or article prose copied. Publication dates
and article redistribution rights were not established. Review the product's gesture contract
rather than imposing that example's physics. Recheck when the gesture primitive or the drag
guide changes.
