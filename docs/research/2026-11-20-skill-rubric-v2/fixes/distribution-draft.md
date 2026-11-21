# Hardening fixes: distribution-draft

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `explicit-only`
- Mean score: `9.25` | Min score: `3.0`
- Blockers: 0

## Metrics below 10.0

### M02_sibling_boundaries: 8.0
- Deduct -0.5 (`skills/distribution-draft/SKILL.md:3`): P036 (auto-explicit, S is explicit) with content-marketing: campaign planning vs post drafting is only disambiguated in content-marketing's body, not descriptions.
- Deduct -0.5 (`skills/distribution-draft/SKILL.md:3`): P053 (auto-explicit, S is explicit) with deslop: distribution-draft excludes deslop in its description, but automatic sibling deslop omits distribution-draft.
- Deduct -0.5 (`skills/distribution-draft/SKILL.md:3`): P060 (auto-explicit, S is explicit) with repurpose-long-video: tie-breaker appears only in repurpose-long-video body, not descriptions.
- Deduct -0.5 (`skills/distribution-draft/SKILL.md:3`): P061 (auto-explicit, S is explicit) with social-research: only social-research description excludes distribution-draft; distribution-draft omits social-research.
- Fix: Name content-marketing, repurpose-long-video, and social-research in distribution-draft's description boundaries, and add reciprocal exclusions in deslop, content-marketing, and repurpose-long-video.

### M05_token_cost: 8.5
- Deduct -1.5 (`skills/distribution-draft/references/sources.md:1`): references/sources.md is an orphaned file inside the bundle that is never linked from SKILL.md.
- Fix: Link references/sources.md from SKILL.md (for example in a short Provenance line at the bottom).

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/distribution-draft/SKILL.md:27`): Step 1 does not state an explicit stop/refusal path when SOURCE is missing, empty, unreadable, or the user confirms they do not own it.
- Fix: Add one sentence in step 1 stopping the run if SOURCE is missing/unreadable or ownership is not confirmed.

### M11_bundled_code: 9.0
- Deduct -1.0 (`skills/distribution-draft/SKILL.md:59`): Branch B mechanical gap: step 4 asks the LLM to compute exact platform-weighted character counts (including X's fixed-length URL weighting) and ledger key matching manually without a deterministic helper script.
- Fix: Add a small stdlib Python helper to count draft lengths (with configurable weighted/URL rules) and check/append used-source ledger keys deterministically, with planted-defect tests.

### M16_behavioral_evidence: 3.0
- Deduct -2.0 (`docs/verification.md:87`): Explicit-only dual suppression metadata is valid (check.py clean), but no live explicit-load trace exists at the current revision.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial, paired with-vs-without-skill evaluation, or bundled test suite exists.
- Fix: Run and record live explicit-invocation traces (/distribution-draft, $distribution-draft) and a paired behavioral eval verifying the 4-option human gate, ledger dedupe, and no-post guard in docs/verification.md.
