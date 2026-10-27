# Motion verification follow-up: additional repos and a pixel comparator

October 26, 2026, Pacific/Honolulu. User authorized review, revision, further web research,
another review/revision round and merge. This extends the
[seven-repository assessment](2026-10-26-seven-motion-repositories.md).

Original base: `cc63e26579301ef13a33ae2ffe4950ddda5fa17b`.
Integration base: `82ed5ff59109b3868b31af6f3b69481149b3a916`.
Branch: `research/seven-motion-repos-20261026`; current session is its sole writer and
integrator. The shared checkout and unrelated dirty paths remain outside this delivery.

## Result and review loop

Added an actual comparator for two saved film frames, using the existing FFmpeg prerequisite
and Python's standard library. It reports dimensions, changed pixels and channel differences,
with exact matching by default. It does not capture frames or judge visual quality.
Also refined editable handoff: verify source ranges, transition handles and effect support,
because valid interchange data can still reference unavailable media or lose an effect.

First review rechecked the original patch against current upstream. Main had gained generated
plate qualification and catalog consolidation; both remain intact. The stale publication
paragraph is now explicitly historical. Research-index conflicts were resolved by preserving
both sets of entries. The seven-source registry moved into a linked record to keep the main
registry below its file-size limit. No entry point was renamed or installed.

The additional round asked which missing mechanisms the film skill could use, rather than
collecting more engines. Four repositories below were selected for different outcomes:
frame comparison, scene export, editorial interchange and real terminal capture.

Second review checked the new tool against its documentation and failure contract, then ran
the complete CLI path with synthetic local stills. A local Ollama worker independently
critiqued the imported-animation guidance and then the comparator. The first returned no
findings. The second proposed a PAM trailing-space defect; the parent reproduced the exact
input through FFmpeg and rejected it because FFmpeg writes a fresh normalized header before
our parser sees it. No unsupported defensive parser was added. Parent review retains ownership
of source, scope and tests; this bounded critique is not a blind skill/control evaluation.

Worker: `gemma4:31b-mlx`, local destination, two completed advisory calls. Request IDs are
in the session scratch record. No Ollama cloud route or new provider was used. No complete-task
saving or behavioral improvement was measured.

## Web research, sources and rights

Searches covered Motion Canvas frame/export behavior, pixelmatch's color and pixel budgets,
OpenTimelineIO source ranges/media availability, and FFmpeg image/PAM/pipe handling.
Primary repositories and official FFmpeg documentation supplied the evidence.
Search results for a Go port of pixelmatch were excluded in favor of Mapbox's original.
Other new-engine announcements and derivative summaries were not adopted.

Each row is a commit pin, observed today. Dates are commit dates. No upstream source, prose,
presets, tapes, prompts or media were copied. This is bounded capability review, not a
dependency/security audit or an executed comparison of these four products.

