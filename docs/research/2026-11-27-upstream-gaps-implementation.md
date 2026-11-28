# Upstream gaps campaign implementation report

## 1. Scope and isolated branch setup

- **Date:** 2026-11-27
- **Branch and worktree:** `feat/upstream-gaps-swarm` branched off `origin/main` (`c1df37e`) in an isolated worktree without modifying `/main` working changes.
- **Baseline and prep commits:**
  - `66bfcde`: Recorded the 63-repo running upstream watchlist across [upstream-watchlist.json](upstream-watchlist.json) and [upstream-watchlist-specialists.json](upstream-watchlist-specialists.json) with 68 ignored tooling repos, `check_upstream_watchlist.py`, and the 2026-11-27 drift baseline report.
  - `00db78a`: Archived [sources.md](sources.md) entries through 2026-11-09 into [sources-archive-2026-10.md](sources-archive-2026-10.md) so shared research files remain compact.
- **Outcome:** Catalog expanded from 87 skills at baseline (`66bfcde`) to 104 skills cleanly indexed across `docs/catalog.md`, `docs/workflows.md`, and `packs.json`.

## 2. Summary by round

### Round 1 (commit `97f76ab`): Existing-owner refinements and folded UI gaps

- **`scripts/install_links.py` & `scripts/test_install.py`** (`vercel-labs/skills` `e7fd0e9e52f0`, MIT): added symlink-safe stale link detection, discovery deduplication across resolved roots (`.agents/skills`), and directory-descriptor pinning.
- **`review-pr`, `monitor-pr`, `skill-research`** (`google/skills` `gerrit-code-review` at `10c799ee69bc`, Apache-2.0): added `<untrusted_pr_data>` and `<untrusted_source_data>` passive delimiters plus read-before-write isolation.
- **`tune-tests` & `harden-skill`** (`marekkirejczyk/skills` `eebf0afe28e1`, MIT): added a 3-second browser test speed budget rule and category balance (`references/test-layers.md`), plus one-requirement-per-eval-case guidance (`references/evaluation.md`).
- **Motion and mobile-web folds:** folded `emilkowalski/skills` (`64eb3deb9a5f`, MIT) `apple-design` and `jakubkrehel/skills` (`672ae44ace6a`, MIT) `better-motion` into `animate` (`references/fluid-gestures.md`, `defaults.md`, `recipes.md`) and `ui-motion` (`SKILL.md`, `references/performance.md`); folded `mobile-native` concepts into `fit-surface` (`references/mobile-fit.md`).
- **Retained coverage:** inspected `ibelick/ui-skills` (`49289efa4ce2`, MIT) and confirmed existing coverage inside `motion-film` and `produce-film`.
- **Checks on `97f76ab`:** independent reviewer Pass 2 `APPROVE` and full `scripts/verify.sh` exited `0` (`87 skills checked, 0 errors`, `242 files scanned, 0 baseline comments allowed`, 122 script tests, 39 maintainer tests, all bundle tests OK).

### Round 2 (commit `d1d545c`): 8 Priority 1 core engineering skills

Added 8 Priority 1 skills (4 automatic, 4 explicit-only with `agents/openai.yaml`):

- `migrate-to-rust` (`google/skills` `10c799ee69bc` Apache-2.0, plus `trailofbits/skills` `149d7b21f406` CC-BY-SA-4.0 `ideas-only`): `#![forbid(unsafe_code)]` Rust porting workflow with bundled pure-stdlib `migration_check.py`, `migration_ledger.py`, and 5 planted-defect tests in `test_migration_check.py` (exact `int` parity above `2**53` and `10**300`, `isclose` combined tolerance semantics, container-only JSON auto-detection, symlink/O_NOFOLLOW safety, bounded 5-iteration ledgers, optional offline HTML).
- `tdd` (`mattpocock/skills` `bbadaa631c37`, `cursor/plugins` `9e278fe4d4ec`, `obra/superpowers` `22f0b463e7a5`, MIT): vertical-slice red-green cycles at public seams (`references/seams-and-antipatterns.md`).
- `diagnosing-bugs` (`mattpocock/skills`, `obra/superpowers`, `warpdotdev/common-skills` `8792394ff1b6`, MIT): fast red repro loops and falsifiable hypotheses (`references/repro-ladder.md`).
- `domain-modeling` (`mattpocock/skills`, MIT): codebase ubiquitous language (`GLOSSARY.md`), illegal-state-preventing types, and selective ADRs (`references/formats.md`).
- Explicit-only (`/reframe`, `/design-interview`, `/architect-modules`, `/to-tickets`): grounded in `cursor/plugins` `pstack`, `mattpocock/skills`, and `addyosmani/agent-skills` `interview-me` (`e997ac5b9a74`, MIT).
- **Checks on `d1d545c`:** independent Pass-2 `APPROVE` (`84f016d2`) and full `scripts/verify.sh` exited `0` (`95 skills checked, 0 errors`, `245 files scanned, 0 baseline comments allowed`, 5 `test_migration_check.py` tests OK).

