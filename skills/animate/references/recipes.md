# Recipes

Starting points for common components. Replace each literal value with the project's token
and each hand-built element with the project's primitive. The `--ease-*` and `--dur-*` names
below are placeholders for whatever the project calls them.

## Press feedback

```css
.pressable { transition: transform 140ms var(--ease-out); }
.pressable:active { transform: scale(0.97); }
```

Keep the scale subtle (0.95 to 0.98). Cards, tiles, tabs, and choices are pressable too, not
only buttons. Skip it on constant-tier controls.

## Anchored overlay: menu, popover, select

```css
.menu {
  /* in the base rule, so the layout survives the exit: gap, flex-direction, padding */
  transform-origin: var(--transform-origin); /* the primitive's trigger-side origin */
  transition: opacity 180ms var(--ease-out), transform 180ms var(--ease-out),
    display 180ms allow-discrete, overlay 180ms allow-discrete;
}
.menu:not([data-open]) { opacity: 0; transform: scale(0.96); }
@starting-style { .menu[data-open] { opacity: 0; transform: scale(0.96); } }
```

Use the primitive's open attribute and origin variable. Dismissal, focus return, and inert
state stay with the primitive. Without one, return focus and set `inert` the moment the menu
closes, or its items take clicks and focus during the fade. If the closed menu stays mounted, add
`visibility: hidden` to the closed rule and `visibility 180ms` to the transition.

## Tooltip

