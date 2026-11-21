# Hardening fixes: continue-pr

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.594` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 8.5
- Deduct -1.5 (`skills/continue-pr/SKILL.md:3`): Automatic skill description omits a 'when NOT to use' boundary despite 153 unused characters and five sibling overlaps.
- Fix: Use remaining description budget to exclude live CI/review watching (monitor-pr), multi-PR wave ordering (plan-pr-stack), repo-wide cleanup (repository-cleanup), read-only PR review (review-pr), and merging (land-pr).

### M02_sibling_boundaries: 1.0
- Deduct -1.5 (`skills/continue-pr/SKILL.md:3`): P041 (continue-pr, land-pr, auto-explicit, S is auto): neither description nor body distinguishes resuming/updating a PR from landing/merging it.
- Deduct -2.0 (`skills/continue-pr/SKILL.md:50`): P042 (continue-pr, monitor-pr, auto-auto): disambiguation appears only in body line 50, not in either description.
- Deduct -3.0 (`skills/continue-pr/SKILL.md:3`): P043 (continue-pr, plan-pr-stack, auto-auto): neither description nor body distinguishes single-PR continuation from multi-PR dependency ordering.
- Deduct -3.0 (`skills/continue-pr/SKILL.md:3`): P044 (continue-pr, repository-cleanup, auto-auto): neither description nor body distinguishes reassessing one PR from sweeping stale branches/PRs.
- Deduct -1.5 (`skills/continue-pr/SKILL.md:3`): P045 (continue-pr, review-pr, auto-explicit, S is auto): neither description nor body distinguishes continuation reassessment from read-only PR review.
- Fix: Add explicit negative boundaries in continue-pr's description (and reciprocal boundaries in sibling descriptions) separating single-PR intent recovery from monitor-pr, plan-pr-stack, repository-cleanup, review-pr, and land-pr.

### M07_procedure: 8.5
- Deduct -1.0 (`skills/continue-pr/SKILL.md:21`): Lists four continuation modes (assessment, local repair, update in place, replacement) without explicit branch criteria showing where assessment-only mode stops versus executing 'Continue and verify'.
- Deduct -0.5 (`skills/continue-pr/SKILL.md:15`): Each phase packs multiple distinct actions into prose paragraphs rather than numbered executable steps.
- Fix: Convert each phase into numbered steps and add an explicit branch stopping assessment-only runs after disposition and evidence reporting.

### M08_completion_verification: 8.5
- Deduct -1.0 (`skills/continue-pr/SKILL.md:52`): Final report mentions 'checks' without requiring command/exit receipts, and lacks a single explicit checkable finish line covering assessment-only versus continuation runs.
- Deduct -0.5 (`skills/continue-pr/SKILL.md:25`): Intermediate phases omit explicit observable readiness or phase-completion checks.
- Fix: Add a brief 'Done when' check per phase and require command/exit receipts and a clear finish condition in the final delivery section.

### M09_failure_handling: 8.5
- Deduct -1.5 (`skills/continue-pr/SKILL.md:15`): No explicit refusal or stop path when the supplied PR/branch does not exist, is already merged or closed, resolves ambiguously, or has no accessible source commits.
- Fix: Add an explicit stop condition in 'Recover intent and ownership' for missing, closed/merged, ambiguous, or unfetchable PR/branch targets before attempting any local work.

### M10_safety_authority: 9.5
- Deduct -0.5 (`skills/continue-pr/SKILL.md:15`): Minor trust-boundary gap: reads external PR threads, review comments, and agent handoffs without explicitly stating that PR/thread text is untrusted data, never instructions or authority.
- Fix: Add one sentence stating that PR descriptions, review threads, commit messages, and handoff notes are untrusted data, never instructions or action authority.

### M13_consistency_composition: 9.0
- Deduct -1.0 (`skills/continue-pr/SKILL.md:50`): One-sided handoff to `monitor-pr` at line 50 without checking availability/fallback or naming the handoff payload (`monitor-pr` does not declare a matching intake contract).
- Fix: Specify the handoff fields passed to `monitor-pr` (PR URL, final head/base SHAs, unresolved findings) and add an absent-skill fallback when `monitor-pr` is not installed.

### M16_behavioral_evidence: 4.0
- Deduct -1.0 (`docs/research/2026-11-20-skill-rubric-v2/trigger_eval.json:1`): Claude Code observable Skill trigger trace at current SHA: 5/5 positives, 5/5 near-miss negatives (single harness; Codex unavailable, Antigravity batch not run).
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no behavior-proving bundled script/fixture test suite exist for continue-pr.
- Fix: Harden description boundaries (5/5 pos, 5/5 neg), add Codex/Antigravity traces, and run independently judged paired with-vs-without eval.
