# Hardening fixes: app-verifier

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.844` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/app-verifier/SKILL.md:4`): Opening phrase 'Set up a way for agents to run and check this app' is slightly indirect and omits common user phrasings such as 'fixture harness' or 'dev-server verification', and the negative clause omits sibling names.
- Fix: Tighten the lead verb ('Record how to launch and verify an app without real credentials...') and include 'fixture harness' while naming excluded siblings within the 360-char budget.

### M02_sibling_boundaries: 4.0
- Deduct -2.0 (`skills/app-verifier/SKILL.md:3`): P004 (agent-readiness, auto-auto): disambiguation appears only in agent-readiness body, not in either description.
- Deduct -0.5 (`skills/app-verifier/SKILL.md:3`): P019 (deslop-ui, auto-auto): app-verifier description excludes UI auditing/fixing, but deslop-ui does not exclude app-verifier.
- Deduct -0.5 (`skills/app-verifier/SKILL.md:3`): P020 (fit-surface, auto-auto): app-verifier description excludes UI auditing/fixing, but fit-surface does not exclude app-verifier.
- Deduct -3.0 (`skills/app-verifier/SKILL.md:3`): P021 (tune-tests, auto-auto): neither description nor body distinguishes recording repeatable app-verification guides from auditing or tuning test suites.
- Fix: Add explicit sibling exclusions in description (distinguishing app-verifier from agent-readiness, tune-tests, deslop-ui, and fit-surface) and mirror them in those siblings.

### M04_simplicity: 9.5
- Deduct -0.5 (`skills/app-verifier/SKILL.md:65`): The list of runtime traps (port, setup/sign-in pages, in-page tabs, slow first loads) and the no-secrets rule are repeated across SKILL.md and references/record-shape.md.
- Fix: Keep the enumerated trap list in references/record-shape.md only and reference it concisely from step 5.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/app-verifier/SKILL.md:28`): Step 1 jumps directly to step 6 (Maintain) whenever any existing launch/feature doc exists, but step 6 assumes entries already carry recorded commits and source paths.
- Fix: Clarify in step 1 or step 6 how to upgrade an informal existing README/recipe that lacks source paths or recorded commits (linking the native-recipe refresh rule).

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/app-verifier/SKILL.md:89`): The final finish line requires proof by step 5 or re-run in step 6 without explicitly covering the blocked-launch termination allowed in step 2, and step 7 does not require command/exit receipts for the cold run.
- Fix: State the blocked-launch finish condition alongside the cold-run proof in the closing line and include command/exit receipts in step 7.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/app-verifier/SKILL.md:35`): No explicit refusal or stop path when the target repository is not a launchable app (for example a pure library) or when shell execution itself is unavailable.
- Fix: Add a brief stop rule in step 1/step 2 for non-app repositories and unavailable shell execution.

### M13_consistency_composition: 9.0
- Deduct -1.0 (`skills/app-verifier/SKILL.md:85`): One-sided handoff: step 7 tells the user that fit-surface, web-app-design, and deslop-ui consume this record, but none of those three skills name app-verifier or its record contract.
- Fix: Either define matching intake notes referencing app-verifier in fit-surface, web-app-design, and deslop-ui, or phrase step 7 as a general project-harness benefit without implying a wired two-sided handoff.

### M16_behavioral_evidence: 1.0
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has no observable should-trigger or should-not-trigger invocation trace at the current revision.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no bundled script/fixture test suite recorded at the current revision.
- Fix: Run and record 5+ positive / 5+ near-miss negative native trigger traces and an independently judged paired with-vs-without-skill behavioral eval in docs/verification.md.
