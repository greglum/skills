# Hardening fixes: map-data-source

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `9.094` | Min score: `2.5`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/map-data-source/SKILL.md:3`): Negative boundary names '(domain-modeling)', which is not a skill in this catalog.
- Fix: Replace '(domain-modeling)' with plain scope text ('codebase domain terms') or an existing catalog sibling name.

### M02_sibling_boundaries: 5.0
- Deduct -0.5 (`skills/map-data-source/SKILL.md:3`): P071 auto-auto overlap with extract-documents is disambiguated only in map-data-source's description.
- Deduct -1.0 (`skills/map-data-source/SKILL.md:3`): P099 auto-explicit overlap with onboard-data is disambiguated only in onboard-data's description.
- Deduct -3.0 (`skills/map-data-source/SKILL.md:3`): P100 auto-auto overlap with reconcile-metric has no tie-breaker in either description or body.
- Deduct -0.5 (`skills/map-data-source/SKILL.md:3`): P101 auto-auto overlap with telemetry-contract is disambiguated only in map-data-source's description.
- Fix: Exclude disputed totals (reconcile-metric) and full project onboarding (onboard-data) in description, and add reciprocal exclusions in extract-documents, telemetry-contract, and reconcile-metric.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/map-data-source/SKILL.md:19`): States that exit 2 means invalid input without explicitly instructing the agent to stop and report the error rather than guessing or converting unsupported formats.
- Fix: Add a brief rule after line 19 stating that on exit 2 (unsupported format, non-UTF-8, or missing source), report the tool error and stop or fall back to declared SQL only if authorized.

### M13_consistency_composition: 9.5
- Deduct -0.5 (`skills/map-data-source/SKILL.md:3`): References a non-catalog skill name 'domain-modeling' in description.
- Fix: Remove the non-catalog skill name 'domain-modeling' from SKILL.md description.

### M15_freshness_provenance: 9.5
- Deduct -0.5 (`skills/map-data-source/references/sources.md:29`): references/sources.md records 7-character abbreviated commit hashes and unverified research-lane notes instead of full 40-character commit SHAs verified against upstream.
- Fix: Replace the 7-character short hashes in references/sources.md with full 40-character verified commit SHAs.

### M16_behavioral_evidence: 2.5
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has no observable should-trigger or near-miss should-not-trigger trace at the current revision.
- Deduct -3.5 (`docs/verification.md:87`): Bundled Python tool and fixture tests pass, but no paired with-vs-without-skill evaluation graded by a separate judge exists at the current revision.
- Fix: Run fresh-session trigger traces and a paired with-vs-without-skill evaluation on a realistic unfamiliar dataset with an independent judge, and record in docs/verification.md.
