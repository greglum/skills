# Hardening fixes: analyze-agent-history

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.812` | Min score: `2.5`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/analyze-agent-history/SKILL.md:3`): Minor phrasing ambiguity: 'Use for session retrospectives' is broader than correction-candidate counting and omits common user phrasings like 'transcripts' or 'chat logs'.
- Fix: Tighten description phrasing from 'session retrospectives' to 'repeated human corrections in agent transcripts' while keeping within 360 chars.

### M02_sibling_boundaries: 3.5
- Deduct -0.5 (`skills/analyze-agent-history/SKILL.md:3`): Overlap pair P010 (auto-auto with encode-correction): only analyze-agent-history disambiguates in description ('changes no instructions'); encode-correction omits the boundary.
- Deduct -3.0 (`skills/analyze-agent-history/SKILL.md:3`): Overlap pair P011 (auto-auto with retro): neither description nor body distinguishes session correction counting from a general repository retrospective.
- Deduct -3.0 (`skills/analyze-agent-history/SKILL.md:3`): Overlap pair P013 (auto-auto with retro-guardrails): neither description nor body distinguishes session-history correction counting from commit/PR guardrails retros.
- Fix: Add explicit negative boundaries in description for general repo retros (retro), commit/PR mistake retros (retro-guardrails), and applying fixes (encode-correction), and mirror them in those siblings.

### M05_token_cost: 9.5
- Deduct -0.5 (`skills/analyze-agent-history/SKILL.md:26`): Mandatory pre-read of the full 98-line references/formats.md before every run rather than loading it conditionally when verifying export shapes or diagnosing partial coverage.
- Fix: Make references/formats.md conditional ('read when inspecting explicit export shapes or diagnosing partial coverage') and add a conditional cue to references/sources.md.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/analyze-agent-history/SKILL.md:58`): Step 3 instructs locating a repo-mode candidate by searching matched sessions for its cue, but the CLI emits no matched-file list or --locate helper to tie an ordinal to a session.
- Fix: Clarify how an authorized follow-up maps an ordinal/cue back to a session file, or add a bounded redacted --locate mode matching retro-agent-friction.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/analyze-agent-history/SKILL.md:26`): Bind-the-input asks to confirm inputs match a supported native shape before running the tool without naming an observable check that avoids reading raw private transcripts first.
- Fix: Let the CLI validate native shapes first via its status/coverage output rather than requiring pre-run format confirmation on raw files.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/analyze-agent-history/SKILL.md:41`): Documents exit 2 for missing/malformed/incomplete evidence but omits the non-JSON exit 1 path raised when --repo is not a git repository or its root is denied.
- Fix: Document exit 1 handling in SKILL.md (or return structured exit 2 JSON from session_records.discover when --repo is invalid).

### M11_bundled_code: 9.5
- Deduct -0.5 (`skills/analyze-agent-history/scripts/session_records.py:402`): Uncaught OSError if an Antigravity .db file vanishes or becomes unreadable between glob() and p.stat() during discovery.
- Fix: Wrap p.stat() in try/except OSError in session_records.discover when counting Antigravity .db files, matching line 365.

### M13_consistency_composition: 8.0
- Deduct -2.0 (`skills/analyze-agent-history/references/formats.md:21`): Direct contradiction between references/formats.md ('Matched sessions are read whole, oldest first, up to 2000') and scripts/analyze_history.py:129, which slices sessions[-MAX_REPO_INPUTS:] and keeps the newest 2000 instead.
- Fix: Align references/formats.md:21 and scripts/analyze_history.py:129 so both agree on newest-first or oldest-first capping, and add a unit test covering >MAX_REPO_INPUTS.

### M16_behavioral_evidence: 2.5
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill with no observable should-trigger or near-miss should-not-trigger invocation trace recorded at current revision.
- Deduct -3.5 (`docs/verification.md:42`): Bundled script/fixture tests exist, but no paired with-vs-without-skill behavioral eval graded by a separate judge exists at current revision.
- Fix: Run fresh-session should/should-not trigger traces across target harnesses and an independently judged paired with-vs-without-skill trial, then record results in docs/verification.md.
