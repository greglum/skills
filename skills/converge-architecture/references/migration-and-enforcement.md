# Safe migration, anti-regression enforcement, and state schemas

Load this reference before executing Round 1 in Phase 2.

## 1. Safe migration playbook

### Behavioral preservation and Two Hats discipline
- **Two Hats rule (Fowler):** Never mix behavioral changes with structural refactoring in the same edit or commit. If a real bug surfaces during analysis, fix and commit it separately (only if within authorized scope) or log it in `.convergence/pending-confirmations.md`.
- **Characterization tests first (Feathers):** Before refactoring poorly covered code, trace callers and write focused tests locking down current observable behavior (normal paths, boundaries, error outputs, side effects). Verify the characterization tests pass on unmodified code before touching production modules. Follow the repository's test-value policy; do not add redundant tests when existing suites already pin the contract.

### Five-point semantic equivalence check
Before consolidating two similar implementations into one canonical owner, verify all five dimensions match across every branch:
1. Boundaries, rounding, numeric precision, and units.
2. Empty, null/None/undefined, and malformed input handling.
3. Time zone, locale, encoding, and text formatting.
4. Error types, wrapping, fallback defaults, and swallowed vs. thrown errors.
5. Side effects, execution ordering, idempotency, and observability fields.

If any dimension differs, do not silently merge: investigate which behavior is canonical, park the choice in `.convergence/pending-confirmations.md` if product semantics are ambiguous, or keep genuinely distinct concepts separate.

### High-stakes ask-gate and external contract freeze
Park the item in `.convergence/pending-confirmations.md` (`status: "pending_confirmation"`) and continue independent tasks whenever a change touches:
- Money, billing, pricing, invoicing, or accounting calculations with divergent duplicate branches.
- Authentication, authorization, permissions, session tokens, or security boundaries with unclear precedence.
- Data migrations, persistent storage formats, serialized wire formats, or compatibility windows.
- Concurrency, distributed locking, retry idempotency, or ordering invariants without deterministic reproduction.
- Public exports, HTTP/RPC routes, DB table/column names, env var keys, config keys, CLI flags, or URL contracts.

### Closed-loop deletion and Branch by Abstraction
- **Closed loop:** Every refactoring round migrates all in-scope callers AND deletes the replaced legacy implementation and temporary adapters before the round closes.
- **Branch by Abstraction (inside a bounded round or authorized multi-step waiver):** Only introduce a temporary facade when a single migration cannot safely swap atomically. Migrate callers in small verified increments behind the facade, then remove both the legacy supplier and the temporary facade (if shallow) before leaving the worktree. If any coexistence must cross rounds, record `coexistence_waiver` (`reason` + `revisit_trigger`) in `state.json`.
- **Off-graph consumer search before deletion:** Before deleting any symbol, file, or config key, search for string references, reflection/metaprogramming, registry maps, DI containers, route/CLI tables, build/CI scripts, template/doc links, generated code inputs, and sibling-repo exports.
- **File-size cap & move-only splits:** Check repo line/token hooks (often 450-800 lines or 20 KB / 5,000 tokens). When consolidating into a canonical owner pushes a file near the cap, split cohesive independent sub-behaviors into subject-named files in a separate move-only commit (with tests green before and after) before changing behavior.

### Mikado safe-revert on thrash
When a round breaks cascading callers or fails twice (`failed_attempts >= 2`) without a sharp new hypothesis:
1. Revert uncommitted edits in the isolated worktree cleanly (`git checkout` / `git restore`) so the tree stays green.
2. Extract the discovered prerequisite blockers as smaller leaf tasks in `state.json` (or mark `blocked` / `pending_confirmation`).
3. Log the failed attempt and reverted state in `.convergence/progress.md`, then proceed to an independent unblocked task.

## 2. Enforceable architecture and fitness functions

Apply the Enforcement Ladder in strict priority order, extending the repository's existing toolchain before adding anything new:

1. **Structural / module boundary:** Make invalid usage impossible via visibility/export scoping (`index` barrels, package-private visibility, language module boundaries, single canonical entrypoints).
2. **Type system and schema:** Encode valid states and invariants in static types, enums/unions, generics, or existing runtime schema validators (Zod, Pydantic, JSON Schema, SQL constraints).
3. **Existing linter, AST check, or fitness function:** Extend the project's native tool instead of installing a second framework:
   - JS/TS: `dependency-cruiser` (forbidden layer edges, orphan/cycle checks), ESLint `no-restricted-imports`, Biome.
   - Python: `import-linter` contracts, Ruff/Flake8 rules, `pytest` architecture tests.
   - Go / Rust / JVM / .NET: Go `internal/` packages & `golangci-lint` `depguard`; Rust crate/module `pub(crate)` visibility & Cargo workspace layering; ArchUnit / NetArchTest.
   - Polyglot structural rules: `ast-grep` YAML rules (`sgconfig.yml`) or lightweight AST checks wired into existing test/lint commands.
   Write **agent-repairable diagnostics** naming file, line, violated invariant, and exact approved replacement path.
