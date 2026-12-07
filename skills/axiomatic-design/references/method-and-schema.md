# MIT Axiomatic Design Method and Matrix Schema

## 1. Extracting FRs, DPs, and Constraints

Keep the three sets strictly distinct before filling any matrix cell:

- **Functional Requirements (FRs):** Minimum set of independent requirements describing *what* the scoped system or subsystem must achieve. Write each FR as a verb-led capability (`Compute regional tax`, `Authenticate checkout session`) without naming the concrete class, database, or transport that satisfies it. Keep all FRs in one analysis pass at a comparable abstraction level (either module/subsystem level or domain-capability level).
- **Design Parameters (DPs):** Concrete architectural solutions in source code (*how* the FR is satisfied): a module, service, interface, schema owner, queue, or state store. Record exact `path:line` anchors.
- **Constraints (Cs):** Global bounds that constrain *all* acceptable designs rather than mapping 1-to-1 to a module (for example: latency SLA, integer-cent precision, offline capability, language runtime). Record constraints separately; never pad the FR axis with global non-functional bounds.

### Handling FR/DP mismatches (`m` vs `n`)

Do not force a square matrix by inventing fake DPs or hiding real FRs:

- **`m > n` (Under-parameterized, Suh Theorem 1):** Fewer DPs than FRs guarantees coupling. One module or state owner is overloaded with multiple independent behaviors.
- **`n > m` (Redundant):** More DPs than FRs indicates duplicate owners, pass-through wrappers, or split implementations of one capability.

## 2. Marking Cells (`X`, `.`, `?`)

Every cell `(FR_i, DP_j)` asks: if `DP_j` changes its implementation, schema, side effects, or contract within `FR_i`'s execution path, does `FR_i` break or change its observable output?

- **`X` (verified coupling):** Direct source evidence (`path:line`) shows `FR_i` depends on `DP_j` via calls, shared mutable state, shared schema/table writes, event/order assumptions, or configuration owned by `DP_j`.
- **`.` (independent):** No functional dependency. Exclude neutral language/logging/metrics primitives and pure value types unless they carry shared mutable state or business rules.
- **`?` (uncertain):** Dynamic dispatch, reflection, external config, or uninspected source prevents confirming independence. Never mark `?` as `.`. Run both a verified pass and a worst-case pass (treating `?` as `X`).

For **every** cell above the diagonal in submitted or canonical order, and **every** off-diagonal cell inside a coupled cycle or Hall-deficient subset, capture a concrete `observable_effect`: what a caller, test, or downstream state would observe if that `DP` changed.

## 3. Matrix Shapes and Meanings

| Shape | Condition | Axiomatic meaning | Operational effect |
| --- | --- | --- | --- |
| `diagonal` | Square, only `(i, i)` is `X` | Uncoupled (Axiom 1 ideal) | Every DP is hot-swappable without touching sibling FRs |
| `lower_triangular` | Square, all `X` on or below diagonal | Decoupled (Axiom 1 satisfied) | Order-dependent (`DP1` before `DP2`), but fixing `DP_j` never breaks earlier `FR_i` (`i < j`) |
| `upper_triangular` / `non_triangular` (order-only) | Reorderable to lower-triangular or diagonal | Row/column ordering artifact | Safe once rows/columns are ordered topologically; report the canonical order |
| `coupled` | Tarjan SCC of size `>= 2` | Coupled (Axiom 1 violated) | Circular feedback; changing one DP in the cycle breaks earlier FRs |
| `coupled_under_parameterized` | `m > n` | Coupled (Theorem 1) | Overloaded DP serves multiple FRs |
| `coupled_deficient` | Match size `< m` (Hall witness) | Coupled or incomplete | Subset of FRs shares too few active DPs, or an FR has no DP |
| `redundant_dps` | `n > m` with full FR matching | Redundant design | Excess DPs; check reduced `m x m` shape after dropping/merging extras |

