# Capture and export review

Use the project's existing capture and renderer interfaces. Record the source revision,
browser/renderer, dimensions, fonts, palette, motion mode, fixed data, assets, scene, and time.
Bundled CLI helper commands (`contact_sheet.py`, `compare_frames.py`, `pair_event_frames.py`,
`check_motion.py`, `probe_export.py`) live in `references/review-helpers.md`.

## Frames and handoffs

1. Wait for explicit readiness: required assets decoded, fonts loaded, timeline built, and the
   requested frame applied. A fixed delay alone does not establish readiness. Stop dependent
   capture on an asset error or timeout.
2. Capture the opening, meaningful action, and payoff of each changed scene (using the
   project's sheet tool or `contact_sheet.py` as an overview). Also inspect consecutive frames
   across each cut and changed handoff (last frame before to first frame after, including
   overlap). For loops, check consecutive frames across the end/start seam for position,
   velocity, visibility, and audio, plus any reset or empty interval and settled frame
   separately against the approved still. Keep fixed backgrounds unchanged through the reset.
3. Confirm seeking changes the picture: identical frames at different planned-motion times
   mean capture ignores time and invalidate frame evidence. Compare a chosen time (plus a
   transition time and endpoint) after forward, backward, and unrelated seeks under identical
   conditions (with the project comparator or `compare_frames.py`). Encoded file hashes are
   not frame evidence.
4. Inspect images at delivery size:
   - Unless the owner sets other sizes, keep body text >= ~2.6% of the short side (28 px at
     1080), titles 4 to 9% of frame height, and hero text >= 1.8x the next text size, all
     inside safe margins. Shorten headlines that wrap past two lines rather than shrinking.
   - Measure the hero subject's rendered pixel width in every main shot at delivery resolution
     against the brief's minimum (first stills frequently frame too wide, shrinking characters
     or product focal points into dots at phone scale).
   - Review a 360 px-wide sheet for phone destinations; text unreadable there fails.
   - Place captions as an overlay in the lower title-safe area; re-split overflowing caption
     groups rather than shrinking below minimum readable size or clipping. Keep only small
     critical labels out of the caption span and leave room for platform controls.
   - Check peak motion extent, blank frames, stranded layers, competing focal points, and
     >= 4.5:1 contrast behind text/marks (never relying on color alone). For overlapping
     scene transitions whose combined opacity dips below 1, paint an opaque stage ground on
     the master root so the default white page cannot flash through dark seams. Check each
     aspect variant at its own size (`references/direction.md`, Choreograph the handoff).
   - For demonstrated clicks, inspect target visibility through approach, press, and result,
     and verify that the pointer hotspot stays on target throughout press compression;
     for typing, inspect focus, character progression, blur, and populated field.
5. Measure motion and watch normal playback end to end for a new film (or the changed sequence
   and neighbors for an update). Run `check_motion.py` (or `ffmpeg -vf freezedetect`) on the
   encoded draft so unintended frozen graphics cannot pass still-only inspection, pass
   `--check-cut-blinks` on multi-shot edits to catch 1-2 frame unready blinks around hard cuts,
   and check `--check-loop-seam` on loops and `--check-audio-peak` after final AAC encoding. Check holds,
   pacing, transitions, and player controls; verify changed flashes against the flash rule in
   `SKILL.md`. Flag stretches with no new element against the stillness limit in
   `references/timing.md`, weighing stillness leads against intended reading holds before adding
   motion. Check muted playback and, for narrated films, audio-only comprehension. Profile
   costly filters/3D layers under playback conditions, and run real-time checks
   (`references/live-browser.md`) for live browser films.
6. Check the encoded result against the timeline's declared intervals (`references/timing.md`,
   Interval modes): opening hook, reading windows, moving-cut velocity, and intentional holds.
   At a moving cut, track the visible subject through the boundary itself and compare its
   projected position, signed velocity, and scale with the intended path.
   Align each effect's measured peak, not its file start, with the measured transient. Confirm
   that dated claims and captured surfaces still match their sources.

### Fixed-stop handoff sampling (encoded output)

For each changed transition or handoff, decode and sample the encoded video at seven fixed
stops: **before** the handoff, **at** start (`0%`), **25%**, **50%**, **75%**, and **95%**
through the transition, and **after** it settles (for hard cuts, use consecutive boundary
frames; for short transitions where stops coincide, inspect every available frame). Inspect
each sampled frame at delivery size and at `360 px` phone width for four failure modes:

- **Competing text:** outgoing titles, labels, or captions clear before incoming copy becomes
  readable so two text layers never fight during overlap.
- **Foreground occlusion:** moving subjects, masks, or layered titles never unintentionally
  cover or clip live labels or focal data; deliberate depth layering behind a foreground element
  keeps key glyphs legible.
- **Chart label timing:** sequential callouts, delta tags, and totals appear only as their bars
  or series reach grounded values and hold long enough to read.
- **One-to-one counts:** check one mark per stated item before convergence or after expansion.
  During the handoff, account for each item and check for unintended duplicates,
  disappearances, or leftover marks.

## Compare an adopted reference

For a requested reference match, compare the draft against adopted relationships in its
reference spec (`references/direction.md`, Study a reference), matching key events across
explicit time pairs (via the project tool or `pair_event_frames.py`). Inspect consecutive
frames for motion and listen for sound cues. Keep this conformance pass separate from the
blind critique (`references/production.md`, Run the critique loop). Tie findings to the
reviewed render, fix the owning cue/scene input, and recapture affected events and neighbors.
Missing reference media leaves the requested match unverified; continue independent checks.

## Check execution and coverage

Read each audit section's execution status and sampled times, not just its finding count.
Zero findings with zero samples, an unstarted browser, or an earlier lint failure is unrun.
Record omitted samples and inspect omitted changed handoffs before claiming coverage. Capture
or decode success never marks visual review, watching, or listening complete.

This evidence check is informed by the HyperFrames
[check command](https://github.com/heygen-com/hyperframes/blob/8bca7c4417b59b47fca851183a8d47a4565bad0c/packages/cli/src/commands/check.ts)
(Apache-2.0, observed October 10, 2026; recheck when audit output or renderer changes).

## Encoded output

When a media file is requested, use the installed renderer and encoder matching the target
container. Inspect metadata with the project verifier or `probe_export.py` (container, codecs,
dimensions, duration, fps, pixel format, audio streams, color metadata, AI-disclosure/provenance
metadata, and subtitle/chapter sidecars). Check video, audio, and container durations and start
offsets separately. Compare decoded audio with picture on the encoded presentation timeline,
and decode/play representative frames and loop boundaries.

Inspect each thumbnail or poster as its own settled scene frame (never a transition, end card
only, or placeholder subtitle). For requested transparency, decode alpha-aware frames,
inspect alpha and transition edges composited over light and dark footage, and verify target
browser/editor playback (reporting unavailable target playback as unverified).

Report only files actually produced; separate passed, failed, unavailable, and unrun checks.
Subjective scores and fixed review-round counts are not acceptance evidence. Restore inspection
aids before export, and never hide a defect by fading or shrinking it.
