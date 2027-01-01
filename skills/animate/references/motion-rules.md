# Motion rules

The gate and fallback values shared by `animate` and `ui-motion`. Both bundles carry this file
byte for byte; edit the copy in `animate`, then copy it over the other.

The project's own tokens, primitives, and motion policy outrank every value here. Use a value
only when the project is silent, and report each one you use as a choice. Prefer adding it to
the project's token file over hard-coding it.

## Gate: purpose and frequency

Name one purpose: `feedback`, `spatial continuity`, `state legibility`,
`bridging a jarring change`, `explanation` (onboarding or marketing only), or `delight`
(`rare` tier only). "Looks nice" is not a purpose. Data the user is reading or acting on does
not move for style.

| Tier | Examples | Motion |
| --- | --- | --- |
| `constant`: 100+ a day, or any keyboard shortcut | Command palette, focus jumps, core navigation | None |
| `frequent`: tens a day | Hover, list navigation, common toggles | Near-instant feedback, or none |
| `occasional` | Menus, dialogs, sheets, toasts, settings | Standard motion |
| `rare` | First run, empty states, success, completion | The only place for delight |

Frequencies are estimates unless analytics establish them. When the user explicitly asks for a
celebration, toy, or showcase, the motion is the content: it passes the gate, and a polite fade
is the wrong answer. The word "animate" alone does not qualify.

## Duration

| Element | Band |
| --- | --- |
| Press feedback | 100 to 160 ms |
| Tooltip, small popover | 125 to 200 ms |
| Menu, select, dropdown | 150 to 250 ms |
| Dialog, sheet, drawer | 200 to 400 ms; up to 500 ms for large travel |
| Toast | 200 to 400 ms; 200 to 250 ms with short travel for confirmations seen many times a day |
| Explanatory or marketing sequence | Longer when the sequence is the content |

Input feedback, menus, and tooltips stay under about 300 ms. Exits run shorter and travel less
than enters (a dropdown opening in 200 to 250 ms closes around 150 ms), unless leaving the
screen explains where something went. After the first tooltip in a group opens, open its
neighbors with no delay and no entrance.

## Scale and origin

- Small surfaces (tooltips, popovers, dropdowns) enter from `scale(0.96)` to `0.97`; large ones
  (dialogs, panels) from `0.98` to `0.99`, and exit with a smaller shift. Never `scale(0)`.
- Anchored overlays grow from their trigger. Dialogs stay centered.

## Easing

| Role | Curve |
| --- | --- |
| Enter, exit, respond to input | Strong decelerate: `cubic-bezier(0.23, 1, 0.32, 1)` |
| Move or morph on screen | Strong symmetric: `cubic-bezier(0.77, 0, 0.175, 1)` |
| Sheet or drawer travel | `cubic-bezier(0.32, 0.72, 0, 1)` |
| Color or hover change | `ease` |
| Constant motion (progress, marquee) | `linear` |

Built-in `ease-out` is weak for deliberate motion. Never use a slow-start curve (`ease-in`) for
an entrance or a response to input. For any other curve, use a published collection rather than
inventing control points.

## Springs

- Default to critically damped (`bounce: 0`) for UI swaps, indicators, and layout moves: for
  example `{ type: "spring", visualDuration: 0.3, bounce: 0 }`, `0.4` for indicators, `0.45` for
  drawers.
- Reserve `bounce` of `0.1` to `0.3` for drag releases, flicks, and playful rare moments.
- Springs can keep velocity through an interruption, which is why gestures use them. In Motion,
  use `visualDuration` or physics values for that: a spring resolved from `duration` starts from rest
  and ignores `velocity` (checked in 14.12.0). Color-only and opacity-only changes use a curve.

## Groups and gestures

- Stagger 30 to 80 ms per item and cap the total: past a handful, reveal the rest together. A
  stagger never blocks input.
- Where flick dismissal is intended, use release velocity as well as distance, and tune the
  threshold on a device. Position-only snaps use their declared distance.
- Past a boundary, resist with increasing friction instead of a hard stop.

## Interruption

An element that can change target while it is still moving must turn around from the value on
screen: use a transition or spring, not keyframes, which restart. Name what interrupts it
before calling keyframes a defect. A menu toggled twice or a toast swiped mid-entrance
qualifies. A newly arriving toast is a new element and restarts nothing; older toasts shifting
to make room are what must retarget. One-shot keyframes on something that never changes course
are fine.

## Closed and reduced states

- **Closed but mounted.** `opacity: 0` hides an element from the eye only. A panel resting at
  `scale(0.96)` still covers the page, takes clicks, and stays in the tab order. Add
  `visibility: hidden` to the closed state and `visibility` to the transition, so it flips after
  the exit; or keep the primitive's own hidden state. `pointer-events: none` alone leaves it
  tabbable.
- **Closing.** Until that flip, a fading panel still takes clicks and focus. Return focus and make
  it inert as the close starts, through the primitive or the `inert` attribute.
- **Native open state.** `[open]` and `:popover-open` stop matching as soon as the element
  closes, while its exit still plays. Keep only `display` and the motion endpoints there; layout
  such as `gap` or `flex-direction` placed there collapses on the way out.
- **Reduced motion has to win the cascade.** Match the specificity of the start and end states
  (`.menu[data-starting-style]`, not `.menu`), because that is where the travel lives. When that
  rule changes `transition-property`, restate the whole `transition`, or durations and
  `allow-discrete` pair with the wrong properties.

## Provenance

Curve values, duration bands, spring forms, and the closed-state, reduced-motion, and
interruption corrections adapt [emilkowalski/skills](https://github.com/emilkowalski/skills)
at `68bb9f8` (v2.1.0) and the earlier revisions listed in the catalog notices (MIT License,
Copyright 2026 Emil Kowalski; observed January 1, 2027). The showcase exception and the native
open-state note restate ideas from its open, unmerged pull request 86. Local departures: bands
are ranges, project tokens outrank them, critically damped springs are the default, and scale
never replaces a required layout change. Recheck when those upstream rules or browser support
change.