## 4. Matrix JSON Schema (`version: 1`)

`scripts/analyze_matrix.py` reads UTF-8 JSON from `<matrix.json>` (rejects duplicate JSON keys and non-regular files) and prints JSON (default) or Markdown (`--format markdown`). Pass `--compare <before.json>` when validating a refactored after-matrix against its baseline.

```json
{
  "version": 1,
  "project": "optional-name",
  "revision": "optional-git-sha",
  "scope": "optional-scope-summary",
  "constraints": [
    {"id": "C1", "name": "Constraint description", "source": "path/to/file.py:12"}
  ],
  "frs": [
    {"id": "FR1", "name": "Verb-led requirement", "source": "path/to/file.py:14"}
  ],
  "dps": [
    {"id": "DP1", "name": "ModuleOrInterface", "source": "path/to/file.py:14"}
  ],
  "cells": [
    {
      "fr": "FR1",
      "dp": "DP2",
      "status": "verified",
      "evidence": "path/to/file.py:48",
      "observable_effect": "Changing DP2 alters FR1 output X."
    }
  ]
}
```

Notes:
- `source` accepts a nonempty string or nonempty array of nonempty strings.
- `status` defaults to `"verified"`; set `"uncertain"` for `?` cells.
- Omit zero/independent `.` cells from `cells`.
- `observable_effect` is required on every above-diagonal cell and every off-diagonal cell in a coupled SCC or Hall-deficient subset.

### Exit codes

- `0`: `status == "clean"` (already `diagonal` or `lower_triangular` in submitted order, zero `?` cells, zero missing `observable_effect` entries), and when `--compare <before.json>` is passed, zero `comparison.findings`.
- `1`: Findings or incomplete coverage (`coupled_scc`, `reorder_required`, `under_parameterized`, `hall_deficient`, `redundant_dps`, `unsatisfied_frs`, `unused_dps`, `uncertain_cells`, `missing_observable_effects`), or comparison findings (`fr_removed`, `introduced_above_diagonal`, `uncertain_increased`, `still_coupled`).
- `2`: Invalid CLI arguments, unreadable/non-regular/symlink file, size over 4 MiB, invalid JSON, or schema error (`{"error": ...}` printed on `stdout`).

### Static Tracing and Constraint Guardrails (Observed: 2026-11-28)

Recheck trigger: Recheck if target project linters gain cross-layer direction rules instead of single-file runtime cycle checks, or if its eval scripts change asset pinning conventions.

