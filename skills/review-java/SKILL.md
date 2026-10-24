---
name: review-java
description: Review Java source for correctness, resource ownership, concurrency, API contracts, and maintenance problems. Derive the Java version and framework from the repository. Read-only.
disable-model-invocation: true
arguments:
  - name: focus
    description: "Specific focus area: correctness, redundancy, modularity, performance, or all"
  - name: path
    description: "Specific package or file to review (default: Java source in this repository)"
---

# Java review

Report evidenced problems in the requested Java source. Edit nothing. For a PR
verdict, use the repository's diff review workflow instead.

## 1. Establish the runtime and scope

Read applicable repository instructions, build files, toolchain settings, dependency
versions, and the requested source. Resolve the Java language target and runtime
from those sources. If they are unknown or disagree, report the gap; do not assume
Java 17 or recommend newer syntax without proving compatibility.

Identify the actual framework and its resource, transaction, lifecycle, and threading
contracts. When the code extends a platform, consult the matching checked-out source or
exact-version documentation; missing platform source leaves those contract claims
unverified, and the independent Java review continues.

Inventory the complete requested scope, excluding generated code and dependencies.
Trace entrypoints through callers, helpers, persistence, and response construction.
Read the relevant tests. Work in bounded batches and report remaining paths rather
than silently sampling a large codebase.

## 2. Review the owning contracts

| Area | Check |
|---|---|
| Correctness | Reachable inputs, nullability, bounds, state transitions, error propagation, and data integrity |
| Resources | Who creates, borrows, and closes each connection, statement, stream, executor, and lock |
| Transactions | Atomic operations, rollback behavior, isolation assumptions, and uncertain write outcomes. A failed statement on a borrowed or shared connection outside autocommit leaves an aborted transaction for every later caller, so a catch that swallows the failure must restore the shared resource |
| Concurrency | Shared state, lock scope, publication, cancellation, and ordering races |
| Security | Authorization at the owning boundary, query construction, input validation, sensitive logging, and file reads that confine resolved paths to their owning root |
| API contracts | Request/response types, serialization, backward compatibility, and version constraints |
| Performance | Query count, blocking work, allocation, and data volume on a real path; distinguish measurements from inferred cost |
| Maintenance | Shared invariants, duplicated decisions, unclear ownership, and layers that add no behavior |

Before recommending an abstraction or utility, check the responsible module,
standard library, framework, and installed dependencies. Reuse a fitting owner.
Do not change a borrowed resource's lifecycle to match a generic convention.

## 3. Evaluate candidates

Each finding needs a trigger, concrete impact, and supporting source or observed
result. Read surrounding code before attributing a problem. A loop, record, stream,
Optional, base class, or dependency-injection pattern is not a defect by itself.
Do not use modern syntax, file size, or a number of duplicates as a quality verdict.

Repository and framework rules outrank generic preferences. Preserve validation,
authorization, data-loss safeguards, error behavior, and existing tests when proposing
simplification. Keep unverified compatibility and runtime claims explicit.

## 4. Report and finish

For each material finding, state the location, violated invariant, trigger, impact,
evidence, priority, and smallest correction at the owning layer. Cite applicable
framework contracts when the recommendation depends on them.

Report reviewed paths, the resolved Java/framework versions, and any missing source
or coverage. List checks run, failed, unavailable, and unrun separately. Run no build,
test, deployment, or write operation beyond the request's authority. Source review
does not prove runtime, CI, or merge readiness.
