# Hardening fixes: deslop

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.531` | Min score: `3.0`
- Blockers: 0

## Metrics below 10.0

### M02_sibling_boundaries: 3.0
- Deduct -3.0 (`skills/deslop/SKILL.md:3`): P052 (deslop-ui, auto-auto): high-risk overlap on web UI copy with identical 'deslop/de-AI' triggers and no routing tie-breaker in either description or body.
- Deduct -1.0 (`skills/deslop/SKILL.md:3`): P053 (distribution-draft, auto-explicit, S is auto): distribution-draft description excludes prose-only cleanup to deslop, but deslop omits distribution-draft.
- Deduct -3.0 (`skills/deslop/SKILL.md:3`): P054 (docs-sync, auto-auto): both edit READMEs and project docs; neither description nor body distinguishes prose tell cleanup from factual doc drift.
- Fix: Update deslop description (within 360 chars) to exclude visual/layout UI audits (deslop-ui), factual doc drift (docs-sync), and social post drafting (distribution-draft), and mirror in deslop-ui and docs-sync.

### M06_structure_packaging: 9.0
- Deduct -1.0 (`skills/deslop/agents/openai.yaml:1`): Inspector warning codex-policy-missing: agents/openai.yaml omits policy.allow_implicit_invocation.
- Fix: Add 'policy:
  allow_implicit_invocation: true' to skills/deslop/agents/openai.yaml.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/deslop/SKILL.md:52`): Audit mode exits inside step 2 while step 7 and Completion define audit output fields at the end, creating minor ordering friction.
- Fix: Explicitly jump from step 2 to step 7 in audit mode and align the audit report fields in one place.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/deslop/SKILL.md:69`): No explicit refusal/stop path for empty, binary, generated, or non-prose targets, and no partial-failure recovery guidance if step 6 gates or phrase greps fail after multi-file edits.
- Fix: Add a scope-refusal rule in step 1 for binary/generated/non-prose files and specify repairing or reverting offending edits if step 6 checks fail.

### M10_safety_authority: 9.0
- Deduct -1.0 (`skills/deslop/scripts/lint.sh:26`): scripts/lint.sh automatically executes 'vale sync' to download third-party style packages on a cold cache without a CLI confirmation or opt-in flag, and SKILL.md relies on ambient session authority rather than explicit confirmation for external downloads.
- Fix: Fail closed with a clear message when Vale styles are not cached unless an explicit --sync flag is passed after confirming network download authority.

### M11_bundled_code: 6.5
- Deduct -2.0 (`skills/deslop/scripts/tells.sh:1`): Bundled scripts (scripts/tells.sh and scripts/lint.sh) have zero automated tests and no planted-defect regression fixtures.
- Deduct -1.5 (`skills/deslop/scripts/tells.sh:37`): Script portability and quoting defects: tells.sh uses non-POSIX '\b' in grep -E (contradicting POSIX compatibility claim) and interpolates unescaped $PWD inside sed 's|^$PWD/||'; lint.sh omits '--' before "$@" when invoking vale.
- Fix: Add an automated test suite with planted strong/weak tells and edge-case filenames (including leading dashes and paths containing '|'), replace non-POSIX grep '\b' or use Python/POSIX patterns, escape $PWD safely, and add '--' before "$@" in lint.sh.

### M12_portability: 9.0
- Deduct -1.0 (`skills/deslop/SKILL.md:22`): Assumes internal layout of external non-catalog skills (no-ai-slop's eval.md and humanizer's file mode) and prints a macOS-specific Homebrew hint in SKILL.md.
- Fix: Describe optional prose-review helpers by capability rather than hardcoded internal filenames like eval.md, and keep platform install links generic in SKILL.md.

### M13_consistency_composition: 9.5
- Deduct -0.5 (`skills/deslop/SKILL.md:24`): SKILL.md claims external humanizer/no-ai-slop SKILL.md files stay the source of truth for patterns, while scripts/tells.sh hardcodes a bundled static pattern list from those repos.
- Fix: Clarify that scripts/tells.sh owns the mechanical grep subset while optional external skills supplement semantic review.

### M15_freshness_provenance: 7.5
- Deduct -1.5 (`skills/deslop/scripts/tells.sh:10`): Adapted tell patterns cite blader/humanizer 3.0.0, petergyang/no-ai-slop, and hardikpandya/stop-slop without upstream URLs or immutable commit revisions.
- Deduct -1.0 (`skills/deslop/scripts/tells.sh:10`): Source provenance comment in tells.sh lacks observation dates, local departures, and recheck triggers.
- Fix: Add a dated references/sources.md recording upstream URLs, immutable commit SHAs, licenses, observation dates, local departures, and recheck triggers for humanizer, no-ai-slop, stop-slop, and Wikipedia:Signs of AI writing.

### M16_behavioral_evidence: 4.0
- Deduct -1.0 (`docs/research/2026-11-20-skill-rubric-v2/trigger_eval.json:1`): Claude Code observable Skill trigger trace at current SHA: 5/5 positives, 5/5 near-miss negatives (single harness; Codex unavailable, Antigravity batch not run).
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and zero automated script/fixture tests exist at the current revision.
- Fix: Harden description boundaries (5/5 pos, 5/5 neg), add Codex/Antigravity traces, and run independently judged paired with-vs-without eval.
