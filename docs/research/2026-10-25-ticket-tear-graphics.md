# Ticket-prompt lessons for tactile graphics and films

October 25, 2026. Status: local harvest in an isolated worktree; integration pending.
Base: `62ea521f018640c7f06ad9507dbb20a79bb73f62`, detached HEAD. The user requested
skill-research and local skill improvements, then explicitly added near-term film applications.
Scope: the supplied prompt, relevant catalog owners, corroborating primary sources, and
conditional owner refinements. No full catalog sweep, app build, film production, installation,
commit, or publication. Existing shared-checkout edits belong to other work and were preserved.
The scratch state holds excluded paths, integration ownership and remaining steps.

## What carries forward

The strongest lesson is a coherent specification: a material has visible cues, those cues
respond to geometry and light, interaction changes that geometry, and feedback reflects the
same transition. This is a useful design hypothesis. No controlled evidence establishes that
this prompt or its detail level improves agent output. Its reported success has no supplied
implementation, video, runtime measurement, or origin attribution.

A fresh catalog would keep web surfaces in `web-app-design` and timed film production in
`motion-film`. The former already owns expressive product experiences and has an optional
Three.js learning reference. The latter already owns frame-order independence, representative
shot proof, series assets and encoded review. `system-anatomy` owns explanatory spatial
figures; `diagram-design` owns semantic graphs; `ui-motion` owns app motion and lifecycle cost.
A new ticket-specific or generic graphics skill would duplicate those entry points today.

## Source coverage and method

Read the entire user-supplied prompt. It contains no outbound URLs. Independent public searches
covered built-in iridescence versus custom shading, PBD stiffness/timestep limitations, and
pointer/audio policies. Followed primary docs and the paper below, including the named
sections. Followed only evidence dependencies needed for these decisions. Search results for
third-party tutorials, unrelated skills, and a superficially similar cloth demo were excluded;
they cannot establish the supplied prompt's origin or success.

