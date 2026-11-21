# Hardening fixes: compare-experiments

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.688` | Min score: `2.5`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/compare-experiments/SKILL.md:3`): Minor phrasing gap: description omits common user search terms such as 'benchmark' or 'A/B comparison' within its remaining 82-character budget.
- Fix: Add brief benchmark/A/B phrasing and sibling exclusions in the remaining description budget.

### M02_sibling_boundaries: 2.5
- Deduct -3.0 (`skills/compare-experiments/SKILL.md:3`): Overlap P031 (auto-auto) with codebase-metrics has no tie-breaker in either description or body.
- Deduct -3.0 (`skills/compare-experiments/SKILL.md:3`): Overlap P034 (auto-auto) with reconcile-metric has no tie-breaker in either description or body.
- Deduct -1.5 (`skills/compare-experiments/SKILL.md:3`): Overlap P035 (auto-auto) with temporal-validation is disambiguated only in temporal-validation's description; compare-experiments omits it.
- Fix: Add explicit sibling exclusions to description: not for codebase/harness scoring (codebase-metrics), disputed totals (reconcile-metric), or time-split validation (temporal-validation).

### M05_token_cost: 9.5
- Deduct -0.5 (`skills/compare-experiments/SKILL.md:47`): Bottom paragraph links references/input-contract.md a second time and links references/sources.md without a conditional 'read only when' trigger.
- Fix: Drop the duplicate input-contract.md link and mark references/sources.md as read only when checking provenance or design departures.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/compare-experiments/SKILL.md:16`): Step 1 allows labeling post-hoc observations exploratory, but Step 2 immediately prescribes running freeze before collecting discovery observations without stating how exploratory post-hoc data enters the CLI.
- Fix: Clarify in Step 1/2 that post-hoc exploratory runs still construct and freeze a retrospective plan for compare.py while labeling the result exploratory and omitting pre-registration claims.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/compare-experiments/SKILL.md:39`): Step 6 lists numerical outputs and limits but omits explicit command/exit-code receipts and per-phase completion checks for Steps 1-5.
- Fix: Require Step 6 to include the executed compare.py command(s) and exit code(s) alongside the digests and counts.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/compare-experiments/SKILL.md:13`): SKILL.md does not state how to refuse or stop when supplied data is unstructured raw logs rather than JSON matching the input contract, or when Python 3.10+ is unavailable.
- Fix: Add a brief fallback in Step 1: stop and report missing fields or unavailable Python 3.10+ rather than inventing values to satisfy the JSON schema.

### M11_bundled_code: 8.5
- Deduct -1.0 (`skills/compare-experiments/scripts/compare.py:215`): Confirmation verdict logic returns DOES_NOT_MEET_BAR for mixed-sign pairs whose median clears minimum_improvement and noise, contradicting references/input-contract.md:91-92 and discovery logic at compare.py:189-192.
- Deduct -0.5 (`skills/compare-experiments/scripts/test_compare.py:112`): Automated test suite omits regression tests for mixed-sign discovery/confirmation pairs and duplicate JSON keys.
- Fix: Match confirmation verdict ordering to discovery in compare.py (return INCONCLUSIVE when median clears the bar and noise but positive_pairs != complete_pairs) and add mixed-sign and duplicate-key tests in test_compare.py.

### M13_consistency_composition: 8.0
- Deduct -2.0 (`skills/compare-experiments/references/input-contract.md:91`): Contradiction between references/input-contract.md:91-92 (mixed-sign candidate results with median clearing the bar are INCONCLUSIVE) and scripts/compare.py:215-218 (confirmation returns DOES_NOT_MEET_BAR in that case).
- Fix: Align confirmation verdict handling in scripts/compare.py:213-218 with references/input-contract.md:91-92 and SKILL.md:41.

### M16_behavioral_evidence: 2.5
- Deduct -4.0 (`docs/verification.md:75`): Automatic skill has no observable should/should-not trigger trace in docs/verification.md (Nov 4 trial invoked it by name only).
- Deduct -3.5 (`docs/verification.md:66`): Bundled script tests exist and a single-arm trial ran on an earlier 52-skill revision, but no paired with-vs-without-skill eval graded by an independent judge exists at current SHA.
- Fix: Run and record 5+ positive and 5+ near-miss negative automatic trigger traces plus a separately judged paired with-vs-without-skill evaluation at the current SHA.
