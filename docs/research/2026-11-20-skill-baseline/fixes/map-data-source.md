# Fixes for map-data-source

Mean 9.19, scored at b59c6a0, stale since 957b08d. Back to the [index](../fixes.md).

- **trigger_precision** 9: Add a short 'Use when ...' clause in user words. Say that other databases are covered through the SQL in the methods reference, or state that they are out of scope.
- **boundary_clarity** 6: Add 'Not for disputed totals or join inflation in a metric (reconcile-metric) or model validation splits (temporal-validation)' to the description, shortening the feature list to stay under 360 characters. In the body, add one line for mixed drops: extract documents with extract-documents first, then cite them as `documented` sources.
- **progressive_disclosure** 8.5: At steps 2 and 3, add: 'If the data is too large or lives in a warehouse, run the SQL in methods.md instead of the scripts.' Give tools.md a load condition: read it before citing another profiler's output.
- **failure_handling** 8.5: Add an 'If survey exits 2' rule to step 2. Convert the source to CSV or SQLite read-only if the user allows it, else run the methods SQL against the source, else list the table as not mapped with the error.
- **evaluation_readiness** 8.5: Add a small evals file for the shop fixture. Assert the order_lines grain is order_id+line_no, the price_history join is flagged with fan_out 1.5, weight_g 9999 is recorded as a sentinel with an inferred status, channel drift is recorded as absent rather than null, and the late 1009 row is noted. Add should and should-not trigger prompts for reconcile-metric, temporal-validation and telemetry-contract.
