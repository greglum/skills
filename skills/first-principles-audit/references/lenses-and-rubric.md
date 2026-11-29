# Semantic Modeling, Lenses, and Refinement Rubric

Use this rubric during Wave 1 analysis and final synthesis. Every symbol, rule, and transition must map to real code (`path:line`), avoiding generic computer-science prose detached from the repository.

## 1. Upfront Concrete Semantic Model (5 to 10 lines)

Before applying any lens to a subsystem, write one compact semantic model grounded in concrete source locations:

- **Stateful protocol / controller:** Compact transition table `(State, Event, Guard) -> (Effects, NextState)` naming concrete types, fields, queues, or persisted columns.
- **Transform / query / dataflow pipeline:** Signature `Domain -> Codomain`, canonical invariants, side effects, and state persisted or read across boundaries.
- **Trust / multi-tenant / security subsystem:** Boundary cut `(Caller Inputs, Ambient Auth/State) -> (Authorized Action, Emitted/Persisted Outputs)` naming enforcement points.

## 2. Selective Analysis Lenses (pick 1 to 3 per subsystem)

Prioritize depth on the top 3 to 7 findings across the run. For any skipped lens, cite one concrete code observation explaining why it does not apply (for example: `"Lens 4 skipped: pure stateless transform with no loops, retries, or queues at src/calc.ts:12-68"`).

### Lens 1: State, representation, and expressiveness
- **Check for:** Redundant fields derivable from other state, observational-equivalence quotienting (distinct internal states callers cannot distinguish), representable impossible states (for example dual booleans instead of a tagged union), split sources of truth, missing canonical forms (or obstructions to canonicalization), and **expressiveness limits** (valid domain cases forced into ad-hoc flags, sentinel strings, or leaky workarounds).
- **Evidence bar:** Name exact fields/variants (`path:line`), the redundant state or impossible combination, or the valid domain case the current types reject.

### Lens 2: Invariants, assumptions, and failure boundaries
- **Check for:** Hidden preconditions (ordering, uniqueness, non-emptiness, monotonic clocks, atomicity, caller locks), silent error drops, and partial failure leaving torn state.
- **Evidence bar (CEGAR discipline):** For each breakable guarantee, give a minimal reachable breaking witness (filtering out spurious ones already blocked by upstream guards) and the weakest assumption or guard that restores the guarantee.

### Lens 3: Algebraic laws, convergence, and incrementality
- **Check for:** Missing or broken idempotence, associativity, commutativity, monotonicity, or invertibility; order-dependent or non-confluent rewrite/middleware pipelines; fixed-point/reconciler loops that can oscillate or diverge; and full recomputation where input-to-output delta maintenance wins at measured scale.
- **Evidence bar:** State the exact payoff (which lock, retry branch, cache invalidation, or recomputation pass the law eliminates) rather than listing algebraic terms decoratively.

### Lens 4: Termination, liveness, and scheduling
- **Check for:** Unbounded loops, recursion, retry storms, dead-letter or queue starvation, livelock, and implicit tradeoffs among tail latency, throughput, and fairness.
- **Evidence bar:** Name a concrete decreasing measure (ranking function) proving termination or exhibit a concrete divergence/starvation cycle (`path:line`).

### Lens 5: Determinism, isolation, and hyperproperties
- **Check for:** Run-to-run nondeterminism (map iteration, wall-clock dependence, concurrent event races) and data, state, or timing leakage across users, tenants, or trust boundaries.
- **Evidence bar:** Construct a concrete two-execution witness (`Run A` vs `Run B` differing only in secret, tenant ID, or event delivery order) showing observable divergence or leakage.

### Lens 6: Information and resource lower bounds
- **Check for:** Inherent round-trips, queries, lock holds, bytes transferred, or minimum information across execution cuts vs. accidental serialization, N+1 queries, or redundant copies.
- **Evidence bar:** Name the dominant cost metric, observed or assumed scale (**Verified** or **Unknown**), minimum cut state required by the problem, and any impossibility tradeoff (for example consistency vs. zero round-trips) so redesigns stay physically realizable.

### Lens 7: Lowering and contract enforcement boundary
- **Check for:** Semantics lost, widened, or mangled across representation lowerings (API DTO -> domain model -> SQL/ORM -> wire JSON, config/DSL -> runtime plan), duplicated or missing validation, and runtime checks replaceable by static types/schemas (`parse, do not validate`).
- **Evidence bar:** Trace the exact boundary pair (`path:line` -> `path:line`), note proof-vs-maintenance tradeoffs, and flag custom code reinventing a standard primitive or library contract.

## 3. Minimal Redesign & Refinement Checklist

For each candidate redesign (or when concluding a subsystem is already near-minimal):

1. **Refinement mapping:** Map each **Hard Contract** behavior, edge case, and error/retry path in the current system to the proposed minimal structure (or explicitly call out every breaking delta).
2. **Eliminated complexity:** Name exact state fields, branches, wrapper layers, or failure modes removed.
3. **Representation-independent boundary:** Identify the widest internal boundary safe to evolve without breaking external callers, wire formats, or persisted records.
4. **Standard primitives:** Note any bespoke mechanism replaced by an existing repo helper or standard primitive.
