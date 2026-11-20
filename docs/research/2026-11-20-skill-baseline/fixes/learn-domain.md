# Fixes for learn-domain

Mean 9.34, scored at b59c6a0. Back to the [index](../fixes.md).

- **boundary_clarity** 6: Add to the description and Boundaries: 'For one spec or API lookup use find-docs; for a disputed dashboard number use reconcile-metric; to onboard data and domain together, invoke onboard-data.' Add a one-line route back to learn-domain in extract-documents' description.
- **procedural_clarity** 9: Write the check command as `python3 <skill>/scripts/check_domain_notes.py <artifact-folder>/*.md`. Say where to record Intake answers, for example as Decision cells and an intake note outside the four checked sections.
- **failure_handling** 8.5: Add: 'On exit 2, read the error, fix the input format and rerun. If Python 3.10+ is unavailable, hand over with the check reported as not run and the structure checked by hand against formats.md.'
- **evaluation_readiness** 8.5: Add an evals file with 5 to 10 trigger and non-trigger queries, drawn from the overlap.json requests, and one sample task with named assertions: claims stay Open instead of filled from memory, the questions cite conflicts, and status counts are reported.
