# Mobile fit

Use when the supported surface runs on phones, tablets, or an installed web app. Extend the
existing fit matrix only with applicable mobile conditions; preserve audit mode and real data.

1. **Record the environment.** Identify browser/OS, orientation, browser or standalone
   display mode, and touch or mixed input. Separate desktop viewport emulation, simulator,
   and physical-device evidence. Keep unsupported or unavailable conditions explicit.
2. **Measure visible space.** Exercise browser chrome expanded and collapsed, then focus a
   fixture input to open the software keyboard. Record layout viewport size plus visual
   viewport width, height, offsets, and scale where available. The keyboard can shrink what
   is visible without resizing layout. Compare control bounds in the same coordinate space
   as the visible viewport; a passing document overflow check alone is insufficient.
   Check focused inputs, validation messages, fixed actions, sheets, and dismissal controls.
3. **Choose the height policy and chrome alignment.** Use the product's existing viewport and
   safe-area owner. Pick `100dvh` when an app shell or drawer must track expanding/collapsing
   browser chrome, and `100svh` for stable initial heroes that should not shift on scroll; treat
   keyboard resizing as a separate browser-dependent behavior (`interactive-widget=resizes-content`
   where supported on Android Chrome). For edge-to-edge layouts, inspect `viewport-fit=cover` in
   the viewport meta tag and verify computed `env(safe-area-inset-*)` padding (with `0px`
   fallbacks inside `calc()`) in each orientation while preserving content spacing. Match `<meta
   name="theme-color" media="(prefers-color-scheme: ...)">` (or update it on manual theme
   toggle) to the top chrome background in each color scheme.
4. **Check input behavior.** Tap controls, then scroll and tap elsewhere to expose sticky
   hover styling; gate hover rules behind `@media (hover: hover) and (pointer: fine)` while
   confirming essential actions work without hover. Pair `-webkit-tap-highlight-color: transparent`
   with intentional `:active` press feedback (100 to 160 ms using the project's decelerate easing). On mixed-input devices,
   check keyboard and pointer use too; a hover media query describes an input capability, not a
   device identity. Focus fixture inputs and record any unexpected viewport scale change and
   whether the view recovers on blur: keep form inputs (`input`, `textarea`, `select`) at a
   minimum `16px` font size (scoped via `@media (pointer: coarse)` when desktop uses smaller
   text) and set semantic attributes (`type`, `inputmode`, `autocapitalize="none"`,
   `autocorrect="off"`, `enterkeyhint`) instead of adding `user-scalable=no` or `maximum-scale=1`.
   Scope `user-select: none` (and `-webkit-touch-callout: none` where needed) strictly to UI
   controls so long-pressing does not highlight labels while body text remains selectable.
5. **Check reachability and touch arbitration.** Scroll focused content and bottom actions into
   view, dismiss the keyboard, and rotate where supported. Verify scroll position and usable
   space recover, while keeping zoom, content text selection, and native scrolling intact. Set
   `touch-action: manipulation` on tappable controls to remove residual tap-disambiguation delay,
   `touch-action: pan-y` on horizontal gesture carousels (or native `scroll-snap-type: x mandatory`)
   so vertical page scroll is not hijacked, and reserve `touch-action: none` for full-axis
   custom drag surfaces. Use `overscroll-behavior: none` on app shells (`html, body`) when
   pull-to-refresh fights drawers or canvases, and `overscroll-behavior: contain` on inner
   scrollable containers instead of non-passive `touchmove` `preventDefault()` handlers. Visual
   press feedback must not move a semantic or destructive action from normal activation onto
   pointer-down.
6. **Report the actual proof.** Include viewport mode and keyboard/chrome state with each
   measurement. Restore the initial view state. Desktop resizing can establish responsive
   geometry; it cannot establish physical keyboard, safe-area, or touch behavior. If hardware
   is unavailable, finish source and emulated checks and leave those conditions unverified.

## Mobile CSS and meta checks

| Check | Expected rule or metadata | Avoid |
| --- | --- | --- |
| Hover gating | `@media (hover: hover) and (pointer: fine)` | Ungated `:hover` sticking after touch tap |
| Tap feedback | `-webkit-tap-highlight-color: transparent` + 100 to 160 ms decelerate-eased `:active` | Default browser tap flash or `click`-only feedback |
| Viewport height | `100dvh` for app shells, `100svh` for heroes | `100vh` overflowing under mobile URL bars |
| Input zoom and keyboard | `>= 16px` inputs (or under `pointer: coarse`), `type`, `inputmode`, `autocapitalize="none"`, `autocorrect="off"`, `enterkeyhint` | `user-scalable=no` or `maximum-scale=1` |
| Tap delay and carousels | `touch-action: manipulation` on controls; `pan-y` on horizontal carousels | `touch-action: none` blocking page scroll |
| Overscroll containment | `overscroll-behavior: none` on app shell; `contain` on inner scrollers | Non-passive `touchmove` `preventDefault()` |
| Safe areas | `viewport-fit=cover` + `env(safe-area-inset-*, 0px)` padding | `env()` without `viewport-fit=cover` |
| Text selection | `user-select: none` on controls only | Disabling selection on `body` text |
| Status bar tint | Scheme-matched `theme-color` meta tags matching top chrome | Single static `theme-color` across light and dark |

Read `references/sources.md` (linked from `SKILL.md`) for provenance and platform references when updating this method.
Concrete CSS and HTML mobile-native checks updated in original prose from Emil Kowalski's
[emilkowalski/skills](https://github.com/emilkowalski/skills/tree/64eb3deb9a5f) `mobile-native`
(`64eb3deb9a5f`, MIT License, Copyright 2026 Emil Kowalski; observed November 27, 2026). Local
departures: project design tokens and accessibility/zoom rules govern; omit `overscroll-behavior: none`
on document pages where pull-to-refresh is desired.