Delay the first open in a group (the project's hover-intent delay). Once one is open, open
neighbors instantly with no entrance so scanning a toolbar stays fast.

## Dialog

Fade the backdrop. Enter the panel from `scale(0.98)` and opacity, centered. Exit faster
than the entrance (with a smaller scale shift such as `0.99`). Focus moves on open, not when
the animation ends.

## Sheet or drawer

```css
.sheet { transition: transform 320ms var(--ease-drawer); }
.sheet:not([data-open]) { transform: translateY(100%); }
```

Percentage travel follows the sheet's own height. Leave along the same edge it entered.

## Toast

Use transitions, because a toast can be dismissed or swiped before it settles and older toasts
retarget to make room. (A new toast is a new element; it restarts nothing.) Enter and leave from
the stack's edge with translate and opacity. Swiping out follows the pointer,
then finishes from the displayed position using the component's dismissal and inertia policy.

## Disclosure (accordion, collapsible)

```css
.panel { display: grid; grid-template-rows: 0fr; transition: grid-template-rows 220ms var(--ease-out); }
.panel[data-open] { grid-template-rows: 1fr; }
.panel > .inner { overflow: hidden; }
```

Siblings must move, so this animates layout on purpose. Measure it on the longest real
content. Where supported, `interpolate-size: allow-keywords` with `height: auto` is an
alternative.

## List insert and remove

Enter from a small offset with opacity. When siblings should close the gap during an exit,
retain the outgoing row's displayed bounds outside normal flow and animate the siblings
toward their settled positions at the same time. Use the existing layout owner; preserve
focus and prevent interaction with the removed row. Wait for the fade only when the handoff
needs that order. Check intermediate geometry, not just endpoints. Skip the motion entirely
on frequent-tier lists.

## Group stagger

```css
.item { animation: rise 260ms var(--ease-out) both; animation-delay: calc(var(--i) * 40ms); }
@keyframes rise { from { opacity: 0; transform: translateY(6px); } }
```

Set `--i` per item and cap it so late items share the last delay. Content is interactive
while it arrives. Apply group choreography (`references/choreography.md`, linked from `SKILL.md`) for timing relationships and
the reduced-motion path.

## Selection indicator

Move one indicator element with `transform` between measured positions, or use the runtime's
shared-layout feature. For a color change under the indicator, a clipped duplicate of the
active label avoids a muddy crossfade.

## Hold to confirm

```css
.hold .fill { clip-path: inset(0 100% 0 0); transition: clip-path 200ms var(--ease-out); }
.hold[data-holding] .fill { clip-path: inset(0 0 0 0); transition: clip-path 2s linear; }
```

```js
function holdToConfirm(button, fill, confirmAction) {
  let timer = null;
  const listeners = new AbortController();
  const on = (type, handler) => button.addEventListener(type, handler, { signal: listeners.signal });

  function cancelHold() {
    clearTimeout(timer);
    timer = null;
    delete button.dataset.holding;
  }

  on("pointerdown", (e) => {
    if (timer !== null || !e.isPrimary || e.button !== 0) return;
    button.setPointerCapture(e.pointerId);
    fill.style.transition = "none"; // drop a draining fill back to empty
    getComputedStyle(fill).clipPath; // flush, so the next line starts from empty
    fill.style.transition = "";
    button.dataset.holding = "";
    timer = setTimeout(() => {
      cancelHold();
      if (button.isConnected) confirmAction(); // never act for a button that is gone
    }, 2000);
  });
  on("pointermove", (e) => {
    const r = button.getBoundingClientRect();
    const inside = e.clientX >= r.left && e.clientX <= r.right && e.clientY >= r.top && e.clientY <= r.bottom;
    if (timer !== null && !inside) cancelHold();
  });
  for (const type of ["pointerup", "pointercancel", "lostpointercapture", "blur"]) {
    on(type, cancelHold);
  }
  // The owner runs this on unmount; in React, return it from the effect.
  return () => {
    cancelHold();
    listeners.abort();
  };
}
```

The slow fill is the user's deliberate phase; release snaps back fast. Every way out runs
`cancelHold`: release, a browser takeover, lost capture, sliding off, lost focus, and unmount. A
missed one leaves a destructive timer running. Commit from the timer, never from `transitionend`:
browsers shorten a reversed transition, so it can fire early. Check the position on
`pointermove`, because capture stops `pointerleave`. Give keyboard users an equivalent path.

## Drag release

Follow the pointer one-to-one while held, using the owning primitive's pointer capture.
Define the commit threshold, snap destinations, cancellation and inertia policy first.
Give release one owner: the primitive's settle behavior or your custom animation. For a
custom settle, take over from the displayed position and prevent or stop the primitive's
competing momentum, boundary rebound, or snap. Use release velocity where the interaction
calls for a flick; cancel or retarget the settle on re-grab. Preserve page scrolling on
its intended axis, cancel a tap that becomes a drag, release capture on completion or
cancellation, and keep equivalent actions available without dragging. Ignore extra touch
points after the drag begins.

When other visuals follow a drag, derive them from the displayed position through tracking,
settling and re-grabbing. For a drawer, map its travel to the backdrop's opacity and clamp
the opacity at the endpoints, including during overshoot. Keep these visual values separate
from dismissal and focus state. In reduced motion, preserve any tracking needed to operate
the control and remove decorative travel and bounce under the project's policy.

This distinction is informed by [Motion's drag guide](https://motion.dev/docs/react-drag), observed October 23, 2026.
Publication dates and article reuse rights were not established. No example code or thresholds
are copied; the destination and inertia policy belong to the product.

Recheck when the gesture
primitive or reduced-motion policy changes.

In [Motion v14.9.1](https://github.com/motiondivision/motion/blob/v14.9.1/packages/motion-dom/src/gestures/drag/VisualElementDragControls.ts),
turning off `dragMomentum` zeros release velocity but leaves bounds and snap behavior.
Check the installed primitive before assuming its momentum flag disables the whole settle.

## Crossfade that will not settle

When two states visibly overlap mid-fade after timing is tuned, a brief small blur on both
(a few pixels) can merge them. Blur is paint work; check cost on the target devices.

## Living illustration

For an original hand-drawn or multi-part SVG spot illustration, route authoring and static
contract linting to `svg-illustration`; keep `animate` for canvas or UI-control motion. For a
drawn canvas or SVG subject on a rare-tier surface, such as an empty state or onboarding art,
give each subject one clock and compute every part as a pure function of its time. Split layers
at their pivots and rotate each at its pivot. Run idle loops on seeded phases with periods that
divide the loop length, so the loop closes without a jump. Frame 0 is a finished drawing, and
reduced motion freezes there. Pause the clock when the subject is off screen or the page is
hidden. Frequent-tier chrome around it stays still.

## Expressive rare-tier control

Only for explicitly requested delight on a `rare`-tier control (never frequent or constant
actions). Keep the native `<button>`, `<input>`, or form-associated control intact with focus,
keyboard activation, and immediate state commit when all effects are turned off. Keep the
control plain at rest and choreograph reactions into clear beats (anticipation, hit,
follow-through, settle) on a single shared steppable clock so headless frame strips can inspect
each beat without rAF throttling. Ensure decorative overlay canvases ignore pointer events and
do not break modals or `overflow: hidden` ancestors. Strip decorative particle/impact effects
under `prefers-reduced-motion` while keeping state feedback clear, and report stepped-frame
checks separately from real-speed playback, touch, and screen-reader testing.

Informed by `finktheartist/sakuga-vfx` at `c3dabb1739` (MIT, observed November 25, 2026);
original synthesis, no upstream code or art copied. Recheck if overlay stacking or reduced
motion policies change.

## View transition

```js
if (!document.startViewTransition) update();
else document.startViewTransition(update);
```

Name only the elements whose identity should carry across. The update itself must work
with no transition at all.

## Theme switch transition suppression

Switching themes fires every color, background, and border CSS transition simultaneously, causing
panels and controls to smear unevenly across frames. Disable transitions for the swap, flush
computed styles synchronously, and restore transitions on the next animation frame (or enable the
theme provider's built-in flag such as `disableTransitionOnChange` when present).

```js
function applyThemeWithoutSmear(applyTheme) {
  const sheet = document.createElement("style");
  sheet.textContent = "*, *::before, *::after { transition: none !important; }";
  document.head.appendChild(sheet);
  applyTheme();
  void window.getComputedStyle(document.documentElement).opacity;
  requestAnimationFrame(() => sheet.remove());
}
```

## Motion runtime traps

When the project uses Motion (`motion/react`), avoid these runtime pitfalls:

- **Skip state-swap mount entrances:** Set `initial={false}` on `AnimatePresence` around state
  swaps (tabs, toggles, mode switches) so initial render does not animate in. Omit
  `initial={false}` on intentional page-load entrances, and pass changing `key` props when
  children swap (`sync`, `wait`, or `popLayout` as layout requires).
- **Guard Motion JS props under reduced motion:** Global stylesheet `@media (prefers-reduced-motion: reduce)`
  resets do not stop Motion's inline JS animations. Wrap the surface in
  `<MotionConfig reducedMotion="user">` and branch explicitly with `useReducedMotion()` whenever
  animating `filter` or custom JS properties so reduced-motion users get a clean opacity crossfade.
- **Keep `layoutId` unique and free of conflicting mount props:** Scope every shared `layoutId`
  per item or pair (never reuse one ID across unrelated rows or tab groups). Omit `initial` and
  `exit` on `layoutId` elements so enter/exit transitions do not clash with layout projection,
  wrap the destination in `AnimatePresence` when the origin stays mounted, and pass differing
  visual values such as `borderRadius` via `animate` rather than CSS classes.
- **Measure inner content with `ResizeObserver`:** Put the `ResizeObserver` `ref` on an inner
  wrapper rather than the outer height-animated container. Provide an explicit initial height
  before mount (when measurement starts at `0`), and skip height interpolation when content
  mutates on every keystroke.
- **Match `LazyMotion` features to component capabilities:** With `<LazyMotion>` and `m.*`
  elements, `domAnimation` silently omits `drag` and shared `layoutId` behavior; load `domMax`
  whenever a tree uses gestures or shared-layout projection.
