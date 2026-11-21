# Skill Catalog Hardening Plan

Ordered by `expected_gain * confidence` using verified baseline v2 scores (`372275d`), live Claude Code trigger rates, and comparison v1 reconciliations. Skills sharing confusable boundaries change together in one PR.

## Ownership and Isolation Rules

- **Shared files (coordinator-only):** `docs/catalog.md`, `docs/workflows.md`, `docs/verification.md`, `packs.json`, `harnesses.json`, `README.md`, `CONTRIBUTING.md`, `scripts/`. No worker edits shared files directly.
- **Bundle edits (Hydrogen `gemini-4-hydrogen-high`):** Each builder works in an external candidate copy built via `skills/harden-skill/scripts/apply_candidate.py snapshot-bundle` covering only its assigned `skills/<name>/` directories.
- **Independent review (`gemini-4-neon-high` or `gemini-4-carbon-high`):** Every candidate is reviewed blind against `rubric.md` and original files, and rescored by a scorer who did not build it.
- **Script defects:** Every bundled script defect requires a regression test that fails on the baseline script and passes on the candidate.
- **Routing changes:** Any description edit touching an overlap pair runs before/after 5 positive + 5 near-miss negative queries on both skills in the pair where observable traces exist.
- **Delivery:** One PR per batch off current `main`. Merging each batch PR needs explicit owner approval.

## Priority Batches (All 69 Skills + Repo Cleanup)

### 1. `batch-2-ui-motion-deslop` (Gain x Confidence: 9.5/10, 10 skills)
**Skills:** `animate`, `bounded-generative-ui`, `deslop`, `deslop-ui`, `find-animation-opportunities`, `fit-surface`, `polish-animations`, `review-animations`, `ui-motion`, `web-app-design`.
**Owners:** Worker A (`deslop`, `deslop-ui`, `bounded-generative-ui`, `fit-surface`, `web-app-design`); Worker B (`animate`, `find-animation-opportunities`, `polish-animations`, `review-animations`, `ui-motion`); Coordinator (`packs.json`, `docs/catalog.md`, `docs/workflows.md`, `docs/verification.md`).
**Targets:**
- Fix blocker in `skills/deslop-ui/scripts/ui-tells.sh:51` (`perl -ne` unsafe ARGV open and unguarded `find $@`) with planted-defect test; align extensions with `SKILL.md:96`.
- Add automated tests (`verify.sh`-discovered) for `fit-surface` (`collect-surface.mjs`, `check-browser.mjs`) and `deslop` scripts.
- Fix `animate` `2/5` trigger miss and mutually exclude all UI/motion/deslop pairs (`animate`/`ui-motion`/`review-animations`/`find-animation-opportunities`/`polish-animations`/`web-app-design`/`bounded-generative-ui`/`deslop`/`deslop-ui`).
- Flatten depth-2 references in `ui-motion` (`performance.md:46` -> `sources.md`) and `web-app-design` (`design-synthesis.md:62`); trim generic site essays (`37..40`) in `web-app-design`.
- Add browser-unavailable fallback, `compatibility`, and `codex-policy` fixes on `bounded-generative-ui`.

### 2. `batch-1-review-audit` (Gain x Confidence: 9.2/10, 12 skills)
**Skills:** `audit-ai-code`, `delete-first`, `find-bug-variants`, `global-code-review`, `guided-review`, `review-integration`, `review-pending-changes`, `review-recent-commits`, `review-source`, `security-audit`, `simplify-code`, `state-machine-audit`.
**Owners:** Worker A (`audit-ai-code`, `delete-first`, `global-code-review`, `guided-review`, `review-source`, `simplify-code`); Worker B (`find-bug-variants`, `review-integration`, `review-pending-changes`, `review-recent-commits`, `security-audit`, `state-machine-audit`); Coordinator (`docs/catalog.md`, `docs/workflows.md`, `packs.json`, `harnesses.json`).
**Targets:**
- Resolve the 11-way `M02` review/cleanup cluster (`review-source` `1.0`, `audit-ai-code` `1.0`, `global-code-review` `1.0`, `delete-first` `1.0`, `state-machine-audit` `1.0`, `simplify-code` `3.5`) across both descriptions of every pair (including v1-only overlaps like `audit-ai-code`/`review-recent-commits` and `global-code-review`/`simplify-code`).
- Remove auto/explicit mode-mixing from `delete-first` and `simplify-code` (`SKILL.md` + `docs/workflows.md`).
- Link orphaned `global-code-review/references/gates.md` and `security-audit/examples/scanner-report.sarif`.
- Strip unused `arguments` / `argument-hint` frontmatter warnings (`review-pending-changes`, `review-recent-commits`) and align `codex-policy` / `compatibility`.

