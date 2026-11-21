# Hardening fixes: temporal-validation

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `9.094` | Min score: `2.5`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/temporal-validation/SKILL.md:3`): Minor synonym gap: description omits common user terms 'time-series', 'backtest', and 'walk-forward' (at 359/360 chars).
- Fix: Tighten wording in description to include 'time-series/backtest' while keeping all four sibling exclusions within 360 chars.

### M02_sibling_boundaries: 9.0
- Deduct -0.5 (`skills/temporal-validation/SKILL.md:3`): Overlap P035 (auto-auto) with compare-experiments is disambiguated only in temporal-validation's description.
- Deduct -0.5 (`skills/temporal-validation/SKILL.md:3`): Overlap P111 (auto-auto) with reconcile-metric is disambiguated only in temporal-validation's description.
- Fix: Add reciprocal exclusions in compare-experiments and reconcile-metric descriptions pointing time-split validation requests to temporal-validation.

### M04_simplicity: 9.0
- Deduct -1.0 (`skills/temporal-validation/SKILL.md:23`): Contract field definitions (SKILL.md:23-30 vs references/contract.md:8-21) and naive/rare-event metric rules (SKILL.md:86-90 vs references/metrics.md:7-11,41-51) are duplicated across SKILL.md and references.
- Fix: Keep the contract field schema in references/contract.md and metric selection rules in references/metrics.md, leaving concise action steps in SKILL.md.

### M05_token_cost: 9.5
- Deduct -0.5 (`skills/temporal-validation/SKILL.md:104`): Links to references/tools.md (line 104) and references/sources.md (line 115) lack conditional 'read only when' triggers.
- Fix: Mark references/tools.md as read only when using an external library splitter and references/sources.md as read only when checking provenance.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/temporal-validation/SKILL.md:91`): Step 4 ('Fix the baseline and metrics before scoring') invokes scripts/baseline.py on forecasts.json before Step 5 ('Fit preprocessing inside each fold'), mixing pre-training metric selection with post-training scoring.
- Fix: Keep fixing the baseline/metrics in Step 4, move fitting preprocessing inside each fold ahead of forecast generation, and run scripts/baseline.py after folds are trained.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/temporal-validation/SKILL.md:109`): Steps 1, 2, 5, and 6 lack explicit phase-done criteria, and Step 6 does not require exact command and exit-code receipts for temporal.py and baseline.py.
- Fix: Add a clear completion gate and require Step 6 to report exact commands and exit codes for plan, audit, and baseline runs.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/temporal-validation/SKILL.md:98`): Step 4 documents exit 1 for baseline.py (failed fold) but omits exit 2 (invalid forecast JSON) handling and missing-Python fallback.
- Fix: Document exit 2 for baseline.py in Step 4 and state that missing Python 3.10+ leaves scripted checks unavailable.

### M11_bundled_code: 9.5
- Deduct -0.5 (`skills/temporal-validation/scripts/test_temporal.py:128`): test_temporal.py omits coverage for baseline.py exit-1 failed folds (constant train series or len(train) <= m), availability_missing, fold_incomplete, and regime_notes; temporal.py:327 also flags r['_pt'] == end as an embargo violation when embargo_time == 0 and forward_only is false.
- Fix: Guard the embargo check in temporal.py:327 for embargo > 0 (or strict inequality when embargo == 0) and add tests in test_temporal.py for constant-train MASE failure, availability_missing, fold_incomplete, and regime_notes.

### M14_writing_style: 9.5
- Deduct -0.5 (`skills/temporal-validation/references/metrics.md:43`): Internal authoring-workflow jargon ('Reported, research lane 2026-11-20, not rechecked', 'The coordinator checked') appears in user-facing references (metrics.md, sources.md, tools.md, contract.md).
- Fix: Verify the cited facts against primary sources and rewrite internal 'research lane'/'coordinator' notes into clean user-facing citations.

### M15_freshness_provenance: 8.5
- Deduct -1.0 (`skills/temporal-validation/references/sources.md:13`): references/sources.md leaves K-Dense-AI's commit date unpinned, Peng et al.'s arXiv version unpinned and license unassessed, and marks all rows 'pinned by research lane... not rechecked'.
- Deduct -0.5 (`skills/temporal-validation/references/tools.md:7`): references/tools.md ships specific version and API claims (e.g., scikit-learn 1.9, skfolio CombinatorialPurgedCV, BigQuery AI.EVALUATE) explicitly admitting neither column was checked against library source or docs.
- Fix: Verify upstream commits, dates, licenses, and library APIs directly against primary docs/repos and record exact verified dates and immutable revisions in sources.md and tools.md.

### M16_behavioral_evidence: 2.5
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has no observable should/should-not trigger trace in docs/verification.md.
- Deduct -3.5 (`skills/temporal-validation/scripts/test_temporal.py:58`): Comprehensive bundled script/fixture tests exist (test_temporal.py), but there is no paired with-vs-without-skill evaluation graded by a separate judge at current SHA.
- Fix: Run and record 5+ positive / 5+ near-miss negative automatic trigger traces and a separately judged paired evaluation at the current SHA.
