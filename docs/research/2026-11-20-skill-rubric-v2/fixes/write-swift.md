# Hardening fixes: write-swift

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `9.062` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/write-swift/SKILL.md:3`): Negative boundary in description is soft ('use platform design guidance for visual interface work') and does not clearly exclude read-only state-machine audits or language migrations.
- Fix: Sharpen the negative boundary in description to exclude read-only state-machine audits (state-machine-audit) and visual interface design.

### M02_sibling_boundaries: 7.0
- Deduct -3.0 (`skills/write-swift/SKILL.md:3`): P135 auto-auto overlap with state-machine-audit on cancellation and concurrent state transitions has no tie-breaker in either description or body.
- Fix: Add a mutual description tie-breaker: write-swift excludes read-only implicit state-machine audits (state-machine-audit) and state-machine-audit routes Swift concurrency implementation to write-swift.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/write-swift/SKILL.md:64`): Report line omits requiring command exit-code receipts and explicit separation of failed, unavailable, and unrun checks.
- Fix: Require reporting exact build/test commands, exit codes, and separate passed, failed, unavailable, and unrun dimensions.

### M09_failure_handling: 8.5
- Deduct -1.0 (`skills/write-swift/SKILL.md:53`): Missing partial-failure or rollback guidance when a Swift edit fails compilation, isolation checking, or existing tests.
- Deduct -0.5 (`skills/write-swift/SKILL.md:20`): Does not state a fallback or stop rule when swift is missing, swift --version fails, or the target manifest/project is malformed.
- Fix: Specify stopping/reverting or isolating broken changes on build/test failure, and state the source-only fallback when swift is absent or manifest reads fail.

### M10_safety_authority: 9.5
- Deduct -0.5 (`skills/write-swift/SKILL.md:24`): Does not explicitly state preserving unrelated dirty edits or that editing Swift code does not authorize commits, pushes, or toolchain/package installs.
- Fix: Add a brief authority line preserving unrelated changes and noting no authorization for commits, pushes, or toolchain/dependency installs.

### M16_behavioral_evidence: 1.0
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has no observable should-trigger or near-miss should-not-trigger trace at the current revision.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no behavior-proving bundled script or fixture test suite exist.
- Fix: Run fresh-session trigger traces and a paired with-vs-without-skill Swift concurrency/isolation evaluation graded by a separate judge, and record in docs/verification.md.
