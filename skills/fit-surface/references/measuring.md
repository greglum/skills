# Measuring fit

Read this during the **Measure the matrix** step. A screenshot suggests; a measurement decides. A break predicted from
source is a lead until it renders.

## Method

- Define one measurement helper in the page once per load and call it after each navigation.
  A client-side route change keeps the page, so one helper can sweep a whole section.
- For static geometry comparisons, set and record document and nested scroll positions before
  each independent case. Use the same scroll state for before and after.
- For interaction continuity, preserve the scroll produced by activation, overlays, dismissal,
  and focus return. After settling, measure the focused target against visible space and
  chrome. Keep any normalized geometry capture separate from this interaction proof.
- Quote the viewport (width by height), chrome state, theme, and observed scroll with every
  number.
- Horizontal fit: `document.documentElement.scrollWidth` against `clientWidth`, then each
  scroll container's `scrollWidth` against its `clientWidth`, then each element's right edge
  against its container's right edge less padding.
- Vertical fit: the surface's height against the height budget, and each bounded region's
  `scrollHeight` against `clientHeight`.
- Stability: test both load-time and post-interaction layout shifts with cache disabled on a
  throttled connection (Slow 4G) at mobile and desktop widths, not only on warm localhost. Record
  positions below dynamic controls (search boxes, result lists, validation messages, `"Copied!"`
  label swaps, growing numeric counters, late banners), exercise the interaction, and re-measure
  after refetch or response settlement. Fix the cause so final geometry is known beforehand
  (intrinsic image/SVG dimensions or `aspect-ratio`, metric-matched `@font-face` fallback
  overrides, sized skeletons/avatars, `tabular-nums`, keeping previous data during refetches);
  never mask a shift by hiding the page until loaded or fading moving content. Because the Layout
  Instability API misses CSS transforms, shifts inside cross-origin iframes, off-screen growth,
  and continuous-scroll timing nuances around `hadRecentInput`, pair API measurements with visual
  playback review and emit selector-only locators (never untrusted page text) in agent-read shift
  reports.
- Clipped text: compare the element's `scrollWidth` with its `clientWidth`, then confirm the
  full value is reachable by pointer and by keyboard.

## Observation traps

- **Wrong port.** A configured port is a request. If it is taken, the server picks another.
  Read the port it reports before calling the app broken.
- **Setup screens.** A sign-in, missing-credentials, or configuration page means the
  environment is not set up. It is not a layout finding.
- **Default tab only.** Driving routes by URL lands on each page's default tab. Enumerate
  in-page tabs, or state that only defaults were measured.
- **Unstyled harness.** A fixture page that skips the app stylesheet or theme setup leaves
  tokens undefined. Borders and backgrounds then look broken when they are not.
- **Overlay scrollbars.** On systems with overlay scrollbars the page scrollbar takes no
  width, so a box that fits there can overflow where scrollbars take 15 to 17 pixels. Measure
  where scrollbars take space, or subtract the width explicitly.
- **Stale composite.** A screenshot taken right after setting `scrollTop` from script can show
  the old frame. Trust the DOM over the image.
- **Hidden pane.** A background tab or hidden preview may not paint. Animation frames never
  fire and exiting overlays stay mounted. Bring it to the front, or measure synchronously.
- **Stale module.** After a large edit or a redeploy, the open tab can serve old code or dead
  chunk references that crash every route. Hard reload, and compare the served module with the
  file before concluding an edit did nothing. Inside an agent sandbox, macOS FSEvents can also
  deliver zero file-change events (and `CHOKIDAR_USEPOLLING=1` can be ignored when a bundler
  selects FSEvents first), requiring explicit polling configuration in the dev server.
- **False empty or error.** A first load can return auth errors and render empty states, and
  an HTTP 200 can carry an error body. Confirm real content rendered. Reload once before
  believing a blank page.
- **Input without activation.** A scripted `.click()` may miss pointer-event listeners; even
  real input can hit sticky chrome instead of the control. Preserve the original scroll-state
  observation, then use normal scrolling to expose the control. Confirm the intended pointer
  target or visible keyboard focus, activate it, and assert the expected state before measuring.
- **Wrong node.** A component ref can point at a wrapper rather than the node on screen.
  Measure from the scroll container that owns the element.
- **Console noise.** Errors from browser extensions are not application errors. Check the
  origin.
- **First-entry runner.** Passing several widths or themes does not prove the rig used them;
  a runner that reads only the first entry drops the rest and still exits 0. Find each
  requested viewport and theme in its output before counting the cell.

## State matrix

Select cases from the actual props, data contracts, and reachable branches before rendering.
Record why each axis applies or is skipped: quantity needs repeated items, variable text needs
a variable source, and a mode needs product support. Combine axes when the code couples them
or a measured failure warrants it; avoid a blind cross product. Include sibling pressure for
resizable or nested panels, not just viewport changes.

Cover every row that applies to the surface, at each box. First list each rendered field with
its real limit from the schema, types, API contract, or domain. Distinguish a verified
unbounded field from an unknown limit. An unknown limit is an evidence gap, not by itself a
UI defect or permission to restrict accepted data. Use plausible values while marking the
maximum unverified; report a defect when a supported value causes an observed failure.

- **Volume:** zero rows; zero because a filter excluded everything (different copy and
  actions); exactly one; enough to scroll several screens; more than one page, so paging,
  grouping, and totals engage together.
- **Shape:** the longest realistic string in every text field, with a wrap or truncate
  decision per field (a truncated fact stays reachable); every nullable field empty at
  once, with the record still identifiable; the largest, smallest, zero, and negative numbers
  and the earliest and latest dates where legal; accented, non-Latin, and emoji text where
  users can enter it; colliding values such as two people with one display name.
- **Lifecycle:** first load, with a placeholder that holds the final layout; refetch while
  reading, keeping scroll, selection, and expanded rows; request failure with a clear message
  and retry; an action in flight; an optimistic update that fails.
- **Permission:** each role that can reach the surface, including read-only. An unexplained
  disabled control is a finding.
- **Reading conditions:** 200% zoom; reduced motion, where a busy or saving state needs a cue
  that does not move once spinners stop; and right-to-left text where the product supports it.
- **Display modes:** when a surface has a new and a legacy mode, give each mode populated
  fixtures. A fixture missing the mode field can fall back to legacy, leaving the new mode
  seen only empty.

Reach each state by changing data where the surface receives it: the seed data, an existing
fixture harness, or a throwaway fixture that is removed before the work is handed back. Never
force a break by editing markup or styles. Import the actual component with its existing
providers and tokens. Confirm the intended fixture reached the rendered view; a refetch that
replaces it or missing provider is a harness failure. Hold loading and pending fixtures until
the observer advances them, instead of relying on a short timeout. Keep empty, one, and huge in separate fixtures so
one failure cannot mask another, and recheck every fixture after a fix, the ordinary one
included. Mark a state unreachable when none of those can produce it. Never submit real forms,
mutate real data, deploy, or change permissions to reach a state. Theme and viewport are user
state: record them first and restore them after.
