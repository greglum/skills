# Scenario skills: media workflows and Blender tooling

November 2, 2026, America/Los_Angeles. Focused local harvest from the supplied
[repository](https://github.com/scenario-labs/skills), not a catalog-wide sweep.
Base `main`: `74546b5d794d70d509650c6fb7f4a3d9899d1b4c`.
Branch `research/scenario-skills-20261102`, isolated worktree `skills-scenario-20261102`.
This Codex session chose the changes on that branch. Unrelated dirty files in the shared
checkout and existing worktrees were preserved. Initial harvest stopped before publication;
the later delivery authorization and review are recorded below.
State and validation logs are in the external `skill-research-scenario-20261102` scratch directory.
Window: the supplied snapshot through this observation.

## Result and limits

Useful source with two distinct dependencies: hosted Scenario generation and local application
toolkits. The Blender export/audit machinery provides capabilities the catalog does not ship.
Added one bounded functional slice, an offline GLB inventory, and two procedural refinements:
reference contribution checks in thumbnail-production and draft finalization in motion-film.
These changes do not supply hosted generation, mesh repair or Blender export round trips.

The source's seven-day draft deadline should not become a universal rule. Current BytePlus
documentation gives newer draft IDs a longer lifetime. Scenario's wrapper behavior was not
tested, so the local procedure requires checking the chosen service's deadline.

No upstream code, prompts, screenshots, models or sample media were copied. The initial harvest
ran no installation, account connection, provider invocation, paid generation, existing-scene
mutation, commit, push or publication. The GLB tool was tested on synthetic files. Generation quality,
automatic skill selection, installed state and behavioral benefit versus a control remain
unverified. Explicitly invoke `/harden-skill skills/motion-film` or
`/harden-skill skills/thumbnail-production` for those skill comparisons.

## Method, coverage and rights

The parent performed source retrieval, independent search, capability comparison, owner
refinement and edits. No worker agents or four catalog lanes ran. A fresh catalog would keep
provider adapters separate from portable production methods; extending existing media owners
avoids importing a second media catalog and its sibling-install dependencies.

The upstream snapshot is
[`7f4b801c7248d51b093ec365aceb114bd06139e6`](https://github.com/scenario-labs/skills/tree/7f4b801c7248d51b093ec365aceb114bd06139e6),
committed October 31, 2026, 00:53:09 +01:00. Its LICENSE is MIT, copyright Scenario Inc., 2026.
This licenses the repository material, not connected services, model weights, tutorial media
or reference pictures. Living-page reuse rights below were not assessed; prose and code here
are original synthesis. Source inspection establishes implementation, not successful execution.

| Source | Inspected scope and limits | Consequence |
| --- | --- | --- |
| Pinned README and LICENSE | README catalog and linked destination inventory; full license | Two execution families, rights and coverage boundary |
| `skills/scenario/SKILL.md` | Core discovery, schema, pricing, jobs, download, scope and failure guidance | G1, R1; hosted tools are external prerequisites |
| `skills/scenario-multi-reference/SKILL.md` | Full procedure, reference roles, conflicting contributions, consumed-input metadata, leak review | A1; model-specific claims stay provisional |
| `skills/scenario-seedance-drafts/SKILL.md` | Full procedure, draft IDs, review, completion, cost examples and expiry | A2; no prices or deadlines transplanted |
| `skills/dcc/blender/README.md` | Status, sibling imports, provenance, reported tests and known limits | G2; reported evaluations not reproduced |
| `skills/dcc/blender/scenario-blender-export/SKILL.md` | Full procedure, exports, scale, maps, LODs, engine handoff | A3/G2 |
| Same bundle, `scripts/bx_export.py` | Imports, preset table, compare/round_trip/glb_summary implementations and other entrypoint inventory | A3/G2; not a complete source or security audit |
| `scenario-blender-expert/scripts/bx_audit.py` | Entry points and selected deliverable checks, not every algorithm | G2; delivered topology/scene auditing exists |
| Upstream `tests/scenario-blender-expert` | Test filenames and family evidence descriptions only | Tests exist; their reported outcomes remain author claims |
| Scenario MCP docs | `model_run` and troubleshooting sections for schemas, cardinality, cost and asset IDs | Same-vendor implementation corroboration, not independent quality proof |

The [link ledger](2026-11-02-scenario-links.tsv) accounts for all 196 unique Markdown/HTML
link destinations in the pinned README, including 174 skill/family destinations. It marks
individual bundles inspected, deferred, partial or navigation. README descriptions do not
establish full bundle coverage. Decorative badge images and the logo were excluded from
technical evidence. Product pages, profiles, installer menus, release notes, the installer
feature issue, contribution/specification branches and most specialized bundles were deferred
or classified as navigation. No recursive internet-wide coverage is claimed.

For adopted claims, evidence dependencies were followed into the exact source files and the
independent primary references below. Unreviewed tutorial/video sources behind DCC families
do not support an adoption or performance conclusion here. A prior Scenario X assessment
remains separate: this repository URL does not recover that post, its media or its claims.
The preceding eval report's unrun media and blind comparisons were inherited as unrelated
recheck items, not silently marked complete.

## Claims and independent research

| Source claim or review question | Supporting and contrary evidence | Verdict and local consequence |
| --- | --- | --- |
| Multiple references can contribute different subjects, settings or styles | Scenario gives a concrete role-and-output check; Google's composition and style examples independently show those distinct uses | Supported as a workflow, not a guarantee; A1 |
| Review question: do one-job references, fixed order and negative wording always prevent leakage? | No inspected comparative evaluation establishes universal effectiveness. Google gives examples rather than such a rule. An OpenReview search lead was blocked by browser verification | Unverified universal recipe; X1. Keep contribution checks, resolve conflicts and inspect actual inputs |
| Draft completion refers to a prior draft rather than a new prompt run | BytePlus creation docs independently describe a draft task input and finalization path | Supported documented feature, execution unrun; A2/G1 |
| Source qualifies draft savings by discarded takes and states seven-day expiry | The cost qualification is explicit. Current BytePlus draft/response sections distinguish creation-time validity; Scenario wrapper expiry not verified | Retain conditional cost reasoning; reject a universal deadline in X2 and check the selected service |
| Exact schema and payload pricing are available in Scenario | Scenario MCP docs confirm parameter/cardinality lookup and a no-job cost-estimation mode | Documented vendor behavior, not independently reproduced; R1/G1 |
| A GLB may require extensions or separate resources | Khronos specification sections 3.12 and 4 independently establish both possibilities | Supported; A3 inventories those declarations without loading resources |
| Review question: does export or inventory prove delivery readiness? | Source requires re-import comparison; Khronos validator covers much more than metadata extraction | No; A3 reports INSPECTED only, G2 remains |
| Review question: do reported wins establish universal production benefit? | Blender family reports limited written/live cases and known application limits; original evaluations were not reproduced | General benefit unverified; X3. Do not erase observable tooling advantages |

Primary corroboration, observed November 2, 2026:

- [Google image prompting](https://blog.google/products-and-platforms/products/gemini/image-generation-prompting-tips/),
  Google DeepMind product team, August 26, 2025, creative-composition and style sections.
  Independent of Scenario; vendor examples, not a controlled multi-reference study.
- [BytePlus creation API](https://console.byteplus.com/ark/region:ap-southeast-1/docs/create-video-generation-task-api),
  draft input, draft mode and response sections. Current page distinguishes seven-day older
  IDs from fourteen-day IDs created at or after October 28, 2026, 10:00 UTC+8.
  Context7 `/websites/byteplus_en_modelark` was resolved and queried; a generated endpoint
  snippet and older seven-day text were less reliable than the actual current primary page.
  No API request was made; Scenario wrapper expiry and billing remain unverified.
- [Scenario model_run](https://mcp.scenario.com/docs/tools/model-run) and
  [troubleshooting](https://mcp.scenario.com/docs/troubleshooting), living service docs.
  Supports documented workflow only, not independent safety or effectiveness.
- [glTF 2.0 specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html),
  Khronos 2.0.1, rendered source revision `8e798b02d254cea97659a333cfcb20875b62bdd4`,
  sections 3.12 and 4; [validator README](https://github.com/KhronosGroup/glTF-Validator),
  resource and extension checks. Supports container inventory while separating full validation.

Searches covered Scenario tools/schema/cost; independent multi-reference composition and
failure findings; BytePlus draft identity, validity and completion; and Khronos extension and
resource validation. Search found no usable independent reproduction of Scenario's quality,
universal reference-order rule or Blender benefit claims. The
[OpenReview PDF lead](https://openreview.net/pdf/75e252d15be35f751dd546e43c0cb49df700b5d9.pdf)
was UNAVAILABLE behind browser verification and was excluded from adoption evidence.

## Capability comparison and dispositions

| ID and outcome | Source mechanism | Local owner and runnable coverage | Decision |
| --- | --- | --- | --- |
| A1: compose references without importing unwanted identity or branding | Multi-reference roles, consumption metadata and output checks | thumbnail-production had likeness/privacy checks but no explicit per-reference contribution review; image generation remains supplied by the task's available tool | Adopt procedural refinement; no image adapter built |
| A2: preserve a selected draft through finalization | Draft asset/job ID, completion route and whole-route cost examples | motion-film generated-plates had accepted-file identity and seed limits but no draft/derivative distinction | Adopt procedural refinement; service execution remains G1 |
| A3: inspect exported GLB loader dependencies and declared animation data offline | `bx_export.glb_summary` | New `python3 skills/motion-film/scripts/inspect_glb.py <asset.glb>`; original stdlib inventory of container, extensions, images, external references, skins, morph primitives and animations | Adopt working bounded slice; synthetic CLI proof, no Blender dependency |
| G1: discover, price, run and finalize generated media reproducibly | Scenario-hosted schemas, jobs, assets, completion and error handling | motion-film/thumbnail-production give instructions and use task-supplied tools; no portable Scenario adapter or credentials flow shipped | Gap: service-specific execution machinery absent |
| G2: audit, repair and round-trip a 3D asset in its engine | `bx_audit.deliverable`, `bx_export` presets/comparison/extra_maps/LODs/collision | motion-film mesh procedure plus new metadata inventory; no bundled Blender gate, exporter, re-import runner or repair implementation | Gap: inventory does not close scene/export parity |
| R1: preserve budget, actual inputs, qualified playback and editable exact labels | Core Scenario loop and draft-review guidance | motion-film production/generated-plates/render-review; existing probe_export, compare_frames, pair_event_frames and contact_sheet commands | Retain existing scope; other than A2, refinement pass found no further justified rule |
| R2: protect photo rights, confidential inputs and upload/publication authority | Core scope and lifecycle guidance | thumbnail-production Photos and face references/Produce and inspect; motion-film production contract | Retain existing guards; no new connection or approval ceremony needed |
| X1: mandate reference counts/order, forbid retouching, or require one particular model | Upstream opinionated prompt examples | Conflicts with task-specific controls and existing image-edit workflow | Reject universal rule; keep supported acceptance check in A1 |
| X2: copy a fixed deadline or advertise automatic cost savings | Source's deadline and example CU arithmetic | Current provider contracts and total planned work determine actual result | Reject fixed policy; A2 preserves current-contract lookup |
| X3: install all families or claim production quality from reported wins | Large provider/DCC/game-engine catalog and family evaluation claims | No requested engine project, selected provider, account or comparable local trial | Reject blanket adoption/quality conclusion; keep functional G1/G2 visible |

Three adoptions, two gaps, two retained candidates, three rejected candidates.
Owner inspection also covered motion-film's production contract and imported-mesh source notes,
thumbnail delivery and photo handling, the workflow map, authoring/curation and existing media
scripts. No description defect or new independent skill boundary was established.

G1 next action: identify an actual generation task, provider/project and authorized input/spend
scope. Extend the existing production owner with a service adapter only when that task needs it.
The smallest complete path discovers the schema, quotes the full route, starts once, resumes
returned job IDs, saves the selected original and finalizes by original identity. Acceptance
needs a synthetic authorized provider trial with lost-response, expiry, output and cost checks.
Tradeoff: adapting MIT instructions is cheap; owning an authenticated adapter adds API churn
and service tests; using the existing hosted MCP avoids duplicating its backend. No decision
or connection is required just to keep this research result.

G2 next action: name a Blender asset and target loader/engine. A bounded extension could adapt
the licensed audit/export subset with notices rather than duplicate the entire expert family.
It needs the selected application version, synthetic asset and task-owned export directory.
Acceptance: planted lost-texture/scale/animation defects are detected, valid round-trip retains
required properties, source scene is preserved, and target import is measured and rendered.
Blender API maintenance and real application fixtures make this larger than the offline slice.
Do not report topology repair, round-trip fidelity or engine compatibility from the inventory.

## Applied changes and verification

- thumbnail-production: inspect each reference's requested and unwanted contributions, and check
  actual inputs before blaming prompt text. A1; original prose, no provider/authority change.
- motion-film/generated-plates: preserve original draft identity/deadline and compare all draft
  and finalization costs. A2; no hard-coded model, count, price or expiry.
- motion-film/material-3d and `scripts/inspect_glb.py`: wire the new offline inventory into mesh
  intake. A3; validates container framing and extracts declarations without reading referenced
  files, contacting a service, modifying the asset or claiming glTF validity.
- Research index and author registry record this assessment; README routes readers to portable
  inventory/source notes. Following the curation guide's public-archive boundary, README links
  the shipped notes rather than the excluded private report. The destination ledger records
  deferred source branches.

Initial harvest validation is recorded below. Automated tests establish the asserted
synthetic boundaries only. The new tests meet the maintenance-value bar: a compressed or
externally dependent asset must not be treated as standalone/ready, and a truncated container
must not produce a seemingly complete inventory. They exercise the real CLI and malformed files.
No existing test was weakened, deleted or skipped.

| Check | Result |
| --- | --- |
| `sh scripts/verify.sh` | PASS, exit 0; 51 skills, zero catalog errors, 186 Python tests in one full run |
| Focused `test_inspect_glb.py` | PASS, two tests; real CLI inventory and four malformed-container cases |
| Manual malformed/missing-file CLI checks | PASS; ERROR exit 1 and UNAVAILABLE exit 2, respectively |
| `git diff --check` | PASS |
| `gitleaks dir . --redact --no-banner` | PASS, no findings |
| Bundled generic `quick_validate.py`, both changed skills | FAIL: rejects pre-existing `compatibility` frontmatter; repository checker accepts it; metadata preserved |
| Blind/control, installed-state, real application/provider checks | NOT RUN |

The full suite emits expected fixture error messages while testing failure handling; its
producer exit is 0. Documentation-only result recording does not invalidate the tool tests;
catalog/link checks and secret scanning are refreshed after that record edit.

## Process lessons

- The large README and combined shell output exceeded display budgets. Relevant clipped
  sections were recovered in bounded reads before conclusions. Use normalized table rows and
  separate source ranges when a catalog has long Markdown tables.
- Context7 was useful for discovery, but its synthesized endpoint and old validity text needed
  rechecking against the current primary page. No endpoint was copied or called.
- Source docs, shipped code, reported upstream tests and local synthetic proof answer different
  questions. The GLB slice closes inventory only; the deeper Blender tools remain explicit gaps.
- A multi-file patch failed on a line-wrap mismatch before applying. The exact owner line was
  reread and the patch rebuilt. No unrelated files were changed.

No repeated new process lesson was established. Existing intake and capability rules cover
these distinctions; the research skill's execution path was not changed.

## Not done and recheck triggers

- NOT RUN: upstream tests, live Blender/engine checks, hosted generations and model comparisons.
  Recheck when G1/G2 has a concrete task and authorized environment.
- NOT RUN: blind skill/no-skill runs and independent grading for A1/A2/A3's agent procedure.
  The inventory CLI has synthetic proof; procedural benefit remains untested.
- UNAVAILABLE: the OpenReview paper lead. Recover the original before citing its findings.
- Unverified: exact Scenario wrapper expiry, current model counts, provider pricing, reported
  Blender wins and tutorial-derived quality. Recheck the exact version and live contract before use.
- Deferred: most linked skill bundles and their tutorials. Review the relevant bundle if a
  later request needs its actual implementation; the link ledger preserves this boundary.
- Delivery: Greg subsequently authorized review, refinement, push and merge to private
  `greglum/skills`. Main refreshed to `1f899c3ba44aa5b616714243593ebf8db9c0ae73` before
  final validation. Three insertion conflicts retained both rounds and the newer index archives.
  Independent standards and correctness reviews found no consequential code defect; the scope
  review corrected attribution of reviewer questions. The GLB output now names raw primitives
  directly and serializes once. Exact-head CI, merge and final state are recorded with the PR.
  Public snapshot publication, installation and provider/application trials remain outside scope.