4. **Contract / characterization test:** Add a deterministic test in the closest suite when types and static checks cannot express the runtime invariant.
5. **Unenforced rule (last resort only):** Record a concise note in the local owning doc/ADR and report it explicitly as unenforced.

**Mandatory bad-form proof:** For every newly added or modified mechanical check, verify in an isolated scratch copy (never modifying the committed tree permanently) that a representative violation fails for the intended reason and the fixed tree passes. Record the command and observed failure output in `anti_regression.bad_form_proof`.

## 3. Durable artifact contracts

Keep all convergence bookkeeping inside `<worktree>/.convergence/` (untracked by default so product commits stay clean).

### `.convergence/state.json` schema
Managed and verified by `scripts/convergence_state.py`:

```json
{
  "schema_version": 1,
  "worktree_path": "/path/to/worktree",
  "branch": "arch/converge-20261128-core",
  "base_sha": "<40-char-sha>",
  "scope": "full-repository",
  "max_rounds": null,
  "track_state": false,
  "occupied_paths": ["path/owned/elsewhere.ts"],
  "baseline_checks": [{"command": "npm test", "exit_code": 0, "required": true}],
  "tasks": [
    {
      "id": "T-001",
      "title": "Unify duplicate pricing calculators into domain/pricing",
      "domain": "Business logic and domain model",
      "priority": "high",
      "status": "done",
      "failed_attempts": 0,
      "new_hypothesis": "",
      "blocker_reason": ""
    }
  ],
  "rounds": [
    {
      "round_id": "R-001",
      "status": "done",
      "task_ids": ["T-001"],
      "commit_sha": "<40-char-sha>",
      "touched_paths": ["src/domain/pricing.ts", "src/api/checkout.ts"],
      "override_occupied_paths": [],
      "legacy_retired": true,
      "coexistence_waiver": null,
      "verification": [
        {"command": "npm test", "exit_code": 0, "required": true}
      ],
      "review": {"status": "passed", "unresolved_blockers": 0, "notes": ""},
      "anti_regression": {
        "status": "enforced_and_proven",
        "check_ref": ".dependency-cruiser.js#no-legacy-pricing",
        "bad_form_proof": "Scratch import of legacy/price failed depcruise exit 1"
      }
    }
  ],
  "acceptance_criteria": {
    "authoritative_business_concepts": {"status": "verified", "evidence": "..."},
    "clear_module_boundaries": {"status": "verified", "evidence": "..."},
    "no_unexplained_duplicates": {"status": "verified", "evidence": "..."},
    "no_unapproved_cycles": {"status": "verified", "evidence": "..."},
    "domain_decoupled": {"status": "verified", "evidence": "..."},
    "feature_locality": {"status": "verified", "evidence": "..."},
    "automated_anti_regression": {"status": "verified", "evidence": "..."},
    "contracts_preserved": {"status": "verified", "evidence": "..."}
  },
  "final_gates": [{"command": "npm test", "exit_code": 0, "required": true}],
  "stop_status": "CONVERGED",
  "stop_reason": "All high/medium tasks resolved and 8 acceptance criteria verified."
}
```

### Append-only `.convergence/progress.md` entry
Append one block after each round commit or Mikado revert; never rewrite history to hide failures:

```markdown
## Round R-001 (2026-11-28T09:15:00Z) - T-001
- Status: done | Commit: <sha>
- Options considered: (A) wrapper adapter vs (B) direct caller migration + deletion (chosen: lowest complexity)
- Deleted legacy paths: src/legacy/old_pricing.ts
- Verification: `npm test` -> exit 0; `npx depcruise src` -> exit 0
- Blind review: passed (0 unresolved blockers)
- Anti-regression: `.dependency-cruiser.js#no-legacy-pricing` (bad-form check failed exit 1 in scratch)
```

### `.convergence/adr/ADR-NNNN-<slug>.md` template
```markdown
# ADR-NNNN: <Short decision title>
- Status: accepted
- Round: R-001
- Context: <Entropy problem, co-change evidence, and constraints>
- Options compared: <Option A vs Option B and Deletion/Deepening Test outcome>
- Decision: <Chosen canonical rule/owner and why lowest total complexity>
- Consequences & enforcement: <Deleted paths, preserved contracts, and automated check location>
```

### `.convergence/pending-confirmations.md` decision packet
```markdown
## PC-001: <Decision title> (Task T-004)
- Why confirmation needed: <Product rule / external contract / high-stakes ambiguity>
- Current copies or conflict: <file:line locations and semantic differences>
- Options & recommendation: <Option A vs Option B with tradeoffs>
- Question to settle: <One direct question for the user>
```

### Blind independent reviewer brief
Provide only: the exact round diff (`git show <sha>` or base..head diff), affected contract/caller paths, repository rules (`AGENTS.md` / `REVIEW.md`), and verification outputs. Exclude author justifications. Require explicit pass/fail findings on: behavioral parity, Deletion Test, Deepening Test, incomplete caller migration or lingering legacy paths, over-abstraction, and external contract preservation.
