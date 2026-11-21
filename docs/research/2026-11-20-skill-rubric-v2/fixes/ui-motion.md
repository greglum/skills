# Hardening fixes: ui-motion

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.562` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/ui-motion/SKILL.md:26`): Description omits visual-editor round-trip and reference-to-motion translation intents covered in the body, leaving slight phrasing ambiguity on when those sub-workflows trigger ui-motion vs animate.
- Fix: Clarify in SKILL.md whether reference translation applies only to fixing/refining existing motion (routing net-new reference builds to animate) or note visual-editor tuning succinctly in description.

### M02_sibling_boundaries: 4.5
- Deduct -0.5 (`skills/ui-motion/SKILL.md:3`): Auto-auto overlap P018 with animate: only ui-motion disambiguates in its description; animate omits ui-motion.
- Deduct -0.5 (`skills/ui-motion/SKILL.md:3`): Auto-auto overlap P074 with find-animation-opportunities: only ui-motion disambiguates in its description; find-animation-opportunities omits ui-motion.
- Deduct -1.5 (`skills/ui-motion/SKILL.md:3`): Auto-auto overlap P079 with fit-surface: only fit-surface disambiguates in its description; ui-motion omits fit-surface.
- Deduct -1.5 (`skills/ui-motion/SKILL.md:3`): Auto-explicit overlap P109 with polish-animations: ui-motion is automatic and neither description nor body states a routing tie-breaker.
- Deduct -1.5 (`skills/ui-motion/SKILL.md:3`): Auto-auto overlap P139 with web-app-design: only web-app-design disambiguates in its description; ui-motion omits web-app-design.
- Fix: Add compact exclusions for layout/viewport fit (fit-surface), screen redesign (web-app-design), and full explicit loops (polish-animations) in ui-motion's description, and reciprocate in animate and find-animation-opportunities.

### M04_simplicity: 9.0
- Deduct -1.0 (`skills/ui-motion/references/performance.md:29`): Core rules (opacity/hiding semantics, scale vs layout, drag snap/scroll/tap cancellation, and continuous-effect visibility suspension/teardown) are repeated across SKILL.md, performance.md, reference-to-motion.md, and rendered-review.md.
- Fix: Assign each rule a single owning file inside the bundle (e.g., lifecycle/teardown in performance.md, gesture checks in rendered-review.md) and link instead of restating.

### M05_token_cost: 8.5
- Deduct -1.5 (`skills/ui-motion/references/performance.md:46`): Chained reference depth 2: references/sources.md is never linked from SKILL.md and is only reachable via references/performance.md:46.
- Fix: Link references/sources.md directly from SKILL.md with a conditional provenance trigger so every bundle reference is at most 1 hop from SKILL.md.

### M06_structure_packaging: 9.0
- Deduct -1.0 (`skills/ui-motion/SKILL.md:2`): Frontmatter omits compatibility despite relying on a running browser/app for rendered checks, optional axe-core/UI test rig, performance tracing, optional visual editor, and optional design-reference-library MCP.
- Fix: Add a compatibility field (<=500 chars) to skills/ui-motion/SKILL.md stating browser/runtime check needs, optional tracing/axe-core/editor tools, and the source-only fallback.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/ui-motion/SKILL.md:14`): Steps 3-4 are phrased as direct edits ('Fix geometry...', 'Add only the useful transition') and rely on an earlier intro caveat (L14-15) to reinterpret them as read-only inspection in audit mode.
- Fix: Add brief inline audit-vs-edit cues at steps 3 and 4 so a reader does not have to carry the intro reinterpretation across multiple steps.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/ui-motion/SKILL.md:65`): Step 6 asks for 'checks and their status' without explicitly requiring command/exit receipts for the required source gates.
- Fix: Require step 6 to report exact commands and exit codes for source gates alongside rendered measurements and unverified conditions.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/ui-motion/SKILL.md:62`): Omits explicit stop/refusal handling for non-web targets or empty-motion scopes, and omits rollback/remediation guidance if an implementation fix worsens frame timing or breaks a gate.
- Fix: Add explicit handling for out-of-scope non-web targets and require reverting or reporting regressions when a fix fails gates or degrades frame traces.

### M10_safety_authority: 9.5
- Deduct -0.5 (`skills/ui-motion/SKILL.md:30`): SKILL.md omits explicit gates forbidding commits, pushes, or new runtime/package installs without user authorization.
- Fix: State explicitly in SKILL.md that ui-motion installs no packages/runtimes and makes no commits or pushes without explicit user authorization.

### M12_portability: 9.5
- Deduct -0.5 (`skills/ui-motion/references/reference-to-motion.md:7`): Names a specific non-standard local MCP server (design-reference-library) without framing reference lookup as a generic capability.
- Fix: Phrase the lookup in references/reference-to-motion.md by capability (an available local design/motion reference catalog) rather than assuming the design-reference-library MCP name.

### M13_consistency_composition: 9.0
- Deduct -1.0 (`skills/ui-motion/references/reference-to-motion.md:3`): Description routes new motion to animate, but references/reference-to-motion.md (translating expressive effects/scroll choreography) and performance.md L3 ('new continuous canvas or GPU effect') overlap animate's ownership without a clear handoff.
- Fix: Scope reference-to-motion.md strictly to diagnosing/refining existing interactions or explicitly hand off net-new motion implementations to animate.

### M15_freshness_provenance: 9.0
- Deduct -1.0 (`skills/ui-motion/references/reference-to-motion.md:44`): External reference catalog table in references/reference-to-motion.md (10 third-party sites/galleries) omits observation dates and a recheck trigger, and parts of references/sources.md (Earlier reviews, Oct 7 supplement) omit recheck triggers.
- Fix: Add an observation date and recheck trigger to the external references table in references/reference-to-motion.md and add recheck triggers to the undated sections in references/sources.md.

### M16_behavioral_evidence: 1.0
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has zero observable should-trigger or near-miss should-not-trigger traces at the current revision.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no behavior-proving bundled script/fixture test suite recorded for ui-motion.
- Fix: Run and record 5+ positive and 5+ near-miss negative automatic trigger traces plus paired with-vs-without-skill rendered-diagnosis evals graded by an independent judge.