### Round 3 (uncommitted at report write): 9 Priority 2 skills and watchlist pin refresh

- Added 7 automatic and 2 explicit-only skills (`9` total):
  - `prototype` (explicit-only, `emilkowalski/skills` + `mattpocock/skills` MIT): UI divergence picker and single-file HTML logic sandbox (`references/picker-and-sandbox.md`).
  - `break-ui` (`emilkowalski/skills` MIT): schema-backed worst-case data stress-testing behind a dev-only toggle (`references/worst-case-catalog.md`).
  - `deprecation-and-migration` (`addyosmani/agent-skills` + `cursor/plugins` `pstack` MIT): external zero-downtime Expand/Contract schema rollouts (`references/expand-contract.md`) plus internal same-wave caller migration.
  - `api-and-interface-design` (`addyosmani/agent-skills` MIT): Contract-First schemas, uniform errors, trust-boundary validation, and atomic idempotency patterns (`references/idempotency-and-contracts.md`).
  - `observability-and-instrumentation` (`addyosmani/agent-skills` MIT): on-call question-driven structured logging, `entryPoint` + correlation IDs, bounded RED/USE histograms, OpenTelemetry traces, and 3-line runbooks (`references/signals-and-runbooks.md`).
  - `property-testing` (strict `ideas-only` clean-room synthesis from `trailofbits/skills` `149d7b21f406` CC-BY-SA-4.0 under repo MIT): algebraic invariants, vacuous-property checks, counterexample triage, and scoped mutation testing (`references/invariants-and-mutations.md`).
  - `handoff` (explicit-only, `mattpocock/skills` MIT): redacted OS temp-dir handoff documents separating verified receipts from unverified state without transferring action authority.
  - `diagnose-ci-failures` (`warpdotdev/common-skills` `8792394ff1b6` MIT): read-only PR CI failure categorization (`<untrusted_ci_data>` defense) producing ordered fix plans.
  - `resolve-merge-conflicts` (`warpdotdev/common-skills` MIT): compact context and index-stage extraction (`scripts/conflict_context.py`) plus 6 real temporary-git planted-defect tests (`scripts/test_conflict_context.py`).
- Updated reciprocal exclusions on Round-2 skills (`migrate-to-rust`, `tdd`, `diagnosing-bugs`, `domain-modeling`), indexed all 104 skills across `docs/catalog.md`, `docs/workflows.md`, and `packs.json`, and refreshed `last_reviewed_sha` / `last_reviewed_date` (`2026-11-27`) for 12 inspected upstream repos across `upstream-watchlist.json` (10) and `upstream-watchlist-specialists.json` (2).

## 3. Licensing boundaries and open verification gaps

- **CC-BY-SA-4.0 `ideas-only` boundary:** For `trailofbits/skills` (`149d7b21f406`), both `migrate-to-rust` and `property-testing` were authored clean-room in original headings, prose, tables, and code without copying upstream wording, structure, or snippets.
- **Unrun evaluation gap:** Repository static, comment-ban, symlink, watchlist, installer dry-run, and CLI/script unit suites run during final commit verification; live LLM behavioral A/B evaluations (`SKILL.md` vs no-skill controls via `/harden-skill`) have not yet been executed for the 17 new skills.
