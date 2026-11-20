# Fixes for encode-correction

Mean 9.19, scored at 2ee9068. Back to the [index](../fixes.md).

- **trigger_precision** 9: Replace the pstack clause with user-intent words such as 'stop agents repeating this mistake'. Rewrite the last sentence as 'Not for a one-off fix unless the user states a rule to enforce.'
- **boundary_clarity** 4.5: Add a 'Not for' clause to the description: 'Implements the fix; to find candidates use retro-guardrails or analyze-agent-history; to record judgment-only standards use learn-taste.' Add a one-line sibling routing note to the body, and have learn-taste name encode-correction for mechanical enforcement.
- **procedural_clarity** 9: State a default sweep range (for example, since the last release or the last N merged PRs, unless the user names one). Give the report as a per-class field list.
- **failure_handling** 8.5: Add a fallback. With no ratchet convention and unfixable existing violations, scope the check to new or changed files when the gate supports it. Otherwise report the class as actionable-but-blocked with the violation count and stop before wiring.
- **evaluation_readiness** 7: Add an evals reference with should and should-not trigger prompts. Add a small fixture: two incidents of one failed invariant (must become one class with a check that fails on the real bad example) and one one-off (must not produce a permanent rule). Give each case gradable assertions.
