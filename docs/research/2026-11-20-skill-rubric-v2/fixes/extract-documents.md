# Hardening fixes: extract-documents

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `9.25` | Min score: `2.5`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/extract-documents/SKILL.md:3`): Description includes clear negative boundaries for authoring/browser/vector tasks, but omits close data-pack siblings (`learn-domain` and `map-data-source`) despite 111 unused characters.
- Fix: Append sibling routing within the 360-char budget: 'Not for domain primers (learn-domain) or tabular schema mapping (map-data-source).'

### M02_sibling_boundaries: 7.0
- Deduct -1.5 (`skills/extract-documents/SKILL.md:3`): P070 (extract-documents, learn-domain, auto-auto): only learn-domain disambiguates in description; extract-documents omits it.
- Deduct -1.5 (`skills/extract-documents/SKILL.md:3`): P071 (extract-documents, map-data-source, auto-auto): only map-data-source disambiguates in description; extract-documents omits it.
- Fix: Explicitly exclude domain synthesis (`learn-domain`) and tabular/database profiling (`map-data-source`) in extract-documents's description.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/extract-documents/SKILL.md:67`): Minor reporting gap: step 4 reconciles counts and inspects failures but does not explicitly require reporting verification checks (e.g., manifest checker exit code, OCR/reader checks) separately as passed, failed, unavailable, or not run.
- Fix: Add one sentence in step 4 requiring check receipts (including check_manifest.py exit status and manual fidelity sampling) separated into passed, failed, unavailable, and not run.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/extract-documents/SKILL.md:14`): Minor error-path gap: step 1 does not state an explicit stop/refusal behavior when the requested corpus resolves to zero authorized inputs or an unreadable root directory.
- Fix: Add a one-line stop condition in step 1: if no authorized source exists in the requested corpus, stop and report the missing or out-of-scope target without writing an empty bundle.

### M16_behavioral_evidence: 2.5
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has no observable should-trigger or should-not-trigger trace at the current revision.
- Deduct -3.5 (`docs/verification.md:87`): Bundled manifest checker tests exist (scripts/test_check_manifest.py), but no paired with-vs-without-skill extraction run graded by a separate judge exists at the current revision.
- Fix: Run a 5+ positive / 5+ near-miss negative trigger suite and a paired behavioral extraction eval (mixed PDF/CSV/scanned image/unsupported file corpus) graded by an independent judge.
