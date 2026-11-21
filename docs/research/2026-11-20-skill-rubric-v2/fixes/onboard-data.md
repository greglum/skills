# Hardening fixes: onboard-data

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `explicit-only`
- Mean score: `9.281` | Min score: `3.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/onboard-data/SKILL.md:4`): Description says 'Invoked by name only' without showing the invocation forms (/onboard-data or $onboard-data) or explicitly stating 'for one step alone, use learn-domain or map-data-source'.
- Fix: Add '/onboard-data or $onboard-data' and a concise boundary ('For domain learning or data mapping alone, use learn-domain or map-data-source') within the 600-char budget.

### M02_sibling_boundaries: 9.0
- Deduct -0.5 (`skills/onboard-data/SKILL.md:3`): P096 (auto-explicit, S is explicit) with learn-domain: onboard-data clarifies its orchestrator role in description, but automatic sibling learn-domain omits onboard-data.
- Deduct -0.5 (`skills/onboard-data/SKILL.md:3`): P099 (auto-explicit, S is explicit) with map-data-source: onboard-data clarifies its orchestrator role in description, but automatic sibling map-data-source omits onboard-data.
- Fix: Add brief pointers to explicit-only onboard-data in learn-domain and map-data-source descriptions when both domain learning and data mapping are requested together.

### M04_simplicity: 9.0
- Deduct -1.0 (`skills/onboard-data/references/handoff.md:22`): Child input/output rules (privacy limits -> --no-values, glossary path, prior open questions, and the four meaning statuses) are duplicated between SKILL.md (L50-78) and references/handoff.md (L9-43).
- Fix: Keep sequencing in SKILL.md and move the full per-child payload details solely into references/handoff.md so each contract rule has one owner.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/onboard-data/SKILL.md:45`): Before each child says to continue with independent steps if a child is missing, but Map the data assumes a glossary path from First domain pass without stating the fallback when learn-domain is absent.
- Fix: State in Map the data that the glossary path is optional when First domain pass did not run.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/onboard-data/SKILL.md:36`): Intake does not state an explicit stop/refusal rule if the user supplies neither readable documents nor data locations, or declines read-only confirmation.
- Fix: Add one line in Intake stopping the run if both data locations and documents are missing or read-only scope is not confirmed.

### M13_consistency_composition: 9.0
- Deduct -1.0 (`skills/onboard-data/SKILL.md:106`): Orchestrator hardcodes child script filenames and subcommands (check_domain_notes.py, map_data.py check-claims) that are owned by learn-domain and map-data-source, even though handoff.md already specifies returning child rerun commands verbatim.
- Fix: Remove hardcoded child script paths from SKILL.md:105-107 and rely solely on the verbatim rerun commands returned by each child per references/handoff.md:33.

### M16_behavioral_evidence: 3.0
- Deduct -2.0 (`docs/verification.md:87`): Explicit-only dual suppression metadata is valid (check.py clean), but no live explicit-load trace exists at the current revision.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial, paired with-vs-without-skill evaluation, or bundled test suite exists.
- Fix: Run and record live explicit-invocation traces (/onboard-data, $onboard-data) and a paired orchestration trial covering both happy-path sequencing and a missing companion in docs/verification.md.
