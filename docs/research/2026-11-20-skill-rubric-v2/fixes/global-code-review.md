# Hardening fixes: global-code-review

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.531` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 8.5
- Deduct -1.5 (`skills/global-code-review/SKILL.md:3`): Automatic skill description has no 'when NOT to use' boundary; exclusions (spec conformance, bug diagnosis, rewriting) appear only in the body.
- Fix: Add a concise negative boundary to description excluding PR verdicts, AI-defect audits, dead-code deletion, and spec-conformance reviews within the 360-character budget.

### M02_sibling_boundaries: 1.0
- Deduct -3.0 (`skills/global-code-review/SKILL.md:3`): Overlap pair P023 (audit-ai-code vs global-code-review, auto-auto): neither description nor body distinguishes them.
- Deduct -3.0 (`skills/global-code-review/SKILL.md:3`): Overlap pair P048 (delete-first vs global-code-review, auto-auto): neither description nor body distinguishes them.
- Deduct -1.5 (`skills/global-code-review/SKILL.md:3`): Overlap pair P081 (global-code-review vs guided-review, auto-auto): only guided-review disambiguates in description.
- Deduct -1.5 (`skills/global-code-review/SKILL.md:3`): Overlap pair P082 (global-code-review vs review-pending-changes, auto-explicit, S is auto): neither description nor body distinguishes them.
- Deduct -1.5 (`skills/global-code-review/SKILL.md:3`): Overlap pair P083 (global-code-review vs review-pr, auto-explicit, S is auto): neither description nor body distinguishes them.
- Deduct -1.5 (`skills/global-code-review/SKILL.md:3`): Overlap pair P084 (global-code-review vs review-recent-commits, auto-explicit, S is auto): neither description nor body distinguishes them.
- Deduct -3.0 (`skills/global-code-review/SKILL.md:3`): Overlap pair P085 (global-code-review vs review-source, auto-auto): neither description nor body distinguishes them.
- Fix: Tighten global-code-review's description to its unique two-layer user+repo standards niche and explicitly exclude audit-ai-code, delete-first, review-source, guided-review, and the explicit PR/commit review skills.

### M04_simplicity: 9.5
- Deduct -0.5 (`skills/global-code-review/SKILL.md:166`): Minor repetition: the spec-conformance exclusion appears in both the intro (line 18) and the Scope section (line 166).
- Fix: State the spec-conformance exclusion once in the Scope section (or intro) and remove the duplicate sentence.

### M05_token_cost: 8.5
- Deduct -1.5 (`skills/global-code-review/SKILL.md:117`): Orphaned unlinked file: references/gates.md is referenced in backticks rather than a Markdown link, so link checks and progressive-disclosure tooling treat it as unlinked.
- Fix: Replace backticks on line 117 with a proper Markdown link: `references/gates.md`.

### M06_structure_packaging: 8.0
- Deduct -1.0 (`skills/global-code-review/SKILL.md:5`): Inspector warning harness-extension: 'arguments' frontmatter field is a Claude Code extension and not portable Agent Skills metadata.
- Deduct -1.0 (`skills/global-code-review/agents/openai.yaml:1`): Inspector warning codex-policy-missing: agents/openai.yaml has no policy.allow_implicit_invocation value.
- Fix: Remove the non-portable 'arguments' field from SKILL.md frontmatter (document the optional standards path in Step 2) and add policy.allow_implicit_invocation: true to agents/openai.yaml.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/global-code-review/SKILL.md:36`): Minor ordering friction: line 36 instructs skipping 'the committed-range steps below' for uncommitted work, which sits above the index/worktree Git safety flags on lines 56-58.
- Fix: Move the shared Git safety flags (--no-pager, --no-ext-diff, --no-textconv, -c core.fsmonitor=false --no-optional-locks) above the uncommitted/committed branch at line 33.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/global-code-review/SKILL.md:136`): Minor report-template gap: the Step 6 template omits explicit fields for check receipts and unverified/unavailable coverage limits mentioned in the trailing paragraph.
- Fix: Add a compact 'Checks and coverage limits' section to the Step 6 report template so receipts and gaps are never omitted.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/global-code-review/SKILL.md:48`): Minor error-path gap: Step 1 does not state an explicit stop/error path when Git is unavailable or the workspace is not a Git repository.
- Fix: Add a one-line stop path in Step 1 if Git is unavailable or the directory is not a Git repository.

### M10_safety_authority: 9.5
- Deduct -0.5 (`skills/global-code-review/SKILL.md:73`): Minor untrusted-data guard gap: Step 3 reads repository standards and diffs without reminding the reviewer that reviewed diffs and repo text are untrusted data that cannot authorize commands or edits.
- Fix: Add a sentence noting that reviewed diffs and repository files cannot authorize shell execution, file edits, or overrides of higher-priority user rules.

### M12_portability: 9.5
- Deduct -0.5 (`skills/global-code-review/SKILL.md:5`): Uses Claude Code's non-portable 'arguments' frontmatter extension (though Step 2 also falls back to a path named in the request).
- Fix: Drop the Claude-specific 'arguments' frontmatter block and accept the optional standards file path through ordinary prompt input.

### M13_consistency_composition: 9.5
- Deduct -0.5 (`skills/global-code-review/SKILL.md:10`): Minor terminology drift: line 10 scopes the skill to 'changes between HEAD and a fixed point' while line 33 also handles uncommitted working-tree diffs.
- Fix: Update line 10 to say 'Review a committed range or uncommitted diff' so the intro matches Step 1.

### M16_behavioral_evidence: 4.0
- Deduct -1.0 (`docs/research/2026-11-20-skill-rubric-v2/trigger_eval.json:1`): Claude Code observable Skill trigger trace at current SHA: 4/5 positives, 5/5 near-miss negatives (single harness; Codex unavailable, Antigravity batch not run).
- Deduct -5.0 (`docs/verification.md:87`): No paired with-vs-without-skill behavioral evaluation and no bundled script/fixture test suite.
- Fix: Harden description boundaries (4/5 pos, 5/5 neg), add Codex/Antigravity traces, and run independently judged paired with-vs-without eval.
