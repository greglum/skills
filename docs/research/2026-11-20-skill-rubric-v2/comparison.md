# Baseline Comparison: Rubric v2 vs. Earlier Baseline

Comparison of `docs/research/2026-11-20-skill-rubric-v2/` (SHA `372275d`) against `docs/research/2026-11-20-skill-baseline/` (62 skills at `2ee9068`, 7 at `b59c6a0`, with `map-data-source` stale before PR #112).

## Summary

| Dimension | Baseline v1 (`2026-11-20-skill-baseline`) | Baseline v2 (`2026-11-20-skill-rubric-v2`) |
| --- | --- | --- |
| Revision | Mixed (`2ee9068` / `b59c6a0`), 1 stale row | Uniform (`372275d`) |
| Mean score | `9.14` | `8.846` |
| Calibration | 6 pilot skills; full prompt included examples | 6 pilot skills (MAD `0.083`), zero example scores |
| Double scoring | None in full run (1 rater/skill) | 14 skills (`index % 5 == 0`), MAD `0.156`, QWK `0.989` (`0.784` without `M02` and `M16`) |
| Verification | Sampled line checks + `build_report.py` | 3 Carbon verifiers: `260/261` recorded final cells confirmed (`1` refuted) |
| Overlap pairs | `172` (1 pass) | `139` (`124` shared, `48` v1-only, `15` v2-only) |
| Blockers found | `0` | `1` (`skills/deslop-ui/scripts/ui-tells.sh:51`) |
| Live trigger tests | `0` | `100` Claude Code queries (`10` lowest auto skills) |

## Systematic Biases

- **Mean gap (`8.846` vs `9.14`):** the behavioral metric explains all of it. Excluding `v1` `evaluation_readiness` and `v2` `M16`, the means are `9.274` and `9.277`; excluding boundary metrics as well, `v2` is higher (`9.577` vs `9.455`). `v1` separately documented `+0.3` to `+0.6` drift against its own pilot.
- **v1 static `evaluation_readiness` vs. v2 `M16_behavioral_evidence`:** `v1` scored `evaluation_readiness` from bundle text (`mean 7.12`), missed `docs/verification.md` trials, and ran no trigger traces. `v2` requires observable traces and independent-judge paired trials (`mean 2.39`).
- **v1 boundary inversion:** `v1` penalized `explicit-explicit` pairs more heavily than `auto-explicit`, and missed mode-mixing (`delete-first`, `simplify-code`). `v2` penalizes `auto-auto` most (`-3.0`/`-2.0`/`-1.5`) and charges `-2.0` for mixing modes.
- **v1 vs. v2 rule-repetition split:** `v1` charged repeated rules under `token_economy`, whereas `v2` charges repetition under `M04_simplicity` and reserves `M05_token_cost` for file lengths, inline dumps, orphaned docs, and depth-2 reference chains.
- **v2 lighter procedural/failure scrutiny on 8 cells:** `v2` scorers missed or under-penalized 8 real source defects caught by `v1` (`reconciled` table below).

## Disagreements >= 1.5 Points (181 Aligned Pairs)

Full 181-pair machine-readable adjudication sits in `comparison.json`.

- **69 pairs (`evaluation_readiness` vs. `M16_behavioral_evidence`):** All 69 `v2_supported`. `v2` measures runtime traces and paired evaluations rather than prose readiness, confirmed by 100 live Claude Code trigger queries where 3 skills (`learn-taste`, `docs-sync`, `animate`) hit only `2/5` positives.
- **42 pairs (`boundary_clarity` vs. `M02_sibling_boundaries`):** `v2_supported_method` on weighting and mode-mixing; however, 48 `v1_only` confusable pairs (such as `audit-ai-code` vs `review-recent-commits`, `bounded-generative-ui` vs `deslop-ui`, `continue-pr` vs `refresh-worktrees`, `delete-first` vs `repository-cleanup`, `global-code-review` vs `simplify-code`) are real overlaps and will be fixed alongside the 139 `v2` pairs in [hardening-plan.md](hardening-plan.md).
- **70 remaining non-M02/M16 pairs:**
  - **33 `v2_supported`:** `v2` exposed verified defects `v1` missed, including `deslop-ui` `ui-tells.sh:51` unsafe ARGV open (`M11` `7.5` vs `9.5`), `fit-surface` and `retro-guardrails` untested scripts (`M11` `7.5` vs `10.0`, `6.0` vs `8.0`), `analyze-agent-history` `formats.md:21` sort contradiction (`M13` `8.0` vs `9.5`), `bounded-generative-ui` missing browser fallback (`M09` `7.5` vs `9.5`), depth-2 reference chains in `ui-motion`/`web-app-design`, orphaned files in `distribution-draft`/`global-code-review`/`plan-pr-stack`/`security-audit`, and false-positive `v1` penalties on `extract-documents`, `monitor-pr`, and `security-audit`.
  - **10 `rubric_split`:** `token_economy` vs `M05_token_cost` where `v2` tracked repetition under `M04_simplicity` instead.
  - **19 `rubric_calibration_difference`:** Minor anchor differences without factual errors (`1.5` to `2.0` spread across holistic vs deduction thresholds).
  - **8 `v1_supported` (`reconciled` column below):** Source-verified defects `v2` missed or under-penalized. Original `v2` baseline scores stay unchanged; `reconciled` records the corrected value.

### Reconciled v2 Cells (Only Where v2 Erred)

| Skill | Metric | v1 | v2 Baseline | Reconciled | Source Evidence |
| --- | --- | ---: | ---: | ---: | --- |
| `to-spec` | `M07_procedure` | 6.0 | 9.5 | **8.0** | `SKILL.md:26` asks for exact source pointers while `:94` forbids file paths; draft path unstated. |
| `temporal-validation` | `M07_procedure` | 7.0 | 9.5 | **7.5** | `SKILL.md:91-96` omits `folds.csv` to `forecasts.json` transform; step 5 fold fit follows step 4 scoring. |
| `telemetry-anomalies` | `M09_failure_handling` | 7.0 | 9.5 | **8.0** | `SKILL.md:31-33` lacks fallback when no known-clean reference session exists. |
| `compare-experiments` | `M07_procedure` | 7.0 | 9.5 | **8.5** | `SKILL.md:18` directs freezing before observations on post-hoc inputs; raw export adapter unstated. |
| `codebase-metrics` | `M04_simplicity` | 7.0 | 9.5 | **8.0** | `references/scoring.md:81-105` and `recurring-audit.md` add separate competing profiles/scales. |
| `system-anatomy` | `M12_portability` | 8.5 | 10.0 | **8.5** | `references/mechanisms.md:50` hardcodes catalog-root path `node skills/system-anatomy/scripts/...`. |
| `land-pr` | `M08_completion_verification` | 8.0 | 9.5 | **8.5** | `SKILL.md:105` gives only a Landed template and omits remote PR status checks. |
| `content-marketing` | `M09_failure_handling` | 8.5 | 10.0 | **9.0** | `SKILL.md:61` delegates to `thumbnail-production` with no absent-companion fallback. |
