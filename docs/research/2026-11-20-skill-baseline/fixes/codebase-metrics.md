# Fixes for codebase-metrics

Mean 8.66, scored at 2ee9068. Back to the [index](../fixes.md).

- **trigger_precision** 8.5: Rewrite the description in user words, e.g. 'Score a repository's quality (correctness, security, tests, accessibility, performance...) or how its agent tasks and checks are run, against a fixed weighted plan...', and drop 'frozen local rubric' and 'workshop'.
- **boundary_clarity** 5: Add a not-for clause to the description: 'Not for agent-readiness plans (agent-readiness), change-impact or coupling graphs (graph-engineering), skill audits (harden-skill), iterative improve loops (loop-engineering), or statistical comparison of noisy samples (compare-experiments)', and replace 'agent-readiness audit' at SKILL.md:9.
- **simplicity** 7: Either move the task-harness profile to its own skill or drop it, and make the recurring audit reuse the scoring.md plan/score contract instead of a separate scale-and-anchor scheme.
- **token_economy** 8.5: Keep each of those rules in one owner (SKILL.md) and delete the copies; move the crapper/dryer provenance note to the research record.
- **procedural_clarity** 8: Add a short mode table at the top of SKILL.md (request type -> workflow/profile) and a one-line recipe for building and hashing the diff artifact.
- **evaluation_readiness** 7.5: Add an evals file with trigger queries (including sibling negatives) and one small fixture repo with assertions: plan frozen before edits, eight rows, unknowns kept distinct, no loosened criteria.
- **writing_clarity** 8.5: Split the enumerations into short bullet lists and replace abstract phrases with concrete checks.
