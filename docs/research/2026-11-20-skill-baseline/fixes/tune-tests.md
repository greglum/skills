# Fixes for tune-tests

Mean 8.94, scored at 2ee9068. Back to the [index](../fixes.md).

- **trigger_precision** 8: Rewrite the description to name the three uses in intent words (score test value, make a slow suite faster, trim redundant tests), drop the approval-policy clause, and either remove 'flaky' or add a 'not for fixing flaky tests' clause naming where that work goes.
- **boundary_clarity** 6: Add to the description: 'For deleting dead production code use delete-first; for tracing why checks missed shipped bugs use retro-verification.' In the body, state that a bounded speed target loop is run by loop-engineering with tune-tests speed mode as the step.
- **token_economy** 8: State the dead-code exception once (step 5) and reference it from the mode list and Finish; keep the timing protocol in performance-evidence.md and have SKILL.md step 4 and the ledger timing record point to it.
- **failure_handling** 9: Add: when the scope cannot be read or run in full, narrow to a named subset, mark the rest unledgered, and report coverage of the ledger as partial.
- **currency_consistency** 9: Pick one owner for the dead-code test exception (delete-first, which owns dead-code proof) and have tune-tests link to it.
- **evaluation_readiness** 6.5: Add an evals file with should/should-not trigger queries and two or three fixture suites (a duplicated test, a vacuous assertion, a sleep-based slow test) with expected ledger dispositions and an assertion that audit mode makes no edits.
- **writing_clarity** 9: Split line 27-31 into short sentences, and rewrite 63-64 as 'In speed mode, the scope is the slow items you inspect.'
