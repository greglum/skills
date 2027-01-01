# Remove

Edits code, but only to subtract. Each existing animation must earn its place; "it is already
there" is not a reason to keep it. Deleting everything is also wrong: motion that bridges a
jarring change stays.

Only delete a property or effect, or shorten what is there. Never add a property, replace one
effect with another, change a curve, or retune a spring; those go to `fix`. Motion that should stay but is badly
built goes in the report for `fix`. Removing a dependency needs the user's approval.

## Judge each animation

Take the first line that applies:

1. Opened by a keyboard shortcut, or `constant` tier: **delete**.
2. On data the user reads or acts on: **delete**, unless it shows a real change in value.
3. No purpose from the gate: **keep** only as delight at a `rare` moment, otherwise **delete**.
4. `frequent` tier: **reduce** to near-instant feedback.
5. Over its duration band, or a slide or scale on top of a fade that already carries the
   meaning: **reduce**.
6. Otherwise **keep**.

Marketing pages may keep explanation and one hero entrance. Scroll reveals repeated on every
section fail: they hold content back from people who scroll quickly.

Reduce means less of the same motion: drop the scale, slide, or shadow and keep the fade already
there, shorten the duration on the same curve, tighten a stagger, or run a loop once. If what is
left no longer carries its purpose, delete it.

Look first at command palettes and shortcut-opened menus, tab and route changes, hover lift on
rows and cards, scroll reveals, infinite pulses and glows, charts and counters that replay on
mount, spinners and shimmer on work that finishes in under about 300 ms, and `transition: all`.

## Check what depends on it

Removal is not find-and-replace. Check each of these before deleting:

- **Hidden start states.** An element that begins at `opacity: 0` stays invisible once its
  animation is gone. Remove the start state with the animation.
- **Code that waits.** `animationend`, `transitionend`, exit callbacks, and timers sized to a
  duration. Move necessary state, focus, and unmount work to the non-animated lifecycle; do not
  just delete the callback or assume it still fires. Confirm the operation finishes when no
  animation event occurs.
- **Layout animation hiding a jump.** If removal exposes a shift, keep the animation and report
  the shift for `fix`.
- **Tests and selectors** that wait on animation classes or durations.

Then delete what the removals orphaned: unused keyframes, utilities, tokens, variants, empty
presence wrappers, and motion elements with no motion props. Search for every removed name.

Then run the project's required gates. In the running app, open and close each touched surface,
with reduced motion too: content is visible, focus returns, and nothing waits for a missing
event. Report a check that fails or cannot run.

## Report

| ID | Location | Was | Now | Deciding line |
| --- | --- | --- | --- | --- |
| D1 | `CommandMenu.tsx:24` | 200 ms scale and fade | Deleted | Keyboard |

List what you kept and the purpose that saved it, motion left for `fix`, orphaned code removed,
and any dependency worth dropping.
