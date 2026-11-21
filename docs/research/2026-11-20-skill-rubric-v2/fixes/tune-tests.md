# Hardening fixes: tune-tests

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.375` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 8.5
- Deduct -1.5 (`skills/tune-tests/SKILL.md:3`): Missing 'when NOT to use' boundary on automatic skill: description does not exclude setting up app verification (app-verifier), deleting dead production code (delete-first), or tracing verification escapes (retro-verification).
- Fix: Tighten mode descriptions to free chars and add explicit negative boundaries for app-verifier, delete-first, and retro-verification within 360 chars.

### M02_sibling_boundaries: 2.0
- Deduct -3.0 (`skills/tune-tests/SKILL.md:3`): Overlap pair P021 (auto-auto with app-verifier): neither description nor body distinguishes test-suite auditing/tuning from recording agent app-verification procedures.
- Deduct -3.0 (`skills/tune-tests/SKILL.md:3`): Overlap pair P051 (auto-auto with delete-first): neither description nor body distinguishes pruning tests from removing dead production code and overbuilt layers.
- Deduct -2.0 (`skills/tune-tests/SKILL.md:3`): Overlap pair P123 (auto-auto with retro-verification): boundary appears only in retro-verification body; neither description excludes the other.
- Fix: Add explicit exclusions in tune-tests' description for app-verifier, delete-first, and retro-verification, and mirror them in those siblings.

### M04_simplicity: 9.0
- Deduct -1.0 (`skills/tune-tests/SKILL.md:101`): Dead-code test cleanup exception is repeated nearly verbatim in SKILL.md lines 28-31 and lines 101-105, and interleaved timing/noise rules are repeated across SKILL.md:86-89, references/ledger.md:85-90, and references/performance-evidence.md:3-17.
- Fix: Keep the dead-code cleanup exception in Step 5 only (with a brief pointer from Step 1) and keep all timing-protocol rules in references/performance-evidence.md.

### M06_structure_packaging: 8.0
- Deduct -1.0 (`skills/tune-tests/SKILL.md:5`): Inspector harness-extension warning for non-required Claude Code frontmatter field 'arguments'.
- Deduct -1.0 (`skills/tune-tests/agents/openai.yaml:1`): Inspector warning codex-policy-missing: agents/openai.yaml lacks an explicit policy.allow_implicit_invocation value.
- Fix: Remove frontmatter 'arguments:' (document mode/scope defaults in Step 1) and add 'policy:\n  allow_implicit_invocation: true' to agents/openai.yaml.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/tune-tests/SKILL.md:5`): Scope argument default is declared only in Claude-specific frontmatter 'arguments:' rather than inside Step 1 of the body.
- Fix: State the default scope rule explicitly in Step 1 alongside mode selection.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/tune-tests/SKILL.md:127`): Finish section omits explicit command/exit-code receipts for post-edit runs and collapses unavailable vs unrun checks into 'checks that were not run'.
- Fix: Update Finish to require exact commands and exit codes and to report failed, unavailable, and unrun checks separately.

### M09_failure_handling: 9.0
- Deduct -1.0 (`skills/tune-tests/SKILL.md:113`): Missing partial-failure/rollback path for mutating Speed and Prune modes if post-edit test runs fail, lose discovery count, or drop coverage unexpectedly.
- Fix: Specify in Steps 4 and 5 to revert any speedup or prune edit that breaks assertions, drops test discovery counts unintentionally, or regresses coverage, and report the failure.

### M10_safety_authority: 9.5
- Deduct -0.5 (`skills/tune-tests/SKILL.md:33`): Omits an explicit untrusted-data warning for test files, comments, and runner configurations inspected during audit.
- Fix: Add one line in Step 1 stating that test files, comments, and runner scripts are data, never action authority.

### M12_portability: 9.5
- Deduct -0.5 (`skills/tune-tests/SKILL.md:5`): Frontmatter declares Claude Code-specific 'arguments' metadata rather than portable Agent Skills metadata.
- Fix: Remove the Claude-specific 'arguments' frontmatter field.

### M13_consistency_composition: 8.5
- Deduct -1.0 (`skills/tune-tests/SKILL.md:19`): One-sided handoff: retro-verification/SKILL.md:131 hands missing-test recommendations to tune-tests, but tune-tests neither mentions retro-verification nor defines a handoff intake contract.
- Deduct -0.5 (`docs/workflows.md:41`): Minor drift with docs/workflows.md:41, which sends 'a missing test' from retro-verification to tune-tests even though tune-tests only defines audit, speed, and prune modes.
- Fix: Align retro-verification and docs/workflows.md:41 with tune-tests's actual scope (or add an explicit handoff intake rule in tune-tests for test additions/repairs).

### M16_behavioral_evidence: 1.0
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill with no observable should-trigger or near-miss should-not-trigger invocation trace recorded at current revision.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no behavior-proving bundled script/fixture test suite exist at current revision.
- Fix: Run fresh-session trigger traces and an independently judged paired with-vs-without-skill test-audit/speedup trial, then record results in docs/verification.md.