| Source identity and section | Version/date and reuse boundary | What it establishes |
| --- | --- | --- |
| Supplied ticket prompt, full text | Unattributed, received October 25; publication date and reuse rights unknown | Requested effects and numeric assumptions, not a working artifact |
| Three.js [BufferGeometry](https://threejs.org/docs/pages/BufferGeometry.html), normals and bounds; [Object3D](https://threejs.org/docs/pages/Object3D.html), shadow materials | Living docs observed October 25; Context7 resolved `/mrdoob/three.js/r186` and returned r186 buffer/custom-geometry references; [r186 MIT license](https://github.com/mrdoob/three.js/blob/r186/LICENSE) inspected | Mutable geometry needs coherent attributes/bounds; vertex-shader displacement needs matching shadow treatment |
| Three.js [physical material](https://threejs.org/docs/pages/MeshPhysicalMaterial.html), introduction/iridescence; [color management](https://threejs.org/manual/pages/color-management.html), input/output; [cleanup](https://threejs.org/manual/pages/cleanup.html), opening | Same observation date; live pages are not a frozen destination dependency; original synthesis only | Built-in iridescence exists with per-pixel cost; masks differ from color textures; owned resources need disposal |
| Macklin, Müller, Chentanez, [XPBD](https://matthias-research.github.io/pages/publications/XPBD.pdf), Introduction and §2 | 2016 paper, DOI 10.1145/2994258.2994272; copyright and ACM publication notice inspected, no code/text adopted | PBD stiffness depends on timestep and iteration count; fixed constants are not portable material calibration |
| Glenn Fiedler, [Fix Your Timestep](https://gafferongames.com/post/fix_your_timestep/), accumulator and catch-up sections | June 10, 2004; copyrighted article, no code copied; observed October 25 | Simulation/render clocks can be separated with bounded fixed steps |
| MDN [Pointer events](https://developer.mozilla.org/en-US/docs/Web/API/Pointer_events), capture; [audio best practices](https://developer.mozilla.org/en-US/docs/Web/API/Web_Audio_API/Best_practices), autoplay | Living references observed October 25; no content copied or broad reuse rights inferred | Captured gestures need cancellation handling; interactive audio needs user activation |
| MDN [WebGL best practices](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices), resource and resolution budget guidance | Living reference observed October 25; no code copied | Vertex count is not a complete GPU/memory budget |
| MDN [OfflineAudioContext](https://developer.mozilla.org/en-US/docs/Web/API/OfflineAudioContext), definition/startRendering | Living reference observed October 25; no code copied | Offline audio graph produces a buffer, not an encoded soundtrack in a film |
| Remotion [flickering](https://www.remotion.dev/docs/flickering), multi-threading; [random](https://www.remotion.dev/docs/random), seed and threading | Living references observed October 25; redistribution rights not established | Distributed rendering requires consistent state independent of visit order |

The initially guessed Three.js `/manual/en/` pages returned 404; the current `/manual/pages/`
routes were read instead. A pinned Object3D GitHub fetch and guessed Remotion non-determinism
route were unavailable; official live Object3D and flickering pages supplied the relevant
claims. No API recipe or project dependency upgrade depends on those failed fetches. Current
Remotion frame and random docs were also read; no version-specific API implementation copied.

## Claim checks and decisions

| Candidate | Evidence and limitation | Disposition and local consequence |
| --- | --- | --- |
| Link appearance, mechanism, action, and feedback | The prompt explicitly relates these; improved generation quality remains unmeasured | **Adopt:** effect-to-invariant map in the tactile reference |
| Separate render topology and breakable connections | BufferGeometry documents indexed faces; graph reasoning shows a surviving edge or constraint can bridge separated pieces | **Adopt:** inspect both graphs and all affected diagonal/multi-hop links; prove partial/full release in plain shading |
| Exactly 900 vertices and 25 seam fibers | 25 × 36 = 900; 25 columns permit 25 corresponding bridges, with 24 spaces between them | **Retain:** internally compatible counts, not an error or universal default |
| Rows 24/25 define a 72% seam | On a uniform zero-based 36-row grid there are 35 intervals: row 24 is 68.57%, row 25 is 71.43%; the gap midpoint is 70% | **Reject:** an exact simultaneous reading without further coordinate definition. Resolve seam location before implementation |
| Exclusive seam bridges plus other cross-seam springs | Prompt can mean no extra links, or links grouped with each break; wording leaves ownership ambiguous | **Adopt:** define each cross-boundary constraint's break dependency instead of silently choosing an interpretation |
| Listed stiffness values reproduce 350gsm stock | XPBD qualifies timestep/iteration sensitivity; no measured reference, thickness, scale or calibration supplied | **Reject:** material-fidelity claim. Preserve values only as a requested starting experiment |
| Ten iterations per display frame | Fixed-step literature and XPBD contradict treating this as portable timing/material behavior | **Adopt:** iterations per fixed simulation step with bounded catch-up and suspension reset |
| Foil requires custom shaders | Built-in material offers ordinary iridescence; neither it nor a formula guarantees the requested glitter/emboss appearance | **Retain:** native-first owner, while honoring an explicit custom-shader requirement |
| Packed masks and real deforming contact shadows | Color docs distinguish data maps; Object3D documents custom shadow materials; alpha/topology agreement is engineering synthesis | **Adopt:** sampling/color semantics and consistent visible/shadow silhouette |
| Tear meter, audio and success text track the tear | Event-derived feedback is useful; a visual release cannot establish real checkout/access success | **Adopt:** committed break events for demo feedback, authoritative operations for real success |
| X-ray mode improves the result | Useful for validating constraints, not evidence of appearance or speed | **Retain:** diagnostics are optional unless requested; actual solver state must drive them |
| Seekable film simulation and sound | Existing film invariant plus Remotion/MDN sources; live event loops and live audio do not themselves deliver frame-independent video/audio | **Adopt:** baked/authored trajectory, explicit cues/checkpoints, offline audio asset and encoded listening path |
| Build a new graphics skill or reusable engine now | No implemented engine or validated multi-project interface supplied | **Reject:** separate skill today; preserve engine/shot capability as a gap |

Seven grouped adoptions, three retained candidates, and three rejected candidates. A rejected
claim can still motivate an adoption, such as resolving dimensions rather than copying them.

## Changed owners and capability limits

- `web-app-design/SKILL.md` routes tactile 3D briefs before geometry/shader implementation.
  `references/tactile-3d.md` adds topology, timestep, gesture, material/shadow, reset and
  acceptance guidance. Its provenance stays within the installable bundle.
- `motion-film/SKILL.md` routes material/mechanism shots before seekable construction.
  `references/material-3d.md` adapts interaction to scene time, routes simulation/sound to existing owners, and
  checks moving shots at final sampling/encoding. It adds near-release selection guidance.
- README, source index and author registry link this record. Existing owner text, names,
  invocation policy, installed projections, third-party notices and scripts are preserved.

| Capability | Supplied source | Local result |
| --- | --- | --- |
| Deformable paper, breakable topology, foil/emboss shaders | Requested by prompt; no runnable implementation | Guidance improved; no engine or shader delivered |
| Interactive pointer/audio feedback and x-ray | Requested; no demo | Acceptance conditions, not an implemented component |
| Seekable deterministic 3D film shots | Absent from interactive prompt | Film procedure extended; no baked shot or exporter integration yet |
| Graphics/audio quality or generation improvement | Anecdotal report only | Unverified; no measured gain or professional-quality claim |

**Gap 1:** a validated tactile material/mechanism shot in the existing film project. Owner:
that project's scene/renderer layer, following motion-film. Next: select one approved scene,
implement and encode a representative clip, then inspect seek order, geometry, shadow,
material response, type and sound. Acceptance includes a measured final-profile render cost.
**Gap 2:** specific release allocation. Planned titles, scripts, approved claims, source
projects and delivery variants were not supplied. An async question asks for those. Do not
infer a production plan or change an unidentified film from this research.

## Near-term film opportunities

These are proposed shot roles, not claims about planned films or their shipped capabilities.
Choose from the approved story, rather than forcing the ticket aesthetic into every release.

| Film need | Candidate visual | What makes it useful | Release-safe fallback |
| --- | --- | --- | --- |
| Show a product's physical identity | Restrained material close-up and controlled light/camera sweep | Reveals finish and form before a readable payoff | Keyed rigid object and built-in material |
| Explain a layered mechanism or workflow | Cutaway with one layer lifted and a clearly traced path | Shows where an input travels and what changes | Existing SVG/2.5D geometry with identical labels |
| Explain handoff or separation | Loaded seam, deliberate release, recoil and settled pieces | Makes a specific transition visible; labeled as metaphor when needed | Analytic split and keyed recoil without a solver |
| Show engineering reasoning | Brief diagnostic-to-finished transition over the same geometry | Reveals how structure produces the visible result | Highlight actual edges or constraints in a still-to-motion sequence |
| Show provenance or document flow | Source-backed document layers and focused field-to-result continuity | Keeps source identity visible through a transformation | Crisp DOM/vector sequence, with no invented security certification |

For the next 1–2 days, the proposed order is: identify the films and approved picture beats;
select one high-value shot; prove it as a short moving encoded test; reuse the validated setup
only where it explains another film. Keep typography, lighting, labels, object scale and
sound coherent across the series. A longer render or custom solver must earn its deadline
cost through visible explanatory value. Do not let micro-glitter, holographic surfaces or
fast camera movement obscure the product, claims, UI, captions, or narration.

Hold before scaling the effect until the representative clip passes the existing difficult-
shot gate: no crawling edges or sparkle aliasing after encode/downscale, consistent shadows,
repeatable seeks, clean joins, readable holds, checked mix, and measured render budget.
Produce full final exports through each project's existing gates. This report does not
promise delivery dates or label unrendered graphics enterprise-ready.

## Validation

- **PASS:** `python3 scripts/check.py`, authoritative catalog validation, 41 skills.
- **PASS:** repository installer/checker and all bundled Python suites, 84 tests total.
  The diagram wrapper also exercises the existing Node graph contract suite.
- **PASS:** `git diff --check`; Gitleaks directory scan of the eight owned changed/new files,
  no findings. Existing unrelated files were outside this scoped scan.
- **PASS:** native `quick_validate.py skills/web-app-design`.
- **FAIL:** native `quick_validate.py skills/motion-film` rejects its pre-existing
  `compatibility` metadata. The repository validator supports that required field; preserved
  it rather than weakening the skill to satisfy the older validator. No repository gate failed.
- **NOT RUN:** runtime/behavioral/film checks listed below. No new tests were added for these
  procedural references; they would not prove the intended graphics or agent behavior.

## Process lessons and pending proof

A local Ollama critique used `gemma4:31b-mlx`, request
`6c0a05f9282440df8a6eee4cfa4b09f8`, destination local. Generation completed; most findings
were rejected after direct verification: the count objection was false and the seam calculation
used rows rather than intervals. Its useful lead was clarifying cross-seam constraints.
This was an advisory prompt critique, not a blind skill evaluation or a claimed saving.

Prior reports already distinguish guidance from machinery, so no new skill-research rule is
needed. This round also showed why output caps must be set per read: several overly broad
batched reads clipped output; required owner/source material was recovered with bounded reads.

Blind with/without-skill evaluation, automatic skill selection, installed discovery, runtime
simulation, film rendering, encoded playback and listening are **NOT RUN**. Run
`/harden-skill <path>` in Claude Code or `$harden-skill <path>` in Codex only when the user
requests that explicit workflow. Structural checks cannot establish a behavior improvement.

Recheck on original prompt/demo availability; installed graphics or renderer version changes;
new solver/material requirements; or identification of the actual release briefs and projects.
Shared-checkout integration, commits, installation, push and publication remain unperformed.


## Local-work closeout

The user subsequently authorized review, revision, completion and merge of unfinished local
work. This round was integrated from the archived original into a clean branch based on
`b3be62a`, preserving later catalog changes. Original observations and tests above remain
dated evidence. Current static checks, independent review and delivery status are recorded
in the [closeout record](2026-10-25-local-closeout.md). No film/app build, upstream
installation or blind/control evaluation is claimed by this integration.