### 3. `batch-3-retro-learning` (Gain x Confidence: 9.0/10, 9 skills)
**Skills:** `analyze-agent-history`, `encode-correction`, `harden-skill`, `learn-taste`, `retro`, `retro-agent-context`, `retro-agent-friction`, `retro-guardrails`, `retro-verification`.
**Owners:** Worker A (`retro`, `retro-guardrails`, `retro-verification`, `retro-agent-context`, `retro-agent-friction`); Worker B (`analyze-agent-history`, `encode-correction`, `harden-skill`, `learn-taste`); Coordinator (`scripts/test_shared_copies.py`, `packs.json`, `docs/catalog.md`).
**Targets:**
- Add automated unit + planted-defect regression tests for all 5 canonical `retro-guardrails` scripts (`collect_history.py`, `git_evidence.py`, `github_evidence.py`, `repo_controls.py`, `retro_state.py`), keeping copies synced across `retro-*` (`scripts/test_shared_copies.py`).
- Fix `analyze-agent-history` sort order contradiction (`references/formats.md:21` vs `scripts/analyze_history.py:129`).
- Fix `retro-agent-friction` (`friction_counts.py:33` undocumented `hook_blocked`, `--locate` exit 0 on blocked stores, failure tests).
- Fix `learn-taste` `2/5` trigger miss and mutually exclude `retro`/`learn-taste`/`encode-correction`/`analyze-agent-history`/`retro-*` pairs; split undated harness limits in `harden-skill/references/rubric.md:90`.

### 4. `batch-5-film-content-docs` (Gain x Confidence: 8.6/10, 10 skills)
**Skills:** `content-marketing`, `distribution-draft`, `docs-sync`, `extract-documents`, `find-docs`, `motion-film`, `repurpose-long-video`, `social-research`, `thumbnail-production`, `to-spec`.
**Owners:** Worker A (`motion-film`, `repurpose-long-video`, `thumbnail-production`); Worker B (`content-marketing`, `distribution-draft`, `social-research`, `docs-sync`, `extract-documents`, `find-docs`, `to-spec`); Coordinator (`packs.json`, `docs/catalog.md`, `docs/workflows.md`).
**Targets:**
- Fix `docs-sync` `2/5` trigger miss (explicit directory/CLI/navigation/link cues without overlapping `deslop` or `to-spec`).
- Flatten `motion-film` depth-2 reference chains (`28` refs), add `contact_sheet.py` unit + `max(2, ...)` regression test, add `reconcile-metric` companion fallback.
- Link orphaned `distribution-draft/references/sources.md`.
- Declare `content-marketing` -> `thumbnail-production` companion in `packs.json` + absent fallback (`M09` reconciled `9.0`); clarify `to-spec` pointer/path rule (`SKILL.md:26` vs `:94`) and draft path (`M07` reconciled `8.0`).

### 5. `batch-4-git-pr-lifecycle` (Gain x Confidence: 8.3/10, 9 skills)
**Skills:** `acp`, `continue-pr`, `create-pr`, `land-pr`, `monitor-pr`, `plan-pr-stack`, `refresh-worktrees`, `repository-cleanup`, `review-pr`.
**Owners:** Worker A (`acp`, `create-pr`, `land-pr`, `review-pr`, `monitor-pr`); Worker B (`continue-pr`, `plan-pr-stack`, `refresh-worktrees`, `repository-cleanup`); Coordinator (`docs/catalog.md`, `docs/workflows.md`, `harnesses.json`).
**Targets:**
- Disambiguate `acp`/`create-pr`/`land-pr`/`review-pr`/`continue-pr`/`plan-pr-stack`/`monitor-pr`/`refresh-worktrees`/`repository-cleanup` (including `refresh-worktrees` vs `repository-cleanup` remote cleanup boundary).
- Clean `acp` unused `files` argument and non-required `arguments` warning; fix `land-pr` non-landed output templates and remote PR status check (`M08` reconciled `8.5`).
- Link orphaned `plan-pr-stack/assets/example-snapshot.json` and document report paths.

