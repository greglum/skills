# Fixes for app-verifier

Mean 9.22, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 6.5: Extend the 'Not for' clause: 'Not for auditing or fixing UI (deslop-ui, fit-surface, web-app-design) or general docs drift (docs-sync).' Add a line to docs-sync saying a launch/verification record is re-proven with app-verifier, and have agent-readiness's description name app-verifier for the run-and-check record.
- **token_economy** 8.5: Move the provenance and recheck notes to a short dated 'Sources' footer or a maintainer note outside the execution reference, keeping only the one-line recheck trigger; cut the accessibility paragraph to one sentence or drop it.
- **procedural_clarity** 9: In step 6, add: 'For each new feature or missing field, run steps 3 and 4 for it and write it per step 5's record shape; finish with step 5's cold run when any entry was added.'
- **portability** 9: Add agents/openai.yaml with policy.allow_implicit_invocation: true, and phrase step 7 as 'When fit-surface, web-app-design or deslop-ui are installed, tell the user they read this harness...'.
- **evaluation_readiness** 6.5: Add an evals file with 3 to 5 cases (new record on a small fixture app with a sign-in page, maintenance run after a route change, a regression that must be reported not recorded, a docs-sync-style request that should not trigger), each with graded assertions drawn from the Done conditions.
- **writing_clarity** 9: Rewrite record-shape.md:79-81 as a short list of fields to add to the existing record, and SKILL.md:37 as 'steps a pre-script runs that calling the command directly would skip'.
