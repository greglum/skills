# Video-loop resource ledger

Observed October 26, 2026. Companion to the [assessment](2026-10-26-video-review-loop.md).
All eleven links have the article Part 5 as parent. Pins below are default-branch snapshots
retrieved today; dates are their commit timestamps in UTC, not post dates or release dates.
Complete source trees were inventoried; implementation inspection is bounded as listed below.
No upstream software was installed or executed, and no code, prompts or assets were copied.

## Revision and rights inventory

| Resource | Pinned revision | Commit date UTC | Rights inspected |
| --- | --- | --- | --- |
| [remotion-dev/remotion](https://github.com/remotion-dev/remotion) | [`57ce8de725442ea5410e9190f191580d653607c1`](https://github.com/remotion-dev/remotion/tree/57ce8de725442ea5410e9190f191580d653607c1) | 2026-10-26T11:24:44Z | Special Remotion License; not a blanket MIT grant |
| [remotion-dev/skills](https://github.com/remotion-dev/skills) | [`6c67adcd9cdbe6eb84d76342da89b225f9161cb2`](https://github.com/remotion-dev/skills/tree/6c67adcd9cdbe6eb84d76342da89b225f9161cb2) | 2026-10-22T15:31:16Z | No root license found in complete tree; reuse rights unresolved |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | [`ff0a56340b768f1b7ff8c3bd0ffa32c9f2c07853`](https://github.com/heygen-com/hyperframes/tree/ff0a56340b768f1b7ff8c3bd0ffa32c9f2c07853) | 2026-10-26T11:20:07Z | Apache-2.0 code |
| [nateherkai/hyperframes-student-kit](https://github.com/nateherkai/herk-edit-kit) | [`10511e5af86fc47756ea89803b397422e2d89284`](https://github.com/nateherkai/herk-edit-kit/tree/10511e5af86fc47756ea89803b397422e2d89284) | 2026-10-14T12:51:10Z | MIT code; AIS brand/example exception |
| [motiondivision/motion](https://github.com/motiondivision/motion) | [`cacf983b27c58a102acd77d72edfa4092b77a770`](https://github.com/motiondivision/motion/tree/cacf983b27c58a102acd77d72edfa4092b77a770) | 2026-10-26T08:34:01Z | MIT core; premium offerings separate |
| [airbnb/lottie-web](https://github.com/airbnb/lottie-web) | [`bede03d25d232826e0c9dca1733d542d8a7754fb`](https://github.com/airbnb/lottie-web/tree/bede03d25d232826e0c9dca1733d542d8a7754fb) | 2024-11-19T12:25:21Z | MIT code; animation assets separate |
| [greensock/GSAP](https://github.com/greensock/GSAP) | [`13e2b790546426a1a2e0e9b409f3f8dc6d6611f2`](https://github.com/greensock/GSAP/tree/13e2b790546426a1a2e0e9b409f3f8dc6d6611f2) | 2026-04-13T13:08:30Z | Linked Standard License; terms page unavailable |
| [LottieFiles/motion-design-skill](https://github.com/LottieFiles/motion-design-skill) | [`f9a8a041b85185ee4881b3471d3415e939aac772`](https://github.com/LottieFiles/motion-design-skill/tree/f9a8a041b85185ee4881b3471d3415e939aac772) | 2026-05-18T11:30:13Z | MIT |
| [Barty-Bart/motion-graphics](https://github.com/Barty-Bart/motion-graphics) | [`3d83d987d658601d8a1269eb691622bdcd427335`](https://github.com/Barty-Bart/motion-graphics/tree/3d83d987d658601d8a1269eb691622bdcd427335) | 2026-10-13T09:42:02Z | MIT code; fonts/icons/SFX carry separate notices |
| [howseen-ai/claude-motion-design](https://github.com/howseen-ai/claude-motion-design) | [`3d90d349ef3fdde9b7e89de4df4a2159c9e8697f`](https://github.com/howseen-ai/claude-motion-design/tree/3d90d349ef3fdde9b7e89de4df4a2159c9e8697f) | 2026-10-02T07:21:26Z | MIT code; externally fetched media separate |
| [Mort1d/motion-graphics-skills](https://github.com/Mort1d/motion-graphics-skills) | [`7f0c3714dc81bea52644a5287c6350345009e579`](https://github.com/Mort1d/motion-graphics-skills/tree/7f0c3714dc81bea52644a5287c6350345009e579) | 2026-09-30T04:06:22Z | MIT code; bundled fonts under OFL |

## Delivered capability versus local coverage

These are inspected source mechanisms, not runtime benchmarks. Local procedures can direct
an existing renderer; they do not bundle those engines or all the tools they describe.

| User outcome | Source mechanism and inspected path | Local owner and entrypoint | Local status and consequence |
| --- | --- | --- | --- |
| React scenes, stills and encoded films | Remotion frame hook, `render-still.ts`, `render-media.ts` | Film Remotion reference; project's render command | Instructions plus external engine. Retain project renderer, C5/C6 |
| Agent-assisted creation, preview, rendering and editing | Remotion create/render/best-practices skill bodies and README | Film procedure and Remotion routing | Instructions, not the maintained API catalog. Retain version-matched routing, C6 |
| HTML composition with seekable capture and checks | HyperFrames check command, snapshot-review planner and seek-dispatch runtime | Film seek/readiness, review and production rules | Instructions; probe/sheet helpers provide only a subset. Renderer/QA integration remains C10 |
| Review cuts and keep transcript cues aligned | Herk edit/cut skill bodies, EDL-review builder and beat-sync validator | Film footage/narration; clip-selection tool under repurpose-long-video | Partial. Missing reviewed edit-bay and retiming machinery is C9 |
| Live site transitions, springs and gestures | Motion README and render-step scheduling source | animate/ui-motion; installed project runtime | Procedural coverage using the existing library. Retain C6, no engine import |
| Embed and seek authored animation data | Lottie README and `AnimationItem.goToAndStop` / `advanceTime` | Film renderer adapter or live UI runtime | Instructions; no bundled player. Retain C6, not a full film/export engine |
| Coordinate and seek object/DOM timelines | GSAP `seek`, `totalTime`, `pause`; package and README | Project runtime under film or UI owner | Instructions; no bundled library or encoder. Retain C6 subject to actual terms |
| Choose timing and visual emphasis | LottieFiles skill, context adaptation and quality checklist | animate timing and film direction/timing | Procedural overlap. Retain craft where it fits; reject universal UI thresholds, C13 |
| Speech-timed B-roll and rendered alpha overlays | Barty-Bart `motion-broll` procedure, renderer and word-timing helper | Film narration/footage/render guidance | Partial. No bundled overlay engine or complete transcript adapter, C9/C10 |
| Compare reference and rebuilt frames | howseen `remake_render.py` comparison and `remake_qa.py` | New `motion-film/scripts/compare_frames.py` | Implemented and exercised for event-paired local stills, C1. Not the upstream browser renderer |
| Analyze references and produce a scored/rendered promo package | Mort1d reference analyzer, plan-check, render and QA template tools | Film direction/production; probe_export.py, contact_sheet.py and new compare_frames.py | Partial. Event/beat analysis and reusable template/audio QA remain C8/C10; this is a toolkit, not an index |

## 1. Remotion engine

Read the complete root README and special license, the frame hook, and selected still/media
render paths. The hook subtracts sequence offsets and applies playback rate, so moving the
same hook across sequence boundaries changes its time meaning. Still rendering converts a
requested frame and captures it; media rendering orders produced frames and assembles the
output. They are distinct outputs, not evidence that a still review validates the encode.
Official versioned flickering guidance corroborates frame-order independence and readiness.

The pinned license permits eligible individuals and small organizations to create videos
under stated conditions; other entities need a company license. It restricts reselling a
Remotion derivative. No inference about this user's eligibility or a future license version.
No runtime, Studio editing, composition or performance trial was performed.

## 2. Remotion Agent Skills

Read README and the create, render and encompassing best-practices procedures. The selected
skill bodies declare version 4.0.538. They route actual Remotion authoring, separate still
from video rendering and describe source-editable Studio conventions. The create skill also
distinguishes meaningful hidden files from disposable OS metadata when scaffolding.

These are renderer-specific operating instructions, not a general reference-quality judge.
The repository tree contains no root license. Do not transfer the engine's special license
to a separate repository by assumption. Use maintained installed documentation when relevant;
no text was imported. Detailed map, caption, SaaS and media branches were inventoried, not
exhaustively read or tested.

## 3. HyperFrames

Read README creation/stack/render sections, Apache-2.0 identity, check-command dispatch and
failure/result handling, snapshot-review planning and seek-completion dispatch. This supplies
an HTML-native renderer and surrounding tools, rather than merely assembling Remotion parts.
Its review planner supplies scene beats, phone-width images and seam samples. Its check
command produces sectioned results and optional evidence snapshots; a zero finding count
still needs execution/coverage inspection. Seek dispatch can register asynchronous completion.

This source implements much more than our portable film helper bundle. We retain its useful
outcome boundaries without changing the project's engine. Current source was inspected;
no local preview/render, GPU adapter trial, cloud deployment, installer or dependency audit.
Template galleries and the optional cloud catalog remain outside this focused source path.

## 4. HyperFrames Student Kit, now Herk Edit Kit

The supplied GitHub destination resolves to `nateherkai/herk-edit-kit`. Read its complete
README and actual MIT file, including the AIS brand/example exception. Inspected edit-video,
mistake-review flow, EDL review construction and beat-sync validation. The workflow separates
silence trimming, reviewed mistake decisions, retimed transcripts, graphic beats and encoded
review. The EDL tool creates original/edited review playback; cue validation resolves scene
starts against transcript anchors with explicit failure/unresolved exits.

The kit also documents optional paid transcription/generation. Their credentials and content
transfers are separate choices; a no-key starter is not proof that every workflow stays local.
Draft cards and example projects are not cleared production assets. We do not import its
house style, example brand, provider default or every approval prompt. Local clip selection
does not provide the full speech-edit/retime path, retained as gap C9. No recording was edited.

## 5. Motion

Read core license, README platform/editor/AI sections and render-step queue implementation.
This is a live animation runtime across JavaScript, React and Vue. Scheduling and keep-alive
callbacks drive live frames; they are not an encoded-video or reference-check pipeline.
Explicit-time integration is a renderer adapter's responsibility. The MIT core and paid
Motion+ source/services should not be treated as one license or one capability.

No runtime migration, Motion Studio trial or MCP configuration was needed. One guessed
animation module path was absent from the pinned tree; the actual render-step source supplied
the bounded implementation evidence instead. Native UI timing rules remain with animate and
ui-motion, rather than being imposed on cinematic pacing.

## 6. Lottie Web

Read MIT license, README playback/seeking/loading guidance and the relevant AnimationItem
methods. `goToAndStop` distinguishes a frame request from its time conversion and pauses
playback; normal advancement respects loaded/paused state. This is valuable for an explicit
seek adapter and for authored animation playback. It is not itself a general React film
author, data verifier or MP4 encoder. Asset complexity determines actual load/runtime cost.

The article's lightweight characterization is not a universal measured guarantee. No Lottie
asset was loaded, no After Effects extension was installed, and no linked sample art's rights
were assumed. The full exporter and player dependency graph were outside this path.

## 7. GSAP

Read README, package metadata and source methods for timeline time, seeking and pausing.
The pinned package identifies version 3.15.0. `seek` resolves a timeline position and routes
through total-time handling; `pause` can seek before pausing. This supports authored,
coordinated time under a suitable capture adapter. It does not by itself verify frame
readiness, export sound or encode an MP4.

The README links a Standard License and advertises no-charge commercial use. The official
terms URL redirected to a forums-offline page during this review, so full terms are
**UNAVAILABLE**. No MIT or unrestricted redistribution inference was made. No library/API
change or plugin install depends on that missing evidence in this round.

## 8. LottieFiles Motion Design Skill

Read complete README/license and selected skill, context-adaptation and quality-checklist
sections. It packages choreography, emotional intent, timing/easing and UI patterns. Its
examples and rules center on interfaces; several strict bans and layer requirements are
house guidance, not proof of universal cinematic or accessibility correctness.

Our existing UI and film skills already own purpose, timing, hierarchy and accessible
playback. Adding a second taste skill would duplicate that ownership. Retain scoped craft;
reject mandatory ambient motion, arbitrary universal element counts or one-third travel
limits, and the claim that linear motion is always a critical error. No source text copied.

## 9. Barty-Bart Motion Graphics

Read complete root README/license, B-roll procedure and its complete short renderer and
word-timing helper. The renderer seeks browser graphics and feeds subframes into encoding,
including alpha output handling and encoder failure propagation. This is real machinery,
not just advice to create B-roll. The word helper estimates word starts from cue character
counts when precise recognition is absent; these remain estimates, not forced alignment.

Other declared skills cover subject separation, explainer styles and sound passes. Their
entrypoints were inventoried; those separate ML models/assets and all other style internals
were not audited. MIT code does not cover fonts, icons and audio indiscriminately. The README
separately names OFL, ISC and CC0 resources, plus a paid course. No installation or media reuse.
Keep the useful transcript/render capability gaps explicit instead of claiming local parity.

## 10. howseen-ai Claude Motion Design

Read complete README/license, selected main-skill workflow, full short remake analysis,
comparison render and QA scripts. They extract a reference, seek a coded reconstruction,
pair images and assemble comparison/seam sheets. This is the strongest concrete source for
the adoption. It also exposes assumptions: fixed 24 fps, reference-directory conventions,
fixed scene/brand scans and author-specific environment details. Logged browser errors in
the comparison routine do not alone establish a blocking review gate.

We built an original, smaller adapter for already-rendered local media, with explicit time
pairs for differing durations/fps, actual decoded times, preserved aspect and new-directory
writes. It does not copy the browser renderer, fixed house style, reference soundtrack,
brand marks or demanded worker counts. MIT code and separately fetched media remain distinct.
Our helper closes paired extraction only; reference analysis/audio solving remain C8/C10.

## 11. Mort1d Motion Graphics Skills

Read complete root README/license, selected skill flow, reference analyzer, plan validator,
render tool and QA sections. This is an authored production template with scene/timing data,
capture, synthesized score, export variants and diagnostics. Its reference analyzer estimates
cuts, tempo/phase and motion leads. Those estimates are not verified listening or proof that
motion has the intended meaning. Its plan check maps particular energy words to authored
scene choices; it cannot establish general story quality.

The render tool supports cached chunks and scoped range re-rendering. Selected paths check
file existence and warn if source state changes during rendering. We did not establish that
all reused chunks are revision-valid; our existing film rule requires that proof. QA checks
metadata, loudness, black/frozen regions, flat frames, pops and template traces. Some absent
or unreadable evidence becomes INFO/WARN, and a found count/zero exit cannot establish full
execution. Subjective minimum scores are not acceptance evidence.

This toolkit materially exceeds our helper bundle in reference analysis, template engine and
audio tooling. C8/C10 remain actionable. No comparative render or soundtrack was produced.
Its fonts have separate OFL terms. No code/assets copied and no provider or runtime selected.

## Remaining boundary

All eleven article destinations are accounted for. References needed to justify the adopted
paired-extraction operation were read directly by the parent at the pinned revision. Linked
course content, premium products, sample videos, other ML models, asset inventories, and
unselected subskills remain deferred because they do not settle that adoption. Investigate
their exact component and media licenses, trust boundaries and runtime only before a named
integration. Source access and a permissive code license do not establish working quality.
