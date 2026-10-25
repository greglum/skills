# Native diagram machinery and functional-gap research

Observed October 25, 2026. Status: original local implementation and checks, no publication.
Branch: `main`. Initial base: `e1a7274fe3f0fec2629eb4864759472e4f1d5792`.
The shared checkout advanced to `65fd797b34c0e5b9342b985aa3722b61a1d10055` during this work
through another task's commits. This task made no commit. Existing unrelated edits and the
concurrent Portlock report were preserved. The author registry's moved Archify section was
followed to its new owner rather than restored over the concurrent reorganization.

## Correction and authority

The user explicitly requested native machinery and a stronger research workflow after the
[Archify assessment](2026-10-25-archify.md). That assessment treated checking a feature as
partial local coverage of providing it. The important missing capability was the reusable
renderer/viewer, not only a few diagram-writing rules. Lack of a controlled quality comparison
did not erase Archify's observable functional advantage.

This follow-up implements the bounded local graph path and updates research selection,
comparison and reporting. It does not install Archify, import its runtime, refresh its pin,
change providers, edit global memory, commit, push or publish. Local source changes are already
visible through the existing installed symlinks; no installer was run. Automatic selection in
a fresh harness session has not been exercised.

A fresh design keeps one diagram owner with a small validated graph model and native browser
controls. Rebuilding a separate general-purpose diagram editor would add ownership without
serving this request. The runtime uses Node's standard library at generation time and native
SVG/DOM/Canvas in the browser. It has no runtime packages, server, CDN assets or telemetry.

## Capability comparison

