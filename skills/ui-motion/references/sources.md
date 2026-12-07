# Sources and adaptation

## December 2, 2026 attribute-driven overlay exit review

Reviewed [`vercel-labs/ui` `ui-sdk` `build-interface.md`](https://github.com/vercel-labs/ui/blob/e60608700278/packages/core/skills/ui-sdk/references/build-interface.md#L94) (`Apache-2.0`, repo pin `aba5a0ef85cc`), observed December 2, 2026. Adopted in original prose the CSS attribute-driven overlay lifecycle concept: keeping exiting popups mounted until exit transitions finish and pairing initial entry (`data-starting-style`) and exit (`data-ending-style`) state attributes with explicit reduced-motion handling, without adopting library-specific stylesheet layers or CSS tokens. Recheck when target overlay primitives or CSS `@starting-style` / transition baselines change.

## November 25 motion-polish and scanner review

Reviewed [Jakubantalik/transitions.dev](https://github.com/Jakubantalik/transitions.dev/tree/ec4d48f5aa)
(`LICENSE`, `skills/transitions-polish/SKILL.md`, and `agent/README.md`), observed November 25,
2026. The repository splits rights: `transitions/` and `skills/` use the custom Transitions.dev
License (free personal and commercial use inside products, no redistribution as a competing
motion pack or kit), while `agent/`, `cli/`, and `refine/` are MIT. Its hosted fix command
(`npx transitions-agent fix`) sends affected source files to `api.transitions.dev` (metered
Free and paid Business plans). Adopted usage-based token matching, open/close asymmetry versus
reversible swaps, hover property coverage, and full-surface CSS/Tailwind scan scope in original
prose inside `review-animations` (`standards.md`). No recipes, token scales, scripts, or hosted
endpoints were imported or run. Recheck when upstream license terms or hosted boundaries change.

## October 27 visibility timing correction

[MDN Page Visibility API](https://github.com/mdn/content/blob/21ed9a1338b207e8a39064583c19d9f720235235/files/en-us/web/api/page_visibility_api/index.md)
describes browser policies that suspend background animation-frame callbacks and throttle
timers. Observed October 27, 2026; the linked file revision was verified. This is a technical
reference, with no upstream prose or code copied. Departure: inspect actual visibility and
timeline progress rather than assume that every hidden animation is at time zero. Keep
normal-speed and lifecycle checks. Recheck when the browser, animation driver, visibility
policy or observed timing changes. This guidance does not prove frame delivery or smoothness.

## October 23 studio and gesture review

The studio round trip (`references/visual-editors.md`, linked from `SKILL.md`) records its Motion sources and limits.
[Motion's drag](https://motion.dev/docs/react-drag) and
[gesture guides](https://motion.dev/docs/react-gestures), plus
[Jakub Krehel's swipe example](https://jakub.kr/work/drag-gesture), support distinguishing
position-only snaps from inertia, preserving scroll ownership and checking tap cancellation.
Observed October 23, 2026; exact publication dates and redistribution rights not established.
No code, thresholds or prose copied. Generalize the interaction contract rather than imposing
a library or its defaults. Recheck when the gesture owner or installed runtime changes.

## Earlier reviews

Reviewed September 29, 2026. This skill is original guidance. No upstream prose, code, asset,
or design system is bundled. Read these sources when reviewing provenance or adapting an
upstream change; project design and accessibility policy remain the authority.

- [Emil Kowalski, animate](https://github.com/emilkowalski/skills/blob/d16ebe60d09a5ba2afcb7054ede9d0a10c9f6128/skills/animate/SKILL.md),
  [review-animations](https://github.com/emilkowalski/skills/blob/d16ebe60d09a5ba2afcb7054ede9d0a10c9f6128/skills/review-animations/SKILL.md),
  and [apple-design](https://github.com/emilkowalski/skills/blob/d16ebe60d09a5ba2afcb7054ede9d0a10c9f6128/skills/apple-design/SKILL.md).
  MIT. Adopt purpose, restraint, native-tool choice, token reuse, and interruption principles.
  Fixed curves, timing tables, universal spring use, and a mandatory reduced-motion fade are
  not portable product policies.
- Original working rules: settle geometry before motion, show truthful operation state, and
  reuse the tokens and primitives the project already owns. Repository paths, fixed
  durations, component libraries, and library bans stay with each project.

[Impeccable](https://github.com/pbakaus/impeccable) `d98b0be` (October 7, Apache-2.0) retired
a layout-transition rule after judges rated its findings harmless; the matching measurement
clause was cut here. Observed stutter is still profiled. Recheck these sources when revising
the core interaction procedure or when upstream skill policies change.

## October 11 performance review

Reviewed [Emil's animation-performance](https://github.com/emilkowalski/skills/blob/2d228630ba1446365f614a108cb8252f1feda202/skills/animation-performance/SKILL.md),
MIT, copyright 2026 Emil Kowalski. Adopted the diagnostic questions about concurrent work,
per-frame framework state, descendant style costs, and device evidence in original prose.
Kept them under this skill's existing performance owner, behind a conditional reference.

Cross-checked [Motion's performance guide](https://motion.dev/docs/performance) and
[MDN opacity](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/opacity)
on October 11, 2026. These are mutable technical references, not bundled text or code.
Departure: acceleration depends on the browser and actual driver; transforms cannot replace
required layout, and transparency cannot replace hiding semantics. No fixed blur budget,
universal property ban, runtime install, or blanket compositor guarantee was adopted.

Recheck when a source revision, project policy, rendering mechanism, or observed defect changes
the applicable rule. Source reading is not execution or proof of performance.

## October 7 UTC, October 6 Pacific, 2026 supplement

The reference-to-motion guide (`references/reference-to-motion.md`, linked from `SKILL.md`) is original procedure. It draws on
[Emil Kowalski's comparison exercises](https://emilkowal.ski/ui/train-your-judgement),
[GSAP lifecycle guidance](https://github.com/greensock/gsap-skills/blob/aed9cfd3277740755f6bfc1155c7aa645403b760/skills/gsap-react/SKILL.md),
[scroll geometry guidance](https://github.com/greensock/gsap-skills/blob/aed9cfd3277740755f6bfc1155c7aa645403b760/skills/gsap-scrolltrigger/SKILL.md),
and [native transition fallback](https://developer.mozilla.org/en-US/docs/Web/API/Document/startViewTransition).
The named GSAP skill files are MIT; its runtime has separate terms. Generalize reference
measurement, lifecycle ownership, and functional fallback, while retaining the product's
engine, tokens, router, and accessibility policy.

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

[Emil Kowalski's removal hazards](https://github.com/emilkowalski/skills/blob/c8a79627b59d72d764d6ab6f2c87c09a48169833/skills/remove-animations/SKILL.md#removal-hazards)
(MIT, copyright 2026 Emil Kowalski) informed the no-motion lifecycle check in original words.
[MDN transitionend](https://developer.mozilla.org/en-US/docs/Web/API/Element/transitionend_event)
and [animationend](https://developer.mozilla.org/en-US/docs/Web/API/Element/animationend_event),
observed November 4, 2026, explain missing completion events after removal or cancellation.
Departure: preserve necessary callback work in its semantic owner, rather than moving every
exit callback blindly to close time. No upstream code copied. Living-page publication dates
and reuse rights were not established. Recheck when lifecycle ownership or driver changes.
