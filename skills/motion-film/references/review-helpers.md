# Capture and export review helpers

Use the project's existing capture, comparison, and delivery tools first. When none exist,
these bundled Python 3 helpers inspect local media using installed `ffmpeg` or `ffprobe`.
They install nothing, make no network calls, and never overwrite existing outputs. Extraction
or metadata checks alone never establish visual quality, pacing, or playback acceptance.

## Extract review sheets

```sh
python3 -B -I <motion-film>/scripts/contact_sheet.py film.mp4 review/film-v2 --every 1
```

[`contact_sheet.py`](../scripts/contact_sheet.py) requires a new output directory, writes
4 by 4 pages of 360 px-wide samples (`sheet-NNNN.png`), and saves `ffmpeg.log` and
`manifest.json` mapping one-based row and column positions to decoded frame seconds from the
first video frame. Blank trailing cells are unused.

- Open every page (including the last) and use `manifest.json` to locate findings.
- Extract the final frame separately if needed; `--every` selects the next actual frame at
  least N seconds after the previous sample, not exact grid times or the end frame.
- `EXTRACTED` (exit 0) means sheets were written; exit 1 is failure, exit 2 is invalid input
  or unavailable FFmpeg. On failure, retry into a new directory.
- A sheet is an overview only; run consecutive-frame cut checks and playback review in
  `references/render-review.md`.

## Compare captured frames

```sh
python3 -B -I <motion-film>/scripts/compare_frames.py review/fresh.png review/backward-seek.png
```

[`compare_frames.py`](../scripts/compare_frames.py) reads local PNG, JPEG, BMP, PPM, or PAM
stills, decodes one frame as 8-bit RGBA without resizing, emits JSON, and writes no files.
Exit 0 passes, 1 fails, 2 means invalid input or unavailable FFmpeg.

- Different dimensions fail. Do not use it to certify HDR, wide-gamut, or high-bit-depth
  equivalence (8-bit RGBA conversion drops higher bit depths). Alpha and RGB behind
  transparency count as channels.
- Exact match is default. If the capture contract permits noise, declare both
  `--max-channel-delta` (0 to 255) and `--max-different-pixels` before running. Small pixel
  counts can still hide a changed number or label.
- Compare the same time after different seek histories, and compare two times with planned
  motion (identical captures across motion imply a broken time control). Keep visual review
  separate (`references/render-review.md`).

## Compare reference and draft frames

```sh
python3 -B -I <motion-film>/scripts/pair_event_frames.py reference.mp4 draft.mp4 pairs.json review/v2
```

[`pair_event_frames.py`](../scripts/pair_event_frames.py) compares known cleared local media at
1 to 64 named event time pairs (`[{"event": "...", "reference_seconds": 1.2, "draft_seconds": 1.8}]`)
into a new output directory. For trimmed edits, map output times back to source times first.

- Times are seconds from each input's first decoded video frame; the helper picks the first
  actual frame at or after each request.
- Each `pair-NNN.png` places reference left and draft right inside 360 px square cells without
  cropping (preserving display aspect with padding), alongside `manifest.json` (requested and
  decoded times, input SHA-256 digests, FFmpeg version, commands) and per-pair logs.
- Choose pairs from the scene contract before judging fidelity; extract native-size and
  consecutive frames for fine detail or timing. `EXTRACTED` does not prove conformance,
  playback, or audio.

## Inspect encoded metadata

```sh
python3 -B -I <motion-film>/scripts/probe_export.py film.mp4 \
  --width 1920 --height 1080 --fps 30 --duration 30 \
  --require-audio --video-codec h264 --pixel-format yuv420p \
  --require-bt709 --color-range tv
```

[`probe_export.py`](../scripts/probe_export.py) checks a local media file against the
declared delivery contract using installed `ffprobe`. Pass the contract values, never values
copied from the output being inspected. Exit 0 is `PASS`, 1 is `FAIL`, 2 is `UNAVAILABLE`.

- FPS accepts rationals such as `30000/1001` (0.001 rounding). Duration and start tolerance
  default to 0.1 s (`--tolerance`). Omit `--require-audio` when audio is optional, or
  codec/pixel constraints when unspecified.
- `--require-bt709` asserts `color_space`, `color_primaries`, and `color_transfer` all equal `bt709`; `--color-range tv` verifies studio limited range.
- Requires one primary video stream (excluding attached cover art). Intentionally silent
  deliverables or multi-angle/delayed-audio tracks need the project's verifier.
- Uses `duration_ts * time_base` for stream lengths and never substitutes container length for
  missing stream duration (reporting `UNAVAILABLE` instead).
- Metadata agreement alone does not prove constant frame cadence, decoded picture quality, sync,
  loudness, captions, or target playback. Pass `--check-cadence` (`--cadence-tolerance` default
  `0.35`) to check decoded video frame presentation timestamps for monotonic step consistency, and
  pass `--require-faststart` to verify ISO BMFF `moov` appears before `mdat` for progressive web
  streaming (`UNAVAILABLE` on non-MP4/MOV containers). Verify audio playback in the target
  environment as well.
