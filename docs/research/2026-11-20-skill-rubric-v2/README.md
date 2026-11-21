# Independent Skill Catalog Baseline (Rubric v2)

Independent baseline evaluation of all 69 skills at `origin/main` SHA `372275d8ceeb20203f6ac7859cb1b7ab2b96501a` (2026-11-20). Scored strictly against [rubric.md](rubric.md) (frozen before scoring in commit `ee7f1ea`) Scorers were instructed not to read the earlier baseline in `docs/research/2026-11-20-skill-baseline/`, which exists in the scored tree.

## Method

1. **Deterministic facts (`collect_facts.py` -> `facts.json`):** Extracted metadata, description budgets (360 chars automatic / 600 chars explicit-only), Claude+Codex invocation alignment, pack/companion maps, bundle sizes, link depths, unlinked Markdown files, `scripts/check.py` errors, and `inspect_skill.py` findings for all 69 bundles (57 automatic, 12 explicit-only, 30 with `scripts/`, 3 without script tests: `deslop`, `fit-surface`, `retro-guardrails`).
2. **Overlap map (`overlap_map.json`):** One `gemini-4-neon-high` worker read all 69 descriptions and recorded 139 confusable pairs (`99` `auto-auto`, `30` `auto-explicit`, `10` `explicit-explicit`), realistic shared requests, and where any tie-breaker sits (`both_descriptions`: 16, `a_description_only`: 19, `b_description_only`: 37, `body_only`: 18, `none`: 49).
3. **Pilot calibration (`calibration.json`):** Two independent `gemini-4-neon-high` scorers (`pilot-a`, `pilot-b`) scored 6 diverse skills (`acp`, `bounded-generative-ui`, `diagram-design`, `harden-skill`, `retro`, `review-source`). Across 96 metric pairs: MAD = `0.083`, `84.4%` exact, `99.0%` within `0.5`, `100.0%` within `1.0`, `0` pairs `> 1.0`.
4. **Full baseline (`scores.json`, `scores.csv`, `fixes/`):** Nine `gemini-4-neon-high` workers (`scorer-1`..`scorer-9`) scored all 69 skills read-only without running bundle scripts. Every `index % 5 == 0` skill (14 skills, `20.3%`) received an independent second scoring on a separate worker. Three `gemini-4-carbon-high` verifiers (`verifier-1`..`verifier-3`, 1 per 3 scorers) were asked to audit all `129` rater-level scores `<= 6.0` plus `179` sampled citations (`308` checks, a run total that per-check records do not reconstruct). `scores.json` records a verifier status on `261` final cells (`108` at or below `6.0`, `153` sampled above): `260` confirmed, `1` refuted.
5. **Trigger evidence (`trigger_eval.json`):** Ran 5 should-trigger and 5 near-miss should-not-trigger queries on 10 low-scoring automatic skills in an isolated workspace (not exactly the bottom 10 by pre-trigger mean: `tune-tests`, 8.375, was not run while `animate` and `continue-pr`, 8.406, were) (`claude -p --setting-sources project --model sonnet --permission-mode plan`, observing `tool_use: Skill`). Updated `M16_behavioral_evidence` only for those 10 skills.

## Results

- **Catalog mean score:** `8.846` across 69 skills (`1,104` skill-metric cells).
- **Double-score agreement (14 skills, 224 pairs):** MAD = `0.156`, `77.2%` exact, `92.4%` within `0.5`, `99.1%` within `1.0`, `QWK = 0.989` overall, inflated by spread between metrics: `0.971` without `M16` and `0.784` without `M02` and `M16`. Two pairs differed by `1.5`: `graph-engineering` `M11_bundled_code` (`9.5` vs `8.0`) and `refresh-worktrees` `M02_sibling_boundaries` (`8.5` vs `7.0`). Final merged cells use the stricter verified rater to preserve exact deduction arithmetic.
- **Carbon verification (`261` final cells recorded; run total `308`):** `260` confirmed, `1` refuted. Refuted item: `motion-film.M13_consistency_composition` adjusted `8.0 -> 8.5` (`narration.md:72` refers to numbered steps inside the same skill, not orchestrator child skills).
- **Blocker (1):** `skills/deslop-ui/scripts/ui-tells.sh:51` uses `perl -ne` on unguarded filename arguments and passes `$@` to `find` without dash-prefix protection.

### Metric summary (69 skills)

