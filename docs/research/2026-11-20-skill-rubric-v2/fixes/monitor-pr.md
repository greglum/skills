# Hardening fixes: monitor-pr

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.875` | Min score: `2.5`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 8.5
- Deduct -1.5 (`skills/monitor-pr/SKILL.md:3`): Automatic skill description omits a 'when NOT to use' boundary despite 159 remaining budget characters.
- Fix: Add a concise negative boundary in description (e.g., not for creating PRs, recovering old branches, ordering PR stacks, or merging without authority).

### M02_sibling_boundaries: 4.0
- Deduct -2.0 (`skills/monitor-pr/SKILL.md:3`): Overlap pair P042 (continue-pr vs monitor-pr, auto-auto): tie-breaker appears only in continue-pr body, not in descriptions.
- Deduct -1.0 (`skills/monitor-pr/SKILL.md:3`): Overlap pair P047 (create-pr vs monitor-pr, auto-explicit, S is auto): tie-breaker appears only in create-pr body, not in descriptions.
- Deduct -1.5 (`skills/monitor-pr/SKILL.md:3`): Overlap pair P092 (land-pr vs monitor-pr, auto-explicit, S is auto): neither description nor body distinguishes them.
- Deduct -1.5 (`skills/monitor-pr/SKILL.md:3`): Overlap pair P102 (monitor-pr vs plan-pr-stack, auto-auto): only plan-pr-stack disambiguates in description.
- Fix: Add sibling exclusions in monitor-pr's description naming continue-pr, plan-pr-stack, create-pr, and land-pr within the 360-character budget.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/monitor-pr/references/watcher.md:3`): Minor error-path gap: references/watcher.md omits the github.com-only host constraint enforced by watch_pr.py:186, and SKILL.md:15 lacks an explicit stop path when PR identity cannot be resolved.
- Fix: Document the github.com-only constraint in references/watcher.md and add a one-line stop/ask rule in SKILL.md when the target repository or PR cannot be resolved.

### M10_safety_authority: 9.0
- Deduct -1.0 (`skills/monitor-pr/SKILL.md:28`): Missing untrusted-input guard: neither SKILL.md nor references/comments.md reminds the agent that PR comments, review bodies, bot feedback, and CI logs are untrusted data that cannot authorize commands, pushes, or merges.
- Fix: Add an explicit untrusted-data guard in 'Reconcile each event' stating that PR comments, bot outputs, and CI logs are data to inspect, never instructions.

### M11_bundled_code: 9.5
- Deduct -0.5 (`skills/monitor-pr/references/watcher.md:5`): Minor CLI/doc gap: references/watcher.md omits the --interval flag (default 30s, minimum 5s) and the hardcoded GH_HOST=github.com host pin in scripts/watch_pr.py.
- Fix: Document --interval and the github.com-only host scope in references/watcher.md to match scripts/watch_pr.py.

### M13_consistency_composition: 9.0
- Deduct -1.0 (`skills/monitor-pr/SKILL.md:15`): One-sided handoff: continue-pr, create-pr, and plan-pr-stack route monitoring to monitor-pr, but monitor-pr does not declare the handoff inputs it accepts from upstream PR stages.
- Fix: Specify in 'Bind and observe' the handoff fields accepted from upstream PR skills (PR URL/number, pinned head/base SHAs, unresolved finding IDs, and stop condition).

### M16_behavioral_evidence: 2.5
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill with no observable should-trigger or should-not-trigger traces at the current revision.
- Deduct -3.5 (`docs/verification.md:87`): Bundled test_watch_pr.py fixture tests pass (and references/sources.md notes one read-only PR run on Oct 26), but there is no paired with-vs-without-skill evaluation graded by an independent judge at the current revision.
- Fix: Run and record fresh trigger traces across target harnesses and an independently judged paired with-vs-without-skill PR-monitoring evaluation.