### 6. `batch-7-architecture-tooling` (Gain x Confidence: 8.1/10, 10 skills)
**Skills:** `agent-readiness`, `app-verifier`, `codebase-metrics`, `diagram-design`, `graph-engineering`, `loop-engineering`, `skill-research`, `system-anatomy`, `tune-tests`, `write-swift`.
**Owners:** Worker A (`agent-readiness`, `app-verifier`, `codebase-metrics`, `loop-engineering`, `tune-tests`); Worker B (`diagram-design`, `graph-engineering`, `system-anatomy`, `skill-research`, `write-swift`); Coordinator (`packs.json`, `docs/catalog.md`, `docs/workflows.md`).
**Targets:**
- Fix `graph-engineering/scripts/evidence-graph.mjs:85` symlink CLI guard bug with failing-on-baseline regression test; add read-only architecture-question branch.
- Fix `system-anatomy/references/mechanisms.md:50` relative catalog path (`M12` reconciled `8.5`).
- Clarify `codebase-metrics` profile/scale selection (`M04` reconciled `8.0`).
- Declare `diagram-design` companions (`deslop`, `deslop-ui`) in `packs.json`; deduplicate `tune-tests` repeated rules; fix `P058`/`P059` (`diagram-design`/`graph-engineering`/`system-anatomy`) boundaries.

### 7. `batch-6-data-telemetry` (Gain x Confidence: 7.9/10, 9 skills)
**Skills:** `compare-experiments`, `learn-domain`, `map-data-source`, `onboard-data`, `postgres-investigate`, `reconcile-metric`, `telemetry-anomalies`, `telemetry-contract`, `temporal-validation`.
**Owners:** Worker A (`compare-experiments`, `telemetry-anomalies`, `telemetry-contract`, `temporal-validation`); Worker B (`learn-domain`, `map-data-source`, `onboard-data`, `postgres-investigate`, `reconcile-metric`); Coordinator (`packs.json`, `docs/catalog.md`, `docs/workflows.md`).
**Targets:**
- Fix `temporal-validation` step order (fold preprocessing before scoring) and `folds.csv` -> `forecasts.json` contract (`M07` reconciled `7.5`).
- Add known-clean-absent fallback to `telemetry-anomalies` (`M09` reconciled `8.0`).
- Fix `compare-experiments` mixed-sign confirmation wording (`input-contract.md:91`) and post-hoc export workflow (`M07` reconciled `8.5`).
- Declare `learn-domain` -> `extract-documents` companion in `packs.json` + link/document `assets/` fixtures; disambiguate `map-data-source`/`reconcile-metric`/`learn-domain`/`postgres-investigate`.

### 8. `batch-8-repo-cleanup` (`delete-first`, `simplify-code`, `docs-sync`)
**Scope (Coordinator + `gemini-4-carbon-high` independent verifier):** `scripts/`, `docs/` (non-research docs and maintainer tooling), `packs.json`, `harnesses.json`, `README.md`, `CONTRIBUTING.md`.
**Targets:** Identify dead helpers/docs, simplify duplicate script logic across `scripts/` and `docs/maintainers/`, verify zero callers/failure-path regressions via independent Carbon inspection before any deletion, never delete tests of live behavior, propose deletions for owner approval, and sync `docs/catalog.md`, `docs/workflows.md`, `docs/verification.md`, `docs/overview.md`, and `README.md` with all hardened bundles.

## Verification Strategy for `9.5+` or Verified Written Reasons

- Every batch gets blind candidate review (`gemini-4-neon-high` / `gemini-4-carbon-high`), independent rescoring against `rubric.md`, paired behavioral before/after cases (graded blind by separate judge), and before/after trigger runs on modified routing boundaries.
- For `M16_behavioral_evidence`, skills whose full live external-service/multi-harness evaluation costs exceed available time/quota (e.g., Codex CLI usage limit, live Postgres/GitHub/Remotion/Xcode runs) receive verified written reasons (`cost > benefit` or `external limit`) audited by an independent `gemini-4-carbon-high` reviewer. Written reasons are reported as limits; they do not raise `M16` scores.
