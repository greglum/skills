# Fixes for docs-sync

Mean 9.12, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 5: Add a not-for clause to the description, e.g. 'Not for prose style (deslop), recording how to run or verify the app (app-verifier), restructuring agent instructions for agent work (agent-readiness), or a context retrospective (retro-agent-context).' and add matching one-line routes in those siblings' descriptions.
- **token_economy** 9: Fold SKILL.md:38-40 into the mode bullets (keep only 'selection grants no deletion, publication or deployment') and delete SKILL.md:105-106.
- **procedural_clarity** 9: State that scope (change review, full-tree, named files) and mode (audit, edit) are independent axes, and give a short report template: mode, revision, coverage, findings (locator, claim, evidence, disposition, proposed fix), checks by status.
- **failure_handling** 9: Add: 'If harness docs are unavailable, report the loading check unverified'; and 'Without Git, inventory the filesystem and report tracked status unknown.'
- **currency_consistency** 9: Date or correct the 'by-name' wording in docs/verification.md:76; add one line to docs-sync step 1 accepting a handoff of files, claims and source revision from retro-agent-context.
- **evaluation_readiness** 7: Add a small eval set (e.g. evals/cases.md) with the three acceptance trials (changed CLI flag finds inbound docs; dated result stays dated; unrun command reported unrun) plus an audit-stays-read-only case and a should-not-trigger set (deslop, app-verifier, agent-readiness requests), and record one with/without comparison.
