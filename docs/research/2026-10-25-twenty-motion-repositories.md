# Twenty motion repositories: useful components, conditional export paths

Observed October 25, 2026, Pacific/Honolulu. Focused local harvest from the user's pasted
20-project list. Branch `research/motion20-20261025`, base
`62ea521f018640c7f06ad9507dbb20a79bb73f62`. Parent made the decisions in one sequential
research lane; no catalog-wide lanes or workers. No publication authority supplied.

The projects cover useful production components. The list does not establish 20 installable
agent skills, a model requirement, or a tested combined studio. The most useful local change
is to make the existing seekability contract concrete for stateful simulations and browser
synthesis. Two procedural refinements are applied; no runtime machinery gap is closed.

## Scope, ownership and method

The post URL, author and publication date were not supplied. The complete pasted text is the
seed; shortened GitHub paths were resolved by named project/owner. Read README openings
through line 105 for 19 projects, and OBS's README.rst through line 45 after README.md returned
404. Coverage is bounded, including sponsor-heavy and contents-heavy openings. Read selected
implementation and complete short MIT licenses for the two adopted sources below. No README
opening is represented as a full repository, dependency, skill-bundle or media review.

Read current film entrypoint, narration, production, genre/provenance references, workflow
map, authoring/curation/checker and relevant previous reports. The eight-video report leaves
renderer, rig and alignment machinery open; the production-studio report leaves behavioral
controls and runtime checks open. Those gaps remain. The uncommitted Moran assessment was
read only for overlap; none of its pending edits was transferred into this round.

The shared checkout contained 19 dirty paths, including motion-film genre/production/sources,
research workflow, mobile/design and shared indices. Exact dirty-path hashes and source
responses are preserved outside the repository in task scratch. Only this isolated clone is
owned by the current session. The shared checkout's integration owner was not established,
so shared integration is pending. No original file, index, branch or installed link changed.

A fresh catalog would keep the film owner, project-owned renderer and separate live UI motion
owners. Creating twenty wrappers or a general studio without a concrete film would duplicate
ownership and add unsupported maintenance. We extend those existing contracts instead.

## Source coverage and identity

Each row is a seed destination. Links identify the observed branch/path. Hashes identify
README **blobs**, not repository commits. Observation date is above; publication dates are
unknown. No source code, prompt, media or documentation was copied. Except for the adopted
MIT sources and expressly noted README statements, reuse rights were not established and
must be checked at the exact revision before any adaptation or installation.

The [source and maintainer ledger](twenty-motion-developers.md) records all twenty sources,
README blob identities, inspected capabilities and decision references.

The two adaptation pins are Matter.js `b8ee71cd7f9b49f53639ddaedd6254f1929bcbe5`
(commit date September 30) and Tone.js `445b94d4c0ade2d5c2f60c60f3e48749eb5322d9`
(October 25). See [pinned source notes](../../skills/motion-film/references/sources-simulations.md)
for links and license boundaries. Matter Runner.js lines 1-80 distinguish the browser loop
from direct stepping; Engine.js lines 80-155 expose delta-based state advancement. Tone's
complete Offline.ts creates an offline context, schedules the callback, awaits rendering
and returns a buffer. Those are implementation observations, not successful runtime trials.
A Rapier commit search returned an integration-release commit; it was not used to pin or
certify the JavaScript binding. Its version-labelled living guide supplies the conditions.

## Claims and independent checks

Searches beyond the seed covered Remotion licensing, Rapier determinism, frame-order/physics
rendering and offline browser audio. Read primary Remotion, Rapier, Tone and MDN pages.
Secondary answers and derivative roundups were not evidence for adoption. No usable controlled
comparison was found establishing that this full stack is necessary or better for a model.
No version-specific API recipe is introduced; this round defines engine-neutral invariants.

