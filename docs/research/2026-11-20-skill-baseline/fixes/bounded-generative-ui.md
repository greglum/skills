# Fixes for bounded-generative-ui

Mean 9.25, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 7: In the bounded-generative-ui description, add: 'Not for visual design direction (web-app-design) or AI-look audits (deslop-ui).' In web-app-design and deslop-ui, add one clause routing 'model-selected or generated layouts' to bounded-generative-ui.
- **procedural_clarity** 8.5: Add a short review branch: for an existing feature, check steps 2-4 against the code and report the gaps with file:line. Define Jev in a few words where the reference is linked.
- **completion_verification** 8.5: Change line 15 to require the report to list verified, failed and unrun checks separately, with each one labeled fixture, scripted or captured. Name the deliverable, for example the contract and validator plus the fixed-view fallback.
- **portability** 9: Add policy.allow_implicit_invocation: true to openai.yaml. Add a compatibility line: 'Needs a browser for layout checks; JSON Render and a model provider are optional.'
- **evaluation_readiness** 7: Add evals with 3-5 trigger and non-trigger queries (including the web-app-design and deslop-ui overlap requests). Add one fixture task, such as the support brief in references/json-render.md:9, whose assertions are the step 4 checks. Record one baseline run.
