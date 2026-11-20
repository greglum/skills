# Fixes for diagram-design

Mean 8.94, scored at 2ee9068. Back to the [index](../fixes.md).

- **trigger_precision** 8: Rewrite the description as: 'Create source-grounded system diagrams (Mermaid, SVG, or interactive node maps with tracing, comparison and export). Use when asked to diagram, map or visualize architecture, data flow or workflows. Not for statistical charts, FigJam boards, or anatomy explainers (system-anatomy).'
- **boundary_clarity** 9: Add to the description: 'For anatomy or cutaway explainers use system-anatomy; for dependency or change-impact analysis without a drawing use graph-engineering.' Also name both skills in the SKILL.md:14 routing sentence.
- **simplicity** 8.5: Either move the interactive viewer (scripts/, assets/, examples/, references/interactive-graphs.md) into its own skill, or cut optional viewer features such as hash restore and the comparison mode until a second real use needs them.
- **token_economy** 8.5: Keep the export and offline verification rule in step 5 only and link to it from elsewhere. Drop the generic hierarchy bullets that have no check attached. Replace the clinical references with neutral wording ('production or compliance claims', 'sensitive records').
- **procedural_clarity** 8: Add a ledger template (columns: element ID, kind, claim, source path:symbol, status observed/proposed/unknown), and a three-row format decision table with concrete criteria.
- **calibrated_freedom** 8.5: Scope the companion passes: run deslop on companion prose always, and run deslop-ui only for presentation, publication or HTML deliverables.
- **portability** 8.5: Add agents/openai.yaml with policy.allow_implicit_invocation: true. Name python3 (tests) and Playwright/axe (optional browser checks) in compatibility. Make the Chrome rejection macOS-only, or a warning rather than a hard error.
- **currency_consistency** 8.5: Add "diagram-design": ["deslop", "deslop-ui"] to packs.json companions, or add deslop-ui to the engineering pack.
- **evaluation_readiness** 8: Add evals/: about 5 should and should-not trigger queries (including system-anatomy and graph-engineering confusables), plus 2 method cases. One is a small fixture repo with expected ledger rows; the other is a supplied diagram with a guard that must survive a redraw. Use gradeable assertions for both.
- **writing_clarity** 9: Split the browser-prerequisite paragraph into a short list: Playwright path, headless shell, optional axe. Replace the abstract phrases with the concrete condition they mean.
