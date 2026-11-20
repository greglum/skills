# Fixes for security-audit

Mean 8.84, scored at 2ee9068. Back to the [index](../fixes.md).

- **trigger_precision** 9: In the description, name scanner-report triage (for example 'triage existing SARIF scanner reports') and replace 'audit follow-up' with the concrete case, such as reviewing a change against a prior threat model.
- **boundary_clarity** 6.5: In the description, name the nearest sibling: 'Not for defect review of named code without a security focus (review-source)'. In the body, add one routing line that names review-pr, audit-ai-code, review-integration, postgres-investigate and find-bug-variants. Today skills/security-audit/references/sources.md:15 says only 'Existing local review and variant-search owners remain' without naming them.
- **simplicity** 8: Reduce sarif_review.py to the fields triage needs (results, locations, levels, suppressions, execution status) and let unsupported structures be flagged rather than validated. Replace the delivery paragraph with one line deferring to the repository's PR workflow.
- **token_economy** 8.5: State the evidence-limits rule once, at Step 5 or as one core rule, and delete the restatements. Move the trial narrative into the research record.
- **procedural_clarity** 8: Add a short report skeleton with headings matching SKILL.md:118-121 and a default location. Turn scanner-report triage into an explicit branch that lists the steps it runs: SARIF reader, Step 3 challenge, Step 5 close.
- **currency_consistency** 9: Update the docs/catalog.md:65 summary to match the description: audit security boundaries, build or update a threat model, verify and optionally remediate findings.
- **evaluation_readiness** 7: Add an evals set: a small synthetic vulnerable repo fixture with a planted authorization bypass and a decoy guarded path. Add assertions such as: finds the bypass as confirmed, keeps the guarded path as rejected or needs-validation, stays read-only in audit mode, and records coverage gaps. Run a with and without skill comparison and record it.
- **writing_clarity** 8.5: Split the long sentences into short concrete ones with verbs first. Break the AI and external tools lane into a short bullet list below the table.
