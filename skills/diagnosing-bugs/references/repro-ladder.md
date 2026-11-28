# Reproduction ladder and verification protocols

Use this reference when building, tightening, or scoping a red-capable loop during Phase 1, Phase 2, and the Phase 4 performance branch of `diagnosing-bugs`.

## Ordered 10-rung reproduction ladder

Pick the earliest rung that reliably reaches the broken behavior with low setup cost and an explicit assertion on the user's symptom.

1. **Targeted failing test:** Write or filter a unit, integration, or end-to-end test at the narrowest real seam that exercises the failing path. Prefer existing test runners before creating new harnesses.
2. **Scripted HTTP or API request:** Send an explicit request (`curl` or client script) against a running local dev server. Read auth values from environment variables (`$API_TOKEN`), print `<REDACTED>` in logs, and assert on status code, headers, or response fields.
3. **CLI invocation on a fixture:** Run the command or binary against a saved minimal input file and diff stdout, stderr, or exit status against expected output.
4. **Headless browser script:** Drive the UI flow with Playwright or Puppeteer using `$CHROME_PATH` or bundled headless Chromium (never attach automation to an installed personal Google Chrome profile). Assert on DOM state, console errors, or failed network requests.
5. **Captured trace or payload replay:** Save a redacted failing webhook, RPC payload, HTTP body, or event log locally and feed it directly into the parsing or handling code path.
6. **Minimal isolated harness:** Start only the affected module or service with controlled local doubles for unrelated downstream dependencies so one command triggers the defect.
7. **Property or fuzz loop:** When failures occur only on sparse edge inputs, run hundreds or thousands of generated or mutated inputs in one loop. Print and persist the RNG seed on the first failure so subsequent runs replay deterministically.
8. **Commit or state bisection harness:** Automate checkout/reset, build, and symptom check into a single command driven by `git bisect run` (or config matrix loop) when the defect started between two known states.
9. **Differential comparison loop:** Run identical inputs through two commits, builds, feature flags, or runtimes (known-good vs suspect) and fail whenever outputs, state, or timings diverge beyond tolerance.
10. **Structured human-in-the-loop (HITL) capture:** Last resort when hardware, OS permission dialogs, or physical interaction prevents unattended automation. Provide a short checklist or local wrapper prompt that tells the user the exact numbered steps, records timestamps, exit codes, and redacted log/recording paths, and feeds the captured evidence straight back into the loop.

## Tightening latency, signal sharpness, and determinism

Treat your reproduction command like an engineering tool. Once a slow or noisy loop reproduces the bug, refine three axes:

- **Speed:** Narrow test filters to a single case, skip unrelated boot tasks when a lower seam still reproduces faithfully, reuse prebuilt binaries, and keep immutable fixtures cached in a local temp folder. Target seconds, not minutes.
- **Signal sharpness:** Assert directly on the reported symptom (specific exception class, field mismatch, missing DOM element, or latency ceiling). A generic nonzero exit check lets unrelated setup errors masquerade as the bug.
- **Determinism:** Fix random seeds, inject or freeze wall clocks, isolate temp directories (`mktemp -d`) and ephemeral ports per run, reset mutable test state before each pass, and replace live internet calls with recorded responses.

## Amplifying non-deterministic and concurrency bugs

A bug that reproduces 1% of the time cannot drive fast hypothesis testing. Raise the failure rate until it triggers reliably (ideally >= 50% or within a short repeat batch):

- **Repeat batches:** Wrap the trigger in a 100x to 1000x loop and report the observed rate (`k / N` failures) with exact command parameters.
- **Contention and concurrency:** Run multiple workers, threads, or async tasks simultaneously against the same shared key, row, file, or lock.
- **Tighter resource windows:** Shrink buffer caps, timeouts, cache TTLs, connection pools, or batch sizes within safe local test overrides to expose race boundaries sooner.
- **Temporary probe yields:** Insert short yields, barriers, or sleep offsets tagged with `[DEBUG-<id>]` around suspected interleavings to confirm a race hypothesis. Remove every tagged timing probe before completion, and use deterministic synchronization (latches, channels, barriers, or condition polling) rather than arbitrary sleeps in the final regression test.

## Automated `git bisect run` protocol

Use bisection when a regression appeared between a known-good state and a broken revision.

1. Verify the good commit passes and the bad commit fails with the exact target symptom before launching `git bisect`.
2. Write a self-contained test command or scratch script outside tracked Git paths (so `git bisect` checkout moves do not collide with dirty edits) that exits cleanly per Git's exit-code contract:
   - `0`: revision is good (target symptom absent).
   - `1` to `124`, or `126` to `127`: revision is bad (exact target symptom observed).
   - `125`: revision cannot be tested (build failure, missing dependency, or unrelated harness error) so Git skips it cleanly.
   - `128` or higher (for example `255`): abort bisection immediately on fatal environment corruption.
3. Reset build outputs or temporary state at the start of every bisect check so stale artifacts from an earlier commit never poison the current verdict.
4. Once `git bisect` identifies a culprit commit, manually check out that commit and its parent (`<commit>^`) to confirm the parent passes and the culprit fails with the exact reported symptom. Run `git bisect reset` when done.

## Performance regression baseline protocol

Never guess bottlenecks from reading code or rely on a single noisy timing run.

1. **Declare workload conditions:** Record input size, cardinality, cold vs warm cache state, concurrency level, dataset shape, and machine/OS scheduling context.
2. **Capture a baseline measurement first:** Discard initial warmup iterations when measuring steady-state throughput or latency (measure cold startup separately if startup is the reported defect). Run enough measured samples (`N >= 10` or until variance stabilizes) and report min, median, p95, max, sample count, and allocation/memory metrics when relevant.
3. **Collect execution evidence:** Record a CPU or wall-clock profiler trace, allocation snapshot, or non-mutating query plan (`EXPLAIN`, never `EXPLAIN ANALYZE` against writes or production data). Route PostgreSQL query plans, lock waits, pool saturation, and RLS investigations to `postgres-investigate`.
4. **Vary one factor at a time:** Test each optimization or bisection step under identical workload and scheduling conditions, reporting exact before/after numbers side by side.

## Issue-report and visual verification checks

When diagnosing from a ticket, issue body, or user report rather than a local test failure:

- **Extract complete baseline metadata:** Capture reported vs expected behavior, reproduction steps, OS and CPU architecture, exact app version/build/channel, shell, feature flags, and persisted vs fresh first-run state.
- **Match version and state faithfully:** Test against the reporter's version/build when runnable artifacts exist instead of silently substituting the latest main branch. Preserve persisted config if the bug depends on upgrade or existing state; test fresh clean state when onboarding or first-run initialization is affected. Record both the requested version and the actual tested target, noting any fallback assumptions.
- **Verify symptom and timeline alignment:** Cross-check observed failure signatures and recent deployments or commits (`git log`) against the reported incident window so an unrelated local config mismatch is not mistaken for the bug.
- **Capture safe visual and log evidence:** Prefer a short screen recording for interactive transitions, windowing, or timing bugs, supplemented by ordered screenshots (initial state, pre-action, failure state) for static layout defects and redacted logs with timestamps. Never request reporter credentials or private account identifiers, never sign into real user accounts without explicit safe test-auth authorization, redact every token, cookie, and private URL as `<REDACTED>`, and never post comments to external services unless explicitly instructed.
