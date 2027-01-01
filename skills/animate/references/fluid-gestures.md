# Fluid gesture physics

Web-platform mechanics for direct manipulation, interruptible springs, and momentum release.
Apply the project's existing gesture primitive, motion runtime, tokens, and accessibility rules
first; use this reference to connect pointer tracking, release physics, and mid-flight reversal
into one continuous owner.

## 1. Immediate press response and latency removal

- **Show visual press feedback on pointer-down, not release.** Waiting for `click` or pointer-up
  makes tappable controls feel sluggish. Keep semantic or destructive commits on normal
  activation (`click` / release), while keeping visual press state on `:active` or `pointerdown`.
- **Remove avoidable input waits.** Add `touch-action: manipulation` on tappable controls so
  touch browsers do not wait for a double-tap zoom gesture before dispatching `click`. Audit
  artificial debounces, delayed press classes, and transition delays on the input path.
- **Update continuously while held.** Move drawers, sliders, and swipe rows 1:1 with the pointer
  throughout the drag rather than animating only after release.

```css
.control {
  touch-action: manipulation;
  transition: transform 120ms var(--ease-out); /* decelerate token */
}
.control:active {
  transform: scale(0.97);
}
```

## 2. Direct 1:1 tracking and grab offsets

A dragged surface should stay anchored to the exact point the user grabbed.

- **Preserve the initial grab offset.** Measure pointer position relative to the element's live
  origin on `pointerdown` so grabbing near an edge never snaps the element's center under the
  finger.
- **Capture the pointer.** Call `el.setPointerCapture(e.pointerId)` on `pointerdown` so tracking
  holds when the finger leaves the element. The browser releases it on `pointerup` and
  `pointercancel`. Ignore other pointers while one owns the drag.
- **Use a small threshold.** Commit to a drag only after about `8px` to `10px`, then cancel the
  pending tap. A press that never passes it is a tap, whatever its speed.
- **Decide from the last move, not an average.** Averaging over `~100ms` hides a quick change of
  direction, so a flick back to cancel still reads as forward. Use the speed of the latest move
  for the commit decision, and zero if it came more than about `50ms` before release: a resting
  finger sends no moves. Motion's `info.velocity` is such an average.
- **A flick must point the way out.** A flick back cancels, even past the distance threshold.
- **A cancelled gesture is not a release.** `pointercancel` means the browser took over, usually
  to scroll, and capture can also be lost on its own. Return to rest and skip the distance and
  velocity tests. Motion calls `onDragEnd` for a cancel too, so check the event type.

```js
const SLOP = 8;
let activeId = null;
let dragging = false;
let startY = 0;
let grabOffset = 0;
let last = null; // position and time of the last real move
let velocity = 0; // px/ms of that move

el.addEventListener("pointerdown", (e) => {
  if (activeId !== null || !e.isPrimary || e.button !== 0) return;
  activeId = e.pointerId;
  dragging = false;
  el.setPointerCapture(activeId);
  const y = currentLiveY();
  stopSettle(y); // cancel the running animation and hold what is on screen
  startY = e.clientY;
  grabOffset = e.clientY - y;
  velocity = 0;
  last = { y: e.clientY, t: e.timeStamp };
});

el.addEventListener("pointermove", (e) => {
  if (e.pointerId !== activeId) return;
  const dy = e.clientY - last.y;
  const dt = e.timeStamp - last.t;
  if (dy !== 0) {
    // Moves sharing a timestamp have no measurable speed, but a reversal still has to count.
    // The 8ms floor keeps bunched events from reading as a flick.
    if (dt > 0 || dy * velocity < 0) velocity = dy / Math.max(dt, 8);
    last = { y: e.clientY, t: e.timeStamp };
  }
  if (!dragging) {
    if (Math.abs(e.clientY - startY) < SLOP) return;
    dragging = true;
    grabOffset += e.clientY - startY; // start from here, so the surface does not jump
  }
  setTransformY(e.clientY - grabOffset);
});

const endDrag = (e) => {
  if (e.pointerId !== activeId) return;
  activeId = null;
  // A tap, a browser takeover, or lost capture goes back to rest.
  if (!dragging || e.type !== "pointerup") return settle(restY, 0);
  const rested = e.timeStamp - last.t > 50;
  release(rested ? 0 : velocity); // distance and direction policy lives here
};
for (const type of ["pointerup", "pointercancel", "lostpointercapture"]) {
  el.addEventListener(type, endDrag);
}
```

