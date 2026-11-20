# Fixes for find-animation-opportunities

Mean 9.31, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 7: Add 'to fix or diagnose existing motion use ui-motion' and a 'not for visual restyling; use deslop-ui' clause to the description, and name polish-animations there as the full loop. Have deslop-ui's description route motion requests to find-animation-opportunities, and review-animations' description route 'what should gain motion' to it.
- **failure_handling** 8: Add a partial-result rule: when the scope cannot be swept fully, list the swept and unswept surfaces in the verdict and offer a narrower scope. Add 'if animate or polish-animations is not installed, hand the ledger to the user as the build spec'.
- **portability** 9: Add policy.allow_implicit_invocation: true to agents/openai.yaml, and a one-line compatibility field (needs source file access; no browser required).
- **currency_consistency** 9: Replace the numbers in step 4 with a pointer to the owning duration bands (animate/references/defaults.md), or name one owner and cite it from the other two skills.
- **evaluation_readiness** 6.5: Add an evals/ file with 3-5 cases: a small fixture UI with one planted teleporting toast, a constant-tier command palette that must be rejected, and a layout-shift jar that must be a non-motion fix. Give assertions on the ledger (row cap, rejected list, file:line evidence, no edits), plus trigger and non-trigger queries against animate, review-animations, ui-motion and deslop-ui.
