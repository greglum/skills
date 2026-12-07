---
name: video-color-grade
description: >-
  Color grade, color correct, or reference-match local video and stills with deterministic
  33x33 .cube LUTs, look grids, and comparison showreels. Covers S-Log3 decode, film/brand
  looks, CIE Lab matching, and split toning. Not for film editing (motion-film), clip cuts
  (repurpose-long-video), or UI palettes (design-system-craft, web-app-design).
compatibility: >-
  Needs Python 3.10+ (standard library only) and installed ffmpeg/ffprobe for still grids,
  video grading, reference matching, and showreels. Generating .cube LUTs works without ffmpeg.
  Never overwrites existing outputs without --force.
---

# Video color grade

Grade existing video and stills with deterministic Rec.709 math baked into 33x33 `.cube` LUTs plus
FFmpeg finishing filters. Framing, timing, and frame count stay intact, so seamless loops remain
seamless and exported `.cube` files load directly in DaVinci Resolve, Premiere, or After Effects.
All processing runs locally and never overwrites existing files without `--force`.

Read [color operations and look schema](references/ops-and-looks.md) before authoring custom looks.

## 1. Inspect the source and configure looks

- Probe the source clip or still (`ffprobe`) and extract representative frames to see whether it is
  flat log footage (`slog3`), neutral, or already high-contrast. On high-contrast sources, reduce
  look `contrast` and `saturation` values by roughly one third.
- Copy [starter looks](assets/looks_library.json) into a working `looks.json` next to the project
  and keep, tune, or drop entries. Never use movie titles or film-stock trademarks in deliverable
  look names.
- To export `.cube` LUTs standalone without rendering media (works without `ffmpeg`):

```sh
python3 -B -I <skill-dir>/scripts/lut_engine.py looks.json out/luts --size 33
```

If `ffmpeg` or `ffprobe` is unavailable, stop after generating and inspecting `.cube` LUTs via `lut_engine.py`, and report `match_reference.py`, `render_grade.py`, `build_showreel.py`, and `frame_parity` checks as `UNAVAILABLE` / `NOT RUN`.

## 2. Measure a reference look (optional)

When matching a target frame or brand key art, measure CIE Lab statistics first (use `--crop` to
exclude borders or UI chrome) and add `{"op": "match", "stats": "match.json"}` to the look:

```sh
python3 -B -I <skill-dir>/scripts/match_reference.py clip.mp4 reference.png match.json
```

Re-run `match_reference.py` whenever the source clip changes.

## 3. Run a fast still test first

Grade one frame (`--frame` or `--time`) across candidate looks and review `<out>/grid.png` before
encoding full video:

```sh
python3 -B -I <skill-dir>/scripts/render_grade.py clip.mp4 --looks looks.json --out review/stills --frame 0
```

Inspect `<out>/grid.png` and individual PNGs under `stills/` for clipped highlights, crushed
shadows, or unnatural skin shifts.

## 4. Render full video and verify parity

Render graded BT.709 MP4 deliverables (audio preserved when present; never truncated with
`-shortest`):

```sh
python3 -B -I <skill-dir>/scripts/render_grade.py clip.mp4 --looks looks.json --out renders --video --only 01_sunset_glow,10_clean_brand_pop
```

Verify that `render_grade.py` exits `0` with `"frame_parity": true` for every rendered look, or hand
off exports to `motion-film` (`probe_export.py --require-bt709`) for full delivery verification.

## 5. Build a comparison showreel (optional)

Assemble an ordered wipe-transition comparison reel across rendered looks (add `--music track.mp3`
to normalize audio to `-18` LUFS):

```sh
python3 -B -I <skill-dir>/scripts/build_showreel.py --renders renders --looks looks.json --out reel.mp4 --order 00_ungraded,01_sunset_glow,03_teal_orange
```

## 6. Completion and handoff

Deliver the graded MP4/PNG paths, `luts/*.cube` files, `grid.png`, and any `match.json` or
showreel artifacts. Separate `PASS`, `FAIL`, `UNAVAILABLE`, and `NOT RUN` receipts with exact
commands and exit codes (`lut_engine.py`, `match_reference.py`, `render_grade.py` with
`frame_parity`, and `build_showreel.py`), keeping missing `ffmpeg`/`ffprobe` or skipped looks
explicit. See [sources](references/sources.md) for adaptation provenance.
