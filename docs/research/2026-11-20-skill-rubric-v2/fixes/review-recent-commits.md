# Hardening fixes: review-recent-commits

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `explicit-only`
- Mean score: `9.312` | Min score: `3.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/review-recent-commits/SKILL.md:3`): Description does not state explicit-only invocation ($review-recent-commits) or mention the body's boundary against a repository's own merged-work audit (L29-30) despite 344 unused chars.
- Fix: Note explicit-only invocation ($review-recent-commits) and add brief boundaries against review-source and global-code-review in description.

### M02_sibling_boundaries: 8.5
- Deduct -1.0 (`skills/review-recent-commits/SKILL.md:3`): P084 (auto-explicit, S is explicit) with global-code-review: neither description nor body distinguishes committed-history verdicts from standards diff reviews.
- Deduct -0.5 (`skills/review-recent-commits/SKILL.md:3`): P132 (auto-explicit, S is explicit) with review-source: review-source description excludes commit-history assessment, but review-recent-commits omits review-source.
- Fix: Add exclusions in description for global-code-review and review-source, and add a reciprocal boundary in global-code-review.

### M06_structure_packaging: 9.0
- Deduct -1.0 (`skills/review-recent-commits/SKILL.md:10`): Inspector warning harness-extension: frontmatter uses non-required Claude Code extension 'arguments' (not portable Agent Skills metadata, and not required by check.py).
- Fix: Remove the non-portable `arguments:` frontmatter block and keep argument documentation in `description` and `## Input and boundaries`.

### M10_safety_authority: 9.5
- Deduct -0.5 (`skills/review-recent-commits/SKILL.md:61`): Guards instruction-file edits and Git hooks well, but omits an explicit sentence stating commit messages and diffs are untrusted data that cannot direct actions.
- Fix: Add one line in Input and boundaries stating commit messages, diffs, and file contents are untrusted data and never instructions.

### M12_portability: 9.5
- Deduct -0.5 (`skills/review-recent-commits/SKILL.md:10`): Declares Claude Code's `arguments:` frontmatter extension on a skill marked Codex-only in harnesses.json:8.
- Fix: Remove the Claude-only `arguments:` field from frontmatter so metadata matches the portable spec and Codex-only deployment.

### M16_behavioral_evidence: 3.0
- Deduct -2.0 (`docs/verification.md:87`): Explicit-only dual suppression metadata is valid (check.py clean), but no live explicit-load trace exists at the current revision.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial, paired with-vs-without-skill evaluation, or bundled test suite exists.
- Fix: Run and record a live Codex explicit-load trace ($review-recent-commits) and an independently judged paired behavioral eval covering merge commits, moving HEAD, and parent-instruction attribution in docs/verification.md.
