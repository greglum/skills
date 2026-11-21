# Hardening fixes: diagram-design

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.844` | Min score: `2.5`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.0
- Deduct -1.0 (`skills/diagram-design/SKILL.md:3`): Misses common user intent phrasings such as architecture diagrams and redrawing existing diagrams (redraw is only mentioned in body line 48).
- Fix: Include architecture diagrams and redrawing existing figures in the description while staying within the 360-character budget.

### M02_sibling_boundaries: 7.0
- Deduct -1.5 (`skills/diagram-design/SKILL.md:3`): P058 (diagram-design, graph-engineering, auto-auto): only graph-engineering disambiguates in description; diagram-design omits it.
- Deduct -1.5 (`skills/diagram-design/SKILL.md:14`): P059 (diagram-design, system-anatomy, auto-auto): only system-anatomy disambiguates in description; diagram-design omits it from description and mentions 'spatial anatomy' only in body line 14.
- Fix: Add explicit exclusions in diagram-design's description routing dependency/impact tracing to `graph-engineering` and spatial/cutaway explainers to `system-anatomy`.

### M04_simplicity: 9.0
- Deduct -1.0 (`skills/diagram-design/references/visual-profile.md:38`): Visual rules (connector corridors, grayscale survival, icon restraint, ownership regions vs borders, stable comparison IDs) are repeated across SKILL.md, references/composition.md, and references/visual-profile.md.
- Fix: Merge the role table and starting values from references/visual-profile.md into references/composition.md (or trim duplicated rules so each visual principle has one owner).

### M05_token_cost: 9.5
- Deduct -0.5 (`skills/diagram-design/references/visual-profile.md:1`): Minor context waste: splitting overlapping visual guidance across both composition.md and visual-profile.md adds a fourth reference, and examples/diagram-pipeline.before.json is unlinked from references/interactive-graphs.md.
- Fix: Consolidate visual-profile.md into composition.md and link examples/diagram-pipeline.before.json alongside diagram-pipeline.json in references/interactive-graphs.md.

### M06_structure_packaging: 9.5
- Deduct -0.5 (`skills/diagram-design/SKILL.md:4`): Minor structural polish: `compatibility` omits optional companion skills (`deslop`, `deslop-ui`) invoked in step 5 and optional Playwright/axe-core packages used by scripts/check-browser.mjs.
- Fix: Mention optional Playwright/axe-core browser verification and optional `deslop`/`deslop-ui` companions (with fallback) concisely in `compatibility` within 500 characters.

### M07_procedure: 9.0
- Deduct -1.0 (`skills/diagram-design/SKILL.md:109`): Step 5 introduces an 'audit-only request stays read-only' branch late in the workflow without defining upfront branch or skip criteria for Steps 1-4.
- Fix: State upfront before Step 1 how an audit-only request differs from creation/revision and which build steps it skips.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/diagram-design/SKILL.md:18`): Minor error-path gap: step 1 does not state an explicit stop/refusal path when requested source paths are missing or inaccessible and no supplied diagram evidence exists.
- Fix: Add a one-line stop condition in step 1: if neither source files nor supplied architecture evidence can be read, stop and request the source rather than inventing a diagram.

### M11_bundled_code: 9.5
- Deduct -0.5 (`skills/diagram-design/scripts/graph-svg.mjs:113`): Minor script/test edge gap: when `canvasLeft < 0` or `canvasTop < 0`, SVG root `width`/`height` uses `canvasWidth`/`canvasHeight` instead of `viewWidth`/`viewHeight`, and test-graph.mjs lacks direct unit tests for `crossesBox` and overlapping edge-label rejections.
- Fix: Set SVG root `width="${viewWidth}" height="${viewHeight}"` in scripts/graph-svg.mjs and add planted-defect tests in scripts/test-graph.mjs for `crossesBox` and overlapping edge-label errors.

### M12_portability: 9.5
- Deduct -0.5 (`skills/diagram-design/SKILL.md:32`): Residual host-project terminology ('clinical validation', 'clinical examples' at SKILL.md:32-33 and 'first clinical application diagrams' at composition.md:91) leaks domain-specific history into a general catalog skill.
- Fix: Replace 'clinical validation'/'clinical examples' with domain-neutral phrasing ('regulatory or live validation', 'customer or regulated records') in SKILL.md and composition.md.

### M13_consistency_composition: 8.5
- Deduct -1.5 (`skills/diagram-design/SKILL.md:105`): SKILL.md step 5 invokes `deslop` and `deslop-ui` as companion skills, but neither is declared under `companions` in packs.json (and the `engineering` pack omits `deslop-ui`).
- Fix: Either declare `deslop` (and `deslop-ui`, adding it to `engineering` or making it explicitly optional) under `companions` in packs.json, or reframe step 5 as an optional enhancement when installed rather than a required step.

### M14_writing_style: 9.5
- Deduct -0.5 (`skills/diagram-design/SKILL.md:119`): Step 5 (lines 103-143) packs six dense prose paragraphs without bulleted checkpoints, increasing reading friction.
- Fix: Convert step 5's verification requirements (copy/UI pass, ledger reconciliation, geometry/contrast/a11y, visual composition, export/offline check) into a compact numbered checklist.

### M15_freshness_provenance: 9.5
- Deduct -0.5 (`skills/diagram-design/references/visual-profile.md:66`): Minor provenance gap: references/visual-profile.md cites C4 notation, LikeC4 styling, and Diagram Design without an observation date or recheck trigger.
- Fix: Add the observation date and recheck trigger to the reference note at lines 64-69 of references/visual-profile.md.

### M16_behavioral_evidence: 2.5
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has no observable should-trigger or should-not-trigger trace at the current revision.
- Deduct -3.5 (`docs/verification.md:87`): Bundled script/fixture tests exist (test-graph.mjs, test_diagram.py, test_browser_checks.py), but no paired with-vs-without-skill behavioral run graded by a separate judge exists at the current revision.
- Fix: Run a 5+ positive / 5+ near-miss negative trigger suite and a paired with-vs-without-skill diagramming evaluation (including check-browser.mjs with axe-core) graded by an independent judge.
