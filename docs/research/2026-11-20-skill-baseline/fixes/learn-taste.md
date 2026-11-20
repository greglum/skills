# Fixes for learn-taste

Mean 8.94, scored at 2ee9068. Back to the [index](../fixes.md).

- **trigger_precision** 8.5: Replace the abstract trigger with concrete user-intent cases, for example 'when a user says remember this, do it this way from now on, or update our standards/DESIGN.md/skill from this correction'. Drop 'Pairs with the skill doing the work' or name what it pairs with.
- **boundary_clarity** 7: Add a not-for clause to the description, such as 'Not for code, type or check enforcement (encode-correction), mining session logs (analyze-agent-history), or auditing a whole skill (harden-skill)'. Add a matching routing line in Update the owner.
- **unique_value** 9: Make the check concrete. Name the entry points to start from (AGENTS.md, DESIGN.md, the skill description) and the assertion to make, for example that the new rule decides the original case and the stop case correctly.
- **procedural_clarity** 8: Add an ordered owner search: repo instruction files, DESIGN.md or standards docs, existing checks, then skill bundles. Add an explicit entry threshold, such as a stated user policy, or the same correction twice.
- **completion_verification** 8.5: Define the final report as edited owner path(s) plus a verified, failed and unverified list. Define the surfaced-candidate format: proposed wording, target owner path, evidence and scope limits.
- **failure_handling** 8: Add short fallbacks. With no owner, propose a location and ask. With an unwritable or external owner, surface the candidate. With missing history, work from the current task only and say so. When a rerun is impossible, report the change as unverified.
- **evaluation_readiness** 6: Add references/evals.md or an evals.json with should and should-not trigger queries, including the confusable sibling requests from overlap.json. Add two or three scenario cases with gradeable assertions: correct owner chosen, one-off choice kept local, read-only run makes no edit.
- **writing_clarity** 9: Rewrite line 60 as a direct instruction, for example 'Testing the skill by loading it directly does not show that it auto-triggers; report each separately.' Add one short concrete example to the signal list.
