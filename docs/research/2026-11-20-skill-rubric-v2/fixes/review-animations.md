# Hardening fixes: review-animations

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.656` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/review-animations/SKILL.md:3`): Description routes away to animate and ui-motion but omits exclusions for discovery sweeps (find-animation-opportunities) and timeline films (motion-film) despite 54 remaining chars.
- Fix: Use remaining description budget to add 'opportunity sweeps: find-animation-opportunities; films: motion-film'.

### M02_sibling_boundaries: 5.0
- Deduct -0.5 (`skills/review-animations/SKILL.md:3`): Auto-auto overlap P017 with animate: only review-animations disambiguates in its description; animate omits review-animations.
- Deduct -1.5 (`skills/review-animations/SKILL.md:3`): Auto-auto overlap P073 with find-animation-opportunities: only find-animation-opportunities disambiguates in its description; review-animations omits it.
- Deduct -2.0 (`skills/review-animations/SKILL.md:24`): Auto-auto overlap P104 with motion-film: tie-breaker appears only in review-animations body (L22-24), not in either description.
- Deduct -1.0 (`skills/review-animations/SKILL.md:3`): Auto-explicit overlap P108 with polish-animations: review-animations is automatic and omits polish-animations from its description and body.
- Fix: Add explicit description routing for find-animation-opportunities, motion-film, and polish-animations (explicit full loop) within the 360-char budget, and reciprocate in animate/motion-film.

### M04_simplicity: 9.0
- Deduct -1.0 (`skills/review-animations/SKILL.md:40`): Severity bullets in SKILL.md repeat nearly all of the miss criteria already defined in references/standards.md (frequency tiers, slow-start curves, scale(0), origin, interruption, reduced motion, WCAG 2.2.2, 300ms/500ms thresholds, layout vs transform, lifecycle).
- Fix: Assign each standard's severity level (Block/Fix/Polish) directly inside references/standards.md and keep SKILL.md's Severity section as a short mapping/decision rule without duplicating every criterion.

### M06_structure_packaging: 8.0
- Deduct -1.0 (`skills/review-animations/agents/openai.yaml:1`): Inspector warning codex-policy-missing: agents/openai.yaml omits policy.allow_implicit_invocation.
- Deduct -1.0 (`skills/review-animations/SKILL.md:2`): Frontmatter omits compatibility despite optionally exercising a running web app/browser and referencing ui-motion and animate companions.
- Fix: Add policy.allow_implicit_invocation: true to skills/review-animations/agents/openai.yaml and add a compatibility field to SKILL.md stating source-read requirements, optional running-app verification, and absent-companion fallbacks.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/review-animations/SKILL.md:72`): Output lacks an explicit single finish-line statement and omits recording environment details (browser, viewport, revision) when step 4 rendered checks actually run.
- Fix: Add a one-line finish criterion in Output and specify recording the revision, browser, and viewport when rendered checks run.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/review-animations/SKILL.md:20`): Step 1 does not specify how to stop cleanly on empty diffs, surfaces with zero motion code, or out-of-scope non-web (React Native/Expo) targets.
- Fix: Add explicit stop paths in step 1 for empty/no-motion scopes (report 'no motion in scope' with searched files) and non-web native motion targets.

### M13_consistency_composition: 8.5
- Deduct -1.5 (`skills/review-animations/references/standards.md:4`): References animate's fallback defaults without an absent-companion fallback (standards.md:4) and uses ui-motion's rendered review (SKILL.md:34) without declaring companions in packs.json.
- Fix: Inline the fallback bands needed for grading directly in standards.md (so standalone installs do not depend on animate) and declare optional companions under companions.review-animations in packs.json.

### M15_freshness_provenance: 8.5
- Deduct -1.0 (`skills/review-animations/references/standards.md:57`): Provenance section omits the observation date for the Emil Kowalski source and omits a recheck trigger for all cited sources.
- Deduct -0.5 (`skills/review-animations/references/standards.md:58`): Cites emilkowalski/skills using an abbreviated hash (2d22863) without a full upstream URL or full immutable commit hash.
- Fix: Add the full GitHub commit URL, full 40-char SHA, observation date, and explicit recheck triggers to skills/review-animations/references/standards.md Provenance.

### M16_behavioral_evidence: 1.0
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has zero observable should-trigger or near-miss should-not-trigger traces at the current revision.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no behavior-proving bundled script/fixture test suite recorded for review-animations.
- Fix: Run and record 5+ positive and 5+ near-miss negative automatic trigger traces plus paired with-vs-without-skill motion code review evals graded by an independent judge.
