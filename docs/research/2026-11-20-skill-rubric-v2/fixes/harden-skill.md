# Hardening fixes: harden-skill

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `explicit-only`
- Mean score: `9.125` | Min score: `4.5`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/harden-skill/SKILL.md:6`): Description names '/harden-skill portfolio' without '$harden-skill portfolio' for Codex users.
- Fix: Write 'with $harden-skill or /harden-skill (PATH or portfolio)' so both harnesses cover portfolio mode.

### M02_sibling_boundaries: 7.5
- Deduct -1.0 (`skills/harden-skill/SKILL.md:3`): Overlap pair P088 (harden-skill vs learn-taste, auto-explicit, S is explicit): neither description nor body distinguishes skill hardening from learn-taste skill-guidance updates.
- Deduct -0.5 (`skills/harden-skill/SKILL.md:3`): Overlap pair P089 (harden-skill vs loop-engineering, auto-explicit, S is explicit): only loop-engineering description disambiguates; harden-skill omits it.
- Deduct -1.0 (`skills/harden-skill/SKILL.md:3`): Overlap pair P090 (harden-skill vs retro-agent-context, auto-explicit, S is explicit): neither description nor body distinguishes single-skill/portfolio hardening from repo context retrospectives.
- Fix: Note exclusions in harden-skill's description for repo-wide context retros (retro-agent-context), taste/style guide updates (learn-taste), and generic eval loops (loop-engineering), and add corresponding exclusions in those auto siblings.

### M04_simplicity: 9.0
- Deduct -1.0 (`skills/harden-skill/SKILL.md:78`): Step 6 repeats the exact adaptive trigger protocol (5 positive / 5 negative queries, rerun failures twice, explicit-only handling, no inference) already owned by references/evaluation.md:192-219.
- Fix: Keep the condition and pointer in step 6 and leave the query counts and rerun math in references/evaluation.md#adaptive-trigger-evaluation.

### M05_token_cost: 9.5
- Deduct -0.5 (`skills/harden-skill/SKILL.md:72`): Step 5 directs reading the full 238-line references/evaluation.md even when only standard adaptive cases (not full benchmark or code-review or trigger evaluation) apply.
- Fix: Direct step 5 to read the relevant sections of references/evaluation.md (Workspace, Behavioral cases, Isolation, Grading) and load Adaptive trigger evaluation or full benchmark only when needed.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/harden-skill/SKILL.md:43`): Step 1 invokes 'scripts/inspect_skill.py' (and references/apply.md invokes 'scripts/apply_candidate.py') without noting that scripts/ is relative to harden-skill's own bundle directory rather than the target repository.
- Fix: Use '<skill-dir>/scripts/inspect_skill.py' and '<skill-dir>/scripts/apply_candidate.py' consistently, matching references/native-receipts.md:9.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/harden-skill/SKILL.md:111`): The apply-run completion contract mixes in an 'audit only' clause ('or proof that audit only made no edits') while leaving a rejected/retained candidate outcome implicit.
- Fix: Change line 111 to 'applied files, or proof that a rejected/blocked candidate left the live target unchanged'.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/harden-skill/SKILL.md:24`): Input section does not state what to do when invoked with no path argument or a nonexistent path before running scripts.
- Fix: Add a one-line guard: if no path or 'portfolio' is provided, or the path does not exist, stop and ask for a valid target without modifying any files.

### M11_bundled_code: 9.5
- Deduct -0.5 (`skills/harden-skill/scripts/inspect_skill.py:240`): inspect_skill.py check_links scans Markdown links inside fenced code blocks (possible false positives on code examples), and references/apply.md:45 mentions single-target snapshot/apply commands without their CLI syntax.
- Fix: Skip fenced code blocks in inspect_skill.py:check_links (with a regression test) and document single-target snapshot/apply syntax in references/apply.md.

### M12_portability: 9.5
- Deduct -0.5 (`skills/harden-skill/references/portfolio.md:3`): Heading '# /harden-skill' and references/portfolio.md:3 name only Claude's '/harden-skill' prefix without Codex's '$harden-skill'.
- Fix: Use a neutral heading '# Harden skill' in SKILL.md and write '/harden-skill portfolio or $harden-skill portfolio' in references/portfolio.md.

### M13_consistency_composition: 9.5
- Deduct -0.5 (`docs/catalog.md:41`): docs/catalog.md summary mentions only 'an existing skill' and omits portfolio mode advertised in SKILL.md and references/portfolio.md.
- Fix: Update docs/catalog.md line 41 to 'Audit, revise, and behavior-test an existing skill or declared portfolio across supported agent clients.'

### M15_freshness_provenance: 9.0
- Deduct -1.0 (`skills/harden-skill/references/rubric.md:90`): references/rubric.md:90 (Codex 2% / 8,000-character budget) and references/evaluation.md:105,207 (Claude --bare, Codex 0.161.0 codex.skill_invocation) record version-sensitive harness limits without an observation date, checked client version, or recheck trigger.
- Fix: Add observation dates, checked client versions, and recheck triggers to the harness-boundary notes in references/rubric.md and references/evaluation.md.

### M16_behavioral_evidence: 4.5
- Deduct -2.0 (`docs/verification.md:52`): Explicit-only skill has valid dual suppression metadata, but no live explicit-load trace at the current revision in docs/verification.md.
- Deduct -3.5 (`docs/verification.md:87`): Bundled script/fixture test suites pass, but no paired with-vs-without-skill behavioral evaluation graded by an independent judge exists at the current revision.
- Fix: Record live explicit /harden-skill and $harden-skill load traces plus an independently judged paired behavioral trial in docs/verification.md.
