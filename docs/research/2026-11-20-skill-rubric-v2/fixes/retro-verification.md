# Hardening fixes: retro-verification

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.719` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 8.5
- Deduct -1.5 (`skills/retro-verification/SKILL.md:3`): Missing 'when NOT to use' boundary on automatic skill: description does not exclude general retros (retro), recurring-mistake retros (retro-guardrails), session friction (retro-agent-friction), or test tuning (tune-tests).
- Fix: Trim verbose trigger repetition in description to add explicit exclusions for general retros (retro), recurring mistakes (retro-guardrails), and session friction (retro-agent-friction) within 360 chars.

### M02_sibling_boundaries: 1.0
- Deduct -2.0 (`skills/retro-verification/SKILL.md:131`): Overlap pair P069 (auto-auto with encode-correction): boundary routing gate/rule implementation to encode-correction appears only in body line 131, not in descriptions.
- Deduct -1.5 (`skills/retro-verification/SKILL.md:3`): Overlap pair P117 (auto-auto with retro): only retro disambiguates in description; retro-verification omits routing general retros to retro.
- Deduct -3.0 (`skills/retro-verification/SKILL.md:3`): Overlap pair P121 (auto-auto with retro-agent-friction): neither description nor body distinguishes defects escaping passing checks from slow/failing gates in sessions.
- Deduct -3.0 (`skills/retro-verification/SKILL.md:3`): Overlap pair P122 (auto-auto with retro-guardrails): neither description nor body distinguishes verification-layer escape tracing from recurring-mistake guardrails retros.
- Deduct -2.0 (`skills/retro-verification/SKILL.md:131`): Overlap pair P123 (auto-auto with tune-tests): boundary routing missing-test work to tune-tests appears only in body line 131, not in descriptions.
- Fix: Add explicit negative boundaries in retro-verification's description for retro, retro-guardrails, retro-agent-friction, tune-tests, and encode-correction, and mirror them in those siblings.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/retro-verification/SKILL.md:49`): Step 2 documents exit 2 for evidence gaps but omits handling for exit 1 fatal failures (e.g., invalid --ref or non-git repository).
- Fix: Note exit 1 fatal-error handling in Step 2 (stop and report the blocker without advancing tracking).

### M11_bundled_code: 9.5
- Deduct -0.5 (`skills/retro-verification/scripts/test_find_escapes.py:58`): test_find_escapes.py omits regression tests for .git-blame-ignore-revs filtering and --since-sha missing/non-ancestor exit 2 gaps.
- Fix: Add unit tests in test_find_escapes.py covering .git-blame-ignore-revs formatting-commit exclusion and rejected --since-sha exit 2 behavior.

### M13_consistency_composition: 8.5
- Deduct -1.0 (`skills/retro-verification/SKILL.md:130`): One-sided handoffs: Step 7 hands missing tests to tune-tests and gate/rule fixes to encode-correction, neither of which declares accepting retro-verification handoffs.
- Deduct -0.5 (`skills/retro-verification/references/layers.md:50`): Scope drift with tune-tests: references/layers.md:50 hands 'absent at a test layer' (adding a missing test) to tune-tests, whose own modes cover audit, speed, and prune rather than authoring new tests.
- Fix: Route missing behavior/contract tests to the nearest suite owner or encode-correction (level 4 behavior test) rather than tune-tests, and make the encode-correction handoff two-sided.

### M16_behavioral_evidence: 2.5
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill with no observable should-trigger or near-miss should-not-trigger invocation trace recorded at current revision.
- Deduct -3.5 (`docs/verification.md:42`): Bundled script tests exist, but no paired with-vs-without-skill behavioral eval graded by a separate judge exists at current revision.
- Fix: Run fresh-session trigger traces and an independently judged paired with-vs-without-skill verification-retro trial, then record results in docs/verification.md.
