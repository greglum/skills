# Fixes for review-source

Mean 8.91, scored at 2ee9068. Back to the [index](../fixes.md).

- **trigger_precision** 8.5: Rewrite the description as 'Audit current source (files, a feature, or a codebase, including unchanged code) for reachable defects... Use when asked to review, audit, or find bugs in named code. Not for ...', and drop the stack-discovery sentence.
- **boundary_clarity** 3: Add one routing clause to the description (e.g. 'For security threat models use security-audit; for a known bug's siblings, find-bug-variants; for edits, simplify-code or delete-first') and a short 'Route elsewhere' list in the SKILL.md intro covering audit-ai-code, state-machine-audit, global-code-review, review-integration, review-pr and review-recent-commits.
- **unique_value** 9: Cut the generic checklist in step 2 to the non-obvious rules (refute against guards and consumers, contract vs shipped runtime, no finding from pattern or count alone) and let the references carry stack-specific checks.
- **token_economy** 9: Delete the duplicated unresolved-contract paragraph from java.md and drop both Origin sections (or move provenance to a maintainer note).
- **procedural_clarity** 8.5: Define a priority scale (e.g. P0 security/data loss, P1 reachable defect, P2 maintenance) with ordering, and state that documentation comes from checked-out sources or an already-authorized docs tool; otherwise record the contract as unverified.
- **evaluation_readiness** 6.5: Add an evals file with should and should-not trigger queries (including the sibling requests above) and two or three small planted-defect fixtures (e.g. a Java borrowed-connection close, a React stale async response) with assertions on the expected findings and on refuted false positives.
- **writing_clarity** 9: Replace 'fingerprints' with a concrete action (e.g. 'recheck the Git revision and file hashes of scoped files') and split the long preservation sentence into short ones.
