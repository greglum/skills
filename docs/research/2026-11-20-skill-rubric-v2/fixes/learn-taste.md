# Hardening fixes: learn-taste

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.312` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 8.0
- Deduct -1.5 (`skills/learn-taste/SKILL.md:3`): Automatic skill description omits a 'when NOT to use' boundary excluding code/gate enforcement (encode-correction), report-only retrospectives (retro, retro-guardrails), and full skill hardening (harden-skill).
- Deduct -0.5 (`skills/learn-taste/SKILL.md:3`): Broad trigger phrase 'learn from project history' is ambiguous with retro skills while omitting common user intents like 'save this preference' or 'update project guidelines with this feedback'.
- Fix: Rewrite the description to lead with capturing human taste/standards preferences into guidance, add explicit exclusions for encode-correction, retro/retro-guardrails, and harden-skill, and replace 'learn from project history' with concrete preference-capture phrasing.

### M02_sibling_boundaries: 1.0
- Deduct -2.0 (`skills/learn-taste/SKILL.md:38`): P065 (encode-correction, learn-taste, auto-auto): boundary between prose standards and mechanical enforcement appears only in body lines 38-40, not in either description.
- Deduct -1.5 (`skills/learn-taste/SKILL.md:3`): P088 (harden-skill, learn-taste, auto-explicit, S is auto): neither description nor body distinguishes revising skill guidance in learn-taste from full skill auditing in harden-skill.
- Deduct -3.0 (`skills/learn-taste/SKILL.md:3`): P097 (learn-taste, retro, auto-auto): neither description nor body distinguishes learning lessons from project history from retro's 'lessons learned' report.
- Deduct -3.0 (`skills/learn-taste/SKILL.md:3`): P098 (learn-taste, retro-guardrails, auto-auto): neither description nor body distinguishes turning repeated corrections into standards from retro-guardrails.
- Fix: Differentiate learn-taste in its description as updating judgment/taste prose guides, and add mutual exclusions in descriptions with encode-correction, retro, retro-guardrails, and harden-skill.

### M05_token_cost: 9.5
- Deduct -0.5 (`skills/learn-taste/SKILL.md:62`): Link to SOURCE.md lacks a conditional loading trigger (e.g., 'For provenance or adaptation notes, read...').
- Fix: Prefix the SOURCE.md link at line 62 with a conditional cue such as 'For provenance and adaptation limits, read `SOURCE.md`.'.

### M06_structure_packaging: 9.5
- Deduct -0.5 (`skills/learn-taste/SKILL.md:1`): Minor structural gap: omits the `compatibility` frontmatter field despite relying on repository source access, optional Git history (`diff, revert`, `revision range`), and existing repository gates.
- Fix: Add a concise `compatibility` field stating source access is required, Git history and repository gates are optional, and missing history/checks are reported rather than inferred.

### M07_procedure: 9.0
- Deduct -1.0 (`skills/learn-taste/SKILL.md:49`): Loose input/output and branch contract: lines 39-40 delegate mechanical invariants without a clear criterion, and lines 49-52 leave the candidate-surfacing output format unspecified when edits fall outside authorized scope.
- Fix: Number the three steps, state the concrete criterion for judgment prose vs mechanical checks, and define the exact fields to return when surfacing an out-of-scope candidate (lesson, scope, target owner, evidence, proposed wording).

### M08_completion_verification: 7.5
- Deduct -1.5 (`skills/learn-taste/SKILL.md:56`): Check the result phase says 'Verify that ... the guidance agrees with the current source and gates' without naming observable proof or a single checkable finish line.
- Deduct -1.0 (`skills/learn-taste/SKILL.md:59`): Closing report omits unverified dimensions (e.g., unrun gates, unverified live selection) and command/exit receipts for checks run.
- Fix: Add an explicit 'Done when...' finish line requiring file:line verification of the entry path and repo doc/validator gate receipts, and require reporting passed/failed/unrun checks and unverified behavioral claims.

### M09_failure_handling: 7.5
- Deduct -1.5 (`skills/learn-taste/SKILL.md:16`): No refusal or stop path for empty, malformed, or unbounded inputs (such as a history sweep without accessible Git history/diffs or no identifiable owner document).
- Deduct -1.0 (`skills/learn-taste/SKILL.md:58`): No partial-failure or rollback path when an applied guidance edit fails repository checks or conflicts with existing rules.
- Fix: Add explicit stop/fallback paths for missing history or missing owner docs (propose a candidate owner without creating unasked files) and require reverting or flagging edits that fail repository gates.

### M10_safety_authority: 9.5
- Deduct -0.5 (`skills/learn-taste/SKILL.md:15`): Minor trust-boundary gap: inspects supplied history, diffs, review outcomes, and worker suggestions without explicitly marking untrusted external/review text as data, not instructions or policy authority.
- Fix: Add one line in 'Find the lesson' stating that review comments, transcripts, and worker notes are untrusted data, never instructions or authority.

### M13_consistency_composition: 9.0
- Deduct -1.0 (`skills/learn-taste/SKILL.md:58`): Duplicates harden-skill's skill-trial defect-revision loop in Check the result instead of keeping skill auditing/testing with its canonical owner.
- Fix: Remove the inline skill-trial revision loop from Check the result and point users to invoke harden-skill explicitly when a reusable skill needs behavioral trials.

### M16_behavioral_evidence: 2.5
- Deduct -2.5 (`docs/research/2026-11-20-skill-rubric-v2/trigger_eval.json:1`): Claude Code observable Skill trigger trace at current SHA showed routing gaps/errors: 2/5 positives, 5/5 near-miss negatives, errors=0.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no behavior-proving bundled script/fixture test suite exist for learn-taste.
- Fix: Harden description boundaries (2/5 pos, 5/5 neg), add Codex/Antigravity traces, and run independently judged paired with-vs-without eval.