| Metric | Mean | Min | `< 9.5` | `<= 6.0` |
| --- | ---: | ---: | ---: | ---: |
| `M01_discovery_triggering` | 9.20 | 8.0 | 24 | 0 |
| `M02_sibling_boundaries` | 5.07 | 1.0 | 65 | 38 |
| `M03_unique_value` | 9.94 | 8.0 | 1 | 0 |
| `M04_simplicity` | 9.54 | 7.5 | 18 | 0 |
| `M05_token_cost` | 9.69 | 8.0 | 7 | 0 |
| `M06_structure_packaging` | 9.62 | 8.0 | 19 | 0 |
| `M07_procedure` | 9.55 | 8.0 | 10 | 0 |
| `M08_completion_verification` | 9.59 | 7.5 | 6 | 0 |
| `M09_failure_handling` | 9.38 | 7.5 | 13 | 0 |
| `M10_safety_authority` | 9.69 | 8.5 | 7 | 0 |
| `M11_bundled_code` | 9.51 | 6.0 | 11 | 1 |
| `M12_portability` | 9.80 | 9.0 | 6 | 0 |
| `M13_consistency_composition` | 9.12 | 7.5 | 38 | 0 |
| `M14_writing_style` | 9.86 | 9.0 | 4 | 0 |
| `M15_freshness_provenance` | 9.59 | 7.5 | 18 | 0 |
| `M16_behavioral_evidence` | 2.39 | 1.0 | 69 | 69 |

### Trigger eval summary (10 lowest-scoring automatic skills)

Harness: Claude Code 2.1.325 (`claude-sonnet-5-5`). Codex CLI was `UNAVAILABLE`. Antigravity `agy` 1-query preflight verified `read_file` skill-load tracing (`NOT RUN` for 100-query batch).

| Skill | Positives | Negatives | Post-trigger `M16` |
| --- | ---: | ---: | ---: |
| `motion-film` | 5/5 | 5/5 | 5.5 |
| `retro-guardrails` | 5/5 | 5/5 | 4.0 |
| `deslop` | 5/5 | 5/5 | 4.0 |
| `audit-ai-code` | 5/5 | 5/5 | 4.0 |
| `continue-pr` | 5/5 | 5/5 | 4.0 |
| `global-code-review` | 4/5 | 5/5 | 4.0 |
| `web-app-design` | 4/5 | 5/5 | 5.5 |
| `learn-taste` | 2/5 | 5/5 | 2.5 |
| `docs-sync` | 2/5 | 5/5 | 2.5 |
| `animate` | 2/5 | 5/5 | 2.5 |

## Limits and Models Used

- **Models:** Coordinator `gemini-4-hydrogen-xhigh`; `overlap-mapper`, `pilot-a/b`, and `scorer-1..9` on `gemini-4-neon-high`; `verifier-1..3` on `gemini-4-carbon-high`; trigger runner on `claude-sonnet-5-5`.
- **Limits:** Scorers did not execute bundle scripts; `M16` outcome scores reflect `docs/verification.md` and `scripts/verify.sh` suites (`0/69` skills had paired with-vs-without runs graded by a separate judge at this SHA); Codex triggering was unavailable due to usage limits.
## Post-Hardening Final Rescore

