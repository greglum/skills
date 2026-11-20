# Fixes for retro-agent-friction

Mean 9.19, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 7.5: Spend the 7 spare description characters, plus a body line, on the siblings: 'Token cost of instructions goes to retro-agent-context; commit-level breakage to retro-guardrails; a general retro starts at retro.' Add the matching pointer to retro-guardrails' description.
- **simplicity** 9: Split the shared reader so discovery and read_export live in a module this skill copies, and the message extractors stay only in analyze-agent-history.
- **procedural_clarity** 8: In step 6, list the friction version of each recommendation field: a hash and category in place of the bad example, a redacted mechanism summary, and no quoted command. Give the report file pattern, for example reports/<completed_at>.md.
- **resource_integrity** 9: Extend the existing test with one tracked case: a --since window, a blocked store that must return exit 2 with marker_advance null, and a capped backlog that must set marker_advance to the last processed session.
- **portability** 8.5: Name a harness-neutral owner for each fix kind, for example 'the harness's settings file (Claude: update-config; Codex: config.toml)'. State the ~/.agents/state/retro default in compatibility.
- **currency_consistency** 8.5: Add a hook_blocked row to friction.md, or fold that rule into hook_blocking_error. Change 'hook reruns' to 'hook failures' in both descriptions.
- **evaluation_readiness** 7: Add a small evals file with trigger queries for retro, retro-agent-context, retro-guardrails and analyze-agent-history, plus one synthetic-session case with assertions: a one-session group is watch, no paths or quotes appear in the report, and a recurred fix is listed first.
