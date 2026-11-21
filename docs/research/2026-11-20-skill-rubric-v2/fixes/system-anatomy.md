# Hardening fixes: system-anatomy

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `9.281` | Min score: `2.5`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/system-anatomy/SKILL.md:3`): Description covers only creation ('Create a source-grounded interactive anatomy...') and omits auditing an existing figure (body line 17).
- Fix: Change the opening verb to 'Create or audit' so audit requests on existing anatomy figures match the description.

### M02_sibling_boundaries: 9.0
- Deduct -0.5 (`skills/system-anatomy/SKILL.md:3`): P059 auto-auto overlap with diagram-design is disambiguated only in system-anatomy's description.
- Deduct -0.5 (`skills/system-anatomy/SKILL.md:3`): P105 auto-auto overlap with motion-film is disambiguated only in system-anatomy's description.
- Fix: Add reciprocal exclusions naming system-anatomy in the descriptions of diagram-design and motion-film.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/system-anatomy/SKILL.md:125`): Done summary omits requiring command and exit-code receipts for repository gates and build/capture checks.
- Fix: Require exact command and exit-code receipts alongside passed, failed, unavailable, and unrun checks in the Done summary.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/system-anatomy/SKILL.md:20`): Step 1 lacks an explicit stop/refusal rule when the referenced source implementation or model is missing or unreadable.
- Fix: State in Step 1 that if the cited source or model cannot be read, stop and report the missing evidence rather than inventing structure.

### M13_consistency_composition: 8.5
- Deduct -1.5 (`packs.json:91`): Step 4 directs loading deslop and deslop-ui (and Step 3 directs loading ui-motion when available), but packs.json declares no companions for system-anatomy (and deslop-ui/ui-motion are not in the engineering pack).
- Fix: Declare deslop (and deslop-ui/ui-motion if required, aligning packs) in packs.json companions, or soften Step 4 to treat them as optional companions with explicit availability checks.

### M16_behavioral_evidence: 2.5
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has no observable should-trigger or near-miss should-not-trigger trace at the current revision.
- Deduct -3.5 (`docs/verification.md:87`): Bundled slider-crank model and builder tests pass, but no paired with-vs-without-skill evaluation graded by a separate judge exists at the current revision.
- Fix: Run fresh-session trigger traces and a paired with-vs-without-skill explainer build evaluation graded by a separate judge, and record in docs/verification.md.
