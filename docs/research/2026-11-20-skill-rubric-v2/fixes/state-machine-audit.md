# Hardening fixes: state-machine-audit

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.5` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 8.5
- Deduct -1.5 (`skills/state-machine-audit/SKILL.md:3`): Automatic skill description omits a 'when NOT to use' boundary despite 82 characters of unused budget.
- Fix: Add a concise negative boundary in description distinguishing state-machine audits from general source reviews (review-source), AI-diff audits (audit-ai-code), and Swift implementation (write-swift).

### M02_sibling_boundaries: 1.0
- Deduct -3.0 (`skills/state-machine-audit/SKILL.md:3`): P029 (audit-ai-code, auto-auto): neither description nor body distinguishes state-machine audits from audit-ai-code's mirrored-state/locking/race checks.
- Deduct -3.0 (`skills/state-machine-audit/SKILL.md:3`): P134 (review-source, auto-auto): neither description nor body distinguishes state-machine/lifecycle transition audits from general source reviews.
- Deduct -3.0 (`skills/state-machine-audit/SKILL.md:3`): P135 (write-swift, auto-auto): neither description nor body distinguishes auditing implicit concurrent state from implementing Swift actor-isolation/cancellation changes.
- Fix: Add explicit sibling boundaries in state-machine-audit description and reciprocally in audit-ai-code, review-source, and write-swift.

### M06_structure_packaging: 9.0
- Deduct -1.0 (`skills/state-machine-audit/SKILL.md:1`): Frontmatter omits 'compatibility' even though the procedure relies on running target code/tests, optional model checkers, and scratch-space checks.
- Fix: Add a compatibility field stating source-read requirements, optional test/model-checker execution, and the source-only audit fallback when execution is unavailable.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/state-machine-audit/SKILL.md:50`): Closing handoff omits command/exit receipts for executed code/checker runs and lacks a single explicit completion line.
- Fix: Require command/exit receipts for executed checks and state a single checkable completion sentence in the closing section.

### M09_failure_handling: 8.5
- Deduct -1.0 (`skills/state-machine-audit/SKILL.md:35`): Temporary guard-breaking check ('break the specific guard in scratch space... rerun on the restored source') lacks explicit isolation/rollback steps if execution fails mid-check or the working tree is dirty.
- Deduct -0.5 (`skills/state-machine-audit/SKILL.md:10`): No explicit refusal/stop path for stateless or out-of-scope targets where no implicit state machine exists.
- Fix: Specify running guard-mutation checks only in an isolated scratch copy/worktree (never mutating a dirty working tree in place) with guaranteed cleanup, and add a clean stop path for stateless targets.

### M10_safety_authority: 9.0
- Deduct -1.0 (`skills/state-machine-audit/SKILL.md:35`): Runs real project code/checkers and temporarily breaks a guard without explicitly stating that code execution and temporary edits require authorized scope and must preserve pre-existing dirty files.
- Fix: State explicitly that running project code, model checkers, or scratch-space guard mutations stays within authorized execution scope and never touches dirty user files.

### M15_freshness_provenance: 9.5
- Deduct -0.5 (`skills/state-machine-audit/SKILL.md:60`): Sources section records URLs, commit pin, license, date, and recheck trigger, but does not explicitly state the local departures from Cursor's Pstack workflow.
- Fix: Add one sentence in Sources naming the local departures from Pstack (for example, tool-agnostic lightweight checks instead of requiring a specific formal-verification toolchain).

### M16_behavioral_evidence: 1.0
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has no observable should-trigger or should-not-trigger invocation trace at the current revision.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no bundled script/fixture test suite recorded at the current revision.
- Fix: Run and record native trigger traces and an independently judged paired with-vs-without-skill eval on an async stale-callback/cancellation bug fixture in docs/verification.md.
