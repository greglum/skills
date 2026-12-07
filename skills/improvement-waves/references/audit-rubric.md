# Audit rubric and improvement priority

Load only the lenses that match the repository's active surfaces recorded during the
initializer step.

## Priority tiers

Rank candidate improvements in this order:

1. **Correctness, concurrency, and systems guarantees:** failing or flaky checks, logic
   bugs, atomicity and ordering races, **liveness** bugs, **deadlock freedom** violations,
   **linearizability** bugs on strongly consistent state, missing **graceful
   degradation**, and **vacuously true** tests or CI gates.
2. **Security, privacy, and resource hygiene:** auth or permission gaps, injection or
   SSRF, secret exposure, leaked file handles, sockets, temp files, or orphan processes.
3. **Simplification and legibility:** proven dead-code removal, deleting speculative layers
   or unused indirection, and improving codebase, CLI, or doc **progressive disclosure**
   and **information scent** so humans and agents locate the right owner on the first hop.
4. **Measured reliability, performance, and interaction craft:** reducing **perceived
   latency**, adding safe **optimistic UI** with deterministic rollback, and refining
   interactive UI feel where user-facing surfaces exist.
5. **Doc, config, and harness drift:** stale runbooks, broken links, mismatched CLI flags,
   or weak mechanical checks.

Skip cosmetic churn, no-payoff renames, and speculative abstractions. Add a test only when
it catches a likely or harmful regression nothing else catches, and confirm it fails before
the fix.

## Lens 1: Systems and correctness (always active)

Inspect hot paths, state transitions, async orchestration, storage, and test/CI gates for:

- **Liveness:** jobs, retries, queues, streams, and background workers must make forward
  progress and terminate under error, timeout, or cancellation. Watch for unbounded
  retries, dropped callbacks, stuck loading states, and zombie processes.
- **Deadlock freedom:** locks, database transactions, channel sends/receives, and worker
  dependency graphs must avoid circular waits and lock-order inversions.
- **Atomicity, ordering races, and linearizability:** watch for check-then-act races, lost
  updates, stale-read overwrites, and out-of-order async responses overwriting newer
  state. Enforce **linearizability** where a store, lock, ledger, or API claims strongly
  consistent total-order semantics; do not flag caches or queues that are eventually
  consistent by design.
- **Graceful degradation:** dependency timeouts, partial outages, missing optional tools,
  and rate limits must fail cleanly with bounded fallbacks and truthful error states, never
  silent corruption or unhandled crashes.
- **Vacuously true checks:** flag tests, assertions, linters, or CI steps that pass without
  exercising the claimed invariant (empty-array `.every()`, assertions inside unreached
  branches, swallowed non-zero exits, skipped suites reporting green, or mocks that stub
  out the buggy unit).

## Lens 2: UX, feel, and legibility (conditional on UI, CLI, or interactive surfaces)

Activate for apps, web surfaces, CLIs, and developer-facing tools:

- **Perceived latency:** cut time-to-first-feedback on user actions (instant local echo,
  streaming output, non-blocking background work, meaningful progress states) rather than
  chasing invisible micro-benchmarks.
- **Optimistic UI:** apply immediate client state updates for reversible user actions only
  when paired with deterministic rollback, conflict handling, and clear error recovery.
- **Progressive disclosure:** keep primary controls, CLI help, and diagnostics uncluttered;
  reveal advanced options, raw payloads, and secondary controls on demand.
- **Information scent:** ensure navigation labels, button text, CLI subcommands, error
  messages, and file names clearly predict what lies behind them and what action fixes a
  failure.
- **Tactile UI timing and visual confirmation (interactive UI only):**
  - **Coyote time:** add forgiving grace windows on pointer/hover menu exits, late-click
    or focus transitions, and quick-dismiss undo so slight human timing slips do not drop
    intent.
  - **Hitstop:** check only rare high-stakes, destructive, or completion transitions where
    a brief confirmation beat prevents disorienting instant vanishes; never add artificial
    delay to frequent inputs or fight perceived latency.
  - **Impact frame:** check that commitment, validation error, and state settlement render
    a clear, immediate visual confirmation cue that respects reduced-motion settings.
  - For broader animation systems or choreography work, record the lead and route the user
    to `find-animation-opportunities` or `ui-motion` when installed instead of absorbing
    that specialist workflow here.

## Lens 3: Security, hygiene, and simplification (always active)

- **Trust boundaries:** untrusted input validation, path traversal, command or SQL
  injection, SSRF guards, authz checks on every entrypoint, and never logging or quoting
  secret values.
- **Resource hygiene:** close streams, file descriptors, temp directories, browsers, and
  child processes on both success and failure paths.
- **Simplification:** delete dead code and redundant wrappers; prefer a clean rebuild of a
  tangled slice over layering another workaround.
- **Harness and doc drift:** verify documented commands, flags, CI checks, and agent
  instructions match current source.

## Audit angles for the 3-angle stop rule

Ensure at least 3 distinct, applicable audit angles exist even on backend-only repositories
(for example: 1. concurrency, state ordering, and failure-path probes; 2. security,
resource hygiene, and dependency boundaries; 3. simplification, non-vacuous test/CI
validity, and doc/harness drift). On UI or CLI repositories, include Lens 2 as an active
angle.

## Scout finding contract

Each scout returns at most 8 verified leads, ordered by leverage:

- `title`: short concrete problem statement
- `lens`: `systems` | `ux-feel` | `security-hygiene`
- `evidence`: exact `path:line` on the pinned base and observed behavior
- `impact`: what fails or degrades today
- `falsification`: how a check or probe can prove the defect exists before editing
- `owned_paths`: minimal file set the fix touches (used to verify disjointness)
