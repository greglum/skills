# Invariant taxonomy, generator rules, and mutation triage

Load this reference before choosing algebraic invariants, writing or auditing
generators, or running scoped mutation checks.

## Core invariant taxonomy and multi-language hints

Pick the strongest property the contract guarantees. Prefer domain-specific
builders from the repository's existing library over ad-hoc random loops.

| Pattern | Contract assertion | High-fit targets | Multi-language generator hints |
| :--- | :--- | :--- | :--- |
| Round-trip | `decode(encode(x)) == x` or `parse(format(x)) == canonical(x)` | Serializers, codecs, parsers, URL or query builders, compression | Python (`Hypothesis`): `st.builds`, `st.text`; TS (`fast-check`): `fc.record`, `fc.string`; Rust (`proptest`): `prop_compose!` structs; Go (`rapid`): `rapid.Custom` typed structs |
| Idempotence | `f(f(x)) == f(x)` | Normalizers, formatters, deduplicators, path cleaners, upserts | Mix valid and messy inputs via `st.one_of` (`Hypothesis`), `fc.oneof` (`fast-check`), `prop_oneof!` (`proptest`), or `rapid.OneOf` (`rapid`) |
| Differential oracle | `target(x) == reference(x)` on shared valid domain | Optimized algorithms, caching layers, decimal math, query rewrites | Constrain both paths equally: `st.decimals(allow_nan=False)`, `fc.integer({min, max})`, `0..10_000i64`, or `rapid.IntRange` |
| Monotonicity and conservation | `sum(out) == sum(in)`, `len(out) == len(in)`, or `a <= b => f(a) <= f(b)` | Billing splits, ledgers, sorting, pagination, rate limiters | Generate non-empty collections with `st.lists(..., min_size=1)`, `fc.array(..., {minLength: 1})`, `prop::collection::vec`, or `rapid.SliceOfN` |
| Structural preservation | Output keeps bounds, uniqueness, ordering, schema, or access rules | Validators, graph transforms, filters, permission checks | Derive dependent bounds using `st.composite`, `fc.tuple(...).chain(...)`, `.prop_flat_map`, or sequential draws inside `rapid.Custom` |
| Stateful model equivalence | Command trace produces matching outputs and state against a simple model | Caches, queues, DB transactions, lifecycles, smart contracts | `RuleBasedStateMachine` (`Hypothesis`), `fc.commands` + `fc.modelRun` (`fast-check`), `proptest-state-machine`, `rapid.StateMachine`, or `Echidna`/`Medusa` invariant functions |

Language notes for adjacent ecosystems:

- **Java (`jqwik`)**: use `@Property`, `@ForAll`, `@Provide` with `Arbitraries`
  combinators for typed generation, and `ActionChain` for stateful sequences.
- **Solidity (`Echidna` / `Medusa`)**: expose contract-level invariant functions
  (for example `echidna_*` booleans or `invariant_*` checks) covering balance
  conservation, role boundaries, and solvency across arbitrary call sequences.

## Generator design rules

### Prefer constructive generation over filtering

Filtering out invalid values with `assume()`, `.filter()`, or early returns hides
bugs and starves edge-case coverage.

- **Stop filter starvation**: if preconditions discard more than half of generated
  samples, the generator is modeled too loosely. Discarding 95% to 99% hits runner
  filter limits and leaves complex branches untested.
- **Build valid structures directly**:
  - Draw an index and take `index % len(items)` instead of filtering out-of-range
    indices.
  - Accumulate positive deltas to emit strictly increasing timestamps instead of
    generating a list and filtering out unsorted runs.
  - Pick the enum tag or variant first, then construct fields valid for that tag.
- **Reserve filtering for rare exclusions**: use `.filter()` or `assume()` only when
  a constraint is cheap and hits almost never (such as avoiding `a == b` over large
  64-bit integers).

### Compose for clean shrinking

A property failure is only actionable if the runner can shrink it to a minimal
reproduction.

- **Compose small primitives**: combine independent sub-generators (`builds`,
  `record`, `prop_compose!`, `Custom`) rather than hashing random bytes into parsed
  strings, which defeats shrinking.
