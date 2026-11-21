# Hardening fixes: retro-agent-friction

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.438` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M02_sibling_boundaries: 1.0
- Deduct -2.0 (`skills/retro-agent-friction/SKILL.md:120`): Overlap pair P067 (encode-correction vs retro-agent-friction, auto-auto): boundary exists only in retro-agent-friction body (line 120), not in descriptions.
- Deduct -1.5 (`skills/retro-agent-friction/SKILL.md:3`): Overlap pair P115 (retro vs retro-agent-friction, auto-auto): only retro description disambiguates general vs single-focus retro; retro-agent-friction omits it.
- Deduct -2.0 (`skills/retro-agent-friction/SKILL.md:3`): Overlap pair P118 (retro-agent-context vs retro-agent-friction, auto-auto): boundary exists only in retro-agent-context body, not in descriptions.
- Deduct -2.0 (`skills/retro-agent-friction/SKILL.md:3`): Overlap pair P120 (retro-agent-friction vs retro-guardrails, auto-auto): boundary exists only in retro-guardrails body, not in descriptions.
- Deduct -3.0 (`skills/retro-agent-friction/SKILL.md:3`): Overlap pair P121 (retro-agent-friction vs retro-verification, auto-auto): neither description nor body distinguishes slow/failing gates friction from verification escapes.
- Fix: Trim symptom examples in description to fit exclusions for general retros (retro), verification escapes (retro-verification), context cost (retro-agent-context), and guardrail implementation (encode-correction), and coordinate mutual sibling descriptions.

### M04_simplicity: 9.5
- Deduct -0.5 (`skills/retro-agent-friction/SKILL.md:34`): Lines 34-36 restate a 'Where the ledger reference says last_sha' caveat even though references/ledger.md:37-38 already states that session retros store last_session_at.
- Fix: Shorten lines 34-36 to note only that an incident ref uses category, hash, and date instead of a commit.

### M05_token_cost: 9.5
- Deduct -0.5 (`skills/retro-agent-friction/SKILL.md:149`): Link to references/sources.md at line 149 lacks a conditional trigger ('read only when...').
- Fix: Add a conditional cue such as 'Read references/sources.md only when checking schema provenance or updating field parsers.'

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/retro-agent-friction/SKILL.md:133`): Step 7 report structure requires coverage and gaps but does not explicitly require recording the friction_counts.py command and exit code (0 vs 2).
- Fix: Require reporting the friction_counts.py command and exit code alongside coverage and gaps in section 2 of the report.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/retro-agent-friction/SKILL.md:23`): Step 1 does not explicitly state the refusal/stop behavior when the target folder is not a Git repository (scripts exit 1).
- Fix: Add a one-line stop rule in step 1: if the target path is not a Git repository, stop and report the error without creating state.

### M11_bundled_code: 7.0
- Deduct -1.0 (`skills/retro-agent-friction/scripts/friction_counts.py:33`): Script/doc drift: friction_counts.py:33 emits heuristic category 'hook_blocked', which is missing from the category table in references/friction.md:13-32.
- Deduct -1.5 (`skills/retro-agent-friction/scripts/test_friction_counts.py:26`): scripts/test_friction_counts.py has only two tests covering happy-path --days 1 and redaction; it lacks regression tests for exit-2 blocked stores, marker_advance hold vs advance, --since/--start-tracking, --max-sessions backlog, --output file mode, and cross-file deduplication.
- Deduct -0.5 (`skills/retro-agent-friction/scripts/friction_counts.py:284`): In --locate mode, friction_counts.py returns exit 0 even when discovery reports blocked stores (gaps), and numbered_records does not guard OSError on vanishing files.
- Fix: Document 'hook_blocked' in references/friction.md, add regression tests for gap exit-2, marker_advance, --since, --max-sessions, --output, and deduplication, and guard OSError/gaps in --locate mode.

### M12_portability: 9.0
- Deduct -1.0 (`skills/retro-agent-friction/SKILL.md:118`): Step 6 (lines 118-119) and step 4 (line 94) name Claude Code built-in skills (fewer-permission-prompts, update-config) and .claude/settings*.json as fix owners without Codex or generic harness equivalents.
- Fix: Name Codex/generic configuration owners (such as harness settings or ~/.codex/config.toml) alongside the Claude Code built-ins when recommending permission, sandbox, or hook fixes.

### M13_consistency_composition: 8.5
- Deduct -1.0 (`skills/retro-agent-friction/SKILL.md:120`): One-sided handoff: step 6 routes code-level controls to encode-correction, but encode-correction does not document accepting retro-agent-friction's category/hash handoff contract.
- Deduct -0.5 (`skills/retro-agent-friction/SKILL.md:34`): Minor drift between SKILL.md:34 (implying ledger.md only says last_sha) and references/ledger.md:37-38 (which already documents last_session_at).
- Fix: Make the retro-agent-friction to encode-correction handoff two-sided and align SKILL.md:34 with references/ledger.md:37-38.

### M15_freshness_provenance: 9.0
- Deduct -1.0 (`skills/retro-agent-friction/references/sources.md:10`): references/sources.md records 'Claude Code desktop and Codex, current versions' without the exact client version numbers observed when documenting native JSONL field names.
- Fix: Record the exact Claude Code and Codex versions observed on 2026-11-18 in references/sources.md.

### M16_behavioral_evidence: 2.5
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has no observable should/should-not trigger trace at the current revision in docs/verification.md.
- Deduct -3.5 (`docs/verification.md:87`): Bundled script tests pass, but no paired with-vs-without-skill behavioral evaluation graded by an independent judge exists at the current revision.
- Fix: Run a 5+ positive / 5+ near-miss negative trigger trace and an independently judged paired behavioral evaluation, then record results in docs/verification.md.
