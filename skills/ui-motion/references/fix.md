# Fix

Edits code, unless the user asked only for a diagnosis; then return each defect with its
location, cause, evidence, and proposed fix.

## 1. Trace the interaction

Follow the real state from the initiating action through pending, settled, error, and
interrupted states. Record the user's task, the motion's purpose, and how often it runs. Motion
that fails the gate in motion rules is removed rather than repaired (`references/remove.md`,
linked from `SKILL.md`).

Reuse the component's existing lifecycle and animation mechanism, and extend the shared
primitive when its other callers need the same invariant. Prefer CSS transitions or browser
animation APIs for simple motion. A film-only runtime exception does not extend to the rest of
an application. When `web-app-design` or a design file specifies motion, reproduce its values
exactly and leave unspecified elements static.

## 2. Settle geometry and state first

- Reserve the space content needs before crossfading it. Keep pending and settled layouts
  compatible, overlays anchored to their trigger, and reader position stable through refreshes.
- Drive loading and completion from the actual operation. A decorative timer cannot declare
  success or turn an unknown task into numeric progress.
- Preserve focus, selection, errors, retry, and interaction during a visual handoff. Every state
  must read correctly without motion.

## 3. Interrupt it

People close a menu while it is still opening; agents click once and wait. Interrupt at about
30% and 70% of the duration, on local or test data only. Sample computed `transform` and
`opacity` each frame: a jump is a change far larger than in the frames around it.

- Close while opening, open while closing, and toggle five times in a second. It ends in the
  state of the last input.
- Switch to a third item before the second settles.
- Press Escape halfway. It closes and focus returns to the trigger.
- Click the page behind a closing overlay. The click lands.
- Grab a moving drawer and let go. It follows the pointer and keeps its speed.

| What you see | Likely cause | Fix |
| --- | --- | --- |
| Jumps to fully open, then closes | Keyframes restart from their first frame | A transition between two states, with `@starting-style` or the primitive's start attribute |
| Restarts from zero on each click | A changing `key`, or initial values applied again | Keep the element mounted and change its state |
| Clicks ignored until it ends | An `isAnimating` guard or disabled trigger | Commit state on input; delete the guard |
| New content waits for the old to leave | A sequential exit mode | Overlap them, unless the order explains something |
| Page blocked after closing | The fading overlay still takes clicks | Make it `inert` and return focus as the close starts |
| Vanishes or sticks after quick toggles | A stale timer or completion event | Cancel it on every change; check current state before unmounting |
| Drawer stops dead on release or re-grab | A curve, or a Motion spring given `duration`, starting at zero speed | A spring from the displayed position and velocity (motion rules, Springs) |
| Menu content collapses on the way out | Layout styles on `[open]` or `:popover-open` | Move them to the base rule |
| Theme change smears colors | Every color transition fires at once | Suppress transitions, flush styles, restore on the next frame |

Use the component library's own way of doing this before writing one. Keep an exiting overlay
mounted until its exit finishes, pairing its entry and exit state hooks with explicit
reduced-motion handling. Name the animated
properties, reuse the product's tokens, and never let an animated transform erase a layout
transform on the same element. Honor a draggable surface's declared snap policy: a position-only
snap ignores velocity, while a flick policy hands the release velocity to the landing point
(`animate` holds the full drag contract).

For stutter, dropped frames, or motion that slows under load, follow
`references/performance.md` before changing drivers or adding compositor hints. Use its
lifecycle checks for any continuous canvas or GPU effect, even without reported stutter.

## 4. Check access

Follow the product's reduced-motion contract and check the computed result, not just the media
query. A generic fade must not override a deliberate policy that removes motion. Keep focus and
keyboard actions usable throughout, using the existing accessible overlay primitive for focus,
dismissal, and mounting. Scope hover motion to `(hover: hover) and (pointer: fine)`; touch and
keyboard users still need visible feedback.

## 5. Verify in the running app

Follow `references/rendered-review.md`, then repeat step 3 on every fix at normal speed and
slowed down, with reduced motion on and off. Run the project's required gates. If a change fails
a gate or degrades a frame trace, revert it or report the regression. Finish when the requested
behavior and gates pass, or name the blocker and the evidence needed to settle it.

Report one row per defect:

| Where | Interrupted by or seen when | What happened | Fix |
| --- | --- | --- | --- |
| Account menu | Closing at 30% | Jumped to fully open, then closed | Keyframes to transition (`menu.css:14`) |

Then list what you tried that held up, and what still needs a finger on a real phone.
