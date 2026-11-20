# Fixes for retro

Mean 9.31, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 7: Add 'Not for human-correction counts in session history; use analyze-agent-history' to the retro description. Add a 'general retro starts at retro' clause, as retro-guardrails has, to the descriptions of retro-verification, retro-agent-context, retro-agent-friction and analyze-agent-history.
- **procedural_clarity** 8: Define one comparable score: for example, distinct incidents with a stated weight per signal type, plus a tie rule. Add: 'If a top focus is not installed, run the next installed focus in its place.'
- **evaluation_readiness** 6: Add evals or a references/evals file with should and should-not trigger queries (including the analyze-agent-history and single-focus requests) and two or three fixture triage scenarios. Each scenario gets expected top-two focuses and report assertions: no more than 150 lines, no more than 3 action items each with an owner, numbers labeled.
