# Fixes for distribution-draft

Mean 9.31, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 8.5: Add to the description: 'For campaign planning or performance reports use content-marketing; for clips from long video use repurpose-long-video; for researching others' posts use social-research.' Optionally add to content-marketing's and repurpose-long-video's descriptions that post drafts go to distribution-draft by name.
- **procedural_clarity** 9: In step 2, name a default ledger path and format (for example a JSONL file with one record.md object per line). In step 7, link references/record.md as the row shape.
- **calibrated_freedom** 8.5: Add a small deterministic counter script (for example scripts/x_count.py implementing the documented weights and URL length, with a planted over-limit fixture). Have step 4 run it, falling back to 'unconfirmed' when it cannot run.
- **failure_handling** 8.5: Add to step 1: stop and report when ownership is denied, or when the source cannot be read in full. Add to step 7: when the ledger cannot be written, give the user the final text and the unwritten rows, and report the write failure.
- **evaluation_readiness** 6.5: Add evals/ with 3-4 cases. Each case pairs a source with its expected outcome: private-name flag resolved, ledger match stops, X draft over the weighted limit shortened, unknown gate reply re-prompted, no post or sign-in attempted. Record one with/without-skill comparison.
