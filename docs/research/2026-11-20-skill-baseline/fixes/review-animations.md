# Fixes for review-animations

Mean 9.28, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 8: In the description add 'To find where motion belongs use find-animation-opportunities; films go to motion-film.' and in the body add one line routing review-and-fix-everything requests to polish-animations; add 'grade with review-animations' to animate's description.
- **token_economy** 9: Keep the numeric thresholds and WCAG rule in standards.md and have the Block list cite 'standard 4' and 'standard 8'; move the provenance paragraph to a maintainer record or a separate reference not loaded at review time.
- **procedural_clarity** 9: Define the frequency tiers in one line in standards.md (constant, frequent, occasional, rare with examples) and add a default scope in step 1 (for example the working-tree diff, else ask).
- **portability** 8.5: Add a compatibility line naming animate and ui-motion as optional, and make the numbers in standards.md the stated fallback when animate is absent; add policy.allow_implicit_invocation: true to agents/openai.yaml.
- **evaluation_readiness** 7: Add a small evals set: two or three motion diffs with planted Block defects and one clean diff, each with expected verdict and finding IDs, plus should/should-not trigger prompts against animate, find-animation-opportunities and ui-motion.
