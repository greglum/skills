# Fixes for loop-engineering

Mean 8.78, scored at 2ee9068. Back to the [index](../fixes.md).

- **trigger_precision** 8.5: Rewrite the description in user words (for example 'iterate on a change until fixed acceptance checks pass') and name the noisy-measurement and harness-trial cases.
- **boundary_clarity** 6: Add to the description: 'For test-suite speed use tune-tests; for scoring codebase quality use codebase-metrics; to analyze collected samples use compare-experiments.' At SKILL.md:24-30, hand the sample analysis to compare-experiments when installed.
- **unique_value** 8.5: Cut the generic iteration steps to the non-obvious rules (expected observable difference, evidence tied to exact content, reviewers without the implementer's verdict) and spend the space on the measurement and trial discipline.
- **token_economy** 8.5: Delete the graph sentence and the self-evaluation sentence; keep composition confirmation in one place.
- **procedural_clarity** 8.5: Add a short contract/report template (result, baseline, acceptance, checks, budget, stop conditions; per-iteration rows; verified/failed/unknown) and move the collector/runner step before the contract's Ready line.
- **currency_consistency** 8: Remove the Graphify block from loop-engineering's sources.md, keep only the Anthropic evaluator-optimizer source that informs this skill, and leave Graphify provenance to graph-engineering.
- **evaluation_readiness** 6: Add evals with should and should-not prompts (including the tune-tests, codebase-metrics and compare-experiments confusions) and gradeable assertions, such as: contract frozen before edits, unknowns kept unknown, stops at the bound, no criteria loosened.
- **writing_clarity** 8.5: Break the long lists into bullets with short sentences and replace the slogan with a plain statement of what the skill produces.
