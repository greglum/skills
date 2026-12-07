# Claim classification and enforcement guide

Break each audited file (`AGENTS.md`, `CLAUDE.md`, harness rules, skills, and
architecture/spec docs) into atomic claims. Give every claim exactly one class.

## 1. Three-way taxonomy

| Class | Test question | Action |
| --- | --- | --- |
| `DELETE` | Does current source code, a type definition, a manifest, a schema, or a code index already state this fact authoritatively? | Delete the prose immediately. |
| `ENFORCE_THEN_DELETE` | Can a compiler, type signature, schema validator, linter, AST rule, unit/contract test, property-based test, or fixed `tdd` replay test from a `ui-property-fuzz` trace reject violations deterministically without human taste? | Implement and prove the executable check first, wire it into CI/gates, then delete the prose. |
| `KEEP_CANDIDATE` | Does this require product judgment, external system context, or human approval that no local automated check can verify? | Trim to the shortest concrete form at its narrowest owner, then test it in Phase 3 ablation. |

## 2. Concrete classification examples

### `DELETE` (restates code, types, or manifests)

- Directory trees and file maps (`src/auth/ handles login, src/db/ holds models...`).
- Lists of npm/make scripts or CLI flags already defined in `package.json`, `Makefile`,
  or `--help`.
- Type shapes, enum values, database columns, or default config values copied from
  code into Markdown.
- Generic coding advice any capable model already follows ("write clean code",
  "handle errors properly", "keep functions cohesive").

### `ENFORCE_THEN_DELETE` (convert to executable check, then delete)

- **Layer/import boundaries** ("controllers must not import repositories directly"):
  encode as an import-linter rule, ESLint `no-restricted-imports`, ArchUnit/depcruise
  rule, or AST test.
- **Forbidden APIs or unsafe patterns** ("never use `eval`", "never call `os.system`",
  "never commit `.env` or hardcoded URLs"): encode in existing linter, semgrep/AST
  check, or pre-commit/verify script.
- **Naming, exports, and file-size caps** ("files stay under 500 lines", "no bare
  `utils.ts`", "kebab-case skill folders"): encode in the repo's existing validator or
  lint configuration.
- **API/schema invariants** ("every endpoint returns `{error: {code, message}}`",
  "all timestamps are UTC ISO-8601"): encode in shared response types, schema
  validators, or contract tests.
- **Doc/link/command freshness** ("every skill must appear in `catalog.md`"): encode in
  a manifest/link check script wired into `verify.sh` or CI.
- **Invariants one example cannot reject** ("sorting is stable", "serialize then parse
  round-trips", "a closed dialog never leaves focus trapped"): encode as a property
  test with a generator, or as a pinned UI-property trace.
- **Formatting and comment rules** ("no em dashes in docs", "no explanatory comments"):
  encode in existing lint or verify scripts.

### `KEEP_CANDIDATE` (irreducible judgment calls)

- **Non-obvious operational or release gates** ("never push to `main` directly",
  "confirm before running database migrations against production").
- **External environment constraints** ("installed Google Chrome stalls TLS keychain;
  use bundled Chromium").
- **Unenforced domain tradeoffs** ("prefer latency over strong consistency on feed
  reads; billing writes must stay strongly consistent").
- **Non-standard local workflows** ("run `scripts/verify.sh` before reporting done"
  when CI is external or non-obvious).

## 3. Enforcement order and proof rules

When converting an `ENFORCE_THEN_DELETE` claim:

1. **Types and module boundaries first:** narrow an API or type so invalid calls do
   not compile or validate.
2. **Existing linter or repo checker second:** extend the tool the repository already
   runs (ESLint or AST checks, or Semgrep rules verified with `semgrep --test` valid
   and invalid samples when the repo already runs Semgrep). Write a repairable
   diagnostic naming `file:line`, the violated invariant, and the concrete replacement.
3. **Contract or behavior test third:** extend the closest suite only when the failure
   is materially harmful and not already caught by types or lints.
4. **Property-based and fixed UI-replay invariant tests fourth:** use only when a
   single example cannot reject the claim and a generator or scripted state assertion
   can. Use `property-testing` for code invariants, or a fixed replay test written
   with `tdd` from a `ui-property-fuzz` minimized trace. This rung never ranks above
   types or linters. Unpinned open-ended UI exploration is non-deterministic and stays
   out of `ENFORCE_THEN_DELETE`; keep such claims as `KEEP_CANDIDATE`.
5. **Planted-defect proof (mandatory, for every rung):**
   - Introduce one realistic violation of the rule in a temporary edit or scratch copy.
   - Run the check and confirm it exits nonzero for the exact intended reason.
   - Revert the violation and confirm the clean tree exits `0`.
   - Confirm the check is actually executed by the repo's verification script or CI
     workflow, not left orphaned on disk.

## 4. Protected boundaries (never silently delete)

Do not delete prose solely because an ablation task did not trigger it if it records:

- Explicit security, privacy, credential-handling, or authorization boundaries not yet
  enforced by code.
- Legal, copyright, or third-party license notices (`LICENSE`, `THIRD_PARTY_NOTICES.md`).
- External production, billing, or human-approval stop gates.

Record every protected exception explicitly in the final report with its file path,
byte size, and reason it could not be enforced in code.
