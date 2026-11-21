# Hardening fixes: polish-animations

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `explicit-only`
- Mean score: `9.156` | Min score: `3.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 9.5
- Deduct -0.5 (`skills/polish-animations/SKILL.md:3`): Explicit-only description omits a 'when NOT to use' boundary distinguishing the full build-and-review loop from single-step motion fixes (`ui-motion`) or read-only audits (`review-animations`).
- Fix: Append a concise exclusion within the 600-char budget: 'Not for fixing one broken transition (ui-motion) or read-only motion audits (review-animations).'

### M02_sibling_boundaries: 7.5
- Deduct -0.5 (`skills/polish-animations/SKILL.md:3`): P016 (animate, polish-animations, auto-explicit, S is explicit-only): polish-animations disambiguates in description, but automatic sibling animate fails to exclude it.
- Deduct -0.5 (`skills/polish-animations/SKILL.md:3`): P072 (find-animation-opportunities, polish-animations, auto-explicit, S is explicit-only): polish-animations disambiguates in description, but automatic sibling find-animation-opportunities omits it from description.
- Deduct -0.5 (`skills/polish-animations/SKILL.md:3`): P108 (polish-animations, review-animations, auto-explicit, S is explicit-only): polish-animations disambiguates in description, but automatic sibling review-animations fails to exclude it.
- Deduct -1.0 (`skills/polish-animations/SKILL.md:3`): P109 (polish-animations, ui-motion, auto-explicit, S is explicit-only): neither description nor body states a routing tie-breaker between polish-animations and ui-motion.
- Fix: Add a boundary against `ui-motion` in polish-animations's description, and add reciprocal exclusions in the descriptions of `animate`, `find-animation-opportunities`, `review-animations`, and `ui-motion`.

### M04_simplicity: 9.5
- Deduct -0.5 (`skills/polish-animations/SKILL.md:51`): Minor repetition: source-identity invalidation rules appear in SKILL.md lines 51-55 and again in references/resume.md, and `plan-only` rules are scattered across five separate locations.
- Fix: Keep the full source-identity manifest rules solely in references/resume.md and consolidate the `plan-only` short-circuit into one block under 'Arguments and authority'.

### M07_procedure: 9.5
- Deduct -0.5 (`skills/polish-animations/SKILL.md:72`): Minor branch rigidity: Phase 1 requires 'a package manifest with a UI framework', which can falsely reject valid static/vanilla web apps that lack a package manifest.
- Fix: Broaden Phase 1's workspace check to 'a web application workspace with interactive UI source for the scope (e.g., package manifest or static HTML/CSS/JS entrypoints)'.

### M08_completion_verification: 9.5
- Deduct -0.5 (`skills/polish-animations/SKILL.md:132`): Minor reporting gap: Phase 8 lists check outcomes as 'passed, failed, or not run', omitting `unavailable` as a distinct status when browser automation or a companion is missing.
- Fix: Update Phase 8 line 132 to report every check distinctly as passed, failed, unavailable, or not run.

### M09_failure_handling: 9.5
- Deduct -0.5 (`skills/polish-animations/SKILL.md:24`): Minor error-path gap: no explicit handling for malformed or out-of-range arguments (e.g. `max=0`, `max=20`, `rounds=0`, or a nonexistent scope path).
- Fix: State in 'Arguments and authority' that out-of-range `max`/`rounds` values or missing scope paths stop with a clear error before starting discovery or preflight.

### M11_bundled_code: 9.5
- Deduct -0.5 (`skills/polish-animations/references/resume.md:10`): Minor Branch B gap: references/resume.md asks the agent to manually hash and reconcile tracked/untracked files, index identities, symlinks, and lockfiles in Markdown state without a small helper script.
- Fix: Either simplify resume manifest tracking to `git status --porcelain` + `git rev-parse HEAD` + `shasum` on owned files, or bundle a small tested manifest snapshot script.

### M12_portability: 9.5
- Deduct -0.5 (`skills/polish-animations/SKILL.md:65`): Lines 65-66 name Claude Code and Codex explicitly for subagents instead of purely capability-based wording (omitting other harnesses like Antigravity).
- Fix: Replace client-specific subagent sentences at lines 65-66 with capability-based wording ('Use native subagents with isolated worktrees when the harness supports them; otherwise run each phase sequentially...').

### M14_writing_style: 9.5
- Deduct -0.5 (`skills/polish-animations/SKILL.md:106`): Phases 1, 4, and 5 pack dense 10-to-12-line prose blocks without sub-bullets, hurting scannability.
- Fix: Break Phases 1, 4, and 5 into concise bullet points separated by decision and exit condition.

### M16_behavioral_evidence: 3.0
- Deduct -2.0 (`docs/verification.md:87`): Explicit-only dual suppression metadata is valid, but there is no live explicit-load invocation trace on Claude Code or Codex at the current revision.
- Deduct -5.0 (`docs/verification.md:87`): No behavioral trial and no behavior-proving bundled script/fixture test suite exist for polish-animations.
- Fix: Record live explicit-load traces on Claude Code and Codex plus a paired behavioral trial (including `plan-only`, missing-companion fallback, and resume drift invalidation) graded by a separate judge.
