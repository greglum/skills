# Diagnose animation performance

Use for a reported performance defect on existing motion. For an existing continuous canvas
or GPU effect without a reported defect, inspect the lifecycle checks in step 3 and verify
hide/restore/unmount behavior; the diagnosis and before/after trace steps apply only to a
reproduced problem. Net-new UI motion belongs to `animate`; multi-plane 2.5D scroll stories belong to `parallax-story`. Keep the requested audit
or implementation mode.

1. **Capture the failing action.** Record browser and library versions, device, refresh
   rate, content size, and competing work such as navigation or hydration. Capture a trace
   or frame measurements before editing. A 60 Hz display allows about 16.7 ms per frame;
   120 Hz allows about 8.3 ms for all work. Desktop CPU throttling does not reproduce a
   phone's GPU or memory limits. Without reproduction, report hypotheses and missing evidence.
2. **Trace the driver and the cost.** Identify the actual animated properties and owner.
   Expand shorthands and `transition: all`; a library name does not establish its execution
   path. Use the recording to choose the next investigation:

   | Observation | Inspect |
   | --- | --- |
   | Stall during navigation or hydration | Long tasks and whether updates require a main-thread callback |
   | Cost grows with drawer or list content | Inherited custom-property updates, descendant style recalculation, and rendered node count |
   | Framework commits on each frame | State writes in pointer, scroll, or animation handlers; separate transient visual values from committed application state |
   | Frequent layout or paint | Affected subtree, animated dimensions, filters, shadows, and painted area |
   | Layer growth or visual jump at start | Layer allocation and promotion; a scoped hint is a candidate only after measurement |
   | Work continues while an effect is invisible | Offscreen/hidden-document suspension and whether a stopped frame loop can restart correctly |

   CSS and WAAPI can use the compositor for eligible animations; they do not guarantee it.
   Check installed-version behavior before replacing library shorthands with a transform
   string. Preserve every existing transform and percentage-based geometry.

   - **`will-change` discipline:** Add `will-change` with the exact animated properties (such as
     `will-change: transform, opacity` or `will-change: scale`) only after capturing first-frame
     stutter or observing a 1px to 2px start or settle jump (common in Safari on iOS). Never use
     `will-change: all`, never place it on static elements, and remove unused hints.
   - **Runtime weight and feature mismatches:** When Motion uses `<LazyMotion>` with `m.*`,
     verify the loaded feature bundle matches the interaction: `domAnimation` trims bundle cost
     for basic transitions, while `drag` and shared `layoutId` silently fail unless `domMax` is
     loaded. Avoid loading `domMax` or full `motion.*` where unused.
   - **Reduced-motion runtime coverage:** A CSS `@media (prefers-reduced-motion: reduce)` reset
     does not reach Motion's JS-driven inline styles. Verify `<MotionConfig reducedMotion="user">`
     plus an explicit `useReducedMotion()` branch whenever `filter` or custom JS properties are
     animated.
   - **Blur, scroll drivers, and View Transitions:** Keep animated `blur()` small (`<= 8px`,
     short one-shot effects only) and avoid continuous animation of large `backdrop-filter`
     surfaces. Prefer CSS Scroll/View Timelines (`animation-timeline: view()`) or
     `IntersectionObserver` visibility pausing over JS `scroll` event polling (`scrollY`/`scrollTop`).
     Reserve View Transitions for navigation-level swaps rather than rapid, interruptible UI
     controls where cancellation and retargeting matter, and treat element size changes as
     potentially layout-triggering.
   - **Scroll-driven multi-layer stages:** Anchor full-bleed stages with `position: fixed; inset: 0`
     over a scroll spacer if the target browser clips a tall sticky stage. Limit fixed positioning
     to the story's scroll section so it cannot cover neighboring content.
     Because `view()` does not advance on a `position: fixed` stage, drive fixed stages with
     `animation-timeline: scroll(root)` or one passive `requestAnimationFrame`-coalesced progress
     reader. Map progress to the stage's scroll range and honor `?p=<0..1>` overrides. Treat
     omitting `decoding="async"` on cut-revealed high-res `<img>` layers as a browser hint against
     blank decode flashes, warm-decode offscreen plates via `img.decode()` after initial load,
     keep `<= 6` active high-res textures at once, cull fully occluded/offscreen layers
     (`visibility: hidden`, clearing `will-change`), and reset `filter: none` once animated blur
     settles near zero.
3. **Preserve meaning when reducing cost.** Scaling changes the visual size of children,
   not document flow. It cannot replace an expanding panel when siblings must move.
   Opacity alone leaves invisible controls available to interaction; preserve the owning
   primitive's focus, hit-testing, accessibility, and mount/unmount lifecycle. Shadow and
   filter substitutions can change appearance. Keep layout animation when required and
   measured acceptable; optimize the demonstrated cost rather than banning a property.
   For effects that own a canvas or GPU resources, inspect both visibility suspension and
   teardown: cancel pending frames, disconnect observers, remove listeners, and release
   owned graphics resources. Suspend visual work only; hiding an effect must not cancel the
   underlying operation or prevent its authoritative completion. Unsupported rendering or
   a disabled effect must leave the meaningful content and actions usable.
4. **Prove the remedy.** Change the responsible layer, then repeat the same action, load,
   content size, and recording conditions. Keep `will-change` hints scoped strictly to measured
   animated properties (`transform, opacity`), verify any added hint removed the stutter or 1px
   to 2px settle jump, and delete hints that do not help. Recheck interruption, reversal,
   reduced motion, and the semantic final state through rendered review (`references/rendered-review.md`, linked from `SKILL.md`).
   Report the measured difference and remaining device coverage, not a universal frame-rate claim.

For attribution and browser/library references, see `references/sources.md` (linked from `SKILL.md`). Runtime `will-change`,
`LazyMotion`, and reduced-motion JS boundary notes also draw on original synthesis from Jakub Krehel's
[jakubkrehel/skills](https://github.com/jakubkrehel/skills/tree/672ae44ace6a) `better-motion`
(`672ae44ace6a`, MIT License, Copyright 2026 Jakub Krehel; observed November 27, 2026); blur ceiling,
scroll-timeline, and View Transitions interruption boundaries draw on Julien Thibeaut's
[`ibelick/skills`](https://github.com/ibelick/skills/tree/aa3806d9817883d1c9d7a0a31d14d22d2da06571)
`fixing-motion-performance` (`aa3806d98178`, MIT, observed December 6, 2026); scroll-driven fixed
stage, `decoding="async"` omission, active high-res texture cap, and `filter: none` teardown rules
draw on `google-gemini/demolab` `nano-banana-parallax` (`482f4ef68d6f`, Apache-2.0, observed
December 8, 2026). Recheck if Motion
runtime APIs or browser compositor behavior changes.
