# Fixes for retro-verification

Mean 9.25, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 5.5: Add to the description: 'Not for implementing the fix (tune-tests for tests, encode-correction for gates), mistake recurrence in general (retro-guardrails), or a verdict on specific commits (review-recent-commits).' Add a matching 'verification escapes go to retro-verification' line to retro-guardrails' description.
- **procedural_clarity** 9: Define ranking as highest share then most lines, excluding introducers with false_positive_hints; name the report file (for example reports/<YYYY-MM-DD>-<head12>.md).
- **failure_handling** 8.5: Add to step 2: 'Exit 1 means the tool failed: report its stderr, do not advance the marker, and continue with the other tool's output as a partial report if it succeeded.'
- **resource_integrity** 8.5: Add a planted-defect test for collect_history.py (in the canonical retro-guardrails copy): a one-off --days run must give marker_advance null, a gap must give null, and a run with no human review must cap at candidate.
- **evaluation_readiness** 8: Add an evals file with a small fixture escapes.json/history.json plus expected dispositions (for example two escapes from one introducer count once; author-only review caps at candidate), and 3-5 should/should-not trigger queries against retro-guardrails and tune-tests.
