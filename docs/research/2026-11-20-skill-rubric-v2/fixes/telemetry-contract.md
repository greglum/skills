# Hardening fixes: telemetry-contract

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `9.344` | Min score: `2.5`
- Blockers: 0

## Metrics below 10.0

### M02_sibling_boundaries: 8.5
- Deduct -1.5 (`skills/telemetry-contract/SKILL.md:3`): P101 (auto-auto) with map-data-source: map-data-source excludes telemetry-contract in its description, but telemetry-contract omits map-data-source in description and body.
- Fix: Add a brief exclusion in description routing unfamiliar data profiling without a sensor contract to map-data-source (within the 37 remaining chars).

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/telemetry-contract/SKILL.md:68`): Step 4 report template does not explicitly require recording the checker command and exit code (0/1/2) or include a concise Done-when finish line.
- Fix: Add checker command/exit code to step 4's report requirements and state a single finish line.

### M11_bundled_code: 9.5
- Deduct -0.5 (`skills/telemetry-contract/scripts/check_contract.py:365`): Edge-case bugs and test gaps: check_contract.py:365 uses `or 0.05` so an explicit rate_tolerance of 0 silently becomes 0.05 (similarly gap_factor: 0 at L230), check_contract.py:242 counts unparseable sensor time as ingest_time_unparseable, and test_telemetry_contract.py does not cover --units or iso8601 timestamps.
- Fix: Replace `or` defaults with explicit `is None` checks and positive/nonnegative validation in validate(), count ingest_time_unparseable only when ingest time fails to parse, and add --units and iso8601 tests.

### M15_freshness_provenance: 9.5
- Deduct -0.5 (`skills/telemetry-contract/references/sources.md:5`): references/sources.md records unverified 7-character short commit hashes and unverified licenses carried over from a research lane rather than verified full immutable commit SHAs.
- Fix: Verify and pin full 40-character commit SHAs and checked license notices for each cited repository in references/sources.md.

### M16_behavioral_evidence: 2.5
- Deduct -4.0 (`docs/verification.md:87`): No observable should-trigger or should-not-trigger invocation trace recorded for this automatic skill at the current revision.
- Deduct -3.5 (`docs/verification.md:87`): Bundled script and planted-defect fixture tests exist (skills/telemetry-contract/scripts/test_telemetry_contract.py), but no paired with-vs-without-skill evaluation graded by a separate judge exists at the current revision.
- Fix: Run and record real-harness trigger traces and an independently judged paired eval on faulty telemetry fixtures in docs/verification.md.
