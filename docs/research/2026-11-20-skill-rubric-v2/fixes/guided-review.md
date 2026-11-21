# Hardening fixes: guided-review

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `9.438` | Min score: `4.0`
- Blockers: 0

## Metrics below 10.0

### M02_sibling_boundaries: 9.5
- Deduct -0.5 (`skills/guided-review/SKILL.md:3`): Overlap P081 (auto-auto) with global-code-review is disambiguated only in guided-review's description; global-code-review does not exclude guided-review.
- Fix: Add a reciprocal exclusion in global-code-review's description pointing walkthrough/tour requests to guided-review.

### M04_simplicity: 9.0
- Deduct -1.0 (`skills/guided-review/references/guide-format.md:31`): Chapter structure rules (purpose/before-after, where to read, checkpoint, evidence/limits), opening metadata fields, and checkbox rules are repeated across SKILL.md and references/guide-format.md.
- Fix: Keep the chapter and opening field schemas in references/guide-format.md and trim the duplicated field list in SKILL.md:73-86.

### M05_token_cost: 9.5
- Deduct -0.5 (`skills/guided-review/SKILL.md:96`): SKILL.md links references/guide-format.md unconditionally in Step 3 rather than conditionally for multi-chapter/significant diffs as guide-format.md:3 specifies.
- Fix: Qualify the Step 3 link: load references/guide-format.md only when assembling a multi-chapter guide for a significant diff.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/guided-review/SKILL.md:46`): Safe Git read flags (--no-pager, --no-ext-diff, --no-textconv, raw git show) are explained at lines 46-48 after Step 1's 'Complete when' line, despite governing reads across Steps 1 and 2.
- Fix: Move the safe Git read rules above Step 1's 'Complete when' line (or into a short pre-step read safety block) and avoid repeating the flags twice.

### M14_writing_style: 9.5
- Deduct -0.5 (`skills/guided-review/SKILL.md:30`): Lines 28-39 pack working-tree scope, content fingerprinting, partial-clone variables, filter/submodule checks, and fallback Git commands into one dense 12-line bullet.
- Fix: Split working-tree scope and Git filter/partial-clone safety into separate short bullets.

### M16_behavioral_evidence: 4.0
- Deduct -2.5 (`docs/verification.md:75`): Only a single automatic-selection trial per harness on an earlier 52-skill revision is recorded in docs/verification.md (no 5+ positive / 5+ near-miss negative suite at current SHA).
- Deduct -3.5 (`docs/verification.md:64`): Nov 4 trial in docs/verification.md was single-arm without a no-skill control or separate judge at the current SHA.
- Fix: Run a full 5+ positive / 5+ near-miss negative trigger suite and an independently judged paired with-vs-without-skill evaluation at the current SHA.