- Check installed FFmpeg CLI options after tool upgrades: FFmpeg 9 removed
  `-filter_complex_script` (use `-/filter_complex <file>`; observed October 23, 2026; recheck
  when upgrading FFmpeg or running custom filter-script pipelines).

## Check motion, loop seams, and post-encode audio

```sh
python3 -B -I <motion-film>/scripts/check_motion.py film.mp4 \
  --min-freeze 0.5 --allow-hold 4.0:5.5 --check-loop-seam --check-cut-blinks --check-audio-peak --max-true-peak -1.0
```

[`check_motion.py`](../scripts/check_motion.py) uses installed `ffmpeg` to catch four defects
that still frames and container probes miss. Exit 0 is `PASS`, 1 is `FAIL`, 2 is `UNAVAILABLE`.

- **Unplanned freezes:** runs `freezedetect` across the primary video stream and fails on any
  frozen stretch at or above `--min-freeze` outside declared `--allow-hold START:END` windows.
- **Loop-seam duplicate frame (`--check-loop-seam`):** compares decoded frame 0 against the
  last frame and fails if they are identical or within `--loop-max-mean-delta` (default `2.0`
  mean RGB channel delta, catching lossy-encoded frame-N loop stutter). Larger difference still
  needs visual velocity/pose review across the seam.
- **Cut-frame blinks (`--check-cut-blinks`):** reads per-frame luma (`signalstats` `YAVG`) and
  flags 1 to `--blink-max-frames` (default `2`) transient dips or flashes exceeding both
  neighboring frames by `--blink-threshold` (default `20.0`), catching unready frames around hard
  cuts without flagging clean brightness step-changes.
- **Post-encode audio (`--check-audio-peak`, `--check-silence`):** runs `ebur128=peak=true`
  and fails when true peak exceeds `--max-true-peak` (default `-1.0` dBTP), catching AAC
  intersample peak clipping introduced after mixing. Silent tracks pass by default under bare
  `--check-audio-peak` for backward compatibility; pass `--fail-on-silent`, `--min-lufs`,
  `--max-lufs`, and `--max-lra` to enforce delivery loudness and non-silent audio bounds, and
  pass `--check-silence` (`--silence-db` default `-55.0`, `--min-silence-sec` default `1.5`) to
  fail unexpected dead air outside declared `--allow-hold` windows.

## Remap cues after narration re-voicing

```sh
python3 -B -I <motion-film>/scripts/retime_words.py \
  --scratch scratch-words.json --final final-words.json --cues cues.json --out timemap.json
```

- [`retime_words.py`](../scripts/retime_words.py) computes a monotone longest-common-subsequence
  piecewise `timemap` from scratch word timestamps to final word timestamps, remaps cue times,
  and fails (exit `1`) when matched word coverage falls below `--min-coverage` (`0.6`) or any
  unmatched stretch exceeds `--max-unmatched-sec` (`2.0`).

## Mix timeline audio and master loudness

```sh
python3 -B -I <motion-film>/scripts/mix_timeline_audio.py timeline.json --out mix.wav \
  --target-lufs -16 --true-peak -1.5 --lra 11 --duck-db -10
```

- [`mix_timeline_audio.py`](../scripts/mix_timeline_audio.py) verifies input stems and `kit.lock.json`
  SHA-256 digests safely, aligns Foley cues by measured `peak_ms`, applies speech-activity ducking
  (`-9` to `-12` dB) on music, runs two-pass FFmpeg `loudnorm`, remeasures the staged master with
  `ebur128`, and preserves existing files unless `--force` succeeds after acceptance.

```json
{
  "schema": 1,
  "duration_ms": 4000,
  "voice": "voice.wav",
  "music": { "path": "music.wav", "offset_ms": 0, "gain_db": -6.0 },
  "kit": "kit/kit.lock.json",
  "events": [
    { "cue": "ui_tap", "at_ms": 1250, "gain_db": -3.0 }
  ]
}
```

- `duration_ms` must be in `[400, 1800000]` (matching the EBU R128 minimum 400 ms gating block).
  `voice` and `music` accept a relative path string or `{ "path", "offset_ms", "gain_db" }`.
  `events[]` aligns each cue's measured `peak_ms` from `kit.lock.json` onto `at_ms`.

## Check motion dynamism and seamless loop QA

```sh
python3 -B -I <motion-film>/scripts/check_dynamism.py film.mp4 --max-still-share 0.40 --max-hold 0.60
node <motion-film>/scripts/render_loop.mjs --qa loop.mp4
```

- [`check_dynamism.py`](../scripts/check_dynamism.py) samples decoded luma frames at 24 fps
  (160x90) in pure Python stdlib via `ffmpeg` and fails if unallowed still-frame share exceeds
  `--max-still-share` (default `0.40`) or any unallowed hold exceeds `--max-hold` (default `0.60` s).
  Pass `--allow-hold START:END` (repeatable) for deliberate editorial pauses.
- [`render_loop.mjs`](../scripts/render_loop.mjs) (`--qa`) verifies loop seam continuity across frame
  N-1 -> 0 -> 1, detects duplicated end-frames (`frame N == frame 0`), and checks BT.709 color tags.
