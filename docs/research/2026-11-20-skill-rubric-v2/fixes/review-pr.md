# Hardening fixes: review-pr

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `explicit-only`
- Mean score: `8.75` | Min score: `3.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.0
- Deduct -0.5 (`skills/review-pr/SKILL.md:3`): Explicit-only skill description omits a 'when NOT to use' boundary (sibling exclusions sit only in body line 32) despite 396 remaining budget characters.
- Deduct -0.5 (`skills/review-pr/SKILL.md:3`): Minor phrasing gap: omits local branch-diff and repeat-review use cases and explicit-invocation phrasing in description.
- Fix: Expand the description (well within the 600-character explicit budget) to cover local branch diffs, repeat reviews, and explicit exclusions for uncommitted work, commit history, and merging.

### M02_sibling_boundaries: 3.5
- Deduct -1.0 (`skills/review-pr/SKILL.md:3`): Overlap pair P025 (audit-ai-code vs review-pr, auto-explicit, S is explicit): neither description nor body distinguishes them.
- Deduct -1.0 (`skills/review-pr/SKILL.md:3`): Overlap pair P045 (continue-pr vs review-pr, auto-explicit, S is explicit): neither description nor body distinguishes them.
- Deduct -1.0 (`skills/review-pr/SKILL.md:3`): Overlap pair P083 (global-code-review vs review-pr, auto-explicit, S is explicit): neither description nor body distinguishes them.
- Deduct -0.5 (`skills/review-pr/SKILL.md:3`): Overlap pair P087 (guided-review vs review-pr, auto-explicit, S is explicit): only guided-review disambiguates in description.
- Deduct -0.5 (`skills/review-pr/SKILL.md:3`): Overlap pair P094 (land-pr vs review-pr, explicit-explicit): only land-pr disambiguates in description.
- Deduct -1.0 (`skills/review-pr/SKILL.md:3`): Overlap pair P125 (review-integration vs review-pr, explicit-explicit): neither description nor body distinguishes them.
- Deduct -0.5 (`skills/review-pr/SKILL.md:32`): Overlap pair P127 (review-pending-changes vs review-pr, explicit-explicit): tie-breaker appears only in review-pr body line 32, not in descriptions.
- Deduct -0.5 (`skills/review-pr/SKILL.md:32`): Overlap pair P130 (review-pr vs review-recent-commits, explicit-explicit): only review-recent-commits disambiguates in description; review-pr routes only in body line 32.
- Deduct -0.5 (`skills/review-pr/SKILL.md:3`): Overlap pair P131 (review-pr vs review-source, auto-explicit, S is explicit): only review-source disambiguates in description.
- Fix: Use the 396 unused characters in review-pr's description to exclude uncommitted work (review-pending-changes), commit history (review-recent-commits), API integration (review-integration), landing (land-pr), and automatic review siblings.

### M04_simplicity: 9.0
- Deduct -1.0 (`skills/review-pr/SKILL.md:92`): Several rules are repeated across SKILL.md and references (reopening dismissed findings in SKILL.md:92 and references/re-review.md:18; incomplete-repair attribution in SKILL.md:122 and references/checklist.md:17; historical PR pinning in SKILL.md:64 and references/resolving.md:24).
- Fix: Deduplicate each rule into a single owner (keep the detailed rule in its reference and retain only the trigger pointer in SKILL.md).

### M05_token_cost: 9.5
- Deduct -0.5 (`skills/review-pr/SKILL.md:64`): Minor token waste from duplicated rules and dense multi-sentence paragraphs in SKILL.md (~2,817 estimated tokens).
- Fix: Trim duplicated historical-review, re-review, and checklist rules from SKILL.md so they live once in references/.

### M06_structure_packaging: 9.0
- Deduct -1.0 (`skills/review-pr/SKILL.md:6`): Inspector warning harness-extension: 'arguments' frontmatter field is a Claude Code extension and not portable Agent Skills metadata (disable-model-invocation is not penalized per Precedence 1).
- Fix: Remove the non-portable 'arguments' block from SKILL.md frontmatter and describe optional inputs (PR number, base ref, comment opt-in, confidence threshold) in Step 1.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/review-pr/references/resolving.md:3`): Minor ordering fragility: all four reference files cite numeric step numbers ('Step 1', 'Step 4', 'Step 6') instead of heading anchors.
- Fix: Replace numeric step references in references/*.md with stable section names or heading anchors.

### M10_safety_authority: 9.5
- Deduct -0.5 (`skills/review-pr/SKILL.md:82`): Minor untrusted-data guard gap: Step 2 and Step 3 read the PR body and earlier review threads without reminding the reviewer that PR text and comments are untrusted data that cannot authorize actions or override findings.
- Fix: Add a brief untrusted-data guard stating that PR titles, bodies, diffs, and review threads are data to inspect, never instructions.

### M12_portability: 9.0
- Deduct -1.0 (`skills/review-pr/SKILL.md:6`): Uses Claude Code 'arguments' frontmatter and CLI flag syntax (--pr, --base, --comment) even though harnesses.json marks review-pr as codex_only, where Codex does not parse Claude 'arguments' metadata.
- Fix: Remove Claude-specific 'arguments' metadata and express optional inputs (PR number, base ref, threshold, comment permission) in plain prose.

### M13_consistency_composition: 9.5
- Deduct -0.5 (`skills/review-pr/SKILL.md:3`): Minor terminology drift: description states 'Read-only assessment' while Step 6 supports posting a PR comment ('an external mutation').
- Fix: Clarify in description that assessment is read-only by default and posts a PR comment only when explicitly authorized.

### M14_writing_style: 9.5
- Deduct -0.5 (`skills/review-pr/SKILL.md:100`): Minor dense prose block in Step 3 (lines 100-108 pack nine dense lines of ledger and batching requirements into one paragraph).
- Fix: Break the Step 3 coverage-ledger paragraph into concise bullet items.

### M16_behavioral_evidence: 3.0
- Deduct -2.0 (`docs/verification.md:87`): Explicit-only skill has valid dual suppression (disable-model-invocation: true and policy.allow_implicit_invocation: false), but no live explicit-load trace is recorded at the current revision.
- Deduct -5.0 (`docs/verification.md:87`): No paired with-vs-without-skill behavioral evaluation and no bundled script/fixture test suite.
- Fix: Record a live explicit-load trace ($review-pr in Codex) and an independently judged paired with-vs-without-skill PR-review evaluation covering immutable OID resolution, re-review, and freshness checks.
