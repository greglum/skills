# Implement the mechanism path in system-anatomy

October 30, 2026. Follows the [Teardown boundary assessment](2026-10-30-teardown-boundaries.md).
Greg authorized implementation, review, refinement, push, merge and task-owned cleanup.
Base: `74546b5d794d70d509650c6fb7f4a3d9899d1b4c` on `origin/main`.
Worktree: `teardown-assessment/skills`; branch: `feat/system-anatomy-mechanisms`.
This session owns the branch and its implementation/navigation/research changes. Unrelated
changes in the installed main checkout remain outside the change.

## Result and boundaries

Extended the existing anatomy owner. Added a conditional physical-mechanism reference and
a working slider-crank example with a dependency-free HTML builder. Software anatomy does
not load the new branch. No new skill, rename, mandatory graphics library, shared package,
provider change or installation. Film production stays with the existing film workflow.

The example is a two-dimensional kinematic model, not Teardown's complete 3D runtime. It
provides a useful bounded creation path without requiring a new rendering stack. It does
not establish force, pressure, real-machine dimensions or predictive accuracy. Parameter
values are explicitly illustrative. No general physics engine or universal simulator builder
was claimed or built. Teardown's broader 3D/capture/runtime advantages remain as assessed.

## Changes in their owners

- `system-anatomy/SKILL.md`: routes physical movement and calculated physical quantities to
  the mechanism branch before input or geometry choices; states the optional Node requirement.
- `references/mechanisms.md`: separates illustrative, kinematic and predictive models;
  requires parameter provenance, inputs/constraints, units, valid ranges, assumptions and
  independent numerical checks. Contains the example build command and the film handoff.
- `scripts/slider-crank.mjs`: pure position model with a declared input domain. A 40 mm
  crank and 120 mm rod drive the geometry and all numerical outputs.
- `scripts/build-mechanism.mjs` and `assets/slider-crank/`: one offline HTML artifact with
  native controls, part inspection, reset and a static no-script explanation. Output creation
  is exclusive, preserving an existing artifact. Build and open require no server or install.
- `scripts/test_slider_crank.mjs`: analytical limits, rigid-link invariants through a full
  revolution, rejected invalid inputs, output preservation and installed-path portability.
- README and workflow map: expose the existing anatomy owner and its optional mechanism path.
  Source index and author registry link this record; portable provenance lives in the bundle.

All code, UI, equations implementation and prose are original. Standard slider-crank geometry
is not a novel equation. The Teardown source pin, MIT rights and unreviewed media/asset limits
remain in the assessment and new reference. No upstream implementation, font, prompt or
media was copied; no upstream dependency was installed or executed.

## Review and refinements

Independent implementation review inspected the model, builder, assets and tests. It reproduced
two portability defects: the original direct-entry URL check silently skipped execution through
an installed directory symlink, and a test's URL pathname retained percent escapes in paths
containing spaces. Removed the unnecessary importable/CLI distinction, used `fileURLToPath`,
and added a real copied-bundle/symlink regression. The bundle now builds when installed alone
through a link, including from a path containing spaces.

Independent skill/spec review checked the changes against the assessment and authoring rules.
It found the same path defect and suggested clarifying the standard-equation attribution.
Both are fixed. No separate skill or film ownership expansion was needed.

Independent rendered review inspected desktop, selected-part, narrow equations and touch
captures. It found weak crank-selection feedback because round stroke caps filled short
dash gaps. Selected parts now use visible butt-ended dashes. The control state and readable
explanation accompany the highlight. Final captures and affected checks were refreshed.

Direct source review also applied the frontend, web-interface, prose and UI-pattern guidance.
The example uses the existing graph examples' palette, native controls and one primary figure;
it introduces no new site-wide token system. No cards, decorative charts, automatic tour,
background animation or synthesized performance figures are needed for this question.

## Verification and evidence limits