On touch, set `touch-action` to leave the other axis to the browser (`pan-x` for this vertical
drag), or it takes the gesture over. Stop the settle and drop the listeners on unmount.

## 3. Interruptibility and 2D axis separation

Every gesture-driven transition must remain grab-able and reversible at any point in flight.

- **Never block input during settle.** A user grabbing a closing sheet or moving card must
  reclaim 1:1 control immediately instead of waiting for the previous animation to complete.
- **Start from the live rendered state.** On re-grab or rapid toggle, read the current on-screen
  transform (not the logical destination state) so retargeting never jumps visually.
- **Avoid fixed timelines for draggable UI.** CSS `@keyframes` and fixed-curve transitions do
  not preserve live velocity across mid-flight reversals. Use a spring solver that carries the
  active velocity into the new target so reversals blend smoothly instead of hitting a sharp
  stop.
- **Decompose 2D drags into X and Y springs.** Running one scalar spring over 2D distance couples
  orthogonal speeds awkwardly; animate X and Y with independent springs so each axis carries
  its own release velocity.

## 4. Critically damped springs by default

Think of springs through two perceptual controls rather than raw physics coefficients:

- **Damping ratio (overshoot):** `1.0` (`bounce: 0` in Motion) settles cleanly with zero
  overshoot. Values below `1.0` (`~0.8` damping ratio, or `bounce` around `0.1` to `0.2`)
  overshoot and oscillate before settling.
- **Response (settle speed):** Typical UI settle response is `0.3s` to `0.4s`. A spring that
  carries velocity has no fixed end; settle time follows distance, velocity, and response.

Default to critically damped for normal UI transitions, repositioned surfaces, and non-flick
swaps. Reserve overshoot for momentum releases, physical flicks, or explicit playful moments.

```js
import { animate } from "motion";

// Default UI settle: critically damped, no overshoot
animate(el, { y: 0 }, { type: "spring", bounce: 0, visualDuration: 0.35 });

// Flick or throw release: slight bounce only after momentum input
animate(el, { y: targetY }, { type: "spring", bounce: 0.2, visualDuration: 0.4, velocity: releaseVy });
```

Use `visualDuration`, or `stiffness`, `damping`, and `mass`, wherever velocity has to carry. In
Motion 14.12.0 a spring resolved from `duration` starts from rest and ignores `velocity`.

## 5. Velocity handoff, momentum projection, and rubber-banding

- **Hand off release velocity.** Convert the last-move velocity to `px/s` and pass it as the
  spring's initial velocity. Libraries expecting **normalized relative velocity** (instead of raw
  `px/s`) divide by remaining travel:

```js
// Normalized initial velocity (guard remaining === 0 before dividing)
const remaining = targetValue - currentValue;
const relativeVelocity = Math.abs(remaining) > 1e-3 ? gestureVelocity / remaining : 0;
```

  Runtimes like Motion accept raw `px/s` directly via `velocity`.

- **Project momentum to choose the snap target.** Instead of snapping purely from release
  position, project where exponential deceleration would carry the surface, pick the closest
  valid snap point to that projected landing spot, and animate there with the release velocity:

```js
// Exponential-decay projection (decelerationRate ~ 0.998 for scroll feel, ~ 0.99 for tighter snaps)
function projectMomentum(velocityPxPerSec, decelerationRate = 0.998) {
  return ((velocityPxPerSec / 1000) * decelerationRate) / (1 - decelerationRate);
}

const projectedY = currentY + projectMomentum(releaseVy, 0.998);
const snapTarget = pickNearestSnapPoint(projectedY, snapPoints);
```

- **Rubber-band past boundaries.** When dragging beyond min/max limits, resist progressively
  rather than clamping to a rigid stop:

```js
function rubberband(overshoot, dimension, coeff = 0.55) {
  return (overshoot * dimension * coeff) / (dimension + coeff * Math.abs(overshoot));
}
```

## 6. Spatial consistency and reduced motion

- **Symmetric paths and trigger origins.** Dismiss along the edge an element entered from, and
  set `transform-origin` toward the trigger element for anchored popovers and sheets.
- **Reduced motion.** Under `prefers-reduced-motion: reduce`, keep the direct 1:1 tracking
  needed to operate a control, strip elastic overshoot and long travel, and swap decorative
  movement for a brief opacity crossfade.