| Source | Commit/date | Rights | Inspected scope and capability |
| --- | --- | --- | --- |
| [mapbox/pixelmatch](https://github.com/mapbox/pixelmatch/tree/ab76f526ef951c0ec6284e314a700e161b1800e6) | `ab76f526ef951c0ec6284e314a700e161b1800e6`, 2026-10-06 | ISC | README in full; index.js through core mismatch counting; LICENSE in full. Perceptual RGBA comparison, anti-alias handling, separate pixel count and color threshold. Source inspection only. |
| [motion-canvas/motion-canvas](https://github.com/motion-canvas/motion-canvas/tree/7b91435c301d530351dcf5ebb91dd139c002e405) | `7b91435c301d530351dcf5ebb91dd139c002e405`, 2026-07-02 | MIT | README and rendering guide in full; Renderer.ts lines 100-174 and 182-244; LICENSE in full. Generator-based authoring, scene seeking, image export and configurable exporters. Source inspection only. |
| [AcademySoftwareFoundation/OpenTimelineIO](https://github.com/AcademySoftwareFoundation/OpenTimelineIO/tree/94e1ad6c9b3c550b7ef06d999166c99b4be3025a) | `94e1ad6c9b3c550b7ef06d999166c99b4be3025a`, 2026-10-25 | Apache-2.0 | README through License heading; timeline-structure through start of Multiple Tracks; clip.cpp through available_range; root license identity. Timeline interchange, ranges, missing media and application-specific effects. Source inspection only. |
| [charmbracelet/vhs](https://github.com/charmbracelet/vhs/tree/24fa2254a9806091e6ee6a980e9f3bcfe0a9ba53) | `24fa2254a9806091e6ee6a980e9f3bcfe0a9ba53`, 2026-09-24 | MIT | README tutorial/install opening and Wait/Sleep/Hide/Show/Screenshot sections; evaluator.go lines 1-65; LICENSE in full. Terminal tape capture, waits and screenshots. Source inspection only; no command executed. |

All four relevant root license identities were checked, with complete MIT/ISC text for the
three short licenses. OTIO's Apache text is not adapted. Linked media/demo licenses,
Motion Canvas's exporter plugins, OTIO's external adapters and VHS's ttyd/browser internals
are deferred. Badges, sponsor links, install recipes and unrelated outbound examples were
not followed. No unseen media was assessed.

Independent corroboration: [FFmpeg image2/image2pipe](https://ffmpeg.org/ffmpeg-formats.html#image2_002c-image2pipe)
and [supported image formats](https://ffmpeg.org/general.html#Image-Formats). Context7 resolved
the exact `/websites/ffmpeg_doxygen/8.0` documentation; its PAM encoder source confirms the
RGBA depth/byte/header layout. The local smoke used FFmpeg 8.1.1, so 8.0 docs alone do not
certify that installed binary. Actual CLI results below establish the exercised path.
Living pages have no redistribution rights assessed; no documentation text copied.

## Capability comparison and dispositions

| ID / outcome | Source mechanism | Local owner/status before change | Decision |
| --- | --- | --- | --- |
| A2 Compare saved frames reproducibly | pixelmatch compares raw arrays, counts changed pixels and distinguishes per-pixel sensitivity from image area | motion-film described pixel comparison but shipped no comparator | **Adopt:** implement a smaller raw-channel comparator using FFmpeg; no perceptual or anti-alias parity claimed |
| A3 Verify editorial handoff against available media | OTIO timeline docs allow source ranges/handles outside available media; clip.cpp keeps missing media references; effects are application-specific | production handoff checked save/reopen/export but did not name these interchange failure modes | **Adopt:** conditional media-range/handle/effect checks in the existing handoff owner |
| T5 Keep renderer-owned scenes and export settings | Motion Canvas has scene reset/seek/render and exporter start/stop, with preview/export settings | motion-film already owns renderer choice, readiness, fps and separate export checks, procedural only | **Retain:** no second film owner or engine-specific wrapper |
| G3 Collect captures after prescribed seek histories | Motion Canvas renderFrame resets/seeks a scene; our imported-player reference names seek checks | No generic browser/engine capture driver; comparator consumes supplied images | **Gap:** comparator closes comparison only |
| G4 Exchange a saved timeline with media links | OTIO data model, media references and external adapter ecosystem | No OTIO import/export/relink adapter | **Gap:** procedural A3 does not implement interchange |
| G5 Capture a real CLI demonstration | VHS evaluates tape commands through a real terminal/browser and can emit screenshots | Application-film guidance, no terminal-tape capture adapter | **Gap:** no VHS/ttyd runtime or target CLI installed |
| R4 Add all four dependencies to the catalog | Repos solve different production jobs | Existing project-owned engines and tools | **Reject:** no concrete need to own a general studio or install all runtimes |

Totals for this follow-up: **2 adopt, 1 retain, 3 gap, 1 reject**.
The original round's two renderer/editor gaps also remain. The comparator does not close them.
Perceptual color metrics, anti-alias detection, heatmaps, masks and windowed scoring remain
external pixelmatch advantages, not implemented local features or required exact-seek checks.

Actionable gaps, all under motion-film's project integration:

- **G3:** select one actual renderer and its existing capture interface. Smallest slice:
  capture the same time fresh, after forward and backward seeks, plus two distinct moving
  times; feed the resulting pairs to the comparator. Accept source/settings identity, missing
  sample failure, a changed-time negative control and appropriate same-time verdicts.
  Dependency/cost: project browser or engine driver, moderate maintenance.
- **G4:** choose the receiving editor and required interchange format first. Smallest slice:
  one cut plus transition, relink cleared local media, save/reopen and export. Accept rational
  time/rate and source ranges, missing media failure, sufficient transition handles and no
  silently dropped effects. Dependency/cost: OTIO and only the required adapter, moderate.
- **G5:** name the CLI and authorized commands/environment. Smallest slice: one synthetic
  tape using a readiness wait, capture and local export; preserve command/output evidence.
  Accept actual output, safe environment scope and readable capture. Dependency/cost:
  VHS, ttyd, browser and FFmpeg, moderate. A tape is executable work, not passive documentation.

No production brief or concrete target for these integrations was supplied. Building generic
adapters now would require speculative engine/editor/command choices; the useful bounded
comparison machinery could be completed without making those choices.

## Implemented path and tests

`skills/motion-film/scripts/compare_frames.py` reads two local still files, decodes their first
frame through FFmpeg into PAM RGBA, checks the decoded shape and compares pixels.
No automatic resize, anti-alias exclusion, file mutation, package installation or network input.
The reference documents the 8-bit limitation, transparent RGB/alpha treatment and the difference
between channel tolerance and a count of changed pixels. Exact comparison defaults to zero
for both. Differences in dimensions fail even when the images have the same pixel count.

Three focused tests guard a small-channel/alpha false pass, confusion between channel and
pixel budgets, and dimension mismatch concealed by equal pixel counts. These are direct
numeric gate failures not caught by types, metadata probing or existing tests. The CLI smoke
separately exercises real decoding and exit statuses; mocks do not establish that integration.

The runtime path is deliberately smaller than pixelmatch: Python standard library and the
already-required decoder, no perceptual algorithm, Node package or imaging dependency.
Comparison keeps two decoded RGBA images in memory and visits every pixel; use the project's
optimized comparator for large batch workloads. No performance claim is made.

## Validation and delivery

Final local checks after integration and the second revision:

| Check | Result |
| --- | --- |
| Catalog checker | PASS: 44 skills, zero errors |
| Required catalog and bundled Python suites | PASS: 124 tests across ten suites; diagram suite includes Node contracts |
| Changed Markdown links/anchors and 20,000-byte file cap | PASS: all 14 changed files |
| Whitespace and Gitleaks current-file scan | PASS |
| Source/contract review | PASS: no unresolved material finding after the second review |
| Paired skill/control, automatic selection and production-film trials | NOT RUN |

One local synthetic CLI run covered five cases:

| Case | Expected result | Observed |
| --- | --- | --- |
| PPM and PNG with the same decoded pixels | PASS, exit 0 | PASS |
| One channel changed by 1 | FAIL, exit 1 | PASS: correct failure |
| The same change with explicit channel allowance 1 | PASS, exit 0 | PASS |
| 2 by 1 versus 1 by 2 with equal pixel bytes | FAIL, exit 1 | PASS: correct failure |
| Invalid PNG | UNAVAILABLE, exit 2 | PASS: unavailable, never false PASS |

These are single-run fixture results, not a production pass rate. No image review, real film
render, playback, visual-editor or upstream runtime trial was performed. No automatic-selection
or paired skill/no-skill evaluation was run. To test the changed procedure, explicitly invoke
`/harden-skill skills/motion-film` in Claude Code or
`$harden-skill skills/motion-film` in Codex.

Commit, push, PR and merge are authorized for this research branch into `greglum/skills`
`main`. Gate results and the merge outcome are checked through the resulting PR. This report
does not grant unrelated installation, production writes, deployment or external messaging.

## Process lessons and rechecks

A worker confused the original PAM header with the normalized decoder output. Reproducing at
the public CLI boundary prevented unnecessary parser flexibility. Keep this single-round
lesson in the report, not the skill body. Output clipping recurred, but source intake and
existing global instructions already own bounded reads; no duplicate policy was added.

Recheck exact source pins and licenses before adaptation; decoder/pixel semantics when FFmpeg
changes; tolerances when capture conditions change; interchange checks when formats, media or
renderer effects change. A future capture driver needs its own evidence and must not convert
the comparator's numeric PASS into full film acceptance.
