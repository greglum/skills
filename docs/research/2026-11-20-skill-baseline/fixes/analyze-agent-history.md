# Fixes for analyze-agent-history

Mean 9.16, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 6.5: Add to the description: 'For a general retro use retro; to turn verified corrections into rules or checks use encode-correction or learn-taste.' Name encode-correction at SKILL.md:61 and add a reciprocal clause to retro, encode-correction and learn-taste.
- **token_economy** 9: State the output-privacy guarantee once in SKILL.md and once in formats.md; trim sources.md history to the current decision and its recheck trigger.
- **procedural_clarity** 8.5: Add a step: list matched sessions with the same discovery rule (or a --list-matches flag that prints paths locally only on request), and point to the CUES patterns in analyze_history.py for the search.
- **failure_handling** 9: Document exit 1 ('not a git repository') and missing git in SKILL.md with the fallback (pass explicit files instead), or catch FileNotFoundError and map it to a reported status.
- **evaluation_readiness** 8: Add an evals file with should/should-not trigger queries (including the retro, encode-correction, learn-taste and retro-agent-friction pairs) and assertions on the final report shape.
- **writing_clarity** 9: Replace jargon with plain phrases (e.g. 'the same root mistake', 'count-only report'), fix the line wrap, and split formats.md:89-94 into short sentences.
