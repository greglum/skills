# Fixes for ui-motion

Mean 9.12, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 6: Add to ui-motion's description: 'Not for whole-app polish loops (polish-animations), viewport or keyboard fit (fit-surface), redesigns (web-app-design), or non-visual state-machine bugs (state-machine-audit).' Add a line routing existing-motion fixes to ui-motion in the animate, find-animation-opportunities and state-machine-audit descriptions.
- **token_economy** 8.5: Keep the suspension and teardown rule only in performance.md step 3. Have SKILL.md step 4 and rendered-review.md point to it. Merge the two performance links into one load condition.
- **procedural_clarity** 9: Add a branch to step 1: 'If the request reports stutter or dropped frames, run references/performance.md before step 2.' Give step 6 a short fixed report skeleton for each mode.
- **portability** 9: Add agents/openai.yaml. Add compatibility: 'Needs source access and a browser that can run the app; axe-core and design-reference-library MCP optional; without a browser, deliver a source-only audit with rendered acceptance marked unverified.'
- **currency_consistency** 9: Add one dated sources.md entry for the reference table, listing each product, its observation date, its license status and a recheck trigger. Or trim the table to the dated sources.
- **evaluation_readiness** 6.5: Add evals/ with 3 to 5 cases: an overlay whose exit callback never fires after motion removal, a non-retargeting toggle, a stuttering drawer with transition: all, an audit-mode request that must change no files, and a should-not-trigger 'add a new animation' request. Give each named assertions, and record one with-and-without run.
- **writing_clarity** 9: Rewrite SKILL.md:31-32 as 'If the repo allows a runtime only for films or demos, do not use it in app UI.' Split rendered-review.md:17-19 into plain steps that say what to drag and what to look for.
