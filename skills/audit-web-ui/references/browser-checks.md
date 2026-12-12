# Browser checks

## Confirm what is running

Verify the checkout, build, address and actual port before reusing a local preview.
Automate only with bundled Chromium or a verified `CHROME_PATH` pointing to a test browser.
Reject installed Google Chrome, including aliases. Report launch failures without weakening
the sandbox. Save and restore viewport and theme. Close only browsers and servers you started.

If the app cannot load, try an existing local fixture or component harness. Verify the real
styles, fonts, theme setup, providers, wrappers and representative data. Limit fixture claims
to what it reproduces. Report missing access or setup. Never bypass sign-in, alter accounts,
change permissions or modify real data to reach a state.

## Exercise the selected cases

- **Navigation.** Follow the task with real pointer input and then keyboard alone. Check
  action order, visible focus, tab order, target size, accessible names and state. Open
  tabs, menus, popovers, drawers and panels explicitly. Record uninspected frames and
  shadow DOM, even on hidden hosts.
- **Focus.** Record the opener and expected return target before opening an overlay.
  Identify a logical successor if the opener disappears. Check Tab and Shift+Tab, then
  keyboard dismissal and settled focus. Test containment only for modal surfaces.
  If `document.activeElement` is `BODY`, check `document.hasFocus()` and page visibility.
  Browser controls or a background tab can take focus. Report an escape only if focus
  reaches a control behind the modal on a focused test page. Otherwise record the gap.
- **Forms and feedback.** Check labels, required fields, keyboard operation, errors,
  value retention and recovery. Use existing fixtures for pending and destructive states.
  In read-only modes, mark states that require submission as blocked. In execution, submit
  only with permission and only after verifying the fixture is isolated and has no external
  effects. Distinguish loading, empty, filtered-empty and error states. Check retry where safe.
- **Tables.** Use realistic long values and enough rows to scroll. Check row and column
  identity, keyboard access, sorting, filtering, grouping, paging and selection through
  refresh. Reach the last row and column. Preserve intentional scrolling when comparisons
  and controls remain accessible.
- **Layout.** Measure container and control edges in the DOM. Compare document `scrollWidth`
  with `clientWidth` and region `scrollHeight` with `clientHeight`. Record viewport dimensions,
  open panels, sticky bars, zoom and scroll positions. Reset page and nested scroll for
  static comparisons. Preserve interaction scroll when checking focus visibility.
- **Accessibility.** Inspect the browser's accessibility tree for roles, landmarks and
  heading order. Check whether changing status messages are exposed and field errors
  are linked to the affected controls. Verify actual announcements with assistive
  technology or mark them unverified. Run project checks and axe-core when available,
  including open overlays. Verify flags in context. Measure contrast from computed colors,
  transparency and state. Check reflow and reduced motion. Report automation, keyboard and
  assistive technology checks separately, including gaps.

## Rule out misleading observations

| Symptom | Check before reporting |
| --- | --- |
| Blank view or apparent success | Check actual content. A successful HTTP status can hide an error, redirect or missing fixture. Retry a cold load once. |
| Crash or unchanged repair | Hard reload, trace console origins and compare served modules to source. Rule out stale chunks and extension errors. Restart only your own preview. |
| Stuck control or overlay | Confirm the hit target, focus and resulting state. If painting stalls in a hidden preview, measure synchronously or use a visible test page. |
| Clipping or duplicates | Measure settled layout after scrolling. Check visible headings against the active tab, excluding visually hidden labels by size and computed clipping. |
| Clean sweep | Match each result to the actual route, tab, state, dimensions and theme. A runner can visit only defaults and exit successfully. |

Tie measurements to their matrix case. Screenshots illustrate appearance only. Exclude sensitive
data and preserve prior evidence by exporting only to a fresh destination when authorized.
