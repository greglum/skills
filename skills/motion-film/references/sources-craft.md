# Craft, simulation, and review-tool sources

Original synthesis and local helpers. Pinned sources below establish upstream ideas, licenses,
and recheck triggers; they do not establish local render quality or behavioral skill lift.

## December 31, 2026 creator-tutorial review

Read from auto-generated captions, not frame measurements; timestamps rechecked against those
captions January 1, 2027. No reuse license established for the videos; no prose, prompts, or media
copied. Recheck if a video or a timing default changes.

- Nick Saraev, [AI video editing course](https://www.youtube.com/watch?v=5C_l4yBFeq8): picks four graphics that cover the range
  (19:30), fits labels by rendered width and compares by wipe (19:58 to 20:15), and applies taste
  after copying a style (14:17). Not adopted: opening on an unrelated viral clip (43:18).
- Sanji Nai-Chien, [three commercials](https://www.youtube.com/watch?v=YnTFCbDFQ5Y): takes one idea from each reference (09:33),
  exports UI as SVG for close-ups (12:05), and treats UI parts as depth objects (22:05).
- Sanji Nai-Chien, [launch video from code](https://www.youtube.com/watch?v=D5qpBbEWTxo) and [24-hour version](https://www.youtube.com/watch?v=-wuREoa4inE): the
  storyboard comes first and states holds and camera moves (11:02; 12:53).
- Sanji Nai-Chien, [design-system method](https://www.youtube.com/watch?v=9XvKyoz6Nmo): one shared system keeps scenes consistent
  (04:20).
- Not adopted from those videos: overshoot on text and camera (`YnTFCbDFQ5Y`, 10:23 to 10:40),
  constant camera drift, which would move held text (`-wuREoa4inE`, 14:20), and never coming to
  rest (`D5qpBbEWTxo`, 09:10).
- Our own additions, not from the videos: no flat uniform holds and no center-square vertical
  crops.
- Kaye, [exDMmwHpd7Q](https://www.youtube.com/watch?v=exDMmwHpd7Q): sketches the motion before prompting (08:02 to 08:14).
- AI LABS, [0ewTWJtsKiE](https://www.youtube.com/watch?v=0ewTWJtsKiE): covers the logo to test product specificity (11:04 to
  11:15).
- Riley Brown, [r-36rTcO_h4](https://www.youtube.com/watch?v=r-36rTcO_h4): storyboards over actual source frames (36:13 to
  36:32).
- HeyGen HyperFrames (Apache-2.0; ideas only, no code copied):
  [seam-gate.mjs](https://github.com/heygen-com/hyperframes/blob/39d059e7f760e7961edc8ec75cfaae4243a4a1e8/.agents/skills/motion-doctrine/scripts/seam-gate.mjs)
  at `39d059e` checks projected subjects across cuts, and
  [oversized-cursor](https://github.com/heygen-com/hyperframes/blob/afdc85d3a71e3b830ed5c36e92a751ca7d552920/.agents/skills/oversized-cursor/SKILL.md)
  at `afdc85d` anchors pointer presses at the tip.

## November 11, 2026 rubric review

The frozen-rubric section in `references/production.md` is original guidance from scored
production rounds. Two sources informed order and noise checks: Wei Lin,
["Reels-RSI"](https://arxiv.org/abs/2610.14495v1), arXiv 2610.14495v1, submitted October 10,
2026 (CC BY 4.0; judges picked the second-shown reel 62 to 81 percent of the time), and
Abhay Zala and others, HeyGen Research,
["Benchmarking Code-to-Video"](https://www.heygen.com/research/introducing-code2video-benchmark),
September 18, 2026 (no reuse license established; ~75 percent human-VLM agreement with
position and own-family bias). Observed November 11, 2026, rechecked November 12. No text,
code, or data copied. Recheck when scored rounds show disagreement above recorded noise.

## October 23, 2026 craft sweep

Defaults in `references/timing.md`, script checks in `references/narration.md`, reference desk
in `references/direction.md`, gates/critique in `references/production.md`, and motion notes in
`references/genres.md` and `references/remotion.md` are original guidance (source numbers are
paraphrased defaults, not locally measured). No upstream prose, code, presets, or media copied.

- X articles (no reuse license established): Francesco ([Oct 10, 2026](https://x.com/francescoinweb3/status/2108882188624121896)), seeco ([Oct 2, 2026](https://x.com/seeconvm/status/2106096193235259564)), beamnxw ([Oct 9, 2026](https://x.com/beamnxw/status/2108616740846420354)), rari ([Oct 1 and 27, 2026](https://x.com/0xwhrrari/status/2105643919119696297)), observed Oct 23-27, 2026: reference desk, six gates, shots as events, 2 fps + consecutive-frame strips, 4-field corrections.
- Remotion 4.0.535 (observed Oct 23, 2026): closed-form `spring()` behavior and per-segment `interpolate` easing.
- Content-tool notes (Oct 23, 2026, ideas only): [FLUX.2 @ 50fe516](https://github.com/black-forest-labs/flux2/tree/50fe5162777813d869182b139e83b10743caef15) (Apache-2.0 code), [Kokoro @ dfb907a](https://github.com/hexgrad/kokoro/tree/dfb907a02bba8152ca444717ca5d78747ccb4bec) (Apache-2.0), [ACE-Step 1.5 @ ca1e85f](https://github.com/ace-step/ACE-Step-1.5/tree/ca1e85fe9430179831e6bc6be790c332190a3866) (MIT), [Podcastfy @ 053b54a](https://github.com/souzatharsis/podcastfy/tree/053b54a0917e35edb2808049499292361ccaae7b) (Apache-2.0), [short-video-factory @ 5ade9ec](https://github.com/YILS-LIN/short-video-factory/tree/5ade9ecfe0feab4c022710140efb3703004691f4) (AGPL-3.0).
- Recheck when pinned sources change timing, caption, or audio defaults, or owner tokens disagree.

## Painted-material sources (October 25, 2026)

Original texture-space and exposure-cadence guidance in `references/genres.md` prompted by
Tobia Donadon's [Shorts Animator post](https://x.com/tobiadonadon_/status/2114445880522604545)
and [product page](https://www.tobiadonadon.com/projects/construct/material/skills/shorts-animator)
(license unavailable). Corroborated by Toon Boom
[Harmony 25 Pencil Line Texture](https://docs.toonboom.com/help/harmony-25/premium/reference/node/filter/animate-pencil-line-texture-node.html)
(updated March 26, 2026), Disney Animation's
[Texture Mapping for Cel Animation](https://media.disneyanimation.com/uploads/production/publication_asset/45/asset/2DTextureMapping_1998.pdf),
and Remotion's [Flickering](https://www.remotion.dev/docs/flickering) (observed Oct 25, 2026;
redistribution rights not established). Recheck when style, sampling, or output profile changes.

## Simulation and synthesized-audio sources (October 25, 2026)

Guidance in `references/simulations.md` and `references/narration.md` informed by Matter.js
[Runner](https://github.com/liabru/matter-js/blob/b8ee71cd7f9b49f53639ddaedd6254f1929bcbe5/src/core/Runner.js)
and [Engine](https://github.com/liabru/matter-js/blob/b8ee71cd7f9b49f53639ddaedd6254f1929bcbe5/src/core/Engine.js)
(MIT, Sept 30, 2026), Tone.js
[offline renderer](https://github.com/Tonejs/Tone.js/blob/445b94d4c0ade2d5c2f60c60f3e48749eb3322d9/Tone/core/context/Offline.ts)
(MIT, Oct 25, 2026), Remotion [frame-order guidance](https://www.remotion.dev/docs/flickering),
Dimforge [JavaScript determinism](https://rapier.rs/docs/user_guides/javascript/determinism/),
and MDN [OfflineAudioContext.startRendering](https://developer.mozilla.org/en-US/docs/Web/API/OfflineAudioContext/startRendering)
(living pages observed Oct 25, 2026). Recheck on engine, replay, or audio-export changes.

## Review sheets, paired frames, and frame comparison (October 26, 2026)

All three comparison helpers in `references/review-helpers.md` are original Python/FFmpeg code
with no upstream prose or code copied:

- **Pixel comparator (`compare_frames.py`):** observed Oct 26, 2026; motivated by Mapbox [pixelmatch](https://github.com/mapbox/pixelmatch/tree/ab76f526ef951c0ec6284e314a700e161b1800e6) (ISC) channel-delta vs pixel-budget split, plus FFmpeg [image formats](https://ffmpeg.org/general.html#Image-Formats) and [image2pipe](https://ffmpeg.org/ffmpeg-formats.html#image2_002c-image2pipe).
- Recheck when FFmpeg filters, pixel formats, comparison semantics, or review contracts change.
