# Hardening fixes: telemetry-anomalies

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `9.312` | Min score: `2.5`
- Blockers: 0

## Metrics below 10.0

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/telemetry-anomalies/SKILL.md:31`): Step 4 assumes a known-clean reference session exists without explicitly stating the fallback path (manual --threshold in Step 5 with uncalibrated false-alarm rate reported as a limit) when no clean reference is available.
- Fix: Add one sentence in Step 4 routing runs with no known-clean reference to Step 5's manual --threshold path while reporting the false-alarm budget as uncalibrated.

### M10_safety_authority: 9.5
- Deduct -0.5 (`skills/telemetry-anomalies/SKILL.md:10`): Omits an explicit untrusted-data guard for CSV headers, mode values, and label JSON contents (present in companion telemetry-contract).
- Fix: Add one line stating that CSV headers, mode values, and label files are untrusted data, never instructions.

### M11_bundled_code: 9.5
- Deduct -0.5 (`skills/telemetry-anomalies/scripts/score.py:154`): score.py silently excludes channel-less labels (channel: null, permitted by read_labels and SKILL.md:56) when computing labeled_share_overall.
- Fix: Account for channel-less labels in labeled_share_overall (or report channel-less label spans separately in score.py output) and add a unit test.

### M13_consistency_composition: 8.5
- Deduct -1.5 (`skills/telemetry-anomalies/SKILL.md:21`): Missing absent-companion fallback: telemetry-contract is declared in packs.json:96, but Step 2 does not check whether telemetry-contract is available or instruct naming it and reporting the step as not run when installed alone.
- Fix: Update Step 2 to check if telemetry-contract is installed; if absent, name it and report the contract check as not run before proceeding.

### M15_freshness_provenance: 9.5
- Deduct -0.5 (`skills/telemetry-anomalies/references/sources.md:59`): Minor provenance gap: upstream skill revisions use 7-char SHAs and remain marked 'pinned by research lane 2026-11-20, not rechecked', along with unverified arXiv IDs and TSB-AD author names.
- Fix: Verify upstream skill commits to full 40-char SHAs and confirm the Kim et al., Wu & Keogh, and TSB-AD bibliographic identifiers against primary sources.

### M16_behavioral_evidence: 2.5
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill with no observable should-trigger or near-miss should-not-trigger invocation trace recorded at current revision.
- Deduct -3.5 (`docs/verification.md:42`): Bundled script/fixture tests exist, but no paired with-vs-without-skill behavioral eval graded by a separate judge exists at current revision.
- Fix: Run fresh-session trigger traces and an independently judged paired with-vs-without-skill anomaly-evaluation trial, then record results in docs/verification.md.
