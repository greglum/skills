# Fixes for motion-film

Mean 8.81, scored at 2ee9068. Back to the [index](../fixes.md).

- **trigger_precision** 9: Add 'video' to the opening clause, for example 'Create, edit, audit, or render videos and films: ...', and stay within the 360-character budget.
- **boundary_clarity** 6.5: Shorten the use-case list in the description to free space under the 360-character budget (it is at 340), then add one routing clause, for example 'UI motion: animate/ui-motion/review-animations; clips cut from long video: repurpose-long-video; thumbnails: thumbnail-production; interactive explainers: system-anatomy.' Mirror these routes in a short 'Not for' line in the SKILL.md body.
- **simplicity** 7.5: Merge the six sources-*.md files into one provenance file (or move provenance out of the installed bundle). Fold the small fragments into their parents: several-films into production, contact-sheets, pair-event-frames and frame-comparison into one review-helpers reference, sources-simulations into the merged provenance file.
- **token_economy** 8.5: Cut the anecdotes to the rule they support, and remove the duplicated naming and focal-point lines from explainers.md, keeping SKILL.md as their owner.
- **progressive_disclosure** 9: In SKILL.md step 5 or 6, add one line naming the bundled helpers (probe_export, contact_sheet, compare_frames, pair_event_frames) with links to their references and a load condition such as 'when the project has no verifier'.
- **procedural_clarity** 9: Turn the step 1 branch reads into a short 'If the film is X, read Y' list or table, and keep the brief-recording sentence as its own step.
- **calibrated_freedom** 9: Scope the multi-draft rule to commissioned or longer narrated films, or make it a recommended option with a reason, and let a short script use a single draft plus the claim check.
- **resource_integrity** 9: Add scripts/test_contact_sheet.py. It should generate a short lavfi clip and assert that the manifest times and page count are correct, that an existing output directory is refused, and that a failed decode leaves no success manifest. Skip the test when FFmpeg is absent, as test_pair_event_frames.py does.
- **portability** 9: Add agents/openai.yaml with policy.allow_implicit_invocation: true. Note the optional deslop/humanizer dependency and its 'report as unrun' fallback in the compatibility field.
- **currency_consistency** 8.5: Give the ffmpeg 9 claim a source, observation date and recheck trigger, or drop it. Add a dated 'Sources and limits' line to remotion.md naming the 4.0.535 observation and when to recheck.
- **evaluation_readiness** 7: Add an evals file with should and should-not trigger queries (including the six overlap requests) and two or three graded task cases, for example an audit of a seeded film with a planted handoff defect and an export with a shortened audio stream. Each case should have named assertions a judge can check.
- **writing_clarity** 9: Rewrite SKILL.md:9-18 as three short mode lines (audit, build/update, render-only), each saying what it changes and where it ends. Split render-review step 4 into sub-bullets for text size, caption placement, contrast and demonstrated actions.
