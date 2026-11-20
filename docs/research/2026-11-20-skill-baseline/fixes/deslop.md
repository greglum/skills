# Fixes for deslop

Mean 9.00, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 6.5: Add to deslop's description: 'For how a UI looks, use deslop-ui; for docs that are stale against code, use docs-sync; for social drafts, use distribution-draft.' Add 'for copy-only wording use deslop' to deslop-ui's description and 'for wording and AI tells use deslop' to docs-sync's.
- **procedural_clarity** 8.5: Add one line: 'In audit mode, run steps 1-2, read for the non-grep patterns, then report per Completion; skip steps 3-6.' Replace 'file mode' with what to pass humanizer (the file path and register).
- **resource_integrity** 7.5: Add a small fixture with one planted line per strong tell plus a clean file, and a test asserting hits and exit codes 1/0/2; either state 'GNU or BSD grep' in compatibility or replace \b with POSIX-safe boundaries.
- **currency_consistency** 9: Name tells by category rather than section number, or add 'checked against humanizer 3.0.0 on <date>; recheck when humanizer's version changes'.
- **evaluation_readiness** 6.5: Add evals with should/should-not trigger queries (including the deslop-ui, docs-sync and simplify-code pairs) and two fixtures (a slop-heavy README and an i18n catalog with ICU placeholders) with assertions: facts and placeholders preserved, strong-tell count reaches 0 or each hit dispositioned, audit leaves git diff empty.