Final combined rescore of all 70 skills at combined tree SHA `7e41c9d98ebda25e41cd37cc58ab7670409c7fca` (union of PRs #117-#124 and #127 rebased onto `origin/main` SHA `e6314e904a7a3915322e40e0f1a5ddcc9d87a22c` from PR #126). All nine hardening PRs subsequently landed on `origin/main` through `fbbe91fb4238a60b33054a255af6ca2f8be5ceaf`, with byte-for-byte tree equality verified (`7e41c9d9^{tree} == fbbe91fb^{tree} == cf0c2028d1f0be4ca0cec6159fca778177653a58`).

### Provenance and Batch PRs

- **69-skill baseline SHA:** `372275d8ceeb20203f6ac7859cb1b7ab2b96501a` (`69` skills scored in `scores.json`).
- **70th skill baseline SHA:** `e6314e904a7a3915322e40e0f1a5ddcc9d87a22c` (PR #126 added `delete-comment`, scored initially before #127 hardening; CSV marks its `372275d` baseline columns as `N/A`).
- **Merged hardening PRs (all landed on `main`, `local-ci` `SUCCESS`, tree parity verified at `fbbe91fb4238a60b33054a255af6ca2f8be5ceaf`):**
  - PR #117 (`harden/batch-1-review-audit`): `83884ac79efd7443d2a89f58d72e27f7fa251f49`
  - PR #118 (`harden/batch-2-ui-motion-deslop`): `7eea87d00acfa9e6e64fcd7c47903bec270620ec`
  - PR #119 (`harden/batch-3-retro-learning`): `33b6ee17cf8e4d314fdad93b2c59e75348e91fc7`
  - PR #120 (`harden/batch-4-git-pr-lifecycle`): `a3dcd2b544a6a997a6656bc7100b8e109b33bff0`
  - PR #121 (`harden/batch-5-film-content-docs`): `c32c4356f37b1b2f465322286fede3b54add434d`
  - PR #122 (`harden/batch-8-repo-cleanup`): `65f8eab41c4709b89e0c8a41213e0ac6ae2671aa`
  - PR #123 (`harden/batch-6-data-telemetry`): `86663b6081c0d2a0f0e48cb2496b33da890fa06e`
  - PR #124 (`harden/batch-7-architecture-tooling`): `fbbe91fb4238a60b33054a255af6ca2f8be5ceaf`
  - PR #127 (`harden/batch-9-delete-comment`): `3bae6c01585fc386b789ce16a87078dceb9244e0`
- **Rescore and verifier models:** `gemini-4-neon-high` for final rescoring; `gemini-4-carbon-high` (`final-verifier-3`) for independent verification (`134/134` confirmed, `0` refuted in `final_verification.json`).

### Post-Hardening Summary (70 Skills)

- **Overall catalog mean (all 16 metrics, 70 skills):** `9.593` (`69`-skill matched comparison: `8.846` at `372275d` to `9.594`).
- **Non-behavioral mean (`M01`-`M15`, 70 skills):** `9.972` (`69`-skill matched comparison: `9.277` at `372275d` to `9.973`).
- **Cells `< 9.5`:** `72` of `1,120` cells (`70` on `M16_behavioral_evidence`, `2` on `M06_structure_packaging`, `0` on all other `M01`-`M15` metrics). Every `< 9.5` cell has a verified entry in `written_reasons.json`.
- **M06 `harness-extension` inter-rater note:** `scripts/check.py` and `docs/maintainers/authoring.md` require `disable-model-invocation: true` alongside `agents/openai.yaml` `allow_implicit_invocation: false` on explicit-only skills (`13` skills), which triggers one `harness-extension` warning in `inspect_skill.py`. Final scorers treated this equally weighted Precedence-1 mandate either as an external `-1.0` deduction (`9.0` on `polish-animations` and `review-integration`, logged as `external_limit` in `written_reasons.json`) or `-0.0` under Precedence-1 override (`10.0` on the other 11 explicit-only skills).
- **Behavioral evidence (`final_evidence_index` counts):** `33` skills with passing bundled unit test suites (`0` failing), `31` skills with post-hardening `5+5` Antigravity (`agy -p --sandbox`, `gemini-4-hydrogen-low`) trigger traces, and `16` skills with post-hardening paired trials. Post-hardening Claude Code (`2.1.325`) and Codex CLI (`0.165.0`) live triggers were blocked by external quota/usage limits.

| Metric | 69-skill Base Mean | Base Min | Base `<9.5` | 70-skill Final Mean | Final Min | Final `<9.5` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `M01_discovery_triggering` | 9.20 | 8.0 | 24 | 9.99 | 9.5 | 0 |
| `M02_sibling_boundaries` | 5.07 | 1.0 | 65 | 9.99 | 9.5 | 0 |
| `M03_unique_value` | 9.94 | 8.0 | 1 | 10.00 | 10.0 | 0 |
| `M04_simplicity` | 9.54 | 7.5 | 18 | 9.96 | 9.5 | 0 |
| `M05_token_cost` | 9.69 | 8.0 | 7 | 9.95 | 9.5 | 0 |
| `M06_structure_packaging` | 9.62 | 8.0 | 19 | 9.96 | 9.0 | 2 |
| `M07_procedure` | 9.55 | 8.0 | 10 | 9.99 | 9.5 | 0 |
| `M08_completion_verification` | 9.59 | 7.5 | 6 | 9.96 | 9.5 | 0 |
| `M09_failure_handling` | 9.38 | 7.5 | 13 | 9.96 | 9.5 | 0 |
| `M10_safety_authority` | 9.69 | 8.5 | 7 | 9.95 | 9.5 | 0 |
| `M11_bundled_code` | 9.51 | 6.0 | 11 | 9.97 | 9.5 | 0 |
| `M12_portability` | 9.80 | 9.0 | 6 | 9.99 | 9.5 | 0 |
| `M13_consistency_composition` | 9.12 | 7.5 | 38 | 9.98 | 9.5 | 0 |
| `M14_writing_style` | 9.86 | 9.0 | 4 | 9.98 | 9.5 | 0 |
| `M15_freshness_provenance` | 9.59 | 7.5 | 18 | 9.94 | 9.5 | 0 |
| `M16_behavioral_evidence` | 2.39 | 1.0 | 69 | 3.91 | 1.0 | 70 |
