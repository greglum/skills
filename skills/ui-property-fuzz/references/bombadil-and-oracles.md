# Bombadil specs and oracles

Use this when step 2 or 3 of the skill writes a spec, a fallback generator, or
a replay check. Package: `@antithesishq/bombadil`. Run it only when it is
already installed. Confirm flags with `bombadil browser --help` on that
install. The shrink command is experimental upstream and was read from the
manual on 2026-12-06.

## Spec language

Import operators from `@antithesishq/bombadil`. If a name below is missing from
the installed exports, use the name that install actually exports.

`extract(fn)` runs in the browser on each captured state. The argument's
`document` and `window` are the page's. The return value must be JSON. Read it
later as `cell.current` inside a thunk.

`always(thunk)` holds in this state and every future state. `eventually(thunk)`
holds in this state or some future state, and `.within(N, "seconds")` bounds how
long an `eventually` check waits before failing. `next(thunk)` holds in the next
state. `now(thunk)` is the one-state formula. Join formulas with `.and`,
`.or`, `.implies`, and `not`. A thunk is required because the check runs again
on later states.

Re-export the defaults you want to keep. A full re-export is
`export * from "@antithesishq/bombadil/browser/defaults"`. Selective exports
drop a default that fights the scenario, such as `reload` during a draft test.
Default properties live in `@antithesishq/bombadil/browser/defaults/properties`
and include `noConsoleErrors`, `noUncaughtExceptions`, and
`noUnhandledPromiseRejections`. Default actions live in
`@antithesishq/bombadil/browser/defaults/actions`. `clicks` and `reload` are
two of them. Read that module before naming any other action.

```typescript
import { always, eventually, extract, now } from "@antithesishq/bombadil";

export {
  noConsoleErrors,
  noUncaughtExceptions,
  noUnhandledPromiseRejections,
} from "@antithesishq/bombadil/browser/defaults/properties";

export { clicks, reload } from "@antithesishq/bombadil/browser/defaults/actions";

const alerts = extract(
  (state) => state.document.querySelectorAll("[role='alert']").length,
);

export const singleAlert = always(() => alerts.current <= 1);

const pending = extract((state) =>
  Boolean(state.document.querySelector("[data-submit-pending]")),
);
const saved = extract((state) =>
  Boolean(state.document.querySelector("[data-save-confirmed]")),
);

export const saveSettles = always(
  now(() => pending.current).implies(
    eventually(() => saved.current).within(5, "seconds"),
  ),
);
```

## Commands

Exploration stays on the start URL's scheme, host, and port. `--allow-url`
takes Chrome match patterns and replaces that implicit boundary. Include the
origin in the list when it should remain allowed. `--output-path` parents must
already exist. For one test, the path is the trace file. For fuzz, it is a
file base: `run.bin` writes `run-0.bin`, `run-1.bin`, and so on.

```bash
bombadil browser test "$URL" spec.ts --headless --exit-on-violation --time-limit=2m --output-path "$RUN/trace.bin"
bombadil browser fuzz "$URL" spec.ts --headless --exit-on-violation --time-limit=5m --output-path "$RUN/run.bin"
bombadil browser shrink "$URL" spec.ts --headless --trace "$RUN/trace.bin" --output-path "$RUN/shrunk.bin" --output-path-overwrite
```

Repeat the test or fuzz boundary and browser flags on shrink. `--trace` is a
file, not a directory. `--time-limit` takes a number plus `s`, `m`, `h`, or
`d`. `--calibration-runs` and `--confirmation-runs-max` are for a violation
that does not reproduce on every replay. Omit them until a replay flakes.

Bombadil launches the browser it manages. Do not point that run at installed
Google Chrome.

## Oracle patterns

Prefer a property the product already promises. The Playwright sequences below
are the deterministic form. Use them as the shrink check, and as the Bombadil
property's meaning.

### Draft survives a tab or route change

Property: a non-empty composer value is still there after leaving the composer
and coming back, unless the trace itself contains a later edit that replaces
it.

Extract the composer value and the active tab or `location.pathname`. An
`always` thunk sees the current sample. Keep the first non-empty composer
value in the extractor, which the manual runs once per captured state, and
fail when a later visit to that route shows a different value without an
intervening edit. If the fuzzer can clear the field as an ordinary action,
this property false-fails. Prefer the scripted sequence when the sentinel
must stay under the test's control.

