# Fixes for content-marketing

Mean 9.06, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 6: Spend the remaining 60 description characters on routing: 'Not for thumbnails (thumbnail-production), clips (repurpose-long-video), outside-account research (social-research) or disputed numbers (reconcile-metric).' Mention distribution-draft in the body only.
- **simplicity** 9: Replace SKILL.md:32-39 with one line: for outside trends or outliers, use social-research's dated record as an input source.
- **token_economy** 9: State the descriptive-only rule once, in step 4, and cut the generic audience advice.
- **procedural_clarity** 8.5: Name where the review decision goes (for example a dated 'Review decision' section appended to brief.md or a review.md beside the build), and name motion-film and deslop as the film and prose workflows, with a fallback when they are absent.
- **failure_handling** 8.5: At SKILL.md:61 and 69, add 'if unavailable, name it and report the step as not run'. In step 3, add 'if Python 3.10+ is unavailable, deliver hand-written briefs marked unvalidated and report the build as not run'.
- **portability** 9: Add agents/openai.yaml with policy.allow_implicit_invocation: true, and move the needed coverage and limits note into references/sources.md, or drop the pointer.
- **currency_consistency** 9: Add thumbnail-production and distribution-draft as content-marketing companions in packs.json.
- **evaluation_readiness** 8: Add an evals file to the bundle with trigger queries (including the five overlap requests as should-not or route cases) and graded assertions for claim blocking, the opening check and the review decision. Rerun the paired comparison on a held-out input.
