# Review

Read-only. Grade motion against a strict bar: default to flagging; approval is earned. Values
come from the project's tokens, then from motion rules (`references/motion-rules.md`, linked
from `SKILL.md`).

## Procedure

1. **Bind scope.** A diff (stated base to head, or the working tree), named files or surfaces,
   or rejected candidates handed over by `find`. With nothing named, use the current branch's
   diff. If it holds no motion code, report `no motion in scope` with the searched paths and
   **Approve**. For a film driven by one timeline, review only its controls, focus, reduced
   motion, and cost; durations and holds belong to `motion-film`.
2. **Inventory every motion in scope:** CSS transitions, animations, and keyframes; inline
   styles, CSS-in-JS, and utility classes (`duration-[...]`); runtime props; Web Animations
   calls; view transitions; frame loops; gesture handlers. Give each a trigger, properties,
   timing, and frequency tier.
3. **Judge each one** against the standards below.
4. **Check the render when you can** through `references/rendered-review.md`.
5. **Decide** by the severity mapping, never by overall impression.

## Ten standards

Each miss is **Block** or **Fix**. **Polish** covers non-blocking cohesion, crossfade masking,
stagger tuning, and token consolidation.

1. **Justified.** Every motion names one purpose from the gate. **Block** miss:
   motion with no valid purpose whose only effect is looking busy.
2. **Frequency-appropriate.** Constant-tier actions and keyboard shortcuts do not animate;
   frequent actions get near-instant feedback or nothing. **Block** miss: motion on a
   keyboard-shortcut or constant-tier action, or a frequent transition that delays repeated
   work.
3. **Responsive curve.** Entrances and responses to input decelerate and start fast. **Block**
   miss: `ease-in` or a slow-start curve on a deliberate entrance or input response.
4. **Short.** Input feedback, menus, and tooltips finish under about 300 ms; dialogs, sheets,
   drawers, and toasts under about 500 ms unless a deliberate reason is stated. **Block** miss:
   unjustified motion exceeding those thresholds.
5. **Physical origin.** Anchored overlays grow from their trigger; dialogs stay centered;
   nothing grows from a point. **Block** miss: `scale(0)` entrance, or a trigger-anchored
   overlay scaling from the wrong origin. **Fix** miss: an unjustified pre-scale below about
   `0.9` on UI chrome that reads as a zoom instead of a surface arrival.
6. **Interruptible.** Rapidly triggered and gesture-driven motion retargets from the value on
   screen. **Block** miss: an element that changes target mid-motion and restarts or cannot be
   interrupted, a release violating its declared snap or inertia policy, or a canceled drag that
   commits an action. Name what interrupts it: a new toast arriving does not restart the others,
   and a one-shot keyframe entrance is fine. A position-only snap can deliberately ignore release
   velocity.
7. **Cheap to render.** Prefer `transform` and `opacity` (eligible for compositing, though the
   actual driver and browser decide). Layout animation is a measured exception, never replaced
   by scaling because scale does not move siblings. **Block** miss: `transition: all`;
   animating `top`, `left`, `width`, or `margin` with a simple transform equivalent and no
   measured need; updating an inherited custom property per frame to move many children; or a
   runtime shorthand whose installed version runs every frame on the main thread while busy.
   Check the version first: Motion accelerates independent transforms (`x`, `y`, `scaleX`) from
   14.2.0, while `layout` and `layoutId` still need the main thread. **Fix** miss: an animated
   transform that overwrites a layout transform.
8. **Accessible.** Reduced motion follows the project's contract; absent one, travel and
   scale go while short opacity or color changes carrying meaning stay. Hover motion is gated
   to `(hover: hover) and (pointer: fine)`. Focus stays visible and correct; opacity alone
   does not hide. **Block** miss: travel with no reduced-motion handling; motion that delays a
   semantic action, leaves hidden controls tabbable/clickable, or breaks focus; or persistent
   automatic motion (>5 s alongside other content) lacking its WCAG 2.2.2 pause, stop, or
   hide control ([W3C criterion and examples](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html),
   tested independently of reduced motion). **Fix** miss: ungated hover motion.
9. **Asymmetric where intent differs.** A deliberate phase (press and hold, destructive
   confirm) is slow; the system's answer is fast. Overlays, modals, dropdowns, and panels
   close faster and quieter than they open, with no overshoot or close delay; reversible
   single-axis swaps (sliding tabs, accordions, side-by-side pages, icon or text swaps) stay
   symmetric. Hover-in is direct and fast while hover-out may settle more softly, with zero
   hover-out delay and transitions covering every property that changes on hover so nothing
   snaps. **Fix** miss: symmetric timing on a press-and-hold, a release as slow as the hold,
   an overlay exit slower or bouncier than its entrance, a delayed close or hover-out, or a
   hover state that snaps an untargeted property.
10. **Cohesive and owned.** Motion uses the product's tokens, matches its character (dense
    tool stays crisp; playful product can bounce more), shares one timing family, and lives
    in the component that owns the state. Match motion tokens by what the motion does, never
    by the nearest numeric value: a 300 ms modal close maps to the project's close token, not
    a numerically closer slow token; leave values with no matching token usage untouched. Its
    animations and listeners end with that owner.
    **Block** miss: an animation, listener, or completion that outlives its owner or
    overwrites newer state. **Fix** miss: hard-coded values where tokens exist, a parallel
    token set, an exit leaving by a different path than its entrance, or a stagger whose total
    time delays the last item noticeably. **Polish** opportunity: cohesion with character,
    crossfade masking, stagger tuning, or token consolidation.

When unsure whether motion feels right, the strongest recommendation is often to delete it.

## Propose fixes that work as written

People paste the **Change** column. Prefer the earliest move that resolves the finding: delete
the motion, reduce it, fix the curve, fix the origin, make it interruptible, use cheaper
properties, make timing asymmetric, then polish. Then check that the change:

- uses the project's token, or the literal curve when there is none. An undefined `var()` makes
  the whole `transition` invalid;
- does not leave a hidden element taking clicks or focus. Replacing `scale(0)` with
  `scale(0.96)` needs the closed-state rule in the same change, not in a note below it;
- does not leave an element stuck at `opacity: 0` after its animation is deleted.

Claim only what the code shows. When a finding depends on how something is mounted or triggered,
state the assumption.

## Report

**Findings**, one row each, most severe first:

| ID | Severity | Location | Current | Change | Why |
| --- | --- | --- | --- | --- | --- |
| R1 | Block | `Menu.css:12` | `transition: all 300ms ease-in` | `transition: opacity 180ms var(--ease-out), transform 180ms var(--ease-out)` | `all` animates unintended properties; a slow start delays the response |

**Verdict:** **Block** if any Block finding remains; otherwise **Approve**, listing open Fix and
Polish rows. Then give leads, unverified behavior, and the feel checks only a person can settle.
