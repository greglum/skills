# Skill quality baseline, 2026-11-20

Every skill in the catalog was scored from 1 to 10 on 16 metrics, giving 69 skills and 1,104
scores. This was an audit only, and no skill was changed. The baseline is the starting point for
a hardening round that aims for 9.5 or higher on every metric.

## Revisions

- 62 skills were scored at `2ee9068`.
- 7 were scored at `b59c6a0` (PR #111), with the same frozen rubric and scorer prompt: the new
  `map-data-source`, `learn-domain` and `onboard-data`, and the changed `temporal-validation`,
  `skill-research`, `telemetry-anomalies` and `telemetry-contract`. `scores.json` keeps the
  four changed skills' earlier scores under `previous_at_2ee9068`.
- Between the two scores, those four moved from 0.25 lower to 0.03 higher in mean. All four
  lost 1 to 2 points on boundary clarity, because the new data skills added confusable pairs.
  `temporal-validation` changed only its description, yet its procedural clarity fell from 8.5
  to 7, so read any single-metric move of 1.5 or less as possible rater noise.
- The `b59c6a0` snapshot was built with `git archive`, which skips `export-ignore` paths. The
  first scoring of these 7 therefore lacked `docs/maintainers/`. Those maintainer files were
  restored from `b59c6a0` and the 7 were scored again; only that second run is kept.
- **Stale row:** `map-data-source` changed after scoring, in PR #112 (`957b08d`). That PR fixed
  the `accepted_values` type bug its scorer reported (`scripts/claims.py`, with a regression
  test) and aligned `SKILL.md` with `dictionary-format.md` on vacuous claims. Its row predates
  those fixes, so resource integrity and currency and consistency now understate it; the
  diff to `957b08d` touches exactly `SKILL.md`, `scripts/claims.py` and `scripts/test_map_data.py`.
  The row is marked stale in every derived file. The `reconcile-metric` and
  `temporal-validation` overlaps are still open.
- The overlap map gained 21 pairs for the new skills (tagged `added_at: b59c6a0`). Skills scored
  at `2ee9068` that now pair with a new skill, such as `reconcile-metric`, `extract-documents`,
  `postgres-investigate` and `temporal-validation`'s neighbors, were not rescored, so their
  boundary scores do not count those pairs.
- PR #111's hardening of the four changed skills left evidence outside the bundles: the round
  report `docs/research/2026-11-20-hardening-and-data-onboarding.md` on main and local
  `/harden-skill` workspaces with frozen cases and trigger queries. The frozen scorer prompt does
  not read them, by agreement, so those four score lower on evaluation readiness than that
  evidence would support.

## Result

- **Mean score: 9.14.** Skill means range from 8.66 (`codebase-metrics`) to 9.59 (`find-bug-variants`).
- **No skill reaches 9.5 on every metric.** 400 of 1,104 scores (36%) fall below 9.5. Each skill
  has between 2 and 12 metrics below 9.5; the median is 6. Treat 400 as a floor: the full run
  scored high compared with the pilot (see [Limits](#limits)).
- **No blockers.** No scorer found an unsafe action, a contradiction or a broken link.
  `scripts/check.py` passes on all 69 skills at `b59c6a0`.
- **Two metrics account for most of the gap:** 61% of all points short of 9.5.
  - *Evaluation readiness* (mean 7.12, no skill at 9.5). No bundle carries trigger queries
    (should and should-not cases) or a recorded with/without-skill comparison. Bundles with
    scripts usually test the script, which shows the tool works, not that the skill helps. Outside
    the bundles, [verification.md](../../verification.md#tested-in-real-harnesses) records real
    harness runs for four skills (`guided-review`, `reconcile-metric`, `compare-experiments`,
    `fit-surface`). Scorers were not pointed at it, so those four are understated here.
  - *Boundary clarity* (mean 6.75, 1 skill at 9.5). The overlap map lists 172 confusable skill
    pairs. 63 pairs of automatic skills have no tie-breaker anywhere, and 14 more resolve only in a body
    the selector never reads before choosing. These are the
    ones a request can select wrongly without the user noticing. Three clusters stand out: code
    review and cleanup (`review-source` 6 such pairs, `global-code-review` 5, `audit-ai-code` 5,
    `delete-first` 4, `state-machine-audit` 4, `security-audit` 3, `simplify-code` 3); data work
    (`map-data-source` 6, `reconcile-metric` 6, `learn-domain` 4, `postgres-investigate` 4); and PR
    flow (`plan-pr-stack` 4, `continue-pr` 3). Another 31 unresolved pairs involve a by-name skill,
    which the user picks explicitly.
- **Next gaps:** *procedural clarity* (8.64; mostly an undefined output shape, undefined inputs,
  or an unclear pause point), *token economy* (9.17; rules repeated between `SKILL.md` and
  references, maintainer notes inside task steps), *failure handling* (9.23; no fallback when
  Python, a companion or a provider is unavailable) and *writing clarity* (9.30).
- **Already strong:** safety and authority (9.84), calibrated freedom (9.80), progressive
  disclosure (9.77), unique value (9.72) and resource integrity (9.70).

## Files

| File | What it holds |
| --- | --- |
| [rubric.md](rubric.md) | The 16 metrics, anchors, deduction method and sources. Freeze before rescoring. |
| [scores.csv](scores.csv) | One row per skill: 16 scores, mean, minimum, count below 9.5, scoring revision, stale marker. |
| [scores.json](scores.json) | Every score with its cited deductions, proposed fix, and what the scorer could not check. |
| [fixes.md](fixes.md) | Index of per-skill files under `fixes/`, each listing the proposed fix for every score below 9.5. |
| [scores-by-skill.md](scores-by-skill.md) | All 16 scores for every skill in one table, lowest mean first. |
| [evidence/](evidence/) | Script-computed facts per skill at `b59c6a0` (`facts.json`, including inspector results for all 69), the 66-skill inspector dump from `2ee9068` (`inspect.json`), and the confusable-pair map. |
| [pilot/](pilot/) | The double-scored calibration pilot. |
| [build_report.py](build_report.py) | Checks `scores.json` and rebuilds the CSV, tables and fixes. Run it after any score change. |
| [scoring-workflow.js](scoring-workflow.js) | The exact scorer prompt and schema used for this baseline. See [Fix before rescoring](#fix-before-rescoring). |

## Method

1. **Research.** The metrics come from Anthropic's skill authoring guide, the agentskills.io guides
   and specification, OpenAI's skill evals post, two 2026 papers on judging skills, and this repo's
   `harden-skill` rubric and authoring guide. [rubric.md](rubric.md#sources) lists them.
2. **Deterministic facts first.** A script, not kept in this folder, read every bundle with the repo's own frontmatter parser
   and recorded description length against budget, invocation flags in both harnesses, packs,
   catalog rows, scripts, tests, links, em dashes and `inspect_skill.py` findings. Scorers took
   these as given.
3. **Overlap map.** One agent read all 66 descriptions and listed confusable pairs with a realistic
   shared request and where any tie-breaker lives. A second pass added pairs for the 3 new skills.
4. **Pilot.** Six skills of different shapes were each scored by two independent agents. They agreed
   within 0.16 to 0.53 points on average, and only 3 of 96 paired scores differed by more than 1
   point. Boundary clarity varied most, so its anchor was tightened before the full run.
5. **Full run.** One read-only agent per skill read the whole bundle and scored by deduction from
   10, citing `path:line` for each deduction. A check of all 459 scorer shell calls found no bundle
   script or test run; three used `python3 -c` only to read files.
6. **Acceptance checks.** All 69 results have 16 scores in half points, and every score equals 10
   minus its deductions. Two mismatches were corrected to that rule (`motion-film` boundary
   clarity 5.5 to 6.5, `review-source` boundary clarity 2.5 to 3), with notes in `scores.json`.
   Of 1,136 deductions, 1,070 cite a `path:line`; the other 66 cite a whole bundle or a named
   absence. All 1,216 line citations resolve at the revision each skill was scored at
   (`build_report.py` checks this). A sample of cited lines was read and matched the stated
   defect. An independent review of the folder then found stale table rows, fixed by generating
   every derived file from `scores.json`.

## Limits

- **Static, not behavioral.** No trigger rate or task pass rate was measured. Trigger precision,
  boundary clarity and evaluation readiness judge readiness from text. Proving them needs the
  with/without-skill runs that `harden-skill` describes.
- **The full run scores about 0.3 to 0.6 high.** On the four pilot skills its prompt did not use as
  calibration examples, the full run's skill mean was 0.28 to 0.58 above the pilot mean, always
  upward, and each skill gained 1 to 6 scores at 9.5 or above compared with either pilot rater. The two skills used as examples
  (`retro`, `web-app-design`) moved 0.17 and 0.06. The likely cause is the calibration block in
  the full-run prompt. Read single scores as possibly high. The metric-level gaps are robust;
  skill order within about 0.3 of mean is noise.
- **Evaluation readiness clusters at 6 to 7.5.** The calibration example deducted 4 for missing
  evals, and scorers may have anchored on it. The gap itself is real: no bundle carries a
  with/without comparison.
- **The overlap map came from one pass.** Scorers checked each pair before deducting, but a pair the
  map missed was not scored.

## Fix before rescoring

Rescoring with `scoring-workflow.js` unchanged keeps numbers comparable, but these defects in the
method should be fixed first, and the baseline rescored with the fixed version:

1. Remove the calibration block from the scorer prompt, or score each skill with two raters and
   average them.
2. The boundary rule halves pairs between a by-name and an automatic skill but charges pairs of two
   by-name skills in full. Pairs where the user picks every skill by name should cost the least.
3. Point evaluation-readiness scorers at `docs/verification.md` so recorded harness runs count.
4. Run scorers against a full checkout or worktree at the target revision. A `git archive`
   snapshot drops the `export-ignore` paths that the prompt names, such as `docs/maintainers/`.
5. Reject results in the workflow itself: half points, score equal to 10 minus deductions, and a
   named list of any scorer that returned nothing. The current script only logs a count.
6. Settle the rubric gaps listed in [rubric.md](rubric.md#known-issues): halved pair costs need a
   rounding rule, named absences need to be allowed in the prompt, and the deduction steps need a
   defined 1-point and 2.5-point size, which scorers used 165 and 6 times.

## Scores by metric

<!-- BEGIN metric table -->
| Metric | Mean | Min | Max | Skills at 9.5+ |
|---|---:|---:|---:|---:|
| Trig: trigger precision | 9.32 | 8 | 10 | 47 of 69 |
| Bound: boundary clarity | 6.75 | 3 | 9.5 | 1 of 69 |
| Value: unique value | 9.72 | 8.5 | 10 | 60 of 69 |
| Simp: simplicity | 9.54 | 6.5 | 10 | 56 of 69 |
| Tok: token economy | 9.17 | 8 | 10 | 36 of 69 |
| PD: progressive disclosure | 9.77 | 8.5 | 10 | 65 of 69 |
| Proc: procedural clarity | 8.64 | 6 | 10 | 12 of 69 |
| Free: calibrated freedom | 9.80 | 8.5 | 10 | 63 of 69 |
| Done: completion verification | 9.54 | 8 | 10 | 59 of 69 |
| Fail: failure handling | 9.23 | 7 | 10 | 43 of 69 |
| Safe: safety authority | 9.84 | 8.5 | 10 | 65 of 69 |
| Res: resource integrity | 9.70 | 7.5 | 10 | 58 of 69 |
| Port: portability | 9.46 | 8.5 | 10 | 54 of 69 |
| Curr: currency consistency | 9.34 | 7.5 | 10 | 43 of 69 |
| Eval: evaluation readiness | 7.12 | 6 | 8.5 | 0 of 69 |
| Write: writing clarity | 9.30 | 8.5 | 10 | 42 of 69 |
<!-- END metric table -->

## Scores by skill

The full 69-row table, lowest mean first, is in [scores-by-skill.md](scores-by-skill.md). Per-skill fixes are under [fixes/](fixes.md).
