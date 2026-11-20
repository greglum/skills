# Fixes for graph-engineering

Mean 9.00, scored at 2ee9068. Back to the [index](../fixes.md).

- **trigger_precision** 9: Rewrite the description to lead with user intent, for example "Find what a change to a file, module or API will affect, trace its consumers and pick the checks to run", and replace "architecture questions" with the specific dependency and impact questions it answers.
- **boundary_clarity** 6.5: Add to the graph-engineering description "Not for module-boundary or folder-structure reviews (agent-readiness) or scored coupling and quality baselines (codebase-metrics)", and add a matching route back to graph-engineering for change-impact tracing in the diagram-design, agent-readiness and codebase-metrics descriptions.
- **token_economy** 9: Delete SKILL.md:18 and move the savings-baseline sentence (62-63) into references/sources.md departures.
- **procedural_clarity** 7.5: Add a decision point after "Trace and check": for a question-only request, stop and report the impact record. Define that record in a few fields: entry point, consumers with edge status and source locator, unknowns and off-graph checks, and checks selected.
- **failure_handling** 8.5: Add a short fallback paragraph: if a required gate fails or cannot run, stop dependent steps and report it as failed or unrun. If the index is stale and refresh is not authorized, use scoped source reads and mark the coverage. Note in evidence-graphs.md that the tool needs a Git repository with at least one commit, and say what to do without one.
- **resource_integrity** 9: Name the research report as repo-only context or drop the pointer. Make the line check ignore a trailing empty segment, and add a test row asserting that line N+1 is rejected.
- **evaluation_readiness** 7.5: Add an evals file with 5 to 10 should-trigger and should-not-trigger queries, including the agent-readiness, codebase-metrics and diagram-design shared requests, plus 2 or 3 impact-task cases with gradable assertions: consumers found, unknowns kept visible, off-graph consumers checked.
- **writing_clarity** 9: Replace "dirty ownership" with "who owns any uncommitted edits", and rewrite 50-51 as "for each consumer, name the existing test or check that proves it still works".
