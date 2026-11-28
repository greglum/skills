# Seams, Vertical Slices, and Anti-Patterns

Use this guide when selecting seams, designing each failing test, or deciding whether a
new automated test earns its keep.

## Public seams and test quality

A **seam** is a public boundary where callers invoke a module, component, CLI command, or
service and observe its outputs, state transitions, or boundary errors without touching
private helpers.

When choosing candidate seams before writing tests:

- Prefer the highest-leverage public contract where real callers enter and outcomes are
  cheap to assert deterministically.
- Write a one-line catches/misses note for each proposed seam (for example, "service API
  seam catches validation, pricing math, and state transitions; misses HTTP status mapping
  and auth middleware").
- A solid test reads like a requirement specification, tests one coherent behavior, and stays
  green across internal refactors that preserve behavior.

## Vertical slicing vs. horizontal bulk testing

Horizontal slicing writes every test up front before any implementation exists. That locks
the suite into guessed function signatures, premature helper splits, and mock expectations
derived from imagined internals. Later implementation changes then force widespread test
rewrites, or tests pass against mocks without exercising real paths.

Work in **vertical tracer-bullet slices** instead:

1. **Slice 1:** Pick the thinnest end-to-end path across one public seam. Write one failing
   test, watch it fail, implement the minimal path to pass, verify green.
2. **Learn:** Let the real interfaces, types, and edge conditions discovered in Slice 1
   inform the next boundary or error case.
3. **Slice N:** Write the next failing test for the next distinct requirement or edge case,
   implement minimally, and keep earlier slices green.
4. **Refactor after green:** Only once behavior slices pass, simplify structure or deepen
   modules without adding mocks or breaking external assertions.

If a task genuinely exposes several orthogonal behaviors, queue them as ordered slices and
drive one slice red-to-green at a time.

## Anti-patterns to reject

### 1. Implementation-coupled tests and private inspection

- **Symptom:** Calling unexported/private methods, asserting how many times an internal
  helper ran, spying on internal class fields, or querying internal storage directly instead
  of reading through the public interface.
- **Why it fails:** Refactoring internal structure without changing external behavior breaks
  the suite, turning tests into friction against cleanup.
- **Fix:** Assert solely on public return values, raised contract errors, or observable
  boundary effects (such as messages sent to an external port).

### 2. Tautological or self-recomputed expectations

- **Symptom:** The test computes its expected output by running the same formula, helper, or
  conversion expression as the code under test, or copies current output into a snapshot
  without verifying correctness.
- **Why it fails:** The test agrees with the implementation by construction and passes even
  when the formula itself is wrong.
- **Fix:** Derive expected values from an independent ground truth: a specification rule, a
  hand-worked calculation, a fixed reference literal, or an external domain invariant.

### 3. Mocking value objects or internal collaborators instead of external boundaries

- **Symptom:** Replacing pure domain objects, data mappers, or sibling internal modules with
  stubs/mocks, leaving the test verifying mock wiring rather than real logic.
- **Why it fails:** Stubs mask real integration defects, encode brittle call ordering, and
  drift silently from the real collaborator's behavior.
- **Fix:** Exercise real domain code and value objects directly. Isolate only genuine
  external I/O, non-deterministic clocks/randomness, network services, or slow OS hardware
  at their outer boundary using faithful fakes or contract-checked adapters. When setup
  still requires mocking many dependencies, treat that pain as a signal to simplify the
  module boundary or inject clean ports.

### 4. Modifying assertions to match broken production code

- **Symptom:** Changing expected values, relaxing strictness, adding retries/sleeps, or
  quarantining/skipping assertions simply to turn a failing run green.
- **Why it fails:** The test stops guarding the contract and certifies buggy behavior.
- **Fix:** Fix the production code when an assertion fails. Update an existing test only
  when the documented specification genuinely changed, and record the reason explicitly.

## When a new test is impractical

Never add a low-value, flaky, or ceremonial test merely to satisfy a TDD checklist. A new
automated test must justify its ongoing maintenance cost: the defect must be realistic or
adversarially reachable, materially harmful, uniquely caught beyond existing types, linters,
and tests, deterministic, and cheap to maintain.

Skip adding a new permanent test when any of these conditions holds:

- **Prohibitive harness cost:** Testing a localized fix would require building a large
  bespoke test harness from scratch, spinning up heavy end-to-end or cloud infrastructure,
  or introducing massive unrelated fixture churn.
- **Brittle or external-only coupling:** The behavior depends on live external services,
  hardware, timing races, or production-only state that cannot be faithfully simulated
  without hiding the actual defect under mocks.
- **Unclear reproduction:** Root cause and minimal repro steps are not yet established
  (diagnose first rather than guessing assertions).
- **Non-executable or covered elsewhere:** The change is pure static configuration or
  generated output already checked by schema, type, or build validation, or an existing
  suite already covers the contract uniquely.

### Closest deterministic behavioral checks to use instead

Skipping a permanent test never means skipping verification. Run the narrowest
deterministic behavioral check that directly exercises the change before and after editing:

- **Targeted standalone repro script:** Run a short, non-destructive script outside the
  repository that imports or invokes the changed boundary with fixed inputs and compares
  pre-fix failure against post-fix output and exit code.
- **CLI or command diff:** Invoke the real CLI or entrypoint on a minimal fixture file and
  compare exit status, stdout/stderr, or generated artifacts before and after.
- **Boundary contract or static check:** Run the project's schema validator, typechecker,
  AST/lint check, or dry-run migration diff directly against the modified contract.
- **Rendered or log assertion:** Use an existing local preview, browser DOM/layout check,
  or structured log capture to confirm the concrete before-and-after state transition.

Document why a permanent test was skipped (naming the cost or coupling barrier), record the
exact fallback check command, observed pre-fix and post-fix output, and exit code, and
keep existing repository suites green.
