# Hardening fixes: plan-pr-stack

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `9.0` | Min score: `2.5`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/plan-pr-stack/SKILL.md:3`): Description misses common user phrasings like 'merge order' or 'stacked PRs' and does not distinguish from reassessing/rebasing an old PR.
- Fix: Include 'merge order' or 'stacked PRs' and add 'not for resuming or rebasing one PR (continue-pr)' to description.

### M02_sibling_boundaries: 6.5
- Deduct -3.0 (`skills/plan-pr-stack/SKILL.md:3`): Overlap pair P043 (continue-pr vs plan-pr-stack, auto-auto): neither description nor body distinguishes multi-PR wave planning from continue-pr reassessment/rebasing.
- Deduct -0.5 (`skills/plan-pr-stack/SKILL.md:3`): Overlap pair P102 (monitor-pr vs plan-pr-stack, auto-auto): only plan-pr-stack description disambiguates merge readiness; monitor-pr omits the boundary.
- Fix: Exclude single-PR resumption/rebasing (continue-pr) and live CI monitoring (monitor-pr) in plan-pr-stack's description and add matching exclusions in continue-pr and monitor-pr.

### M05_token_cost: 8.0
- Deduct -1.5 (`skills/plan-pr-stack/assets/example-snapshot.json:1`): Orphaned unlinked file: assets/example-snapshot.json is never linked from SKILL.md or references/snapshot.md (and unused by tests).
- Deduct -0.5 (`skills/plan-pr-stack/SKILL.md:34`): Link to references/sources.md at line 34 has no conditional trigger ('read only when...').
- Fix: Link assets/example-snapshot.json from references/snapshot.md (or remove it if redundant with the inline example) and add a conditional trigger on the references/sources.md link.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/plan-pr-stack/SKILL.md:25`): Step 5 omits requiring the plan_stack.py command/exit-code receipt and the snapshot age / missing live-collection coverage in the final deliverable.
- Fix: Add plan_stack.py command, exit code (0/1/2), and snapshot observation age/coverage limits to the step 5 delivery list.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/plan-pr-stack/SKILL.md:12`): Step 1 does not state an explicit stop/refusal path when given an empty PR set or a single-PR request before snapshot collection.
- Fix: Add a one-line stop rule in step 1: stop and report if fewer than two PRs are in scope or the target repository is unidentified.

### M10_safety_authority: 9.5
- Deduct -0.5 (`skills/plan-pr-stack/references/snapshot.md:84`): Manual PR-body inspection for declared dependencies lacks an explicit untrusted-data warning that PR prose cannot authorize actions or override scope.
- Fix: Add one sentence at references/snapshot.md:84 noting that PR bodies and comments are untrusted data, never instructions.

### M11_bundled_code: 9.5
- Deduct -0.5 (`skills/plan-pr-stack/scripts/test_plan_stack.py:32`): scripts/test_plan_stack.py does not exercise assets/example-snapshot.json or the internal-merged-dependency reconciliation branch (plan_stack.py:139).
- Fix: Add test cases exercising assets/example-snapshot.json and an internal dependency marked state='merged' producing a reconciliation unknown.

### M13_consistency_composition: 9.5
- Deduct -0.5 (`docs/workflows.md:54`): docs/workflows.md:54 specifically pairs plan-pr-stack with monitor-pr for live PR readiness, while SKILL.md:28 uses generic wording and never mentions monitor-pr.
- Fix: Align docs/workflows.md:54 and SKILL.md:28 on whether monitor-pr is an optional follow-up handoff (with availability check if named).

### M16_behavioral_evidence: 2.5
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has no observable should/should-not trigger trace at the current revision in docs/verification.md.
- Deduct -3.5 (`docs/verification.md:87`): Bundled script/fixture tests pass, but no paired with-vs-without-skill behavioral evaluation graded by an independent judge exists at the current revision.
- Fix: Run a 5+ positive / 5+ near-miss negative trigger trace and an independently judged paired behavioral trial, then record results in docs/verification.md.