Upstream identity and MIT license remain those recorded in the original assessment:
[`25cf37080fc8b1dbe758a4efc3935b55f3327083`](https://github.com/tt-a1i/archify/tree/25cf37080fc8b1dbe758a4efc3935b55f3327083).
Upstream documents and selected source were inspected there; its runtime was not executed.
Own code was written from the required outcomes, without copying upstream code, templates,
assets or prompts. No new external research lane was needed for this direct user correction.
The browser export uses the native contracts documented by MDN for
[Canvas PNG encoding](https://developer.mozilla.org/en-US/docs/Web/API/HTMLCanvasElement/toBlob)
and [SVG serialization](https://developer.mozilla.org/en-US/docs/Web/API/XMLSerializer/serializeToString),
living pages observed October 25, 2026. These establish APIs, not comparative effectiveness.

| User outcome | Archify at inspected pin | Local before this follow-up | Local after this follow-up |
| --- | --- | --- | --- |
| Reusable graph authoring model | Typed renderer input documented | Diagram prose and general source ledger only | Implemented: `graph-model.mjs`, strict versioned JSON input |
| Standalone interactive map | Viewer and generated HTML documented | No shipped graph viewer | Implemented and browser-exercised: `draw-graph.mjs` plus bundled SVG/viewer assets |
| Search and component details | Viewer documented; selected code inspected | Instructions to verify search | Implemented: label/ID/kind/detail/source search, inspection and inert source locators |
| Upstream/downstream and route | Authored graph traversal mechanism inspected | Verification guidance only | Implemented: cyclic directed reach, one shortest route, disconnected/no-route feedback |
| Before/after review | Architecture Delta documented | Manual stable-identity ledger | Implemented: visible snapshots and added/removed/changed/moved/rewired/rerouted ledger |
| Portable static exports | Image/SVG/WebM documented; no upstream trial | Available renderer chosen per task | Implemented and downloaded: active-state SVG and exact 2400 × 1260 PNG |
| Browser and input checks | Upstream automated gates documented | General instructions, no bundled graph gates | Implemented: schema/identity/reference/geometry rejection, contract tests and optional browser checker |
| Rich specialized modes, video and layout features | Broader types, recording and viewer functions documented | No equivalent runtime | Still partial: native graph maps only; gaps below remain explicit |

This establishes functional progress on the listed path. It does not establish full Archify
parity, better visual quality, speed, reliability across repositories or model effectiveness.

## Delivered owners

- `skills/diagram-design/scripts/graph-model.mjs`: validation, search, directional traversal,
  shortest directed route and stable-identity comparison. No execution or impact inference.
- `scripts/graph-svg.mjs`: original SVG layout with labeled conditions, visible types and
  change marks. Rejects node overlap, labels on nodes, overlapping edge labels and paths
  through unrelated nodes. It does not solve arbitrary graph layout or guarantee no crossings.
- `scripts/draw-graph.mjs`: CLI and standalone HTML generation with a hashed script policy,
  escaped graph text, no remote loads, protected inputs and explicit forced replacement.
  Failed validation/rendering keeps an existing artifact intact.
- `assets/graph-viewer.js`, `graph-export.js`, `graph.css`: keyboard-accessible local controls,
  state restoration, snapshot inspection, responsive comparison and native image export.
  Detail panels and the full evidence ledger stay in HTML; static exports retain graph scope,
  selected state, revision and legend. No-script output preserves the figure and ledger.
- `references/interactive-graphs.md` and the skill description: actual commands, input contract,
  limits and proof requirements. Static Mermaid/SVG remains available. Search/tracing now has
  an owned implementation rather than a route to unspecified external tooling.
- `examples/diagram-pipeline*.json`: nine-component synthetic fixture based on the new source
  owners, with source locators and a before snapshot. This is a workflow illustration, not a
  historical observation that all those files existed in a previous revision.

The original prose about static-only ownership was updated in the skill, fidelity reference,
composition provenance and workflow navigation. No new skill name or duplicate runtime owner.

## Research workflow changes

`skill-research` now reaches `references/capability-comparison.md` in both the catalog and URL
paths. A source/local matrix distinguishes implemented, partial, instructions-only, absent
and unverified behavior. A retained feature needs local implementation evidence at the stated
scope; a model's ability to build something on demand is not shipped tooling.

Useful gaps get an owner, missing machinery, smallest complete build, maintenance cost,
acceptance and next action. Bounded local improvements can include code and assets within
existing authority. Larger work names the actual blocking decision or dependency. Assessment-only,
installation, provider, billing and publication boundaries remain. The lane briefs apply the
base-model/no-op question to procedural ideas, rather than using it to dismiss useful tools.
The report format, curation guide, README and source/author indices were updated together.

The gap comparison belongs to research selection and harvest. Existing skill evaluation and
blind-control ownership remain with harden-skill and the authoring guide. No implicit hardening
run was introduced. The direct user correction justified this change without waiting for two
rounds to repeat the same mistake.

## Validation

- PASS: catalog checker, 40 skills and zero errors.
- PASS: all six catalog Python suites, 78 Python tests including the graph-suite wrapper.
  The wrapper runs five Node contract checks for directed reach/route, comparison identities,
  invalid input, injection resistance and preservation of existing artifacts on failure.
- PASS: real isolated Chrome browser checks with network unavailable. Search, empty results,
  keyboard selection and retained focus, upstream/downstream, route/no-route, state restoration,
  reset, snapshot switching and visible version changes were exercised.
- PASS: actual SVG and PNG downloads. PNG header is 2400 × 1260; SVG retains active route
  and snapshot, with no executable script. The exports were opened separately; SVG geometry/selected styles and PNG intrinsic size were
  checked. The PNG was visually inspected.
- PASS: SVG text bounds, measured text/essential-stroke contrast, page overflow at 1440/390,
  controls at least 44px high, and full side-by-side panes at 1800.
- PASS: axe-core 4.10.3 WCAG A/AA automated checks at narrow width. Axe was downloaded into
  temporary verification space; it is not a dependency of generated artifacts or the skill.
- PASS: no-script diagram/ledger, inert hostile detail/source strings, no outgoing HTTP requests
  and no page exceptions in the checked fixture.
- PASS: scoped Gitleaks scans and whitespace checks. The catalog private-name check is included
  in the owning checker. Source review used frontend-design, Ponytail, writing-for-agents and
  the vendored Web Interface Guidelines, with project rules taking precedence.
- NOT RUN: blind paired skill/control comparison, fresh-harness automatic selection, Firefox,
  Safari, assistive-technology testing and comparative Archify runtime/quality/performance.
  Run `/harden-skill skills/skill-research` or `/harden-skill skills/diagram-design` when that
  explicit behavioral evaluation is desired. This task does not claim a measured skill uplift.

The earlier optional creator helper rejected the unchanged `compatibility` metadata field on
both baseline and candidate. The owning catalog validator accepts it. That helper was not used
to remove valid metadata or weaken invocation policy here.

## Remaining gaps and next actions

| Gap | Owner and smallest next action | Acceptance before claiming coverage |
| --- | --- | --- |
| Video recording | `diagram-design` for a requested graph recording, or `motion-film` for a timeline film; choose a concrete delivery need first | Real encoded output, playback, duration, reduced-motion semantics and matching graph state |
| Sequence/ERD and richer specialized renderers | Existing diagram workflow; add a dedicated model only when a named artifact needs native interactions | Preserve message order or keys/cardinality; do not relabel an ordinary node graph as that renderer |
| General layout, groups, zoom and richer navigation | `diagram-design`; use authored coordinates/local scrolling now; extend on a demonstrated map that the current layout cannot serve | Real branch/return/group fixture, readable labels, geometry checks and offline keyboard behavior |
| Research-rule effectiveness | `skill-research`; evaluate fresh inputs with a no-skill control when explicitly requested | Functional gaps identified without invented parity or unsupported comparative claims |

These are capabilities not supplied by this bounded build. They are not hidden behind the
claim that existing guidance already covers them. No installation, public release or upstream
runtime evaluation is needed to use the delivered core locally.

## Process lessons

The first research round optimized for avoiding a duplicate skill and underweighted the
missing runtime. That was a coverage error, not a reason to reject source-grounded work.
The fix changes the disposition criteria and delivers the core feature path in the same task.

A wide comparison initially squeezed both maps beside the inspector. Render review moved the
inspector below comparison maps and stacks them until both fit. A resized full-page capture
showed stale browser tiles; fresh-page capture confirmed the actual DOM and layout. One test
used `innerText` on SVG and was corrected to `textContent`. Chrome timed out on a full-page
SVG-document screenshot, so the independently opened SVG was checked through rendered bounds
and computed styles instead. These are recorded execution lessons,
not new permanent research rules. Source/regression changes triggered only affected reruns.

## Delivery review

The user subsequently authorized review, revision and merge of all remaining work.
Delivery was isolated from the shared checkout on `review/diagram-research-closeout`,
based on published `69e70a0`. The concurrent owned-marketing merge and its updated Portlock
assessment were preserved, including the competitor-research gap's acceptance conditions.
The initial validation counts above describe the earlier catalog, before that merge.

Separate standards and behavior reviews found two defects. The export canvas omitted
negative label extents for valid boundary routes; it now expands the viewBox and background.
A regression failed against the original renderer and passed after the fix. The subprocess
checks used URL pathnames instead of decoded filesystem paths; both now use `fileURLToPath`.
All six Node checks passed from a copied bundle whose path contains spaces and Unicode.
Both reviewers rechecked the fixes and reported no remaining actionable findings.

Final local verification passed the 41-skill checker, 84 Python tests across seven suites,
including the wrapper for six Node contract checks, local Markdown links, whitespace and
secret scans. The offline Chrome check passed again after the code changes: interactions,
state restoration, both exports, comparison, geometry, contrast and axe-core. The parent
opened the PNG and desktop capture for visual inspection. An initial browser launch was
blocked by the execution sandbox; an isolated temporary profile under approved execution
completed the checks. No browser security setting or repository gate was changed.

Blind/control skill-effectiveness and the cross-browser limits above remain unrun. These
are limits on claims, not failing local delivery checks. The pull request and Git history
record CI and merge results; this report does not infer them from local validation.

## Review and delivery closeout, October 25, 2026

The user authorized review, revision and merge for this work. Review used the global coding
standards plus catalog authoring rules and the conversation's functional requirements. The
release candidate was isolated on current `origin/main`,
`69e70a096beafa6bc3c33f5c72cddd31edb0c48d`. Concurrent content-marketing changes were retained;
local Portlock and motion-film edits were excluded from this change.

Review fixed two observable defects: component-list selection could scroll focused controls
out of view on mobile, and long route captions could overflow the SVG/export heading. Selection
now scrolls the graph container locally; shared caption rendering wraps measured text in both
the live view and exported SVG. Browser regressions check visible mobile focus and complete
long captions. Both fixes preserve model meaning and the requested export dimensions.

A required catalog check also exposed a Git-worktree metadata false positive. Its existing
Git-data exclusion covered directories but not the `.git` pointer file. The scanner now skips
that metadata file while retaining checks over skill content. The closest private-name test
was extended; a negative control against the previous scanner fails exactly that regression,
while the corrected scanner passes. No source allowlist or private-name suppression was added.

Local proof before reconciling the concurrent core merge: all seven Python suites passed, 84 tests including the
wrapper for five Node graph contracts at that stage; the catalog checker passed for 41 skills. Real offline
Chrome proof passed search, keyboard focus, both traversal directions, route/no-route, state
restoration, comparison, independent SVG/PNG opening, exact dimensions, geometry, contrast,
axe checks, hostile-text handling and both review regressions. Scoped secret and whitespace
checks also passed. The source was reviewed again after revisions; no material finding remains.

Earlier unrun dimensions remain explicitly unrun: paired model/skill evaluation, automatic
selection in a fresh harness, other browsers and full Archify parity. They are not prerequisites
for the bounded tooling delivery. The concurrent core delivery subsequently landed in PR #12 at `93b0f3b`. This follow-up
preserves its negative-boundary export and portable-path fixes, including all six Node
contracts. Final hooks, local tests, branch requirements and CI availability are rechecked
on the combined candidate; the PR records the remote result.

The reconciled follow-up passed all 84 Python tests and all six Node contracts, plus the full
offline browser checker with both added review regressions. Upstream boundary-route and
spaced/Unicode filesystem-path fixes remain intact. The initial follow-up Check run was marked
failed because the job never started: GitHub's annotation states that an Actions budget prevents
further use. Branch-protection inspection returned unprotected, and repository rulesets were
empty. CI is unavailable evidence, not a passing run or a code-test failure. The authorized
normal merge uses the passing local gates without changing settings or using an admin bypass.
