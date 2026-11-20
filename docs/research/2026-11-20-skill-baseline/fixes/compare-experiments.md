# Fixes for compare-experiments

Mean 9.03, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 6: Add a not-for clause to the description, e.g. 'Not for disputed aggregate totals (reconcile-metric), rubric quality scoring (codebase-metrics), running measurement loops (loop-engineering) or time-ordered model validation (temporal-validation)', and add the reverse pointer to reconcile-metric's and codebase-metrics' descriptions.
- **token_economy** 8: State each limit once (SKILL.md step 6 for reporting, input-contract for tool behavior), drop the duplicate closing link, and move the Round 2 review narrative to the research record, keeping only the NIST source entry.
- **procedural_clarity** 7: Add a step between 1 and 2 that says to transcribe supplied measurements into plan.json and samples.json per the input contract, keeping raw values and failures. Make step 2 branch: if the plan predates the data, freeze it and keep the digest; otherwise write the plan now, freeze it, and label every verdict exploratory in the report.
- **failure_handling** 8.5: In compatibility, say to report the analysis as not run if Python 3.10+ is missing. In step 3, add: on exit 2, read the stderr error, correct the input or plan and rerun, and never report a verdict from a failed run.
- **evaluation_readiness** 8.5: Add an evals file with should and should-not trigger queries (including the reconcile-metric, codebase-metrics and loop-engineering confusables) and two or three behavioral cases with assertions, such as an agent declining to drop a failed run or labeling a post-hoc plan as exploratory.
- **writing_clarity** 9: Rewrite line 28 as 'The tool signs differences so positive always means better, whether the metric should go down or up', and define preservation checks in one clause at first use.
