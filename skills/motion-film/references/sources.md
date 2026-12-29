# Sources and adaptation

## November 25 animation stack and motion QA

Original refinements and bundled `scripts/check_motion.py`, observed November 25, 2026. No
upstream prose, prompts, or code copied:

- `@flxrnc`, *The Fable 5.2 Motion Playbook* (secondary extraction of post
  `2120207374250049675` / Article `2120190721084862464`, published Nov 10, 2026) and FFmpeg
  `17de9f8597` (`9.1.git`, `freezedetect` and `ebur128` docs): motivated `check_motion.py`
  (automated freeze detection, frame-N duplicate loop-seam check, post-AAC true-peak check),
  hero minimum pixel-width measurement, closed-form spring damping ratios, and shared
  `timing.json` clock.
- `JDhruv14/line-art-animation` at `c43d698913` (MIT, Nov 10, 2026): `references/matching.md`
  (VFR `-vf fps=N` time resampling).
- `xinntao/Real-ESRGAN` at `a4abfb2979` (BSD-3-Clause, Apr 2, 2024) plus independent video
  super-resolution reviews: single-frame GAN temporal flicker and text hallucination caution.

Recheck when FFmpeg filter syntax, codec targets, or destination renderer contracts change.

## November 11 live browser films and scored rounds

`references/live-browser.md` records its own sources and limits in place.
`references/sources-craft.md` covers the frozen rubric and craft sweeps.

## November 7 reference format adaptation

