# Creative export correction re-review

APPROVE the corrected snapshot. Both reproduced P2 findings are resolved. This review covered the three correction paths against the original frozen handoff; the other13 creative files remain covered by the first review.

## Exact reviewed content

| Path | SHA-256 |
| --- | --- |
| skills/repurpose-long-video/scripts/export_clips.py | a1422e9dcd33683d6ef056e2661e0f1827b84584828e7b8861492f3f6412c419 |
| skills/repurpose-long-video/scripts/test_export_clips.py | 0955e858e2e5a4e8e56c2f4d1974f52145e9d1b67dd976e4844e30891c583d56 |
| skills/repurpose-long-video/references/clip-export.md | 172f2fb83dbbd994ab04cdad4bb3264ce5970c50f77b05c061cba88cd27c0f14 |

All three files still match the frozen correction receipt after the probes.

## Independent checks

- Re-ran the original delayed-audio reproduction. Export succeeds with both video and audio lasting2seconds. Decoded waveform has zero mean-square energy in0.1-0.3seconds and0.007795 in0.6-0.8seconds. The original half-second audio delay is retained as silence rather than moved to the start.
- Repeated a cut after the source audio had begun, using `[1,2)`. Export succeeds with1second audio/video, audio start0, and audible early waveform energy0.007657. The origin correction does not add a second delay to a later cut.
- Checked a clip wholly before audio onset: source audio starts around1.9768seconds, selected video is `[0,1)`. Export succeeds with a1second padded audio track and1second video. Empty overlap does not break the padded path.
- Re-ran the90-degree display-matrix reproduction. The exporter returns2 with the explicit display-transform refusal and creates no output directory. It no longer applies the encoded-pixel crop in a different orientation. The narrow refusal matches the updated guide; no general transform normalization is implied.
- The positive decoded-tail-duration guard now refuses unavailable duration instead of extrapolating a VFR endpoint. No real missing-duration source was produced in this review, so this is code/refusal inspection rather than a media-runtime claim.
- PASS: all23 repurpose-long-video tests, including existing selector tests and the new real delayed-audio/rotation regressions. The suite retains source/output preservation, NTSC/VFR timing and malformed-plan coverage.

The audio filter now measures timestamps from the effective video origin, pads to its interval, and checks encoded audio start/duration. The guide accurately distinguishes encoded proof from context, subject safety, captions, listening and full playback acceptance. The added regression tests address the confirmed failures rather than framework mechanics or a count target.

No source edits, external media, provider calls, installed Chrome, native skill selection or blind effectiveness trial were performed. Human playback/listening and broader source-format coverage remain unrun. Final integrated catalog, export/privacy and exact-head release gates remain parent-owned.
