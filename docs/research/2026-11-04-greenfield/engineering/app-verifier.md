### app-verifier

**rebuild**, P1, confidence high. Local evidence: `skills/app-verifier/SKILL.md:18`, `skills/app-verifier/SKILL.md:37`, `skills/app-verifier/references/record-shape.md:20`.

**Fresh design.** Build a portable verification-record owner rather than a second generic browser runner. Input is the app, safe fixture routes, required features and available harness. Output is a launch/readiness/feature contract with actual observed end states and source fingerprints. Adapt existing native Claude recipes when they meet it, and produce the same artifact for Codex. Keep a small index plus independently changing feature records; use the project browser rig to execute them.

**Reason and distinct value.** Native recipe capture now overlaps the skill core substantially. The reusable local value is credential-free fixtures, in-page views, observed outcomes, cleanup ownership and drift maintenance across harnesses. A rebuild should retain these and delegate launch plumbing. It must not automatically name a new project skill verify: native name-triggered commit behavior is a separate choice. No evidence here establishes better task quality from replacing the entrypoint.

**Alternatives checked.** [Claude Code bundled run/verify/simplify](https://code.claude.com/docs/en/skills#run-and-verify-your-app): Native run-skill-generator and verify can save reusable per-project launch/check recipes. Documented native feature; not an installed-state or cross-harness test. [Anthropic webapp-testing](https://github.com/anthropics/skills/blob/ca45fc496a3436251f191354091d557da31c15b5/skills/webapp-testing/SKILL.md): Ships a server lifecycle helper plus Playwright examples. Port readiness is not visible feature readiness; no cold project record or fixture contract verified.

**Strongest counterargument.** Native recipes may omit the safe fixture state and per-feature proof this skill enforces. If the project already has a reliable browser harness, the current prose may be cheaper than maintaining an adapter format.

**Preserve.** No real credentials or live data; No driving or stopping foreign servers; Observed readiness distinct from port listening; Preserve regression reporting and feature coverage.

**Acceptance trial.** Reopen the same saved record through Claude and Codex; Reach a dialog and empty/error state without credentials; Change a source route and verify stale evidence is reported; Confirm only processes started by the run are stopped.

**Next step.** Prototype adapter against one real project and synthetic fixtures; only then replace the current procedure.

**Pending-work boundary.** No relevant pending entrypoint change found.
