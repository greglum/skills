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
- **Capture the pointer.** Call `el.setPointerCapture(e.pointerId)` on `pointerdown` and release
  on `pointerup` or `pointercancel` so tracking holds even when the cursor or finger leaves the
  element bounds. Ignore secondary touch IDs once an active pointer owns the drag.
- **Keep a short sample buffer and small hysteresis.** Commit to a drag only after passing a
  small threshold (around `8px` to `10px`), cancel pending tap state, and keep the last few
  `(position, timestamp)` samples.
- **Decide from the last move, not an average.** Averaging over `~100ms` hides a quick change of
  direction, so a flick back to cancel still reads as forward. Use the speed of the latest move
  for the commit decision, and zero if it came more than about `50ms` before release: a resting
  finger sends no moves. Motion's `info.velocity` is such an average.
- **A flick must point the way out.** A flick back cancels, even past the distance threshold.
- **A cancelled gesture is not a release.** `pointercancel` means the browser took over, usually
  to scroll. Return to rest and skip the distance and velocity tests. Motion calls `onDragEnd`
  for it too, so check the event type.

```js
let activeId = null;
let startOffsetY = 0;
const samples = [];

el.addEventListener("pointerdown", (e) => {
  if (activeId !== null) return;
  activeId = e.pointerId;
  el.setPointerCapture(activeId);
  startOffsetY = e.clientY - currentLiveY();
  samples.length = 0;
  samples.push({ y: e.clientY, t: e.timeStamp });
});

el.addEventListener("pointermove", (e) => {
  if (e.pointerId !== activeId) return;
  samples.push({ y: e.clientY, t: e.timeStamp });
  if (samples.length > 5) samples.shift();
  setTransformY(e.clientY - startOffsetY);
});

// px/ms of the last move; 0 when the pointer rested before lifting.
function lastMoveVelocity(now) {
  const [a, b] = samples.slice(-2);
  if (!b || now - b.t > 50) return 0;
  return (b.y - a.y) / Math.max(b.t - a.t, 1);
}

const endDrag = (e) => {
  if (e.pointerId !== activeId) return;
  activeId = null;
  if (el.hasPointerCapture(e.pointerId)) el.releasePointerCapture(e.pointerId);
  if (e.type === "pointercancel") return settle(restY, 0); // not a release
  release(lastMoveVelocity(e.timeStamp)); // distance and direction policy lives here
};
el.addEventListener("pointerup", endDrag);
el.addEventListener("pointercancel", endDrag);
```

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
- **Response (settle speed):** Typical UI settle response is `0.3s` to `0.4s`. A spring has no
  fixed duration; settle time follows distance, initial velocity, and response.

Default to critically damped for normal UI transitions, repositioned surfaces, and non-flick
swaps. Reserve overshoot for momentum releases, physical flicks, or explicit playful moments.

```js
import { animate } from "motion";

// Default UI settle: critically damped, no overshoot
animate(el, { y: 0 }, { type: "spring", bounce: 0, duration: 0.35 });

// Flick or throw release: slight bounce only after momentum input
animate(el, { y: targetY }, { type: "spring", bounce: 0.2, duration: 0.4, velocity: releaseVy });
```

## 5. Velocity handoff, momentum projection, and rubber-banding

- **Hand off release velocity.** Convert the last-move velocity to `px/s` and pass it as the spring's initial velocity. Libraries expecting **normalized relative velocity**
  (instead of raw `px/s`) divide by remaining travel:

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
