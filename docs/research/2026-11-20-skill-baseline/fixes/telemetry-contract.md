# Fixes for telemetry-contract

Mean 9.38, scored at b59c6a0. Back to the [index](../fixes.md).

- **boundary_clarity** 7.5: Add 'disputed totals across reports (reconcile-metric)' and 'unmapped or unfamiliar data (map-data-source)' to the description's Not-for clause. Ask reconcile-metric to route suspected unit errors in sensor data here.
- **failure_handling** 9: In step 2, add: 'On exit 2, report the error, fix the contract or data path, and rerun; if Python 3.10+ is unavailable, report the check as not run and list which contract fields could not be checked.'
- **resource_integrity** 9: Use `time.get('rate_tolerance', 0.05)` with an explicit None check, and do the same for gap_factor. Extend test_limits_rates_and_temperature_conversions, or one existing fixture, with an iso8601 time column and one bad ingest cell.
- **evaluation_readiness** 8.5: Add a small evals file with 3 to 5 prompts on faulty.csv: report assertions (bar-to-kPa flagged as a lead, not a fix; counts kept distinct; unchecked parts reported as unchecked), plus should and should-not trigger queries against telemetry-anomalies and reconcile-metric.
