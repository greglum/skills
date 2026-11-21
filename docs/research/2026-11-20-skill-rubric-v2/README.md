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
