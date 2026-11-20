# Fixes for agent-readiness

Mean 8.91, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 4: Add a short 'Not for' clause to the description (trim the lead to fit 360 chars) naming docs-sync for doc drift and graph-engineering for change-impact/architecture graphs, and a 'Not for' block near SKILL.md:12 routing retro-agent-context (report-only context retro), docs-sync, graph-engineering, codebase-metrics, app-verifier and harden-skill (skill bundles).
- **simplicity** 9: Make the item-ID record conditional on multi-agent or multi-session work; otherwise allow the plan in the response.
- **token_economy** 8.5: Keep the scope rule only in the reference and point to it; move reliability.md provenance to docs/research/2026-10-26-agent-readiness.md with a one-line link; cut or fold SKILL.md:169-171 into the report step.
- **progressive_disclosure** 9: In step 4, add 'When an item edits instruction files, boundaries, file size or an architecture rule, follow the structure and context reference' with the link.
- **procedural_clarity** 8.5: State a default record location (the response for read-only runs, a named scratch or task file otherwise) and add one line mapping request wording to mode, defaulting ambiguous 'prepare' requests to a named mode.
- **safety_authority** 9: Add to step 1: 'In a read-only run, keep the record in the response and create no worktree or file.'
- **currency_consistency** 8.5: In step 1 or 3, accept a retro-agent-context report (instruction measures, owners, revision) as input; list app-verifier, encode-correction and codebase-metrics under packs.json companions for agent-readiness, or state they are optional routes.
- **evaluation_readiness** 8: Commit the synthetic fixtures and the assertion list (or a small evals/ file with prompts and assertions) and link it from the bundle or catalog.
