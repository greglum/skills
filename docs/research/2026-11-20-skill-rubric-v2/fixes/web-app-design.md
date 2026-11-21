# Hardening fixes: web-app-design

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.531` | Min score: `5.5`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 8.5
- Deduct -1.5 (`skills/web-app-design/SKILL.md:28`): Several triggers/modes are hidden only in the body and references: read-only design audit mode (L28-30), applying an existing DESIGN.md contract (design-synthesis.md:206), offline recipe/contrast checking (L45), and tactile 3D interaction checks (L104).
- Fix: Either mention applying DESIGN.md and read-only design audits concisely in description (within 360 chars) or split distinct sub-jobs cleanly.

### M02_sibling_boundaries: 6.5
- Deduct -3.0 (`skills/web-app-design/SKILL.md:4`): P030 (bounded-generative-ui, auto-auto): neither description nor body distinguishes general web-app design from model-selected bounded generative UI.
- Deduct -0.5 (`skills/web-app-design/SKILL.md:5`): P139 (ui-motion, auto-auto): web-app-design description routes interaction motion to ui-motion, but ui-motion omits web-app-design.
- Fix: Add an explicit boundary against bounded-generative-ui in both descriptions and add a reciprocal exclusion in ui-motion.

### M03_unique_value: 8.0
- Deduct -1.0 (`skills/web-app-design/references/design-synthesis.md:114`): Substantial 37-line 'Craft that survives real content' section in references/design-synthesis.md largely restates generic UI design fundamentals (hierarchy, typography, spacing, surfaces, color, states).
- Deduct -1.0 (`skills/web-app-design/references/sites/37-claude-code.md:1`): Bundled site cards 37-40 (Claude Code, Cursor, v0, Lovable) are generic product overview essays on coding agents/builders rather than non-obvious web-design rules.
- Fix: Trim generic UI fundamentals from design-synthesis.md to non-obvious failure traps only, and remove generic coding-tool product overviews from references/sites/.

### M04_simplicity: 7.5
- Deduct -1.5 (`skills/web-app-design/references/resource-index.md:3`): Bundle sprawls to 57 files (294 KB), including 40 individual site-review files (167 KB) from a single X post sitting behind resource-index.md and bundling six distinct sub-workflows in one skill.
- Deduct -1.0 (`skills/web-app-design/SKILL.md:93`): Rules and links are repeated across SKILL.md and design-synthesis.md (for example, 'deriving a design record' linked twice at SKILL.md:39 and L94; states and motion principles duplicated between SKILL.md:115-118 and design-synthesis.md:145-150).
- Fix: Collapse the 40 individual site markdown files into the compact resource-index table (or move archival site reviews out of the installable bundle) and deduplicate repeated links and state/motion rules.

### M05_token_cost: 8.0
- Deduct -1.5 (`skills/web-app-design/references/design-synthesis.md:62`): Chained references exceed 1 hop from SKILL.md (max_ref_depth=2): SKILL.md -> design-synthesis.md -> variant-review.md / live-comparison.md, SKILL.md -> resource-index.md -> sites/*.md -> design-synthesis.md, and SKILL.md -> design-reference-tool.md -> examples/monitoring-brief.md.
- Deduct -0.5 (`skills/web-app-design/SKILL.md:79`): Step 3 loads the 248-line multi-topic references/design-synthesis.md unconditionally without splitting or conditionally gating its specialized sub-guides.
- Fix: Flatten all operational references (variant-review.md, live-comparison.md, monitoring-brief.md) to 1 hop from SKILL.md with explicit conditional triggers, and eliminate 2-hop chains through resource-index.md.

### M06_structure_packaging: 8.5
- Deduct -1.0 (`skills/web-app-design/agents/openai.yaml:1`): Inspector warning codex-policy-missing: agents/openai.yaml omits policy.allow_implicit_invocation.
- Deduct -0.5 (`skills/web-app-design/SKILL.md:7`): compatibility lists Python 3.10+ and the destination browser rig, but omits Node.js 18+ plus existing Playwright/axe-core required for bundled scripts/check-variant-browser.mjs.
- Fix: Add 'policy:
  allow_implicit_invocation: true' to agents/openai.yaml and note Node.js 18+ / optional Playwright+axe-core for the variant-review browser check in compatibility.

### M07_procedure: 9.0
- Deduct -0.5 (`skills/web-app-design/references/sites/20-shadcn-ui.md:31`): Several shipped site reference files retain pre-authoring draft notes ('The future skill should...'), creating stale meta-instructions inside the reference corpus.
- Deduct -0.5 (`skills/web-app-design/SKILL.md:14`): Intro names optional skills (frontend-design, web-design-guidelines) without specifying which step invokes them or how their outputs merge into steps 3-5.
- Fix: Rewrite or prune 'future skill' draft notes in references/sites/ and attach frontend-design / web-design-guidelines to the exact steps that invoke them.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/web-app-design/SKILL.md:149`): Handoff summarizes automated evidence without explicitly requiring command/exit receipts for source/build gates.
- Fix: Require exact command/exit receipts for source, build, and browser verification gates in the Handoff section.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/web-app-design/SKILL.md:21`): No explicit refusal/stop path for non-web targets or empty/underspecified briefs, and no partial-failure recovery rule if step 4 edits break existing builds/tests.
- Fix: Add a brief stop check in step 1 for non-web surfaces and state rollback/repair expectations if step 5 source/build gates fail.

### M11_bundled_code: 9.5
- Deduct -0.5 (`skills/web-app-design/scripts/review_variants.py:131`): scripts/review_variants.py reads assets/variant-review.html via template.read_text() without encoding='utf-8', risking locale-dependent decode errors on UTF-8 characters ('·', '…') in the template.
- Fix: Pass encoding='utf-8' to template.read_text() in scripts/review_variants.py.

### M12_portability: 9.5
- Deduct -0.5 (`skills/web-app-design/references/design-synthesis.md:242`): Reusable request template in references/design-synthesis.md uses only Codex '$web-app-design' syntax without the cross-harness '/web-app-design' form.
- Fix: Show both '/web-app-design' (Claude Code) and '$web-app-design' (Codex), or use plain skill-name phrasing in design-synthesis.md.

### M13_consistency_composition: 9.0
- Deduct -1.0 (`skills/web-app-design/SKILL.md:15`): One-sided handoff: SKILL.md and resource-index.md route interaction motion to ui-motion, but ui-motion does not mention web-app-design or define a handoff contract from it.
- Fix: Add a reciprocal boundary/intake note in ui-motion so handoffs from web-app-design are two-sided.

### M14_writing_style: 9.5
- Deduct -0.5 (`skills/web-app-design/references/sites/14-navbar-gallery.md:27`): Unedited research-memo voice ('The future skill should...') and smart quotes remain in shipped reference files.
- Fix: Normalize smart quotes to straight ASCII quotes and remove leftover 'future skill' research-memo phrasing from references/.

### M15_freshness_provenance: 8.5
- Deduct -1.0 (`skills/web-app-design/SKILL.md:50`): MCP tool names for design-reference-library (get_preferences, search_references, get_reference) are hardcoded in SKILL.md without an observation date or recheck trigger.
- Deduct -0.5 (`skills/web-app-design/references/resource-index.md:3`): references/resource-index.md attributes its 40-site library to 'the supplied X post' without recording an author, URL, or date for that originating post.
- Fix: Move MCP tool names into a dated reference with a recheck trigger and either cite or drop the unattributed 'supplied X post' provenance remark in resource-index.md.

### M16_behavioral_evidence: 5.5
- Deduct -1.0 (`docs/research/2026-11-20-skill-rubric-v2/trigger_eval.json:1`): Claude Code observable Skill trigger trace at current SHA: 4/5 positives, 5/5 near-miss negatives (single harness; Codex unavailable, Antigravity batch not run).
- Deduct -3.5 (`docs/verification.md:87`): Bundled Python script/fixture tests (test_design_reference.py and test_variant_review.py) exist for verify.sh, but there is no paired with-vs-without-skill behavioral eval graded by a separate judge at the current revision.
- Fix: Harden description boundaries (4/5 pos, 5/5 neg), add Codex/Antigravity traces, and run independently judged paired with-vs-without eval.
