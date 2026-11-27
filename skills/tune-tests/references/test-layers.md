# Test layering, contract fakes, cost tiering, and bug pinning

Use this reference when refactoring tests, pushing assertions down to cheaper layers,
designing fakes, or budgeting setup and per-test execution cost.

## Push-down ladder

Keep each assertion at the fastest level that can prove the behavior, working upward only
when a faster layer cannot establish the contract:

| Level | Keep here | Move down |
| --- | --- | --- |
| Browser / E2E | One end-to-end journey per critical user flow and browser-only behavior | Form rules, edge cases, and formatting to route, service, or pure tests |
| HTTP / route handler | One test per status code, real wiring to downstream boundaries, and follow-up effects | Additional input or auth-reason branches to service or pure tests |
| Service / use case | Each outcome once and observable state in boundary fakes | Branching rules, parsing, and calculations to pure functions |
| Persistence round trip | Storage fidelity, query filter edges, and lock/transaction guarantees | Row mapping and domain calculations to pure functions |
| Pure function | Deterministic transformations, bounds, empty/full inputs, and edge values | None (cheapest rung) |

Before extracting a pure helper from impure code just to push tests down, confirm the helper
captures a real domain decision (a branch, calculation, or parser) and keeps a natural module
boundary. Never expose private internals or test-only pass-through wrappers.

## Break-code proof for deduplication

Never consolidate or drop a slower duplicate test on assumption or matching test names alone.
Prove overlap before removing or moving it:

1. Identify (or write first) the faster test that covers the same invariant.
2. Temporarily break the target production branch or invariant in a scratch copy.
3. Confirm the faster test fails on that broken behavior.
4. Restore the production code before proceeding.

If no remaining test fails on the break, keep the test (or repair its coverage) rather than
removing it.

## Contract-tested fakes and real value objects

- **Mock only external boundaries:** databases, network calls, clocks, randomness, filesystem
  side effects, and third-party services. Never mock DTOs, entities, or value objects;
  construct real instances (via small test builders when needed).
- **Contract-test every fake:** when a service suite uses an in-memory fake for a repository
  or storage port, run the repository's round-trip contract suite against both the real
  adapter and the fake so fake behavior cannot silently drift from production guarantees
  (including locks, uniqueness errors, and missing-key returns).
- **Check state, not call theater:** prefer asserting return values and resulting state in
  fakes over `mock.ANY`, `expect.anything()`, or bare call-count checks that still pass when
  payloads break.

## Cost tiering (Run, File, Test)

Place expensive setup at the highest tier that preserves test isolation:

- **Run:** once per test run (compile artifacts, run DB migrations once into a template or
  snapshot).
- **File:** once per test file (import app modules, clone the template DB or launch local
  fakes).
- **Test:** once per test case (isolated entity IDs/keys, injected time/ID callbacks, one
  focal action). Keep warm-up work in file setup so tests pass in any order or shuffled.

Before splitting a file or duplicating per-test setup, multiply the added test count by setup
cost per test; optimize expensive setup before multiplying tests.

To measure per-file setup and per-test budgets uniformly across runners, map files to category
budgets in `map.json` (`{"file_budget_ms": 100, "categories": [{"name": "Pure", "budget_ms": 5}], "files": {...}}`)
and run the bundled stdlib aggregator on line (`file_ms <ms> <file>`, `test_ms <ms> <file> > <name>`)
or JSONL logs:

```sh
python3 <skill>/scripts/timing_budget.py --map <tmp>/map.json --over <tmp>/pass.log
python3 <skill>/scripts/timing_budget.py --map <tmp>/map.json <tmp>/pass.log <tmp>/rerun-*.log
```

Re-run any files printed by `--over` three times and use the median rerun duration to avoid
flagging single-run noise.

## Pinning bugs uncovered during refactors

Do not bundle a production bug fix into a test-refactor commit. When refactoring uncovers a
bug in live code:

1. Report the bug clearly with reproduction evidence.
2. Write or keep a passing test that pins today's observed behavior (labeled as current
   behavior) without fixing production code in the refactor step.
3. Add a separate skipped or pending test specification for the intended fix (or record it in
   the handoff), so the later bug-fix change flips only that test.

## Provenance

- Marek Kirejczyk, [`refactor-tests`](https://github.com/marekkirejczyk/skills/tree/0d977fe33af334385d781767db0b1b5757ec3446/skills/refactor-tests),
  MIT, observed November 25, 2026: test-layer push-down ladder, break-code deduplication proof,
  contract-tested fakes, Run/File/Test cost tiering, bug-pinning pattern, and 3x rerun median
  budget reporting (adapted into runner-agnostic Python `timing_budget.py`).
- [`guard-skills` `test-guard`](https://github.com/amElnagdy/guard-skills/blob/95a54f2e366aafa0c2fd5fb7ee7e9c18e6779bee/skills/test-guard/SKILL.md),
  MIT, observed November 25, 2026: ban on match-anything matchers, never mocking value objects,
  MC/DC pairs on compound conditions, and treating production regression tests as sacred.

All guidance here uses original prose and code. Recheck if the repository's test framework or
contract rules change.