- **Minimize chained dependencies**: avoid unnecessary `flat_map` or `chain` stages
  when independent parameters plus simple arithmetic (`low`, `low + delta`) shrink
  smoothly toward zero and minimal sizes.
- **Bound recursive depth and collection size**: cap default nesting depth and max
  collection length so shrinking finishes quickly in local runs and CI.
- **Keep generators pure**: never read wall-clock time, global mutable counters, or
  external state inside a generator; deterministic replay depends on the runner seed.

## Vacuous-property smell patterns

Audit existing and newly written properties against these six failure modes:

| Smell | How it looks | Why it gives false confidence | Repair |
| :--- | :--- | :--- | :--- |
| Mirrored production logic | Test helper duplicates production branching or arithmetic to compute `expected` | Any defect in the shared logic passes both sides equally | Compare against a simpler brute-force oracle, inverse function, or algebraic invariant |
| Filter starvation | Heavy `assume()` or `.filter()` rejects almost all samples | Test passes because few or zero inputs reach the target function | Replace filtering with constructive generation and inspect runner sample stats |
| Crash-only check | Property only checks that `fn(x)` does not throw or panic | Silent data corruption, wrong return codes, or dropped fields pass unchecked | Assert output invariants on success and verify explicit error types on rejection |
| Tautological assertion | Checking `f(x) == f(x)` when transformation is required, or `len(xs) >= 0` | A broken no-op or identity bug satisfies the check trivially | Assert an outcome that a no-op or off-by-one bug violates |
| Mocked core behavior | Storage, clock, or serialization is stubbed inside the property | Real boundary parsing, ordering, or persistence defects never execute | Exercise the real unit or an explicit in-memory state model reset per trial |
| Hardcoded active fields | Generator fuzzes unused labels while keeping amounts, keys, or flags fixed | Boundary values (`0`, `-1`, empty string, duplicates, max limits) are never tested | Vary every decision-driving field across boundary and normal distributions |

## Scoped mutation testing and equivalent-mutant rules

Run mutation testing only on critical modules (parsers, validators, pricing or
decimal math, state transitions, and security boundaries). Unbounded repo-wide sweeps
burn CI time and drown real gaps in noise.

### Tool scoping guide

- **Rust (`cargo-mutants`)**: target specific files (`--file src/codec.rs`) and set
  an explicit per-mutant timeout multiplier so infinite loops fail fast.
- **Python (`mutmut`)**: restrict scope via `--paths-to-mutate` and invoke a fast
  unit and property test command instead of the full integration suite.
- **TypeScript / JavaScript (`Stryker`)**: set `mutate` patterns to core domain files
  and enable coverage analysis (`perTest`) to skip unrelated test files.
- **Java / Kotlin (`PIT`)**: pass explicit `--targetClasses` and `--targetTests`
  filters for the audited package.
- **Go (`mewt` / `muton` or repo-native mutators)**: scope to pure package directories
  containing business rules or encoding logic.

### Mutant disposition rules

Review each surviving mutant and assign one of four explicit classifications:

1. **Real assertion gap**: the mutant changes observable contract behavior (flipped
   comparison, dropped guard, altered arithmetic, skipped validation) and existing
   tests still pass. Action: add or sharpen a property invariant or boundary test that
   fails on that mutant.
2. **Equivalent mutant**: the syntactic change cannot alter observable outputs under
   any valid input (for example changing `<` to `<=` after an earlier clamp, or
   modifying an internal local check already enforced upstream). Action: document the
   reason and move on, or delete proven-dead fallback code if authorized. Never write
   brittle white-box assertions coupled to internal structure just to kill an
   equivalent mutant.
3. **Timeout**: the mutant triggers non-termination or exceeds the configured timeout.
   Action: confirm the loop bound is tested separately and report timeouts distinct from
   kills and gaps.
4. **Unrun or skipped**: coverage filters, build limits, or missing tooling prevented
   testing that mutant. Action: report it explicitly as unrun rather than claiming full
   coverage.

### When to stop mutating

Stop once every critical branch in the scoped module kills meaningful semantic
mutants and remaining survivors are confirmed equivalent or out of scope. Treat
mutation score as a diagnostic signal for weak assertions, not a target percentage.