Playwright sequence: fill a sentinel, switch tab or route, switch back, read
the field. Exit `1` when the value differs; exit `0` when it matches or the
candidate trace does not reach the field.

### Modal and Back

Property: while a dialog is open, focus stays inside it. Back or Escape
either closes it and returns focus to the opener, or leaves it open on the
same URL. The opener control is still in the document. The page underneath
does not navigate away and drop the trigger.

Extract dialog presence, the active element's identity, and
`location.href`. `always` the focus rule. `eventually` the closed-or-stable
rule after a Back action.

Playwright sequence: open the dialog, press Escape, then go Back once. Fail
if the URL changes to an unexpected document or the opener is gone while the
dialog is closed.

### Double submit

Property: two submits of the same form before the first response settles
create one persisted id. The second result is that same id, a disabled
control, or a visible already-sent state.

Extract the visible result ids. `always` that the count for this submission
is at most one.

Playwright sequence: click the submit control twice without waiting for
navigation. Count new rows or ids. Exit `1` when the count is greater than one;
exit `0` otherwise.

### Baseline errors and 5xx

Keep `noConsoleErrors`, `noUncaughtExceptions`, and
`noUnhandledPromiseRejections` in the spec. Add an `always` check for HTTP
5xx only against a signal the installed state object documents, or against a
banner the page renders. Do not invent a network field.

Playwright fallback: listen for `pageerror`, for `console` events whose type
is `error`, and for `response` status `>= 500` on the app origin. Ignore
cross-origin noise that the scenario does not own, and say which hosts were
ignored.

### Layout invariant

`always`: a named region's `scrollWidth` is at most its `clientWidth`, or a
required control's box stays inside the viewport. This is a check during the
action walk. A matrix of viewports, chrome, and themes belongs to
`fit-surface`.

## Playwright fallback

Use this when `bombadil` is not installed. Use the repo's Playwright or
WebDriver. Launch headless. Pass `executablePath` from `$CHROME_PATH` only
when that path is Chrome for Testing or a headless shell. When `$CHROME_PATH`
is unset, omit `executablePath` so Playwright uses its bundled Chromium.
Never pass `channel: 'chrome'` or installed Google Chrome. On macOS that
launch adds keychain keys that stall `gh` and TLS (Chromium issue 577651758).

Stateful generator, one seed, one fresh context:

1. Collect visible `button`, `a`, `input`, `textarea`, `select`, and
   `[role=tab]` controls.
2. Draw the next action from what is visible: click, fill a fixed sentinel,
   activate the next tab, go Back, or click the primary submit twice.
3. Perform that single action. Append one trace object. Recheck every oracle.
4. Stop on the first failure or at the step budget. Write the seed beside
   the trace.

Replay used by the shrinker is not the generator. Open a fresh context,
perform the candidate's actions in order, evaluate the same oracle, exit `1`
when this property fails, and exit `0` when the property holds or the candidate
cannot reach the state. Catch unexpected replay exceptions so harness errors
exit with a code other than `1` (which stops shrinking with exit `2`). Shared
cookies or a reused page make the check non-monotone and the shrink meaningless.

## Trace schema

A trace is a JSON list. Each item is an object:

- `action`: non-empty string, required
- `target`, `value`, `url`: optional strings
- `meta`: optional JSON value
- no other keys

```json
[
  {"action": "type_draft", "target": "composer", "value": "keep me"},
  {"action": "switch_tab", "target": "notes"}
]
```

```bash
python3 -B -I <skill-dir>/scripts/shrink_trace.py --validate trace.json
python3 -B -I <skill-dir>/scripts/shrink_trace.py --trace trace.json --timeout 30 --output shrunk.json --markdown repro.md --check-cmd python3 -B -I -c "<replay>" {trace}
```

Pass `--check-cmd` last; all following tokens are forwarded verbatim as the
replay command. `--validate` exits `0` when the schema holds and `2` when it
does not. Shrink mode exits `0` with a 1-minimal failing subsequence, `1` when
the original trace passes, and `2` on schema, CLI, unexpected child exit, or
timeout errors. The Markdown file is the repro for `diagnosing-bugs`, `tdd`,
and a pull request. It lists steps. It does not state a cause.
