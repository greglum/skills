# Fixes for audit-ai-code

Mean 8.94, scored at 2ee9068. Back to the [index](../fixes.md).

- **trigger_precision** 8.5: Swap most of the tendency list for two or three user-intent triggers (review agent-written changes before committing, fix confirmed AI-authoring defects on request). Keep a short gloss of the defect classes.
- **boundary_clarity** 4: Add one routing clause to the description, for example 'For a verdict on a PR or pending changes use review-pr or review-pending-changes; for standards or over-engineering review use global-code-review; to delete layers use delete-first; for whole-system security use security-audit'. Have global-code-review and delete-first name audit-ai-code for AI-authoring defects in changed code.
- **unique_value** 9: Trim the generic entries to their AI-specific angle, or make each Confirmed-when clause name the AI-typical form of the defect, so every entry adds knowledge the agent lacks.
- **procedural_clarity** 8.5: Define the score with anchors, for example 90+ when the Confirmed-when clause is fully satisfied with caller evidence read, 70-89 when it is satisfied with one assumption named, and below 70 when it is unverified. Or replace the score with a confirmed/unconfirmed rule tied to the Confirmed-when clause.
- **failure_handling** 8.5: Add: 'If a gate fails after a fix, stop applying further fixes, report the failing gate and the fix that preceded it, and leave the remaining findings as report-only.' Add: 'If the remote HEAD cannot be resolved, report it and ask for --base.'
- **evaluation_readiness** 6.5: Add a small evals reference: a few planted-defect diffs (for example a one-caller wrapper, a select-then-insert race, a mirrored-state effect, and a clean diff that must report 'no tendency confirmed'), each with expected tendency IDs. Add should/should-not trigger prompts against global-code-review and review-pending-changes.
