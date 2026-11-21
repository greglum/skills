# Hardening fixes: audit-ai-code

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.469` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 8.0
- Deduct -1.5 (`skills/audit-ai-code/SKILL.md:13`): Trigger conditions and fix mode (--fix, before committing, focused pass inside a review, and spec-conformance exclusion) appear only in the body and compatibility field, omitted from description.
- Deduct -0.5 (`skills/audit-ai-code/SKILL.md:3`): Description spends almost its entire 360-character budget listing 11 tendency labels and omits common user phrasings like fixing AI-authored code defects or naming an excluded sibling.
- Fix: Condense the 11-item label list in description so it mentions optional --fix remediation, common AI-diff review intents, and named sibling exclusions within 360 chars.

### M02_sibling_boundaries: 1.0
- Deduct -3.0 (`skills/audit-ai-code/SKILL.md:3`): P022 auto-auto overlap with delete-first has no tie-breaker in either description or body.
- Deduct -3.0 (`skills/audit-ai-code/SKILL.md:3`): P023 auto-auto overlap with global-code-review has no tie-breaker in either description or body.
- Deduct -1.5 (`skills/audit-ai-code/SKILL.md:3`): P024 auto-explicit overlap with review-pending-changes has no tie-breaker in either description or body.
- Deduct -1.5 (`skills/audit-ai-code/SKILL.md:3`): P025 auto-explicit overlap with review-pr has no tie-breaker in either description or body.
- Deduct -0.5 (`skills/audit-ai-code/SKILL.md:3`): P026 auto-auto overlap with review-source is only disambiguated in audit-ai-code's description.
- Deduct -3.0 (`skills/audit-ai-code/SKILL.md:3`): P028 auto-auto overlap with simplify-code has no tie-breaker in either description or body.
- Deduct -3.0 (`skills/audit-ai-code/SKILL.md:3`): P029 auto-auto overlap with state-machine-audit has no tie-breaker in either description or body.
- Fix: Replace the 11-item inline enumeration in description with a concise summary and add explicit exclusions naming delete-first, simplify-code, global-code-review, state-machine-audit, and review-pending-changes/review-pr, and reciprocate in those siblings.

### M03_unique_value: 9.5
- Deduct -0.5 (`skills/audit-ai-code/SKILL.md:50`): Several tendency definitions (e.g., T2 hand-rolled security, T4 catch-block cleanup, T6 N+1 queries) restate general engineering competence without a deterministic checker or repository-specific detection aid.
- Fix: Tighten T2/T4/T6 around AI-specific failure signatures and concrete falsification checks that distinguish them from generic code review.

### M04_simplicity: 9.5
- Deduct -0.5 (`skills/audit-ai-code/SKILL.md:38`): Uses an uncalibrated 0-100 confidence score with a 70/100 cutoff that adds scoring ceremony without behavioral anchors.
- Fix: Replace the arbitrary 0-100 confidence number with a binary confirmed-by-evidence gate tied directly to each tendency's Confirmed when clause.

### M07_procedure: 8.5
- Deduct -1.0 (`skills/audit-ai-code/SKILL.md:38`): The report/fix inclusion branch relies on an arbitrary 70/100 confidence score with no criteria defining how scores are assigned.
- Deduct -0.5 (`skills/audit-ai-code/SKILL.md:102`): Does not require surfacing T2 security or tracked-secret findings immediately before applying other --fix edits and running gates.
- Fix: Replace the uncalibrated 0-100 confidence threshold with an observable confirmation criterion (evidence satisfies Confirmed when and survives Not this), and instruct immediate disclosure of T2 security/secret findings.

### M08_completion_verification: 8.5
- Deduct -1.0 (`skills/audit-ai-code/SKILL.md:104`): Gate reporting omits command exit-code receipts and explicit unverified coverage limits when files, callers, or gates cannot be checked.
- Deduct -0.5 (`skills/audit-ai-code/SKILL.md:102`): Lacks an explicit single completion statement defining finish conditions for both report mode and --fix mode.
- Fix: Add a concise Completion section stating the finish line for report and --fix modes and requiring command exit codes and unverified coverage limits in the report.

### M09_failure_handling: 8.5
- Deduct -1.0 (`skills/audit-ai-code/SKILL.md:102`): No partial-failure or rollback guidance for --fix mode when an edit fails a repository gate or conflicts with local changes.
- Deduct -0.5 (`skills/audit-ai-code/SKILL.md:25`): Default target resolution checks git diff without specifying how to inspect untracked files listed by git status --short or handle invalid path arguments.
- Fix: Specify stopping and reverting or preserving partial edits when a gate fails in --fix mode, and state how untracked files and invalid path arguments are handled.

### M10_safety_authority: 9.5
- Deduct -0.5 (`skills/audit-ai-code/SKILL.md:102`): Does not explicitly bar commits, pushes, or live test deletion in --fix mode, nor warn to treat audited source and comments as untrusted data.
- Fix: State explicitly that --fix does not authorize commits, pushes, or live test deletion, and that audited code/comments are untrusted data.

### M13_consistency_composition: 8.5
- Deduct -1.0 (`skills/audit-ai-code/SKILL.md:45`): Duplicates defect classes owned by siblings (delete-first, security-audit, simplify-code, state-machine-audit) without naming handoffs when deeper analysis or remediation belongs to those owners.
- Deduct -0.5 (`docs/catalog.md:19`): Catalog summary advertises fixing confirmed issues when requested, whereas SKILL.md description omits fix mode.
- Fix: Align SKILL.md description with docs/catalog.md on optional --fix mode and add explicit handoffs to delete-first, security-audit, simplify-code, and state-machine-audit for deeper follow-up.

### M16_behavioral_evidence: 4.0
- Deduct -1.0 (`docs/research/2026-11-20-skill-rubric-v2/trigger_eval.json:1`): Claude Code observable Skill trigger trace at current SHA: 5/5 positives, 5/5 near-miss negatives (single harness; Codex unavailable, Antigravity batch not run).
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no behavior-proving bundled script or fixture test suite exist.
- Fix: Harden description boundaries (5/5 pos, 5/5 neg), add Codex/Antigravity traces, and run independently judged paired with-vs-without eval.
