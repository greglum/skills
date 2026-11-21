# Hardening fixes: retro-guardrails

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.531` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/retro-guardrails/SKILL.md:3`): Description cleanly excludes `encode-correction` and `retro`, but omits sibling retros (`retro-verification`, `retro-agent-context`, `retro-agent-friction`) and `analyze-agent-history` despite 63 unused chars.
- Fix: Use remaining description budget to note that verification escapes belong to `retro-verification` and session feedback belongs to `analyze-agent-history`.

### M02_sibling_boundaries: 1.0
- Deduct -3.0 (`skills/retro-guardrails/SKILL.md:3`): P013 (analyze-agent-history, retro-guardrails, auto-auto): neither description nor body distinguishes commit/PR mistake retros from session-feedback analysis.
- Deduct -0.5 (`skills/retro-guardrails/SKILL.md:3`): P068 (encode-correction, retro-guardrails, auto-auto): only retro-guardrails disambiguates in description; encode-correction omits retro-guardrails.
- Deduct -3.0 (`skills/retro-guardrails/SKILL.md:3`): P098 (learn-taste, retro-guardrails, auto-auto): neither description nor body distinguishes guardrail retros from turning lessons into standards in learn-taste.
- Deduct -1.5 (`skills/retro-guardrails/SKILL.md:83`): P119 (retro-agent-context, retro-guardrails, auto-auto): only retro-agent-context disambiguates in description; retro-guardrails omits it from description and mentions context only in body line 83.
- Deduct -2.0 (`skills/retro-guardrails/SKILL.md:83`): P120 (retro-agent-friction, retro-guardrails, auto-auto): disambiguation appears only in body lines 83-84, not in either description.
- Deduct -3.0 (`skills/retro-guardrails/SKILL.md:3`): P122 (retro-guardrails, retro-verification, auto-auto): neither description nor body distinguishes recurring mistake guardrails from verification-escape retros.
- Fix: Add explicit exclusions in retro-guardrails's description (and reciprocal exclusions in sibling descriptions) separating commit/review guardrails from `retro-verification`, `retro-agent-context`, `retro-agent-friction`, `analyze-agent-history`, and `learn-taste`.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/retro-guardrails/references/ledger.md:37`): Minor I/O contract gap: step 2 uses `<private-temp-file>` without specifying safe creation/cleanup, and references/ledger.md omits a concrete JSON schema example for `marker.json`.
- Fix: Add a concrete `marker.json` JSON snippet in references/ledger.md and specify creating `<private-temp-file>` via `mktemp` outside the repository.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/retro-guardrails/SKILL.md:49`): Minor error-path gap: step 2 explains exit code 2 (evidence gap) from collect_history.py but omits handling for exit code 1 (hard failure, such as non-git repo or invalid ref).
- Fix: Add one line in step 2 stating that exit code 1 from collect_history.py or retro_state.py stops the run and reports the exact error without writing ledger or marker state.

### M11_bundled_code: 6.0
- Deduct -2.0 (`skills/retro-guardrails/scripts/collect_history.py:1`): Canonical owner of five shared Python scripts (`collect_history.py`, `git_evidence.py`, `github_evidence.py`, `repo_controls.py`, `retro_state.py`) has zero automated tests anywhere in the bundle or catalog.
- Deduct -1.5 (`skills/retro-guardrails/scripts/git_evidence.py:77`): Lacks planted-defect and failure-mode regression tests (required by authoring.md:35) for non-ancestor markers, shallow clones, GraphQL truncation/failure, rename chains, and `confidence_cap` gating.
- Deduct -0.5 (`skills/retro-guardrails/scripts/github_evidence.py:117`): Minor edge gap: `github_evidence.py:117` ignores top-level GraphQL `errors` whenever `"data"` is also present on a non-zero `gh` exit, and `collect_history.py:126` writes `--output` without guarding against writing inside `--repo` or missing parent dirs.
- Fix: Add `skills/retro-guardrails/scripts/test_collect_history.py` with temporary git repos and mocked `gh` responses covering planted-defect cases (non-ancestor marker, shallow repo, self-review vs human-review confidence cap, truncated GraphQL threads, partial GraphQL errors, rename chains, and repo_key determinism), and surface GraphQL `errors` in `github_evidence.py`.

### M12_portability: 9.5
- Deduct -0.5 (`skills/retro-guardrails/scripts/repo_controls.py:48`): Minor harness coverage gap: `repo_controls.py:48` checks only `.agents/` and `.claude/` skill roots, omitting `.gemini/` for Antigravity.
- Fix: Include `.gemini/` alongside `.agents/` and `.claude/` in `repo_controls.py` skill-root detection (and sync across shared copies).

### M13_consistency_composition: 7.5
- Deduct -1.0 (`skills/retro-guardrails/SKILL.md:117`): One-sided handoff to `encode-correction`: retro-guardrails formats recommendations to hand off to encode-correction, but encode-correction declares no matching intake contract.
- Deduct -1.0 (`skills/retro-guardrails/SKILL.md:93`): Duplicates rules explicitly owned by `encode-correction` (the two-incident evidence bar at line 93 and the 5-level control hierarchy at lines 112-114).
- Deduct -0.5 (`skills/retro-guardrails/SKILL.md:13`): Cites sibling `encode-correction` by brittle step numbers ('steps 1 and 2' at line 13, 'step 2' at line 112) instead of heading anchors.
- Fix: Reference `encode-correction` sections by heading anchors (`Establish the evidence`, `Remove the opportunity at its owner`), keep the fallback clearly marked as absent-sibling only, and document intake of retro-guardrails recommendations in `encode-correction`.

### M16_behavioral_evidence: 4.0
- Deduct -1.0 (`docs/research/2026-11-20-skill-rubric-v2/trigger_eval.json:1`): Claude Code observable Skill trigger trace at current SHA: 5/5 positives, 5/5 near-miss negatives (single harness; Codex unavailable, Antigravity batch not run).
- Deduct -5.0 (`docs/verification.md:87`): Zero automated tests for bundled scripts and no behavioral trial exist for retro-guardrails.
- Fix: Harden description boundaries (5/5 pos, 5/5 neg), add Codex/Antigravity traces, and run independently judged paired with-vs-without eval.
