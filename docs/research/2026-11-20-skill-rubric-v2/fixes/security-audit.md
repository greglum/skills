# Hardening fixes: security-audit

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `9.031` | Min score: `2.5`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 8.5
- Deduct -1.5 (`skills/security-audit/SKILL.md:29`): Scanner-report / SARIF triage is a distinct workflow mode promised in docs/workflows.md:13 and SKILL.md:29-32, but 'SARIF' and 'scanner report' are hidden in the body and absent from description.
- Fix: Add 'triage SARIF scanner reports' to security-audit's description (within its 360-character budget).

### M02_sibling_boundaries: 7.0
- Deduct -3.0 (`skills/security-audit/SKILL.md:3`): Overlap pair P133 (review-source vs security-audit, auto-auto): neither description nor body distinguishes general source audits from security threat modeling and vulnerability audits.
- Fix: Exclude general non-security source reviews (review-source) in security-audit's description and add the matching exclusion in review-source.

### M05_token_cost: 8.5
- Deduct -1.5 (`skills/security-audit/examples/scanner-report.sarif:1`): Orphaned unlinked file: examples/scanner-report.sarif is never linked from SKILL.md or references/sarif-ledger.md (line 65 mentions 'The bundled example' without linking it).
- Fix: Link examples/scanner-report.sarif explicitly from references/sarif-ledger.md:65 (and exercise it in test_sarif_review.py).

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/security-audit/SKILL.md:16`): Step 1 lacks an explicit stop/refusal rule when invoked with empty, inaccessible, or non-repository input.
- Fix: Add a one-line stop rule in step 1 to halt and report when no readable repository or supplied SARIF artifact is provided.

### M11_bundled_code: 9.5
- Deduct -0.5 (`skills/security-audit/scripts/test_sarif_review.py:23`): scripts/test_sarif_review.py does not exercise examples/scanner-report.sarif or the 20 MiB MAX_BYTES input guard (sarif_review.py:294).
- Fix: Add tests in test_sarif_review.py running main() on examples/scanner-report.sarif and verifying exit 2 when input exceeds MAX_BYTES.

### M12_portability: 9.5
- Deduct -0.5 (`skills/security-audit/SKILL.md:16`): Step 1 names 'AGENTS.md' specifically instead of generic repository instructions alongside CLAUDE.md.
- Fix: Replace 'Read AGENTS.md' with 'Read the repository's agent instructions' so it reads neutrally across harnesses.

### M13_consistency_composition: 9.5
- Deduct -0.5 (`docs/catalog.md:68`): docs/catalog.md summary omits threat modeling and SARIF triage promised by docs/workflows.md:13 and SKILL.md:3,29.
- Fix: Update docs/catalog.md:68 to mention threat modeling, SARIF triage, and verification/remediation of security findings.

### M16_behavioral_evidence: 2.5
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill has no observable should/should-not trigger trace at the current revision (confirmed in docs/verification.md:87 and references/sources.md:46-47).
- Deduct -3.5 (`docs/verification.md:87`): Bundled SARIF tests pass and an uncontrolled Oct 29 trial ran, but no paired with-vs-without-skill evaluation graded by an independent judge exists at the current revision.
- Fix: Run a 5+ positive / 5+ near-miss negative trigger trace and an independently judged paired behavioral trial, then record results in docs/verification.md.
