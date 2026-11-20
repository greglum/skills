# Fixes for telemetry-anomalies

Mean 9.19, scored at b59c6a0. Back to the [index](../fixes.md).

- **boundary_clarity** 8.5: Add 'unfamiliar data drops (map-data-source)' to the telemetry-anomalies Not-for clause, and add 'sensor faults (telemetry-anomalies)' to map-data-source's description.
- **procedural_clarity** 8.5: Add one branch after step 3: for a residual, score the residual column with the bundled tools; for other methods, calibrate the penalty on the clean reference, write events in the detect.py JSON shape (params, thresholds, events), and score them with score.py.
- **completion_verification** 9: Add to step 7: 'End with three lists: verified (tool output cited), failed, and not run or unknown (for example no contract result, no second clean session).'
- **failure_handling** 7: Add a short failure list: no clean reference, so use a labeled-clean span or report thresholds as uncalibrated; change-point library unavailable, so mark drift as not covered and name the library; exit 2, so quote the stderr error and stop the dependent steps.
- **resource_integrity** 9: Count each event as at least one sample period in coverage(), and spread unchanneled labels across all channels when computing labeled share; extend test_whole_session_detection_is_exposed_by_flagged_share with an unchanneled label.
- **evaluation_readiness** 8.5: Add a small eval file with 3 should-trigger and 3 should-not queries (including the telemetry-contract, temporal-validation and map-data-source neighbors) and report assertions, such as 'baseline row has counts' and 'no point-adjusted metric reported'.
