# Fixes for write-swift

Mean 9.19, scored at 2ee9068. Back to the [index](../fixes.md).

- **trigger_precision** 9: Replace the last description sentence with a 'Not for' clause that names the UI/design owner (for example a Figma or SwiftUI design skill) and move the preserve-architecture rule into the body.
- **boundary_clarity** 8: Add to the description 'To map or audit lifecycle and event ordering without editing, use state-machine-audit', and at SKILL.md:47 say 'use find-docs for version-specific API lookup'.
- **token_economy** 9: Move the SKILL.md Sources section and the concurrency.md Context7 note into a SOURCE.md or the research doc, leaving a one-line link.
- **progressive_disclosure** 9: At SKILL.md:54 add 'When a test helper is shared between XCTest and Swift Testing, read references/concurrency.md#test-boundaries', or move Test boundaries into its own reference named at the Verify step.
- **failure_handling** 8.5: Add to Verify: run the build once before editing and record pre-existing failures; if the target cannot build here, report source-only findings, which targets ran, and which were unrun.
- **evaluation_readiness** 7: Add evals with should/should-not trigger queries and two or three fixture tasks (shared mutation through a forwarding setter, stale result after await, canceled task returning empty success) with gradable assertions drawn from docs/workflows.md:55.
- **writing_clarity** 9: Rewrite line 13 as 'Make the Swift change in the type that owns the behavior and keep the project's build settings'; rewrite or drop line 65 (for example 'A passing build does not show the skill helped').
