# Fixes for temporal-validation

Mean 9.12, scored at b59c6a0. Back to the [index](../fixes.md).

- **boundary_clarity** 7: Add 'not for mapping columns or drift in unfamiliar data (map-data-source)' to this description, and add a 'validation splits: temporal-validation' clause to the compare-experiments, reconcile-metric and map-data-source descriptions.
- **procedural_clarity** 7: Move step 5 before scoring. Add a sub-step that builds forecasts.json from each fold's train and test rows, naming the target column, and says baseline.py covers only point and quantile series. Say to save the contract as contract.json next to folds.csv.
- **failure_handling** 8.5: Add one line per script on exit 2: fix the input, or for too few groups reduce --folds or --test-groups and report the smaller plan. Add a fallback that says to report the audit as not run if Python 3.10+ is unavailable.
- **currency_consistency** 9: Add recheck triggers to contract.md:27-29 and metrics.md:43-44. Keep the baseline and per-fold reporting rules in SKILL.md only, and link to them from metrics.md.
- **evaluation_readiness** 8.5: Add an evals file with should and should-not trigger queries (including the compare-experiments and map-data-source neighbors) and two or three end-artifact assertions, such as 'report lists per-fold baseline MASE' and 'lookahead fixture is reported as failing'.
