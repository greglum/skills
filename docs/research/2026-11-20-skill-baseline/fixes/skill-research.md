# Fixes for skill-research

Mean 9.00, scored at b59c6a0. Back to the [index](../fixes.md).

- **boundary_clarity** 8: Add one clause to the description: "Not for lessons from your own work history (learn-taste), learning a new subject domain (learn-domain), or plain file-to-text conversion (extract-documents)." The find-docs pair was checked and is not a realistic collision, so it needs no change.
- **simplicity** 8.5: Cut url-assessment.md down to the URL-specific parts (claim vetting table, independent search, evidence-chain rules). Have it point back to SKILL.md steps 1 and 4-7 instead of restating them.
- **token_economy** 8.5: Delete source-intake.md:28-37. Keep the license and copy rule only in lanes.md source rules and link to it from the other places. Trim url-assessment.md:41-47 to the version-matched docs and Context7 check.
- **procedural_clarity** 9: Give a default window for a first round (for example the last 90 days, or ask). Give a default source count for the new-authors lane.
- **safety_authority** 9: Require the user's approval (or an explicit scope word) before --secondary and before any paid blind-run comparison. Otherwise record the item as NOT RUN.
- **portability** 9: Declare harden-skill as a companion, or add a fallback: when harden-skill is absent, record the change as untested and describe the blind-run check in plain terms.
- **currency_consistency** 9: Add "Observed YYYY-MM-DD" to the x-recovery sources. Keep the tree-hash rule in one owner (authoring.md) and link to it from lanes.md.
- **evaluation_readiness** 7: Add a small evals file with 2-3 seeded scenarios (one URL with a known unsupported claim, one sweep with a planted duplicate rule), each with gradable assertions drawn from the step "Done when" lines, and record one baseline run.
- **writing_clarity** 9: Rewrite x-recovery.md:37 as "No single exit code means every route is exhausted." Split SKILL.md:47-54 into a short bulleted list.
