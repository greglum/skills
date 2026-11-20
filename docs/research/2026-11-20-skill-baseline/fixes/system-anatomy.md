# Fixes for system-anatomy

Mean 8.94, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 9: Add 'for explorable cutaways or anatomy figures with user controls, use system-anatomy' to the diagram-design and motion-film descriptions.
- **unique_value** 8.5: Cut the generic accessibility and testing checklist to a single pointer to the destination's UI rig. Keep only the rules specific to explanatory figures: metaphor limits, one state model, synthetic data labeling, and stable part identities.
- **simplicity** 9: Ship assets/slider-crank.html prebuilt (with the model inlined) and keep slider-crank.mjs plus its test, or keep the builder but have its test assert the inlined output against the model so the extra layer earns its place.
- **token_economy** 8.5: Keep the physical-object rules only in mechanisms.md and the interaction fallbacks only in craft.md. Replace SKILL.md:103-105 with one conditional line: 'If frontend-design or web-design-guidelines is available, use it for the surrounding page.'
- **procedural_clarity** 8: Define a short ledger template (claim, source path or symbol, revision, status: implemented/proposed/simulated/observed, simplification) and a default location when no docs folder exists. Add an audit output line: which steps run and the finding format.
- **portability** 8.5: Give the command relative to the skill folder ('node <skill-dir>/scripts/build-mechanism.mjs <new-output.html>') and let the output go to the destination project or a temp directory.
- **currency_consistency** 8: Add "system-anatomy": ["deslop", "deslop-ui", "ui-motion"] to packs.json companions, and drop the catalog-state sentence from SKILL.md.
- **evaluation_readiness** 7: Add 2 to 3 eval cases with inputs and assertions. For example: a small software subject where the figure must label its metaphor limits and synthetic readouts; an audit request that must produce no edits; a physical object from a photo that must label unknown internals. Record one with/without comparison.
- **writing_clarity** 9: Rewrite mechanisms.md:87 to name the source whose reuse rights are unknown, and state the order directly: 'Run deslop on the text, then deslop-ui on the rendered page.'