The story structure mapping in `references/direction.md` is original guidance. Higgsfield's
[Content Factory guide](https://higgsfield.ai/blog/higgsfield-introduces-content-factory)
uses references for pacing and format.
[TransNet V2, §1](https://arxiv.org/html/2008.04838#S1) documents missed cuts and false
positives; a detected cut differs from a story beat. Living-page
reuse rights were not established. No upstream text, code, or media was copied. Recheck when
the input scope, bundle, or rights change.

## November 4 reference reconstruction

Independent FFmpeg [stream/frame inspection](https://ffmpeg.org/ffprobe.html) and [scene scoring
implementation](https://github.com/FFmpeg/FFmpeg/blob/eeca9d9280a92ef1536c154346c126cfb9d0ed6a/libavfilter/vf_scdet.c)
support timing inspection and distinguishing a score from a verified cut. No upstream text,
code, or media copied. Recheck when source timing, caption origin, renderer mapping, or
reconstruction scope changes.

## October 29 OpenFilm review

The saved-edit binding check in `references/production.md` is original guidance informed by
OpenFilm contributors' MIT-licensed
[override application](https://github.com/openfilm/openfilm/blob/de5a98bd46e2edfe8a98a6ca5343f925f71d53ff/packages/openfilm/src/overrides.mjs)
and [missing-target warning](https://github.com/openfilm/openfilm/blob/de5a98bd46e2edfe8a98a6ca5343f925f71d53ff/packages/openfilm/src/look.mjs#L56-L64),
observed October 29, 2026. Independent [Upwelling research](https://www.inkandswitch.com/upwelling/),
Ink & Switch, March 2023, section Automatic merging is necessary but not sufficient, supports
reviewing preserved intent after merges. No source text, code, or media copied. Recheck when
editor bindings, scene identity, or save behavior changes.

## October 25 eight-repository refresh

The reusable-style and actor-seed refinements in `references/genres.md` are original wording
informed by LemoLab's
[MY-STYLES.md](https://github.com/lemomo-ai/lemo-opuscar/blob/413a6bd6d78ebd3bdd5abaec9538a26867f890df/MY-STYLES.md)
(MIT code/docs) and John Heibel's
[clawd.js](https://github.com/JohnHeibel/ClaudeAnimationBase/blob/0ac8bf2b31942376cb6b8c4074715595d512acd2/src/clawd.js)
(MIT), corroborated by [Remotion flickering guidance](https://www.remotion.dev/docs/flickering)
(observed October 25, 2026). No upstream code, prompts, characters, or media copied. Recheck
when the base style, actor identity scheme, render sampling, or handoff contract changes.

## October 25 data-to-film review

The data check in `SKILL.md` (`## 2. Ground the story`) is original guidance informed by
Francesco's [production-studio article](https://x.com/francescoinweb3/status/2108882188624121896)
(Oct 10, 2026), Anthropic's
[Dashboards and Motion](https://claude.com/resources/articles/dashboards-and-motion) (Oct 8)
and [Motion export guide](https://support.claude.com/en/articles/17454997-get-started-with-claude-motion),
observed October 25, 2026, and [Spider 2.0](https://proceedings.iclr.cc/paper_files/paper/2025/hash/46c10f6c8ea5aa6f267bcdabcb123f97-Abstract-Conference.html)
(ICLR 2025). No prose, code, or prompts copied. Recheck when data lineage or metric contract changes.

## October 6-7 direction and October 21 production review

`references/production.md` and `references/genres.md` (Oct 21, 2026) generalize ideas from:
[yihui-dev
collection](https://github.com/yihui-dev/awesome-opus5-5-videos/tree/92aee2f586ac0715cb3cbcb6384834f98a33383d)
(MIT),
[Lemo](https://github.com/lemomo-ai/lemo-opuscar/tree/b5e8ef93930b6d828f352055a689320f138237b1)
(MIT code), [Mexicat
MV](https://github.com/mexicat/pdoom-video/tree/fa164b74fd0b26a99375715b619c55b4a0fb3d05) (MIT),
[JohnHeibel
MV](https://github.com/JohnHeibel/PDoomVideo/tree/fa546a38092e75f2b079e6a86d6abc54dd525d17), [MG
styles](https://github.com/Vincentwei1021/mg-styles-15/tree/49052d80bfaf9fa8412cc9710530e5e95a3b8d8c)
(MIT),
[AnimationBase](https://github.com/JohnHeibel/ClaudeAnimationBase/tree/0ac8bf2b31942376cb6b8c4074715595d512acd2)
(MIT), [Athemeroy
brief/effect-fit](https://github.com/athemeroy/awesome-claude-5-5-videos/blob/87e5cbfaa4bf1f6516a6c69be58c42a9b85a1041/docs/production-brief.md)
(CC BY 4.0), and [Chinese prompt
collection](https://github.com/joeseesun/opus-video-prompts/tree/7977c807781d4ba7c235247b8899a72575a30d00).
Recheck selected files and asset rights before reuse.

## October 24 recorded-footage and beat-grid reviews

Recorded-footage edits in `references/genres.md` draw on Browser Use's
[video-use](https://github.com/browser-use/video-use/tree/43cfc566833548093455c9d4a46bd69913b7e552) (MIT, Oct 24, 2026),
[OpenTimelineIO time ranges](https://github.com/AcademySoftwareFoundation/OpenTimelineIO/blob/main/docs/tutorials/time-ranges.md),
[FFmpeg 8.0 trim/atrim](https://raw.githubusercontent.com/FFmpeg/FFmpeg/n8.0/doc/filters.texi), and
[W3C WAI captions](https://www.w3.org/WAI/media/av/captions/) (Sept 17, 2024). Music-led downbeat
checks draw on [librosa 0.11.0 beat_track](https://librosa.org/doc/0.11.0/generated/librosa.beat.beat_track.html)
and [MIREX Audio Downbeat Estimation](https://music-ir.org/mirex/wiki/2026:Audio_Downbeat_Estimation) (Oct 24, 2026).

## Reusable campaigns (November 14, 2026)

eigen's [roundup](https://x.com/e1genqq/status/2121340063254556890) and linked
[campaign article](https://x.com/i/article/2109996653650354178) (Oct 13, 2026) plus Remotion v4.0.540
[Passing props](https://github.com/remotion-dev/remotion/blob/596c2ed0cd3b274065bc1ef76eb82241bd6dbf19/packages/docs/docs/passing-props.mdx)
motivated approved variant inputs, transition copy checks, and per-format layouts in
`references/production.md`. Recheck when campaign inputs, layout, fonts, or renderer change.

## Motion dynamism, BT.709 color tags, and seamless Canvas loops (November 27, 2026)

Adapted from MIT-licensed `scenario-labs/skills` (`v0.63.0`, commit `3c4d18cd0be2e5280a5accebfeef9ddc98b9a15b`, checked 2026-11-27):
- `scripts/check_dynamism.py` translates `scenario-kinetic-film` `dyn.py` and `holds.py` into pure Python stdlib + `ffmpeg` (adding `--allow-hold` exemptions without OpenCV/NumPy).
- `assets/loop-template.html`, `scripts/render_loop.mjs`, and `references/seamless-loops.md` adapt `scenario-motion-loops`, adding explicit macOS Google Chrome rejection (Chromium issue 577651758) and standalone `--qa` BT.709 / duplicate-frame / seam regression tests.
- `scripts/probe_export.py` adds `--require-bt709` and `--color-range` metadata enforcement.

## Software product-film capture and cut-blink checks (December 6, 2026)

- `scripts/check_motion.py` (`--check-cut-blinks`) adds pure-Python `ffmpeg signalstats` transient
  1-2 frame luma blink detection that ignores clean hard-cut brightness steps.
- `references/app-films.md` and `references/render-review.md` add pre-scroll capture settling,
  sticky-bar height filtering (<30% viewport), deterministic recording-texture seeking, and
  gliding camera motion across hard cuts. Recheck if FFmpeg `signalstats` metadata output changes.

## Word-anchor narration retiming, decoded cadence, and audio bounds (December 9, 2026)

Original Python standard-library implementations informed by MIT-licensed upstream projects
(observed December 9, 2026; zero upstream prose or code copied):

- `Leonxlnx/earshot` (`7a7f7c5c70d4`, MIT, Nov 20, 2026): informed opt-in `--fail-on-silent`,
  `--min-lufs`/`--max-lufs`, `--max-lra`, and `--check-silence` bounds in `scripts/check_motion.py`.
  Recheck when upstream word-alignment schemas or FFmpeg `ebur128`/`ffprobe` frame fields change.

## Product-film choreography and UI-first guidance (December 29, 2026)

Original wording in `references/app-films.md` and `references/direction.md` informed by
observed references (no source prose, frames, layouts, or assets copied):

- `maxinspo` (post `2136754550472056863`): motivated checking existing design tokens, layout
  grid, hierarchy, and contrast before filming (`references/app-films.md`).
- `Monisburst Muse` (post `2136502194124034100`) and `ISOM` (post `2136466870970863755`):
  motivated type-to-product transitions, spatial camera moves, and cursor-led evidence
  (`references/direction.md`).
- Local catalog guidance: authorization-gated UI fixes, data reconciliation, real-capture
  distinction for behavior proof, and 360 px feed-width legibility checks.

Recheck when product-film capture or choreography guidance changes.

## Fixed-stop handoff sampling and converging-mark choreography (December 29, 2026)

Original wording in `references/render-review.md` and `references/direction.md` informed by
observed references (no source prose, code, frames, or assets copied):

- Google Gemini DemoLab
  [`nano-banana-parallax`](https://github.com/google-gemini/demolab/tree/19edd061dae1c4d792928177b7b8a16f0de8e7b6/skills/nano-banana-parallax)
  (`19edd061dae1c4d792928177b7b8a16f0de8e7b6`, Apache-2.0): informed the five fixed capture
  stops (`before`, `start`, `25%`, `50%`, `95%` in `scripts/qa_capture.mjs`) and layered-title
  depth guidance (`references/render-review.md`, `references/direction.md`).
- Phil Schmid [post `2135721025132519514`](https://x.com/_philschmid/status/2135721025132519514)
  (contact sheet observed December 29, 2026; audio not checked, no reuse license stated):
  informed sequential chart/diagram labels and many marks resolving into one
  (`references/direction.md`, `references/render-review.md`).
- Local catalog additions: adding the `75%` and post-settle (`after`) stops, sampling the
  encoded video output at delivery size and `360 px` phone width (with consecutive-frame
  fallbacks for hard cuts and short transitions), competing-text separation,
  foreground-occlusion checks, and one-to-one count reconciliation.

Recheck when handoff sampling stops, transition checks, or upstream DemoLab capture scripts change.
