# Hardening fixes: fit-surface

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.875` | Min score: `2.5`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/fit-surface/SKILL.md:3`): Description implies edit-only ('Make one existing web surface fit') and omits read-only audit mode, which is default for unclear requests in the body.
- Fix: Mention 'Audit or fix' (or 'Measure and fix') at the start of the description so read-only layout audit requests route cleanly.

### M02_sibling_boundaries: 8.0
- Deduct -1.5 (`skills/fit-surface/SKILL.md:3`): P020 auto-auto overlap with app-verifier is excluded only in app-verifier's description; fit-surface omits it.
- Deduct -0.5 (`skills/fit-surface/SKILL.md:3`): P079 auto-auto overlap with ui-motion is excluded only in fit-surface's description; ui-motion omits fit-surface.
- Fix: Add a brief exclusion for app launch/verification harness setup (app-verifier) in fit-surface's description, and add a reciprocal fit-surface exclusion in ui-motion.

### M04_simplicity: 9.0
- Deduct -1.0 (`skills/fit-surface/references/measuring.md:29`): Key rules (wrong port, setup screens, in-page tabs, no real-data mutation, static vs interaction scroll handling) are repeated across SKILL.md and references/measuring.md.
- Fix: Keep the concise rules in one owner (either SKILL.md or references/measuring.md) and link to the owning section instead of repeating them.

### M05_token_cost: 9.5
- Deduct -0.5 (`skills/fit-surface/SKILL.md:97`): Link to references/sources.md lacks a conditional loading trigger in SKILL.md.
- Fix: Add a conditional cue on the sources link (e.g., 'Read references/sources.md only when reviewing provenance or updating this method').

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/fit-surface/SKILL.md:89`): Step 7 asks for 'gate results' without requiring command/exit-code receipts or explicitly rolling up Step 6's gate pass condition into a single final completion contract.
- Fix: Require exact gate commands and exit statuses in Step 7 and state the single final finish condition for audit vs edit mode.

### M09_failure_handling: 9.0
- Deduct -1.0 (`skills/fit-surface/SKILL.md:84`): Edit mode lacks a partial-failure or rollback rule when a shared-primitive fix causes a regression in another cell or caller during Step 6 rechecks.
- Fix: Specify reverting or narrowing a fix when Step 6 reveals a regression in another viewport, theme, state, or caller.

### M10_safety_authority: 9.5
- Deduct -0.5 (`skills/fit-surface/SKILL.md:59`): Does not explicitly state that edit mode does not authorize commits, pushes, or dependency installs.
- Fix: Add a one-line authority boundary in Step 5 stating that edit mode does not authorize commits, pushes, or dependency installs.

### M11_bundled_code: 7.5
- Deduct -2.0 (`skills/fit-surface/scripts/collect-surface.mjs:1`): Bundled scripts (collect-surface.mjs and check-browser.mjs) have zero automated tests executed by scripts/verify.sh (check-browser.mjs is a manual Playwright script excluded by test*.mjs).
- Deduct -0.5 (`skills/fit-surface/scripts/check-browser.mjs:78`): check-browser.mjs overwrites existing files in the destination directory despite references/browser-collector.md:29 stating callers should preserve existing artifacts.
- Fix: Add a zero-dependency scripts/test_collect_surface.mjs run by scripts/verify.sh (testing input validation, option checks, and CHROME_PATH rejection with planted defects), and use wx or non-clobbering output paths in check-browser.mjs.

### M13_consistency_composition: 9.5
- Deduct -0.5 (`skills/fit-surface/references/measuring.md:3`): references/measuring.md cites 'step 3' by step number rather than heading anchor.
- Fix: Reference the measuring step by heading name ('Measure the matrix') instead of step number.

### M15_freshness_provenance: 8.5
- Deduct -1.0 (`skills/fit-surface/SKILL.md:36`): Dated harness version limit ('Codex 0.165.0, November 2026') is hardcoded in SKILL.md instead of a dated reference.
- Deduct -0.5 (`skills/fit-surface/references/browser-collector.md:89`): MDN and WAI observation date on browser-collector.md omits the year ('observed October 26').
- Fix: Move the dated Codex 0.165.0 sandbox note to references/browser-collector.md or references/sources.md with a recheck trigger, and add the year to 'observed October 26, 2026'.

### M16_behavioral_evidence: 2.5
- Deduct -4.0 (`docs/verification.md:75`): Automatic skill has no observable should-trigger or near-miss should-not-trigger trace at the current revision.
- Deduct -3.5 (`docs/verification.md:67`): The Nov 4, 2026 harness trial in docs/verification.md is stale (skill changed afterward) and had no without-skill control or independent judge.
- Fix: Run fresh-session automatic trigger traces and a paired with-vs-without-skill evaluation at the current revision with a separate judge, and update docs/verification.md.
