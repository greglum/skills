# Hardening fixes: simplify-code

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.781` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/simplify-code/SKILL.md:3`): Description excludes prose (`deslop`) but omits close code-cleanup siblings (`delete-first` and `audit-ai-code`) despite 58 remaining characters.
- Fix: Add concise sibling boundaries within 360 chars: use `delete-first` for dead-code deletion sweeps and `audit-ai-code` for auditing AI-authoring defects in changed diffs.

### M02_sibling_boundaries: 3.5
- Deduct -3.0 (`skills/simplify-code/SKILL.md:3`): P028 (audit-ai-code, simplify-code, auto-auto): neither description nor body distinguishes simplifying code from audit-ai-code's cleanup/fix mode on changed files.
- Deduct -1.5 (`skills/simplify-code/SKILL.md:3`): P050 (delete-first, simplify-code, auto-auto): only delete-first disambiguates in description; simplify-code omits delete-first.
- Deduct -2.0 (`skills/simplify-code/SKILL.md:13`): Mixes an automatic code-simplification mode and an explicit-only comment-only audit/cleanup mode (also listed in Explicit workflows at docs/workflows.md:68) inside one automatic skill, violating authoring.md:89.
- Fix: Add mutual exclusions in descriptions with `audit-ai-code` and `delete-first`, and either split the explicit-only comment-only mode into its own explicit-only skill or remove the explicit-only mode split inside an automatic skill.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/simplify-code/SKILL.md:20`): Minor input/clarity friction: `--only`, `--exclude`, `--shallow`, and `--dry-run` are named at lines 20-21 without defining their exact semantics (e.g., `--only` glob vs path), and the 'forced failure' clause at line 38 is unexplained in a preservation workflow.
- Fix: Briefly define the four scope flags in step 1 and remove or clarify the forced-failure clause in step 4.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/simplify-code/SKILL.md:48`): Minor reporting gap: SKILL.md line 48 reports 'passed, failed, and unrun checks', omitting `unavailable` as a separate status (which references/comments.md:65 includes).
- Fix: Update SKILL.md line 48 to separate passed, failed, unavailable, and unrun checks with command receipts.

### M09_failure_handling: 8.5
- Deduct -1.0 (`skills/simplify-code/SKILL.md:40`): Missing partial-failure or rollback guidance when a simplification edit fails behavior-preservation checks or repository gates.
- Deduct -0.5 (`skills/simplify-code/SKILL.md:19`): Step 1 lacks an explicit stop/refusal rule for nonexistent paths or targets that resolve to zero eligible files after filtering.
- Fix: Specify reverting or isolating failing edits when Step 4 checks fail, and explicitly report and stop on missing or empty resolved scopes.

### M10_safety_authority: 9.5
- Deduct -0.5 (`skills/simplify-code/SKILL.md:42`): Does not explicitly state that edits do not authorize commits/pushes, nor warn against side effects when running a throwaway comparison script against target code.
- Fix: State that simplification does not authorize commits or pushes and that throwaway comparison scripts must only run pure/authorized code paths without side effects.

### M13_consistency_composition: 9.5
- Deduct -0.5 (`skills/simplify-code/SKILL.md:48`): Minor internal drift between SKILL.md (three check buckets at line 48; no missing-target rule) and references/comments.md (four check buckets at line 65; default-branch diff fallback at line 12).
- Fix: Align the four check-status buckets (`passed, failed, unavailable, unrun`) and missing-target handling between SKILL.md and references/comments.md.

### M16_behavioral_evidence: 1.0
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has no observable should-trigger or should-not-trigger trace at the current revision.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no behavior-proving bundled script/fixture test suite exist for simplify-code.
- Fix: Run a 5+ positive / 5+ near-miss negative trigger suite (testing overlap with delete-first, audit-ai-code, and deslop) and a paired behavioral eval (directory coverage, preservation proof without tests, and explicit comment-only audit) graded by an independent judge.