The artifact was built and exercised in Playwright's headless shell via the configured
`CHROME_PATH`, never installed Google Chrome. Normal OS priority and runner defaults were
preserved. Evidence includes desktop assembly and three part selections, 320 px equations
in reduced and normal motion modes, a 390 px touch interaction and a no-script page.
The private session evidence folder retains final HTML, screenshots, JSON and the runner.

| Check | Result and scope |
| --- | --- |
| Numerical model and builder tests | PASS, four tests; independent limiting values, 361 sampled poses, input domain, overwrite preservation and copied/symlinked bundle |
| Rendered geometry | PASS, tested surfaces have no page/text overflow; measured action targets at least 44 px tall |
| Keyboard and focus | PASS, Home/End/ArrowRight angle changes, Space part selection, visible keyboard focus, reset restores pose and preserves button focus |
| Touch | PASS, part selection and a 15-degree step at 390 px |
| Offline and errors | PASS, no HTTP(S) requests or browser page errors on the exercised output |
| Static fallback | PASS, no-script page keeps the quarter-turn drawing/readings/equations and disables unavailable controls |
| Axe-core 4.10.3 | PASS, zero reported violations on six tested rendered surfaces; not a full accessibility certification |
| Prose/UI scanners | PASS, no strong tells; one unchanged weak prose hit in the existing main skill. Vale has no errors; technical readability and two equation-sentence warnings remain advisory |
| Catalog validator | PASS, bundle metadata, links and portability rules |
| Complete repository verification | PASS, `sh scripts/verify.sh` exit 0, including all bundled suites |
| Native quick validator | FAIL, bundled validator rejects `compatibility`, which this catalog requires and supports; no metadata was stripped to satisfy the narrower parser |
| Blind skill/control comparison and native automatic selection | NOT RUN; no general skill-quality, selection, speed or cost improvement claimed |
| Real-device touch, screen-reader announcements, predictive validation and film export | NOT RUN; emulated touch and screenshot/audit evidence do not establish these |

All three independent reviewers rechecked their final scoped files or captures and reported
no remaining findings. The exact-head local-CI receipt accompanies delivery.
Source, license and privacy review covers the scoped diff. The final delivery gate runs from
a clean pushed head and includes the catalog suites and snapshot/branch secret scans.

## Dispositions and remaining gaps

The assessment's physical-model-contract and bounded mechanism-example gaps are now adopted
within `system-anatomy`. Its general interactive 3D runtime and simulator-to-film capture
gap remain. A new simulator skill and a physical catalog split remain rejected at this scope;
the existing owner handles the selected outcome without new discovery or install contracts.

Recheck the model if equations, dimensions, permitted range, intended use or rendering change.
For broader simulation tooling, start from a concrete requested mechanism and acceptance
contract. For evidence of skill behavior beyond this implementation, explicitly invoke
`/harden-skill skills/system-anatomy`; this implementation did not invoke that audit workflow.

## Process lessons and delivery

Test a skill through its actual installation shape, not just its source path. The independent
review found a failure that a direct checkout run missed. Keep no-script source and live
readings aligned through explicit fallback checks. Two early browser assertions tested driver
semantics incorrectly: programmatic focus did not establish keyboard focus visibility, and
the disabled state belongs to the nested control. Corrected the driver and reran it.
Neither failure justified changing working product behavior.

No recovery, catalog-wide evaluation or unrelated local-tooling rules changed. Merge authority
targets `greglum/skills` only. Public-repository synchronization, deployment and modifications
to unrelated installed copies remain outside this delivery. Task cleanup preserves other
worktrees and any conflicting installed-main edits.

The first commit attempt correctly stopped at the global 5,000-token file cap: both growing
research indexes exceeded it. A separate documentation commit moved their October 26 and
older entries verbatim into linked archives in the same directory. Relative source links
and earlier-archive navigation remain intact. No internal callers used moved heading anchors.
Before/after catalog suites and a byte-for-byte moved-section comparison cover the split;
the implementation commit adds this round's entries to the smaller current indexes.
