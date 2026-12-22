# Sources and adaptation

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
