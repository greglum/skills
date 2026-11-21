# Hardening fixes: skill-research

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `explicit-only`
- Mean score: `9.156` | Min score: `4.5`
- Blockers: 0

## Metrics below 10.0

### M02_sibling_boundaries: 9.0
- Deduct -1.0 (`skills/skill-research/SKILL.md:3`): Overlap pair P078 (auto-explicit with find-docs): neither description nor body distinguishes catalog/source vetting from version-specific API/library documentation lookup.
- Fix: Add a brief exclusion in skill-research's description ('Not for version-specific API/CLI documentation lookup; use find-docs') and mirror in find-docs.

### M04_simplicity: 7.5
- Deduct -1.5 (`skills/skill-research/SKILL.md:28`): Sprawling modularity: 7 overlapping reference files (~53 KB) plus an 11.5 KB SKILL.md split URL and catalog-sweep rules across too many files instead of 2-3 focused modules.
- Deduct -1.0 (`skills/skill-research/references/url-assessment.md:70`): Repeated rules across SKILL.md and references/url-assessment.md (capability comparison, refinement pass, integration ownership, X recovery, and report/lessons upkeep are restated in both).
- Fix: Consolidate references into 3 focused modules (e.g., url-and-source-intake.md, x-recovery.md, sweep-and-report.md) and eliminate rule duplication between SKILL.md and url-assessment.md.

### M05_token_cost: 9.5
- Deduct -0.5 (`skills/skill-research/references/url-assessment.md:20`): A single URL round fans out across 5-6 cross-linked reference files (url-assessment, source-intake, x-recovery, capability-comparison, report, integration-ownership), inflating context cost.
- Fix: Reduce cross-reference fan-out by merging overlapping URL-intake and capability-comparison steps into one reference loaded on URL runs.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/skill-research/SKILL.md:28`): Minor ordering friction: URL mode tells the agent to replace SKILL.md steps 2-5 with references/url-assessment.md while still running SKILL.md steps 1, 6, and 7, yet url-assessment.md steps 1 and 4 duplicate steps 1 and 6.
- Fix: Have references/url-assessment.md cover only the URL-specific research/vetting stages (2-5) and link cleanly back to SKILL.md's bind, record, and publish anchors.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/skill-research/references/url-assessment.md:115`): Both SKILL.md:178 and references/url-assessment.md:115 define closing summaries with slightly different checklists, leaving minor ambiguity on which governs a URL round.
- Fix: Keep one canonical Completion checklist in SKILL.md and remove the duplicate finish paragraph from references/url-assessment.md.

### M11_bundled_code: 9.5
- Deduct -0.5 (`skills/skill-research/scripts/recover_x.py:197`): recover_x.py's except clause omits http.client.HTTPException (e.g., IncompleteRead, BadStatusLine), risking an uncaught traceback instead of a FAILED attempt record, and test_recover_x.py does not test the 1 MiB response cap.
- Fix: Add http.client.HTTPException to the caught exceptions at recover_x.py:197 and add unit tests for truncated HTTP responses and the MAX_BYTES cap.

### M12_portability: 9.5
- Deduct -0.5 (`skills/skill-research/SKILL.md:151`): Names only Claude Code's '/harden-skill <path>' without Codex's '$harden-skill <path>' on a cross-harness skill.
- Fix: Write '`/harden-skill <path>` or `$harden-skill <path>`' at SKILL.md:151.

### M13_consistency_composition: 9.5
- Deduct -0.5 (`skills/skill-research/references/url-assessment.md:113`): Cross-file references cite numeric steps ('step 1', 'step 6', 'step 7') in references/url-assessment.md and references/report.md instead of heading anchors.
- Fix: Replace numeric step references in url-assessment.md (lines 10, 113) and report.md (line 32) with Markdown heading anchors.

### M14_writing_style: 9.5
- Deduct -0.5 (`skills/skill-research/SKILL.md:47`): Minor wordiness and dense multi-topic paragraphs in SKILL.md (lines 47-63) and references/x-recovery.md.
- Fix: Break dense paragraphs in SKILL.md Step 1 and references/x-recovery.md into short, scannable bullets.

### M15_freshness_provenance: 9.0
- Deduct -1.0 (`skills/skill-research/references/x-recovery.md:125`): references/x-recovery.md documents version-sensitive X oEmbed and FxEmbed v2 API endpoints and Article JSON schemas without an observation date.
- Fix: Add an explicit observation date (YYYY-MM-DD) to the Sources and rechecks section of references/x-recovery.md.

### M16_behavioral_evidence: 4.5
- Deduct -2.0 (`docs/verification.md:87`): Valid dual explicit-only suppression metadata exists, but no live explicit-load trace is recorded at current revision.
- Deduct -3.5 (`docs/verification.md:42`): Bundled recover_x.py tests exist, but no paired with-vs-without-skill behavioral eval graded by a separate judge exists at current revision.
- Fix: Run live explicit-invocation traces on Claude Code and Codex plus an independently judged paired URL-vetting trial, then record results in docs/verification.md.