| Claim | Supporting and limiting primary evidence | Verdict and consequence |
| --- | --- | --- |
| Twenty open-source skills | READMEs describe libraries, an editor, a capture application and renderers. Remotion/HyperFrames link actual skills, but every tool is not thereby a skill | Unsupported blanket classification; R1 |
| All usable under a uniform free license | [Remotion root license](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md), Free License/Company License, has eligibility and use restrictions. FFmpeg README notes configuration-dependent LGPL/GPL components | Contradicted uniform-license inference; R2. Do not copy or install from a roundup |
| Rapier is only 3D collisions | README identifies 2D/3D engines; [JavaScript determinism](https://rapier.rs/docs/user_guides/javascript/determinism/) requires same version, initial values, operation order and step count | Seed label is incomplete. A1 uses these conditions without promising universal pixel identity |
| A seeded live loop will export correctly | Matter source shows accumulated state. Independent [Remotion frame-order guidance](https://www.remotion.dev/docs/flickering), Multi-threading issue, requires order-independent frames; one worker does not fully fix timing | Unsupported. A1 supplies replay/bake and seek checks as a local design conclusion |
| Browser sound means video capture has sound | Tone Offline.ts actually returns a rendered buffer; independent [MDN offline rendering](https://developer.mozilla.org/en-US/docs/Web/API/OfflineAudioContext/startRendering), return value, documents the completed audio buffer | Unsupported inference. A2 makes audio an explicit encode input |
| OpenCut supplies the advertised agent/headless path now | [Current README](https://github.com/OpenCut-app/OpenCut/blob/main/README.md), Status, says rewrite and coming features. Linked [classic README](https://github.com/OpenCut-app/opencut-classic/blob/main/README.md) says archived and no longer maintained | Unverified current agent/editor readiness; G4, not a ready replacement |
| Speed, quality or Opus-specific advantage | Faster-whisper publishes a bounded hardware/configuration benchmark; other source superlatives are vendor claims, not this combined workflow's measured results | Unverified generalized benefit; R1/R3. No model selection or comparative promise |

Living documentation observed today; redistribution terms were not checked. MDN establishes
browser semantics independently of Tone; Remotion's independently maintained renderer makes
the stateful-loop failure consequential. Neither proves our edits improve agent behavior.

## Capability comparison and candidate decisions

Local motion-film ships `scripts/probe_export.py` and tests, plus procedures. No bundled
renderer, solver, synthesizer, ASR, asset optimizer or timeline editor was found. UI skills
are procedural owners too; their engine guidance does not implement the listed libraries.
Each candidate below has one disposition. References in source rows can support several
outcomes without implying source/local feature parity.

| ID / outcome | Source mechanism and local owner | Local status and disposition |
| --- | --- | --- |
| A1 Seek a stateful scene reliably | Matter engine/runner; Rapier conditions; motion-film step 4 | **Adopt:** new simulation procedure and conditional route. No bake/replay runtime shipped |
| A2 Include synthesized sound in export | Tone offline context returns buffer; narration owner | **Adopt:** explicit offline result, encode input and early/late cue checks. No synth adapter shipped |
| T1 Plan, render and hand off a film | Remotion/HyperFrames production paths; motion-film production/render-review | **Retain:** existing project renderer selection, input identity, handoff and encoded review at procedural scope |
| T2 Build live UI animation | Anime/react-spring; animate/ui-motion/review-animations | **Retain:** native/existing-engine choice, interruption and reduced motion already owned. No animation library implemented locally |
| T3 Inspect export metadata | FFmpeg ffprobe; motion-film probe_export.py | **Retain:** implemented dimensions/fps/duration/stream checks; does not encode, listen or establish picture quality |
| G1 Render 2D/3D/shaders/particles as a film | Pixi, p5, Paper, Three, OGL, tsParticles, GL Transitions and video engines | **Gap:** graphics and render machinery absent locally. A1 does not implement it |
| G2 Optimize a 3D asset | glTF Transform read/transform/write with codec dependencies | **Gap:** no local asset optimizer or visual-equivalence check |
| G3 Generate voice and transcribe captions | Chatterbox model runtime; faster-whisper/CTranslate2 | **Gap:** rights/timing/review guidance only, no synthesis or ASR adapter |
| G4 Capture/edit through a usable saved project | OBS capture pipeline; OpenCut editor lineage with rewrite limits | **Gap:** no capture or timeline editor runtime; current agent path unverified |
| R1 Require twenty skills or a specific model | Promotional framing; no shared evaluation | **Reject:** classify actual artifacts and inherit the user's harness/model |
| R2 Treat public code as unrestricted reuse | Remotion special license, FFmpeg mixed components, unreviewed asset/weight terms | **Reject:** existing production rights owner already requires exact inputs/terms |
| R3 Install or combine the entire list | Seed has no concrete output contract or demonstrated all-tool dependency | **Reject:** use the selected project's responsible layer; no bulk installation |

Totals: **2 adopt, 3 retain, 4 gap, 3 reject**, counting candidate groups, not repositories.

All four gaps belong to motion-film when making films; live application implementations stay
with their project and UI owners. Next actions and smallest complete checks:

- **G1:** choose one actual film and reuse its renderer, then add only its needed effect
  adapter. Browser/GPU/encoder maintenance is substantial. Acceptance: missing required asset
  fails, fresh/reordered frames agree within the declared tolerance, joined encoded playback
  and listening pass, and failed replacement preserves the prior export.
- **G2:** choose one cleared GLB and optimization budget before selecting transforms. Preserve
  the original and declare decoder dependencies; medium maintenance. Acceptance: compare size,
  rendered materials/transparency, animation and selected views before/after in the actual
  target renderer. Smaller bytes do not prove visual equivalence.
- **G3:** choose an authorized voice/recording, exact weights/runtime and local/provider scope
  before downloading models. Medium/high dependency maintenance. Acceptance: short synthetic
  take, repeated words/names/numbers, reviewed timings, final-mix captions and listening.
- **G4:** choose the actual capture/edit target and maintained version first. High UI/runtime
  maintenance. Acceptance: capture the intended surface, edit, save/reopen from persisted
  inputs and export the same content without session-only state. Recheck OpenCut maturity.

These larger implementations need a named production brief to resolve architecture, assets
and dependencies. Building a generic studio now would be speculative. No procedural edit
is counted as closing them.

## Applied changes and refinement pass

A1 extends the existing explicit-time invariant through a conditional reference. Initial
state, input order and fixed steps are explicit; replay from the initial state, using baking
or checkpoints when measured cost warrants; compare fresh, forward, backward and worker seeks. Collision callbacks
must not duplicate audio or external effects during replay. The source shows stateful
advancement, while independent frame-order requirements motivate the export procedure.

A2 extends narration's existing mix/cue step. Browser synthesis must produce a completed
buffer/stem for the encode, with declared duration/rate/origin and audible cue checks near
both ends. It prevents accepting live preview sound as evidence that a captured video has
an audio track. No new dependency, API wrapper or provider is prescribed.

Refinement inspected production rights/cache/handoff, genre/seed/footage, narration,
render-review, Remotion guidance, export probe and UI routing. Existing rights and model
boundaries need no duplicate rules. Rendered review remains distinct from metadata. New
provenance is linked from the existing source owner rather than inflating its near-limit file.
The registry has one row per reviewed maintainer and an independent-corroboration row.

## Validation and delivery

Single local runs on the isolated branch:

| Check | Result |
| --- | --- |
| `python3 scripts/check.py` | PASS: 41 skills, zero errors |
| Installer/checker and all bundled Python suites from CI | PASS: 84 tests across seven suites; diagram suite invokes its Node contract checks |
| JavaScript suite discovery | No standalone `test_*.mjs` files found |
| Whitespace, changed-file links, 20,000-byte limit and secret scan | PASS |
| Shared-checkout dirty-file hashes | PASS: unchanged from the recorded snapshot |

No tests are added for
these prose changes; required existing suites remain intact. Behavioral effect, automatic
selection, upstream installation, model inference, actual media rendering and playback are
**NOT RUN**. Request `$harden-skill skills/motion-film` in Codex or
`/harden-skill skills/motion-film` in Claude Code for a blind run with a no-skill control.
Do not infer behavioral proof from the catalog checker.

At the initial assessment, changes remained local and uncommitted in the isolated research branch. Integration into the
original checkout, commit, push, PR and merge were pending. No installation or publication occurred in that assessment.
The original checkout's concurrent research is preserved.

## Process lessons and rechecks

Broad tool responses repeated metadata and clipped useful output. Saved responses and
bounded content extraction recovered the decision-relevant portions. OBS uses README.rst;
a missing guessed Markdown path was corrected after the first 404. A README blob hash is
not a repository commit, and a commit search may return an integration branch rather than
the binding in question. Only the two adopted implementations use checked immutable pins.

Earlier film reports already teach actual capability comparison, and this round used that
owner rather than add another research rule. No repeated uncovered process defect justifies
a change to skill-research. No worker lane claims needed correction.

Every seed destination is accounted for at the stated README scope. Deeper implementation,
all exported APIs, tutorials, examples, demos, linked asset/model licenses, dependency trees
and runtime security are deferred until a chosen project needs them. Navigation, badges,
sponsor links and unrelated examples were excluded. The one consequential OpenCut classic
link was followed. No full recursive or rendered review is claimed.

Recheck current revisions and exact terms before reuse, and check model weights/media
separately from source licenses. Recheck simulations on step/input/engine or worker changes,
audio on cue/rate/duration/export changes, OpenCut on a maintained release, and behavioral
benefit when the paired evaluation is authorized. The missing original post identity does
not block assessment of its supplied text; it blocks attribution and any unseen demo review.

## Delivery review, October 25

Greg authorized review, revision and merge of this round. Two independent reviewers read all
ten owned paths against the initial base. Standards review found one scope defect: collision
sound was required even when audio was outside the brief. The completion check is now
conditional. Both reviews also caught a malformed validation-table row, and scope review
requested that the report reflect replay-first simulation handling. All three fixes are applied.

The isolated branch was refreshed onto remote main `f25edc6455993c14e0b9a80cfb5544bacbc38f94`.
Three additive README/registry/index conflicts preserved both rounds' entries. No shared
checkout was changed. Refreshed local validation passed: 43 skills, zero errors and 115 tests
across nine Python suites, including the diagram suite's Node contract checks. The original
41-skill/84-test result above describes the initial assessment, not the refreshed base.
Whitespace, owned-file links/size and secret checks are required again through final commit.
PR checks and the guarded merge record establish remote delivery separately.

Behavioral controls, actual film rendering, playback and listening remain NOT RUN. No tool
installation, paid generation or film publication follows from this skills merge.
