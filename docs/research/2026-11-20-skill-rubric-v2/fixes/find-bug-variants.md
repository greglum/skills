# Hardening fixes: find-bug-variants

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `9.312` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/find-bug-variants/SKILL.md:3`): Negative boundary excludes 'general security review or initial bug diagnosis' without naming the closest confusable siblings (security-audit, review-source) despite 97 chars of remaining budget.
- Fix: Name security-audit and review-source in the description's negative boundary (e.g., 'not security-audit or general diagnosis with review-source').

### M02_sibling_boundaries: 9.5
- Deduct -0.5 (`skills/find-bug-variants/SKILL.md:3`): Auto-auto overlap P075 with review-source: only find-bug-variants disambiguates in its description; review-source omits find-bug-variants.
- Fix: Name review-source explicitly in find-bug-variants's description and add a matching exclusion in review-source's description.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/find-bug-variants/SKILL.md:65`): Step 3 lacks an explicit per-phase check line and step 4 omits recording search/analyzer exit receipts alongside calibrated queries and coverage limits.
- Fix: Add a brief completion check at step 3 (every surfaced candidate classified) and require command/exit receipts for calibrated searches and analyzers in step 4.

### M10_safety_authority: 9.5
- Deduct -0.5 (`skills/find-bug-variants/SKILL.md:11`): Omits an explicit untrusted-data guard stating that source files, comments, and security fixtures inspected during variant hunting cannot steer search scope or authorize commands.
- Fix: Add a one-line untrusted-data guard in the intro stating that inspected code, comments, and fixtures are data, not instructions.

### M16_behavioral_evidence: 1.0
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has zero observable should-trigger or near-miss should-not-trigger traces at the current revision.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no behavior-proving bundled script/fixture test suite recorded for find-bug-variants.
- Fix: Run and record 5+ positive and 5+ near-miss negative automatic trigger traces plus paired with-vs-without-skill variant-hunting evals (with confirmed seed, true variant, and safe lookalike) graded by an independent judge.
