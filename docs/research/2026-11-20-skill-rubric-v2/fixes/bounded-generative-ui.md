# Hardening fixes: bounded-generative-ui

- Starting SHA: `372275d8ceeb20203f6ac7859cb1b7ab2b96501a`
- Invocation: `automatic`
- Mean score: `8.594` | Min score: `1.0`
- Blockers: 0

## Metrics below 10.0

### M01_discovery_triggering: 8.0
- Deduct -1.5 (`skills/bounded-generative-ui/SKILL.md:3`): Automatic skill description omits a 'when NOT to use' boundary (e.g., general static web apps or fixed views).
- Deduct -0.5 (`skills/bounded-generative-ui/SKILL.md:3`): Minor synonym gap: omits common user phrasing such as dynamic/adaptive layouts or JSON Render while 83 budget chars remain.
- Fix: Add a brief negative boundary (e.g., 'Not for general static web UI design; use web-app-design') and common phrasing like dynamic layouts or JSON Render within the 360-character budget.

### M02_sibling_boundaries: 7.0
- Deduct -3.0 (`skills/bounded-generative-ui/SKILL.md:3`): Overlap pair P030 (bounded-generative-ui vs web-app-design, auto-auto): neither description nor body distinguishes model-selected component catalog UIs from general web-app design.
- Fix: Add an explicit exclusion in description naming web-app-design for general or fixed web UIs and pair it with a reciprocal exclusion in web-app-design.

### M06_structure_packaging: 8.0
- Deduct -1.0 (`skills/bounded-generative-ui/agents/openai.yaml:1`): Inspector warning codex-policy-missing: agents/openai.yaml has no policy.allow_implicit_invocation value.
- Deduct -1.0 (`skills/bounded-generative-ui/SKILL.md:1`): Missing compatibility frontmatter field despite requiring browser verification in Step 4 and optional React/provider tooling in references/json-render.md.
- Fix: Add policy.allow_implicit_invocation: true to agents/openai.yaml and add a concise compatibility field declaring browser verification and optional provider/React requirements with offline fallback.

### M07_procedure: 9.0
- Deduct -1.0 (`skills/bounded-generative-ui/SKILL.md:3`): Description advertises 'Design, build, or review' but Steps 1-4 assume building a UI and provide no branch criteria or read-only path for a review-only request.
- Fix: Add an explicit upfront branch distinguishing design/build from read-only review requests, specifying what review inspects and delivers.

### M08_completion_verification: 9.0
- Deduct -1.0 (`skills/bounded-generative-ui/SKILL.md:15`): Completion line asks only for 'which checks ran' without requiring explicit separation of passed, failed, unavailable, and unrun checks or unverified limits.
- Fix: Update the finish line to require separating passed, failed, unavailable, and unrun checks (including browser/provider limits) alongside check receipts.

### M09_failure_handling: 7.5
- Deduct -2.0 (`skills/bounded-generative-ui/SKILL.md:13`): Step 4 requires browser checks for facts, source links, keyboard order, narrow layout, and fallback with zero fallback instructions when browser tooling is unavailable.
- Deduct -0.5 (`skills/bounded-generative-ui/SKILL.md:11`): Minor error-path gap: no explicit stop/refusal guidance when source components or trusted data contracts are missing or malformed.
- Fix: Add an explicit absent-browser fallback (complete contract/static checks and report browser/layout checks as unavailable) and a stop path when required app components or data sources are missing.

### M10_safety_authority: 8.5
- Deduct -1.0 (`skills/bounded-generative-ui/SKILL.md:13`): SKILL.md omits explicit confirmation gates for package installs, paid/hosted model provider calls, or data egress (those guards appear only inside the optional references/json-render.md).
- Deduct -0.5 (`skills/bounded-generative-ui/SKILL.md:3`): Minor scope slackness: no explicit read-only guard when invoked for a review request.
- Fix: State directly in SKILL.md that package installs, external/paid model calls, and source edits outside an authorized build require user authority, and that review requests stay read-only.

### M13_consistency_composition: 9.5
- Deduct -0.5 (`docs/catalog.md:20`): Minor terminology drift: SKILL.md advertises 'Design, build, or review' while docs/catalog.md summarizes only 'Build and verify'.
- Fix: Align docs/catalog.md line 20 with SKILL.md so both reflect design, build, review, and verification scope consistently.

### M16_behavioral_evidence: 1.0
- Deduct -4.0 (`docs/verification.md:87`): Automatic skill with no observable should-trigger or should-not-trigger invocation traces at the current revision.
- Deduct -5.0 (`docs/verification.md:87`): No paired with-vs-without-skill behavioral evaluation and no bundled script/fixture test suite.
- Fix: Run and record fresh should/should-not trigger traces across target harnesses and an independently judged paired with-vs-without-skill evaluation covering valid, contrasting, and malformed layouts.
