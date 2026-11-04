# Creative integration review

REVISE before publication. Reviewed the frozen16-file creative allowlist in the integration worktree against base `4fc370754e709518d3b2e32fe1395fa84d8642e4`. All16 content hashes still match the handoff at review completion. No source was edited.

## Findings

- **P2: audio start offsets are discarded.** `skills/repurpose-long-video/scripts/export_clips.py:210` uses `asetpts=PTS-STARTPTS` after trimming audio. That rebases the first surviving audio sample to zero, even when it originally follows the effective video start. A generated three-second video with audio delayed by half a second exports `[0,2)` with exit0/EXPORTED; source audio starts at0.476780 seconds, while exported audio starts at0 and lasts1.523220 seconds. The relative sound position is changed while timestamp acceptance still passes because it only compares video timing and audio presence. Keep audio timestamps relative to the effective video cut start, or pad the leading gap deliberately, and verify preserved audio/video alignment with an appropriate codec tolerance. Extend the closest real-media fixture to cover delayed audio and a cut beginning after audio has started. Reproduction: `/tmp/review_clip_audio_offset.py`; scratch fixture directory was sent to parent.

- **P2: crop coordinates are validated in one orientation and applied in another.** `skills/repurpose-long-video/scripts/export_clips.py:155-160` and `references/clip-export.md` define the crop in encoded source pixels, but the ffmpeg input at lines203-206 uses default automatic rotation. A generated320x180 source with a90-degree display matrix exports the valid encoded crop `[114,10,90,160]` successfully, while ffmpeg rotates the input before cropping and clamps the x coordinate. The decoded export has mean absolute channel error124.29 from the intended encoded crop and1.81 from the automatically rotated crop. Its receipt still records the original crop. Honor the declared coordinate space and output transform, or refuse nonidentity display transforms before creating output. A narrow refusal is sufficient for this fixed-crop slice; no general rotation framework is needed. Add a representative display-matrix regression. Reproduction: `/tmp/review_clip_rotation.py`.

## Nonblocking evidence note

`export_clips.py:74-75` estimates the final frame's duration from the preceding interval when decoded duration is absent. That estimate cannot prove an exact final VFR boundary by itself. My generated MP4/MKV/WebM/AVI sources all supplied a final duration, so I did not establish an additional runtime failure. Prefer explicit unavailable evidence or a verified video-specific endpoint for that branch rather than calling an inferred tail exact. Container duration alone can include a longer audio stream.

## Scope and checks

Read the whole exporter, all new tests, clip-export guide, selector contract,16-file diff, and film-craft/source-rights notes. The narrow authority, actual-rejection, fit, stage-routing, private-export and isolated-run changes preserve their owner boundaries. No new skill, dependency, provider or publication action is implied. Film-craft explicitly identifies the source license discrepancy and claims no copied text/code or runtime generation capability; I did not independently re-audit every upstream source file.

PASS: repurpose-long-video's21 tests, including real NTSC/VFR encoding cases; catalog checker51/0; original/new output preservation in the existing suite; frozen content hashes. Additional safe synthetic probes reproduced both findings without external media or services. Code size is bounded and the tests exercise meaningful output/identity/timing contracts rather than reasserting constants.

No installed Chrome, upstream executable, real user media, provider call, full playback/listening, native skill-selection test or blind benefit comparison ran. Existing tests do not cover delayed audio or transformed video orientation. Parent should repair the two confirmed boundaries, rerun affected real-media tests, and request a focused re-review of the changed paths.
