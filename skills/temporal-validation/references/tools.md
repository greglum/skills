# Library splitters and evaluators

Reported by research lane 2026-11-20; recheck against the docs for the version in use.
Recheck trigger: a major version release of any listed library.

The research lane reported these APIs. The "Gap to cover" column is this bundle's own
reasoning about what to check, not a claim from the library docs. Neither column was
checked against library source or docs here.

| Tool | Reported API | Gap to cover |
| --- | --- | --- |
| scikit-learn 1.9 (Reported, research lane 2026-11-20) | `TimeSeriesSplit(gap=)`; no grouping | Assign whole groups to folds first, as `plan` does, or a race can straddle a split |
| statsforecast | `cross_validation(df, h, step_size, n_windows)` | Check feature availability and preprocessing boundaries yourself |
| sktime | Expanding and sliding window splitters | Confirm how groups and label windows are handled |
| skfolio | `CombinatorialPurgedCV(purged_size, embargo_size)` | Train can follow test; audit with `forward_only: false` and a matching `embargo_time` |
| skfolio | `WalkForward` | Confirm its size units before mapping groups or time onto them |
| BigQuery ML | `ML.ARIMA_EVALUATE` | Confirm whether its figures are in-sample before treating them as a backtest |
| BigQuery | `AI.EVALUATE` | Confirm the evaluated window and metrics, and hold out by time yourself |

Common gaps to check in any tool:

- A splitter does not know when a feature became available. Join features as-of
  availability time before splitting.
- Preprocessing leaks unless it is fit inside each fold, for example by passing the whole
  pipeline to the cross-validation call.
- Fold counts and sizes may be in rows. Convert the contract's group and time terms first.

Whatever splitter you use, export its fold assignments to the audit CSV and run the audit.
