# Inspection domains, red flags, and convergence rubric

Use this reference during Phase 1 whole-system discovery and when ranking tasks in `.convergence/state.json`.

## 1. Twelve inspection domains

Inspect all 12 domains across the target scope and map findings to concrete owners and file paths:

| Domain | Entropy signals to look for | Day-one target state | Over-engineering trap to avoid |
| --- | --- | --- | --- |
| UI components and design system | Ad-hoc colors/spacing, forked primitives, duplicated validation/state inside view trees | Shared design tokens and composable primitives; pure presentation separate from business logic | Building a custom theme engine or splitting cohesive UI files into tiny wrappers |
| Business logic and domain model | Scattered rules across controllers/UI, anemic models, parallel calculators for one rule | Cohesive domain modules owning business invariants and single source of truth | Adding DDD repository/factory ceremony around simple CRUD logic |
| API interfaces and data contracts | Inconsistent DTO shapes, unvalidated boundaries, version drift, leaking DB types | Explicit validated boundary schemas with stable, minimal external contracts | Wrapping internal module calls in redundant DTO serialization layers |
| State management and data flow | Mirrored/derived state stored redundantly, implicit state flags, race-prone transitions | Single authoritative state owner; derived values computed; explicit state transitions | Introducing global event buses or heavyweight state stores for local UI state |
| Data access and caching | Raw queries scattered in handlers, inconsistent cache invalidation, mixed ORMs | Cohesive storage/query modules with explicit cache ownership and TTL/invalidation rules | Creating generic repository interfaces over one concrete database |
| Configuration and environment variables | Direct `process.env` / `os.environ` reads scattered across modules, undocumented flags | One typed, startup-validated config owner injected or imported by consumers | Dynamic config-reload frameworks when static startup parsing suffices |
| Error handling and retry mechanisms | Swallowed exceptions, mixed error conventions, ad-hoc retry loops without jitter/bounds | Explicit domain/boundary error taxonomy and one bounded retry/backoff policy | Wrapping every call in custom `Result` boilerplate where native errors are clear |
| Logging and observability | Mixed logger packages, unstructured prints, PII/secret leakage, missing correlation IDs | One structured logger owner with consistent context fields and redacted trust boundaries | Building custom telemetry pipelines beyond existing project observability |
| Permissions and authentication | Repeated auth checks in routes, implicit role strings, bypassable client-side checks | Central policy enforcement at trust boundaries; default-deny checks and typed principals | Fine-grained RBAC engines when fixed role/capability checks cover real requirements |
| Naming, directory structure, and module boundaries | Synonym drift (3 names for 1 concept), circular imports, cross-layer leaks, temporal folders | Consistent domain vocabulary, clear dependency direction, deep information-hiding modules | Moving folders solely for symmetry without shrinking coupling or interface surface |
| Utility functions and shared infrastructure | Grab-bag `utils`/`helpers` files, multiple date/format/HTTP helpers doing the same job | Subject-named domain helpers with one canonical helper per job | Extracting 2-line trivial expressions or creating `common/` dumping grounds |
| Testing, build, and development toolchain | Flaky/duplicated test stubs, slow bloated suites, prose-only rules, unpinned scripts | Faithful shared test harnesses, fast deterministic gates, enforced architecture checks | Rewriting working build scripts or replacing native runners with extra wrappers |

## 2. Ousterhout red flags (design smells)

Flag concrete structural defects rather than style preferences:

- **Shallow module:** Interface complexity approaches or exceeds implementation complexity; caller must understand internals to use it safely.
- **Pass-through method or variable:** Function or argument forwarded across layers without transforming data, enforcing an invariant, or hiding a decision.
- **Information leakage:** Same file format, schema quirk, retry assumption, or ordering rule embedded across multiple independent modules (often exposed by `cochange_hotspots` in `preflight_scan.py`).
- **Temporal decomposition:** Modules split strictly by runtime step order (`read -> parse -> transform -> save`) rather than by the knowledge/decision each hides, forcing shared internal knowledge across steps.
- **Special-general mixture:** Narrow one-off product special cases tangled inside general-purpose infrastructure, forcing flags and branching leaks on every caller.
- **Change amplification:** Adding or editing one business concept requires synchronized edits across many unrelated files.

## 3. Four-tier dependency classification

Classify dependencies before designing module-deepening or test harnesses:

1. **In-process pure or in-memory state:** No external I/O. Merge shallow siblings into one deep module and test directly through its public boundary.
2. **Local-substitutable I/O:** Filesystem, embedded SQLite, local clocks/queues with fast in-memory or temp stand-ins (`tempfile`, fake clock, in-memory DB). Deepen around the boundary and test against faithful local substitutes.
3. **Remote but owned (Ports and Adapters):** Internal RPC/HTTP services, worker queues, or shared datastores owned by the product. Isolate transport behind a narrow owned boundary port and verify with contract tests + deterministic in-memory adapters.
4. **True external dependency:** Third-party APIs outside repository control (payment processors, auth providers, external SaaS). Isolate behind a single anti-corruption adapter normalizing errors, timeouts, and payloads; test with boundary contract fixtures and never leak vendor types into the domain core.

## 4. Task priority and value-floor rubric

Rank every discovered task in `.convergence/state.json`:

- **High:** Eliminates parallel implementations of core rules, breaks active circular dependencies between core modules, centralizes scattered SSOT/auth/config/state owners, deletes dead legacy subsystems, or encodes a failing anti-regression boundary check.
- **Medium:** Deepens shallow multi-file abstractions, improves locality of change across co-change hotspots, consolidates duplicated non-trivial helpers with verified semantic parity, or fixes cross-layer leaks.
- **Low:** Minor vocabulary normalization (internal symbols only), local dead-code trimming inside one module, or test-harness deduplication.
- **Reject (do not queue):** Cosmetic directory renames, wrapping one-caller code in new interfaces, speculative "future extensibility" layers, splitting clean cohesive files solely to hit an arbitrary line count, or merging distinct concepts whose code happens to look similar.

## 5. Eight acceptance criteria evidence matrix

Before setting `stop_status` to `CONVERGED`, map all 8 criteria in `state.json` to verified evidence:

| Criterion key | Required observable evidence |
| --- | --- |
| `authoritative_business_concepts` | Inventory mapping each core business concept in `architecture-map.md` to one owning module/type with verified callers |
| `clear_module_boundaries` | Each core module documents/exposes a minimal public API; no unexplained pass-through or leaky helper layers remain |
| `no_unexplained_duplicates` | Duplicate-implementation ledger resolved (consolidated + deleted, or documented semantic difference / approved `coexistence_waiver`) |
| `no_unapproved_cycles` | Import/dependency check or graph verification shows zero unapproved circular dependencies between core modules |
| `domain_decoupled` | Core business modules have zero direct imports from UI views, storage drivers, framework entrypoints, or raw external SDKs |
| `feature_locality` | Recent co-change hotspots and cross-cutting business rules consolidated so representative feature changes stay localized |
| `automated_anti_regression` | Critical invariants enforced via types, lint/AST rules, fitness checks, or contract tests with isolated bad-form proof |
| `contracts_preserved` | Full baseline/final build, type, lint, characterization, and contract test suites pass with zero unapproved external contract breaks |
