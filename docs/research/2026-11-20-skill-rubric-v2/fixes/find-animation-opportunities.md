# Hardening fixes: find-animation-opportunities

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `9.0` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M02_sibling_boundaries: 7.0
- Deduct -1.0 (`skills/find-animation-opportunities/SKILL.md:3`): Overlap pair P072 (auto-explicit with polish-animations): automatic find-animation-opportunities omits polish-animations from its description (routing only in body line 105).
- Deduct -0.5 (`skills/find-animation-opportunities/SKILL.md:3`): Overlap pair P073 (auto-auto with review-animations): only find-animation-opportunities disambiguates in description; review-animations omits find-animation-opportunities.
- Deduct -1.5 (`skills/find-animation-opportunities/SKILL.md:3`): Overlap pair P074 (auto-auto with ui-motion): only ui-motion disambiguates in description; find-animation-opportunities omits ui-motion completely.
- Fix: Add ui-motion (for fixing existing stutter/continuity) and polish-animations (explicit full loop) to description within the 49 remaining chars, and add find-animation-opportunities to review-animations' description.

### M06_structure_packaging: 9.0
- Deduct -1.0 (`skills/find-animation-opportunities/agents/openai.yaml:1`): Inspector warning codex-policy-missing: agents/openai.yaml lacks an explicit policy.allow_implicit_invocation value.
- Fix: Add 'policy:\n  allow_implicit_invocation: true' to skills/find-animation-opportunities/agents/openai.yaml.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/find-animation-opportunities/SKILL.md:85`): Ledger format omits output slots for Step 1's recorded token/runtime/reduced-motion inventory and Step 3's cleared seam classes.
- Fix: Add a brief header block in Ledger format for scope, token source, runtimes, reduced-motion policy, and cleared hunt classes.

### M09_failure_handling: 8.5
- Deduct -1.5 (`skills/find-animation-opportunities/SKILL.md:24`): No refusal or stop path when the target repository or named scope has no web UI files, is empty, or is out of scope (e.g., CLI or backend-only repo).
- Fix: Add an explicit stop path in step 1 when no interactive web UI files exist in the target scope, reporting the searched paths instead of forcing a ledger.

### M13_consistency_composition: 9.0
- Deduct -1.0 (`skills/find-animation-opportunities/SKILL.md:62`): One-sided handoff to review-animations: step 6 points defective existing motion to review-animations, but review-animations does not reference find-animation-opportunities or accept its rejected-candidates input.
- Fix: Document accepted find-animation-opportunities rejected-candidate pointers in review-animations (or specify the exact handoff fields: file:line, current motion, suspected defect).

### M16_behavioral_evidence: 1.0
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill with no observable should-trigger or near-miss should-not-trigger invocation trace recorded at current revision.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no behavior-proving bundled script/fixture test suite exist at current revision.
- Fix: Run fresh-session trigger traces and an independently judged paired with-vs-without-skill evaluation on a sample UI repo, then record results in docs/verification.md.