- **Use `scan_dependencies.py` before filling cells:** Run `python3 -B -I <skill-dir>/scripts/scan_dependencies.py <root> [--lang auto|ts|rust|python] [--layers <layers.json>] [--emit-matrix <skeleton.json>]` to detect file SCCs, layer SCCs, above-diagonal `path:line` edges, and dynamic-import `uncertain_hints`. The `--emit-matrix` skeleton intentionally omits `observable_effect` so `analyze_matrix.py` keeps the Matrix-Before-Refactor Gate enforced.
- **File-level cycle linters miss upward layer coupling:** Rules such as ESLint/oxlint `import/no-cycle` commonly ignore TypeScript `import type` edges and never flag a one-way upward import (`DP1 -> DP4`) unless a single-file runtime loop completes. Trace static imports across declared layer boundaries directly instead of trusting cycle-linter silence.
- **Static-import tracing completeness:** Scan multiline `import ... from` statements, `export ... from` re-exports, dynamic `import(...)`, and `new URL(..., import.meta.url)` calls; strip `?query`/`#hash` suffixes; and resolve extensionless relative specifiers (`.ts`, `.tsx`, `.mts`, `.mjs`, `.js`), `/index.*` directory barrels, and configured path aliases before marking a cell `.`. Note that `scan_dependencies.py` resolves relative `./` and `../` specifiers directly and does not automatically resolve `tsconfig` path aliases or `.js`-to-`.ts` ESM remaps.
- **Rust production vs `#[cfg(test)]` imports:** Exclude inline `#[cfg(test)]` modules when building the production design matrix (`scan_dependencies.py --lang rust` strips inline `#[cfg(test)]` blocks while keeping line numbers) so test-only references inside production files do not fabricate false runtime SCCs. Pass external test files kept under `src/` via `--exclude` if they import test helpers from higher layers.
- **Overloaded schema-plus-registry hub pattern (`TS` / `ESM`):** When an aggregating registry module defines shared types/schemas AND imports shard modules to assemble a combined export, every shard imports the hub back, creating an `m > n` / bidirectional cycle. Extract pure schema/types into an upstream leaf module re-exported by the hub for callers.
- **Hash-pinned or externally verified leaf contracts:** Before relocating a contract file, search tests, evals, and build scripts for SHA-256 or byte-hash checks (for example, hash-pinned guardrail or policy contract files). If a file is byte-pinned and imports nothing internally, record the pin as a Constraint (`C`) and keep it as an unedited low-layer leaf guarded by a boundary test.
- **Layer map JSON schema (`--layers`):** Top-level JSON allows `layers` (required list) and `exclude` (optional glob list). Each entry requires nonempty string `id`, accepts selector lists `files`, `modules`, `prefixes`, `exclude_files`, `exclude_prefixes`, and optional matrix metadata `name`, `fr`, `fr_id`, `source`. Unknown or duplicate keys fail with exit code `2`.
- **Multi-tsconfig TS/ESM separation and boundary tests:** Keep shared type or schema leaves imported by Node-only build or eval scripts free of browser or DOM type imports so Node `tsconfig` checks stay clean. Keep architectural boundary test fixtures inline or in non-test helpers rather than importing another `*.test.*` file.
- **Rust crate handler vs pure schema/validation split:** Break top-level Rust module SCCs by separating HTTP/API handlers and cross-domain validation from pure schema, protocol constant, and capability modules, and avoid placing out-of-module `impl Type` blocks for low-layer types in higher layers (which can hide call-graph cycles behind type method syntax). Verify boundaries by stripping comments, string/raw-string/char literals, and `#[cfg(test)]` blocks while parsing multiline and nested `use crate::{...}` groups and `super::` paths.

## 5. Refactoring Patterns

Only propose refactors after printing the FRs, DPs, Constraints, Matrix, Shape Verdict, and Above-Diagonal Coupling Ledger.

### Stage 1: Coupled to Lower-Triangular (Satisfy Axiom 1)

1. **Split overloaded DPs (`m > n` or Hall bottleneck):** Separate distinct responsibilities living in one god module or shared config struct into dedicated DPs, one per FR.
2. **Break bidirectional calls with a one-way flow:** Replace mutual callbacks (`DP2 -> DP3` and `DP3 -> DP2`) with a pipeline where `DP2` emits an immutable value object or domain event consumed downstream by `DP3`, eliminating the upward read `(FR2, DP3)`.
3. **Assign a single owner to shared mutable state:** When two DPs mutate the same cart, session, or database table, give writes to one DP and pass read-only snapshots downstream.
4. **Extract a shared upstream contract (`DP0`):** When two peer modules read and mutate each other's raw internal structures, introduce an upstream immutable schema/snapshot owner before both peers.

### Stage 2: Lower-Triangular to Diagonal (Optional, Hot-Swappable Modules)

A lower-triangular matrix already prevents backward ripple bugs. Diagonalize a below-diagonal cell `(FR_i, DP_j)` (`i > j`) only when `DP_j` changes frequently, needs A/B swapping, or imposes brittle schema churn on `FR_i`:

- Invert control via an explicit narrow port/adapter owned by `FR_i`, populated at composition root.
- **Axiom 2 (Information Axiom) tie-breaker:** When two candidate refactors both achieve lower-triangular or diagonal form, prefer the candidate with lower information content (fewer moving parts, simpler contracts, fewer indirection layers, easier verification).
