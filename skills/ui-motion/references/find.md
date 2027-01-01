# Find

Read-only. Sweep an interface for state changes that motion would make clearer, and reject the
rest. The result is a short ledger that `animate` can build from row by row without re-deciding
why each row exists. Most candidates fail. "Nothing here earns motion" is a valid result.

## Procedure

1. **Bind scope.** Use what the user named; otherwise the app's interactive UI. Note the token
   source, each motion runtime and version, the reduced-motion policy, and the product's
   character: a dense work tool earns less and subtler motion than a consumer or marketing
   surface.
2. **Map frequency** for every surface you will judge, and whether it is keyboard-initiated,
   using the tiers in motion rules (`references/motion-rules.md`, linked from `SKILL.md`).
3. **Sweep every seam class** in the hunt list. Each has candidates with `file:line` evidence or
   is cleared with what you searched; clear classes with no matching surface together.
4. **Gate every candidate.** The first failure rejects it and names the reason: tier, purpose,
   duration band, then function. Motion must not delay an action, hide state, or move a target
   under the pointer. If the jar comes from layout shift, missing reserved space, or untruthful
   loading state, record a non-motion fix instead of masking it. If a primitive already animates
   the moment, record it as covered.
5. **Rank and cap.** Order survivors by clarity gained for the least change. Keep at most 7 rows
   for an app and 3 for a single view.

## Hunt list

- **Feedback gaps:** pressable controls with no pressed state; async actions with no pending
  state. Pending motion must follow the real operation, never a timer.
- **Teleporting content:** conditional renders, swapped panels, route content, list inserts
  and removals, disclosures that snap open.
- **Missing spatial link:** menus, popovers, and tooltips with no origin at their trigger;
  sheets and toasts that leave differently from how they arrived; selection indicators that
  jump between tabs or segments.
- **Group arrivals:** an occasional-tier grid or list that appears all at once. A stagger
  must stay short in total and never block input.
- **Gesture seams:** drag or swipe that jumps on release, violates its declared snap or
  inertia policy, or hits an unintended hard stop at its bounds.
- **Rare moments:** first run, empty states, success, and completion rendered flat.

Useful searches: `{open &&` and similar conditional renders, `hidden` or `display: none`
toggles, `aria-expanded`, `<details>`, `.map(` over lists that change, pointer and drag
handlers, empty and success components, router outlets. Search `transition`, `@keyframes`,
`animate`, and the runtime's components first so you do not propose what already exists.

## Ledger format

**Inventory and coverage:**

- **Scope:** searched paths and product character.
- **Token source:** file path (or `none`).
- **Runtimes:** installed motion libraries and versions (or `none`).
- **Reduced-motion policy:** contract location (or `none`).
- **Cleared hunt classes:** each empty seam class and the searches run to clear it.

**Opportunities**, ordered by leverage:

| ID | Location | Today | Purpose | Tier | Proposal | Owner | Confidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A1 | `Toast.tsx:41` | New toasts appear with no transition | Bridging a jarring change | Occasional | Enter and exit from the stack edge with translate and opacity; `--duration-overlay`; retarget on rapid adds; reduced motion keeps a short fade | `ToastViewport` | High |

A proposal names the trigger, what moves, the properties, origin or path, the timing token
(or a band when the project has none; `animate` picks the exact value), interruption
behavior, and the reduced-motion variant. Owner is the component or primitive to change.

**Rejected candidates:** location, what was considered, and the gate that rejected it. List
defective existing motion once, with `file:line`, `current motion`, and `suspected defect`, so
`review` or `fix` can start from it. There is no minimum count.

**Non-motion fixes:** geometry or state defects found during the sweep.

**Verdict:** one paragraph on how much motion this interface needs, the highest-leverage row, and
what source alone cannot judge. Rows are built with `animate`.
