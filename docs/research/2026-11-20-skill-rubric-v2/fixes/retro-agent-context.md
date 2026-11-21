# Hardening fixes: retro-agent-context

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.781` | Min score: `2.5`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/retro-agent-context/SKILL.md:3`): Description phrase 'cost too much' is mildly ambiguous with session-level token waste (retro-agent-friction) because the exclusion of session transcripts only appears in the body.
- Fix: Clarify 'instruction/context budget' in description and note that session transcripts belong to retro-agent-friction.

### M02_sibling_boundaries: 3.0
- Deduct -0.5 (`skills/retro-agent-context/SKILL.md:3`): Overlap P009 (auto-auto) with agent-readiness is disambiguated only in retro-agent-context's description.
- Deduct -0.5 (`skills/retro-agent-context/SKILL.md:3`): Overlap P063 (auto-auto) with docs-sync is disambiguated only in retro-agent-context's description.
- Deduct -0.5 (`skills/retro-agent-context/SKILL.md:3`): Overlap P066 (auto-auto) with encode-correction is disambiguated only in retro-agent-context's description.
- Deduct -1.5 (`skills/retro-agent-context/SKILL.md:3`): Overlap P090 (auto-explicit) with harden-skill has no tie-breaker in either description or body.
- Deduct -1.5 (`skills/retro-agent-context/SKILL.md:3`): Overlap P114 (auto-auto) with retro is disambiguated only in retro's description; retro-agent-context omits it.
- Deduct -2.0 (`skills/retro-agent-context/SKILL.md:14`): Overlap P118 (auto-auto) with retro-agent-friction is disambiguated only in body (line 14), not in either description.
- Deduct -0.5 (`skills/retro-agent-context/SKILL.md:3`): Overlap P119 (auto-auto) with retro-guardrails is disambiguated only in retro-agent-context's description.
- Fix: Add exclusions in description for session transcripts (retro-agent-friction), general retros (retro), and single-skill hardening (harden-skill), and add reciprocal boundaries in siblings.

### M04_simplicity: 9.5
- Deduct -0.5 (`skills/retro-agent-context/SKILL.md:127`): Recommendation fields are stated in SKILL.md:127-128 while also referencing the guardrail-oriented recommendation checklist in shared references/ledger.md:3-10.
- Fix: Clarify in SKILL.md:128 that references/ledger.md defines only the JSONL ledger schema while SKILL.md:127 owns context-recommendation fields.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/retro-agent-context/SKILL.md:47`): Step 2 documents exit code 2 (evidence gap) for collect_history.py but omits stop/reporting handling for exit code 1 (non-git repo, invalid ref, or missing Python 3.10+).
- Fix: State explicitly in Step 2/3 that exit 1 from collect_history.py or context_inventory.py halts the dependent step and reports the failure and unrun checks.

### M11_bundled_code: 8.0
- Deduct -1.5 (`skills/retro-agent-context/scripts/test_context_inventory.py:17`): scripts/test_context_inventory.py has only one Codex-chain test and lacks planted-defect/failure-mode regression tests for claude_chains, @import hop limits, missing_paths, escaping symlinks, skill mirrors, and stale ancestor code indexes.
- Deduct -0.5 (`skills/retro-agent-context/scripts/context_inventory.py:333`): context_inventory.py does not validate --codex-max-bytes > 0 (0 silently falls back to default; negative values produce negative percentages and false 'over' status) and ignores git check-ignore non-match vs error exit codes.
- Fix: Validate --codex-max-bytes > 0, check git check-ignore exit status (>1 error), and add planted-defect tests in test_context_inventory.py for broken links/imports, >4 import hops, escaping symlinks, and stale ancestor indexes.

### M13_consistency_composition: 8.5
- Deduct -1.0 (`skills/retro-agent-context/SKILL.md:122`): One-sided handoffs: Step 6 hands fixes to encode-correction, retro-guardrails, docs-sync, and agent-readiness, none of which document accepting a retro-agent-context handoff packet.
- Deduct -0.5 (`skills/retro-agent-context/references/ledger.md:9`): Minor drift with shared references/ledger.md: SKILL.md:128 cites ledger.md for recommendation fields, but ledger.md:9 requires control failure text that does not apply to context trims or doc-sync fixes.
- Fix: Add handoff intake notes in receiving skills (or scope handoff fields to what receivers accept) and link directly to references/ledger.md#ledger in SKILL.md:128.

### M16_behavioral_evidence: 2.5
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has no observable should/should-not trigger trace in docs/verification.md.
- Deduct -3.5 (`skills/retro-agent-context/scripts/test_context_inventory.py:18`): Minimal bundled script test exists (test_context_inventory.py), but there is no paired with-vs-without-skill evaluation graded by a separate judge at current SHA.
- Fix: Run and record 5+ positive / 5+ near-miss negative automatic trigger traces and a separately judged paired evaluation at the current SHA.
