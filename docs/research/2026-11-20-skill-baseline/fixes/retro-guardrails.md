# Fixes for retro-guardrails

Mean 9.06, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 5.5: Add one routing clause to the description: 'Escapes past tests or review go to retro-verification; agent tool and session friction to retro-agent-friction; agent instructions to retro-agent-context; writing standards to learn-taste.' Add a reciprocal clause to encode-correction's description ('to find candidates in history first, use retro-guardrails').
- **resource_integrity** 8: Add a test that builds a temp git repo with a rename, a revert and a merge with side commits, runs collect_history.py --no-gh, and asserts the signals, gaps and marker_advance; include a planted defect such as a non-ancestor --since-sha that must produce the gap.
- **currency_consistency** 8.5: Change short_description to 'Report recurring mistakes and which lessons deserve a control', and drop 'in report mode' from default_prompt.
- **evaluation_readiness** 7: Add an evals file with 3 to 5 cases: a fixture history with a two-incident recurrence (expect confirmed or candidate), a one-off (expect watch), an empty window, and a landed control that recurred (expect it at the top), each with assertions a judge can grade.
