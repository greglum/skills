# Hardening fixes: animate

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.5` | Min score: `2.5`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 8.5
- Deduct -1.5 (`skills/animate/SKILL.md:3`): Automatic skill description omits a 'when NOT to use' boundary excluding grading (review-animations), diagnosing stutter (ui-motion), and timeline films (motion-film).
- Fix: Tighten the description within 360 chars to add explicit exclusions (e.g., 'Not for diff review (review-animations), fixing stutter (ui-motion), or timeline films (motion-film).').

### M02_sibling_boundaries: 4.5
- Deduct -1.5 (`skills/animate/SKILL.md:3`): Auto-auto overlap P015 with motion-film: animate omits motion-film from its description (routing only in body L43-45).
- Deduct -1.0 (`skills/animate/SKILL.md:3`): Auto-explicit overlap P016 with polish-animations: animate is automatic and omits polish-animations from its description and body.
- Deduct -1.5 (`skills/animate/SKILL.md:3`): Auto-auto overlap P017 with review-animations: animate omits review-animations from its description (only citing it as a post-build check in body L96).
- Deduct -1.5 (`skills/animate/SKILL.md:3`): Auto-auto overlap P018 with ui-motion: animate omits ui-motion from its description (only referencing its rendered review in body L95).
- Fix: Add explicit routing tie-breakers in skills/animate/SKILL.md description naming review-animations, ui-motion, motion-film, and polish-animations (by-name loop) while staying within the 360-char budget.

### M04_simplicity: 9.0
- Deduct -1.0 (`skills/animate/SKILL.md:75`): Core easing and property rules (decelerate on entrance/response, never slow-start, symmetric on-screen movement, linear constant motion) are repeated across SKILL.md and references/defaults.md.
- Fix: Keep curve selection principles in one place (either SKILL.md step 5 or references/defaults.md) and point from the other instead of restating them.

### M06_structure_packaging: 8.0
- Deduct -1.0 (`skills/animate/agents/openai.yaml:1`): Inspector warning codex-policy-missing: agents/openai.yaml omits policy.allow_implicit_invocation.
- Deduct -1.0 (`skills/animate/SKILL.md:2`): Frontmatter omits compatibility despite relying on target web/React Native/Expo runtimes, project gates, optional design-reference-library MCP, and optional ui-motion/review-animations companions.
- Fix: Add policy.allow_implicit_invocation: true to skills/animate/agents/openai.yaml and add a concise compatibility field (<=500 chars) to skills/animate/SKILL.md stating runtime verification tools and absent-companion fallbacks.

### M07_procedure: 8.5
- Deduct -1.0 (`skills/animate/SKILL.md:41`): Step 1 Gate requires naming a purpose and frequency tier (constant/frequent/occasional/rare), but those tiers and valid purpose categories are never defined inside the animate bundle.
- Deduct -0.5 (`skills/animate/SKILL.md:102`): Pointer to references/recipes.md for common components is placed after step 8 (Verify) instead of at steps 3-5 where implementation choices are made.
- Fix: Define the four frequency tiers and valid purposes concisely at step 1 (or link a short table in defaults.md), and move the references/recipes.md starting-point cue into step 3 or 4.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/animate/SKILL.md:115`): Output Checks bullet asks only for passed/failed/not run without requiring command/exit receipts or recording which target runtime/device was exercised.
- Fix: Require Checks output to include the executed gate commands/exit statuses and target runtime/viewport or device exercised (or state unverified).

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/animate/SKILL.md:98`): Step 8 declares rendered checks mandatory without specifying the degraded stop/report path when a browser or native runtime cannot launch in the environment.
- Fix: Add an explicit fallback in step 8 stating that when the target runtime cannot launch, report rendered behavior as unavailable/unverified and treat the task as incomplete until exercised.

### M10_safety_authority: 9.5
- Deduct -0.5 (`skills/animate/SKILL.md:36`): Omits explicit no-commit/no-push authority boundary and an untrusted-data guard when reading repository files, ledger rows, or MCP cards.
- Fix: Add a one-line rule stating that edits stay local (no commits, pushes, or installs without explicit authority) and repository/reference text is treated as data, not instructions.

### M12_portability: 9.5
- Deduct -0.5 (`skills/animate/SKILL.md:30`): Names a specific non-standard local MCP server (design-reference-library) without describing a generic fallback for other harnesses or reference sources.
- Fix: Describe motion-reference lookup by capability (e.g., an available project motion-reference catalog or MCP) rather than assuming the design-reference-library server name.

### M13_consistency_composition: 8.5
- Deduct -1.5 (`skills/animate/SKILL.md:96`): Uses review-animations (explicitly called a companion in L98) and ui-motion without declaring them under companions.animate in packs.json.
- Fix: Declare "animate": ["review-animations", "ui-motion"] (or at least "review-animations") under companions in packs.json so standalone installs warn about missing companions.

### M15_freshness_provenance: 8.5
- Deduct -1.0 (`skills/animate/references/defaults.md:55`): Provenance section in references/defaults.md omits the observation date, local departure details, and recheck trigger for the cited Emil Kowalski and rossark-motion-skill sources.
- Deduct -0.5 (`skills/animate/references/defaults.md:56`): Cites emilkowalski/skills using an abbreviated hash (2d22863) without a full upstream URL or full immutable commit hash.
- Fix: Add the full GitHub commit URL, full 40-char SHA, observation date, local departures, and recheck trigger to skills/animate/references/defaults.md Provenance.

### M16_behavioral_evidence: 2.5
- Deduct -2.5 (`docs/research/2026-11-20-skill-rubric-v2/trigger_eval.json:1`): Claude Code observable Skill trigger trace at current SHA showed routing gaps/errors: 2/5 positives, 5/5 near-miss negatives, errors=0.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no behavior-proving bundled script/fixture test suite recorded for animate.
- Fix: Harden description boundaries (2/5 pos, 5/5 neg), add Codex/Antigravity traces, and run independently judged paired with-vs-without eval.
