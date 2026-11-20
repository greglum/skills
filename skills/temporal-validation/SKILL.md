---
name: temporal-validation
description: Plan and audit validation for models on time-ordered or grouped data (sessions, events) with rolling-origin folds, purge, embargo, lookahead, group and label-window leaks, naive baselines. Not for comparing models on shared folds (compare-experiments), disputed totals (reconcile-metric), sensor checks (telemetry-contract) or anomalies (telemetry-anomalies).
compatibility: The planner, auditor and baseline scorer need Python 3.10+ and only its standard library. They read local CSV and JSON files and write JSON to stdout. No network, provider, database or installation is required. Model training and feature pipelines stay in the project's own tools.
---

# Temporal validation

Deliver a validation record that a reviewer can rerun: the temporal contract, the folds,
a clean audit, per-fold metrics beside a naive baseline, and stated limits. This skill
plans and checks evaluation. It does not train models, change data or pick a model for you.

Random splits on time-ordered data look better than the model will do in use. Rows from one
session or event leak through shared conditions. A feature joined on event time can carry values the
model would not have had yet. Fix these before reading any metric.

## 1. Write the temporal contract first

Before touching data, write the contract in the task's record. Use the
[contract reference](references/contract.md) and the
[example contract](assets/contract.json). Record:

- the unit of observation and its hierarchy, for example reading within run within session within season;
- the prediction time: the moment the model must answer;
- for each feature, the time its value becomes available to the model, not the time it describes;
- the label horizon: how far after prediction time the label is decided, as a number in
  `label_horizon_time`, so the audit can check every label window;
- the grouping key whose rows share conditions and must stay on one side of a split;
- the embargo, in time units, around each test period;
- known regime breaks, such as rule, tyre or car changes.

Mark unknown availability as unknown. Do not guess it from a column name. If a feature's
availability cannot be established, exclude the feature or report the result as provisional.

## 2. Plan folds

Prepare a rows CSV with `row_id`, `group`, `prediction_time`, `label_end_time`, and one
`<feature>__available_at` column per feature. Times are numbers or ISO 8601, never mixed.
If `label_end_time` is absent or empty, `plan` stops unless you pass `--label-horizon T`,
which sets it to prediction time plus `T`. Write the full horizon even where the session ends first.
Then run:

```
python3 <skill>/scripts/temporal.py plan rows.csv --out folds.csv --folds 3 --test-groups 1
```

Options: `--window sliding --max-train-groups N`, `--embargo-groups N`, `--embargo-time T`
(seconds for ISO times), and `--no-purge` only to demonstrate a leak. Groups are ordered by
their first prediction time. Each fold tests the next block of groups and trains only on
earlier ones. Purge drops train rows whose label window reaches into the test period. The
output keeps purged, embargoed and future rows with their split label so the audit sees them.

Choose fold count and test size from the decision the model supports, such as one session or event ahead.
Keep at least one full season cycle of history before the first test fold when seasonality matters.

## 3. Audit before any metric

```
python3 <skill>/scripts/temporal.py audit folds.csv contract.json
```

Exit 0 means no findings, 1 means findings, 2 means invalid input. Each finding names a
check, fold, row count and example row ids. Checks:

| Check | Meaning |
| --- | --- |
| `lookahead` | A feature becomes available after its row's prediction time |
| `availability_missing` | A declared feature has no availability column, or a cell is empty |
| `label_window_short` | A label window is shorter than `label_horizon_time`, so purge cannot see it |
| `group_leak` | One group appears in both train and test of a fold |
| `label_overlap` | A train label window overlaps the test period; purge is missing |
| `forward_order` | A train row is at or after the test start in a forward-only contract |
| `embargo` | A train row falls inside the test period widened by `embargo_time` |
| `fold_incomplete` | A fold lacks train or test rows |
| `shuffle_suspect` | Heuristic: train and test labels interleave in time like a random split |

Fix the data, the joins or the plan, then rerun until the audit passes. Never lower a
threshold, drop a declared feature, edit the contract or alter folds only to pass. If
`shuffle_suspect` fires on folds that are contiguous by design, such as concurrent cars,
keep the finding, show the evidence of the design, and report the result as provisional. A
`regime_notes` entry is not a failure. Report it, and check whether folds that span the break
behave differently.

## 4. Fix the baseline and metrics before scoring

Score a naive forecast and, where the series is seasonal, a seasonal-naive forecast on the
same folds. A model that does not beat the baseline on most folds has not shown value.
Choose metrics by task type from the [metrics reference](references/metrics.md). For rare
events such as failures or interventions, report precision, recall and PR-AUC, not accuracy.

For point and quantile forecasts, `scripts/baseline.py` reports per-fold MASE for the model and
the baseline, pinball loss per quantile and interval coverage:

```
python3 <skill>/scripts/baseline.py forecasts.json
```

Exit 1 means at least one fold failed, for example a constant training series. Report it.

## 5. Fit preprocessing inside each fold

Fit scalers, encoders, imputers, feature selection and tuning on the fold's train rows only.
Refit at every origin. Nested tuning uses inner temporal splits inside the train rows.
Never refit on test or validation rows before reporting. See [tools](references/tools.md)
for library splitters and their gaps, such as splitters with no grouping.

## 6. Report

Give, per fold: train and test groups, row counts, purged and embargoed counts, the metric,
and the baseline metric. Then give the counts of evaluated, failed and skipped folds, the
audit result, regime notes and limits. Spread across folds matters more than the mean.
State what the audit cannot prove: it trusts the supplied availability times, and a
synthetic fixture pass does not show that a real pipeline joins on availability time.

[Sources and departures](references/sources.md) record where these ideas came from.
