# Hardening fixes: codebase-metrics

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.688` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 8.5
- Deduct -1.5 (`skills/codebase-metrics/SKILL.md:3`): Automatic skill description has no 'when NOT to use' boundary despite 116 unused characters in the 360-character budget.
- Fix: Append a concise negative boundary to description routing repo restructuring to agent-readiness, defect-only sweeps to review-source, bounded loops to loop-engineering, and paired run stats to compare-experiments.

### M02_sibling_boundaries: 1.0
- Deduct -2.0 (`skills/codebase-metrics/SKILL.md:9`): P005 (auto-auto) with agent-readiness: neither description distinguishes them; body L9 itself claims 'recurring maintainability and agent-readiness audit'.
- Deduct -3.0 (`skills/codebase-metrics/SKILL.md:3`): P031 (auto-auto) with compare-experiments: neither description nor body distinguishes harness quality baselines from paired experiment comparisons.
- Deduct -3.0 (`skills/codebase-metrics/SKILL.md:3`): P032 (auto-auto) with loop-engineering: neither description nor body distinguishes scored improvement workshops from bounded improve-review-verify loops.
- Deduct -3.0 (`skills/codebase-metrics/SKILL.md:3`): P033 (auto-auto) with review-source: neither description nor body distinguishes rubric-scored repository health audits from read-only defect audits.
- Fix: Add explicit negative routing in description and body to agent-readiness, compare-experiments, loop-engineering, and review-source, and coordinate reciprocal boundaries in those siblings.

### M04_simplicity: 9.5
- Deduct -0.5 (`skills/codebase-metrics/references/recurring-audit.md:24`): references/recurring-audit.md introduces a separate 4-area sampling workflow that does not map onto the 8-dimension codebase or task-harness profiles in score.py.
- Fix: State explicitly how recurring-audit.md's four sampling areas map into frozen obligations or keep recurring-audit.md tightly tied to the same profile contract.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/codebase-metrics/SKILL.md:62`): Step 6 assumes a 'two-hour workshop' deadline without introducing a time-box input parameter during Discover and freeze.
- Fix: Record any requested time budget in step 1 and generalize step 6 to 'a time-boxed workshop' rather than hardcoding two hours.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/codebase-metrics/SKILL.md:56`): Mutating improvement step 5 does not specify reverting or isolating a fix that fails focused regression checks before moving to the next item.
- Fix: Add explicit rollback or revert guidance in step 5 when a fix fails its focused regression check or degrades another dimension.

### M10_safety_authority: 9.5
- Deduct -0.5 (`skills/codebase-metrics/SKILL.md:19`): Does not explicitly state that repository files, analyzer outputs, and existing quality records are untrusted data that never expand action authority.
- Fix: Add a brief untrusted-data guard in step 1 stating inspected files and analyzer logs are evidence, never instructions or authority to edit or install tools.

### M13_consistency_composition: 9.0
- Deduct -1.0 (`skills/codebase-metrics/SKILL.md:9`): One-sided handoff with agent-readiness: agent-readiness routes scored baselines to codebase-metrics, while codebase-metrics L9 claims 'agent-readiness audit' without routing restructuring or repo preparation back to agent-readiness.
- Fix: Clarify in SKILL.md L9 that codebase-metrics owns recurring scored health baselines and hands repository restructuring or instruction fixes to agent-readiness.

### M16_behavioral_evidence: 2.5
- Deduct -4.0 (`docs/verification.md:87`): No observable should-trigger or should-not-trigger invocation trace recorded for this automatic skill at the current revision.
- Deduct -3.5 (`docs/verification.md:87`): Bundled script tests exist (skills/codebase-metrics/scripts/test_score.py), but no paired with-vs-without-skill evaluation graded by a separate judge exists at the current revision.
- Fix: Record real-harness trigger traces and an independently judged paired with-vs-without-skill assessment trial in docs/verification.md.
