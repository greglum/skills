# Fixes for retro-agent-context

Mean 9.09, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 6: Add one clause to the description: 'Not for session token waste (retro-agent-friction), a general retro (retro) or fixing one skill (harden-skill).' Ask docs-sync, agent-readiness and retro-guardrails to name this skill as the place for a windowed context retro.
- **procedural_clarity** 9: Add 'A one-off run with no window uses --days 30 without --start-tracking' to step 1.
- **failure_handling** 9: Add to steps 2 and 3: 'On exit 1, report the error and the step it blocked. If the inventory still ran, deliver an inventory-only report; otherwise stop.'
- **resource_integrity** 8: Extend test_context_inventory.py with planted cases: a broken @import, a dead link and a byte-identical mirrored SKILL.md. Add or point to a test for the shared collector. Fix the docstring to say 'GraphQL queries in batches of 20'.
- **currency_consistency** 8.5: Keep the recommendation field list only in ledger.md, and have step 6 point to it plus the measure addition. Have each receiving skill name the input it accepts from a retro handoff.
- **evaluation_readiness** 7.5: Add an evals file with 3 to 5 cases on a small fixture repo, with gradable assertions. Cover: a Codex chain over 32 KiB is confirmed with no second incident; one drift commit becomes watch; a one-off run writes no state; and a run without gh caps findings at candidate. Record one with-and-without run.
