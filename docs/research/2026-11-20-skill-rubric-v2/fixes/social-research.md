# Hardening fixes: social-research

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `9.344` | Min score: `2.5`
- Blockers: 0

## Metrics below 10.0

### M02_sibling_boundaries: 9.5
- Deduct -0.5 (`skills/social-research/SKILL.md:3`): Auto-auto overlap P039 with content-marketing: only social-research disambiguates in its description; content-marketing omits social-research.
- Fix: Add a reciprocal exclusion in content-marketing's description pointing outside-account/peer research to social-research.

### M05_token_cost: 9.5
- Deduct -0.5 (`skills/social-research/SKILL.md:112`): Link to references/sources.md at line 112 lacks a conditional loading trigger.
- Fix: Add a conditional cue at line 112 (e.g., 'For provenance or future method revisions, read `references/sources.md`.').

### M06_structure_packaging: 9.0
- Deduct -1.0 (`skills/social-research/agents/openai.yaml:1`): Inspector warning codex-policy-missing: agents/openai.yaml omits policy.allow_implicit_invocation.
- Fix: Add policy.allow_implicit_invocation: true to skills/social-research/agents/openai.yaml.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/social-research/SKILL.md:110`): Closing report at step 5 omits recording the lift.py command/exit status or input_sha256 receipt when step 3 runs.
- Fix: Include the lift.py exit receipt and input_sha256 (or output path) in the step 5 closing report when outlier scoring ran.

### M11_bundled_code: 9.5
- Deduct -0.5 (`skills/social-research/scripts/lift.py:60`): URL check uses bare startswith('https://') (allowing empty hosts or whitespace inside URLs), and test_lift.py omits edge tests for empty-data CSV, --top 0, and NaN/inf values.
- Fix: Validate https URLs with urllib.parse.urlsplit (requiring scheme=='https', non-empty netloc, and no whitespace) and add unit tests for empty CSV, --top 0, and NaN/inf inputs in test_lift.py.

### M16_behavioral_evidence: 2.5
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has zero observable should-trigger or near-miss should-not-trigger traces at the current revision.
- Deduct -3.5 (`skills/social-research/scripts/test_lift.py:27`): Bundled script/fixture tests exist (scripts/test_lift.py), but no paired with-vs-without-skill behavioral trial graded by an independent judge is recorded at the current revision.
- Fix: Run and record 5+ positive and 5+ near-miss negative automatic trigger traces plus paired with-vs-without-skill research-record evals (including untrusted-comment injection and thin-sample cases) graded by an independent judge.
