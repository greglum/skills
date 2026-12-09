# Layered parallax storytelling

Read when designing or auditing a multi-plane `2.5D` scroll-driven story across opaque background
plates and transparent foreground layers (`z-scene`, `z-mid`, `z-near`, `z-wipe`). Keep this
document focused on spatial geometry, wipe concealment, GPU texture budgets, and QA probes; bring
in project-owned artwork or generated plates separately, and follow `creative-direction` Phase 4
(`../../creative-direction/SKILL.md`) when distilling third-party visual references into Style Anchors. For a dedicated build workflow,
RGBA cleanup, and scripted multi-viewport captures, use `parallax-story` when installed.

## Spatial depth and opening composition

Lay out every scene inside a unified `16:9` coordinate stage before sourcing plates:

- **Foreground/background separation:** Pair a primary background scene (`z-scene`) with at least
  one grounded middle cutout (`z-mid`) and, when framing helps orientation, a close border cutout
  (`z-near`) scrolling `2x-3x` faster than `z-scene` (keeping tight macro beats to two planes so
  lettering stays clear).
- **Legible copy clearance at laptop height:** Reserve a low-variance resting zone tall enough for
  display copy plus its lowest caption or action line on `1366x768` viewports so bottom lines do
  not cross horizons or bright highlights. Check perspective height, horizon pitch, and ground
  contact across base plates before adding cutouts.
- **Uncluttered entry frame:** Hide initial navigation from visual paint and keyboard Tab order
  (using `inert` or hidden visibility) until scroll begins, then fade in compact corner navigation
  controls (`<= 2` primary `<dialog>` triggers) without a heavy top bar. If display typography sits
  behind a partial foreground edge, keep critical glyphs and word shapes unclipped at `1366x768`
  and `390x844`.

## Stage geometry, alpha prep, and one-way transitions

- **Fixed stage over a scroll spacer:** Use `position: fixed; inset: 0` over a scroll-height
  spacer rather than `position: sticky` on tall tracks, avoiding Chromium HiDPI sticky clip limits.
  Nest all `16:9` plates and cutouts inside one shared `16:9` cover-sized stage with `6-10%`
  overscan so cutouts track `z-scene` across aspect ratios without exposing empty edges.
- **Height-aware copy and asymmetric edge clamping:** Scale display headings with `min(vw, dvh)`
  so copy compresses cleanly on shorter laptop screens. Clamp inward cutout travel so opaque outer
  borders never uncover the backdrop, while allowing transparent inner edges to tuck across the
  frame alongside small `z-scene` pans inside overscan bounds.
- **Alpha-edge dark-bleed protection and bounds check:** When exporting transparent `RGBA` cutouts,
  remove isolated alpha noise specks and fill `alpha === 0` RGB channels with dark ambient color to
  stop white bilinear fringe artifacts. Inspect outermost 1px edge contact (`edge_contact`), visible
  bounds, and 100%-opaque continuous wipe bands (`opaque_wipe_x_bands_pct`,
  `opaque_wipe_y_bands_pct`, `widest_opaque_wipe_x_band_pct`) with
  `python3 -B -I <skill-dir>/scripts/check_pixel_contrast.py alpha <layer.png>`. Extend any layer
  reporting `floating_island: true` (unless intended to float) to flush contact with outer edges.
- **One-way physical wipes and zero ghosting:** Join beats with continuous directional camera travel
  or a solid foreground pillar/ledge wipe. Hold both outgoing and incoming plates at `opacity: 1`
  during the swap and clip the incoming plate strictly inside one single unbroken band reported in
  `opaque_wipe_x_bands_pct` or `opaque_wipe_y_bands_pct` (100% opaque across the wipe axis so zero
  hole leaks behind the clip edge), avoiding pre-activation flashes or reversing yo-yo wipes.

## Loading reliability, GPU memory, and headless QA

- **Immediate decode and strict texture caps:** Omit `decoding="async"` on active layer `<img>`
  tags to prevent blank decode flashes when wipes start. Gate Beat-0 boot on `img.complete &&
  img.naturalWidth > 0` with `load`/`error`/timeout fallback rather than waiting on `Promise.all(img.decode())`,
  then warm-decode upcoming 4K plates asynchronously after initial paint. Keep transforms and state as a pure
  function of scroll progress `p`, hide occluded layers via `visibility: hidden` + cleared `will-change`,
  cap resident high-res textures at `<= 6`, honor `prefers-reduced-motion: reduce`, and disable pointer
  parallax on coarse pointers.
- **Deterministic screenshot hooks:** Support `?p=<0..1>`, `?screenshot=1` (disables smooth scroll,
  hides any loading overlay container, awaits visible images + `document.fonts.ready` + 2 `requestAnimationFrame`
  ticks, then sets `data-screenshot-ready="1"` on `document.documentElement`), and `?reducedMotion=1`
  with browser reduced-motion emulation.
- **Contrast screening and multi-viewport verification:** Record DOM box coordinates (`x0,y0,x1,y1`
  in explicit CSS pixels), resolve CSS Color 4 colors (`oklch()`, `lab()`, `display-p3`) via a 1x1
  `<canvas>` `getImageData` read, capture an 8-bit non-indexed sRGB PNG with text hidden and layout
  preserved, and run:
  `python3 -B -I <skill-dir>/scripts/check_pixel_contrast.py contrast screenshot.png --boxes boxes.json --units px --scale 2`
  (matching `--scale` or per-box `scale`/`cropX`/`cropY` when supplying CSS pixel coordinates over
  a HiDPI screenshot, and requiring `--strict-min` pass or verification of every `below_required_px`
  area against actual glyphs rather than relying on `min_ratio_xy` alone; keep `--screen-composite`
  as screening only). Check `1440x900`, `1366x768`, `390x844`, reduced motion, and wipe seams
  (`start - 0.001`, `start`, `25%`, `50%`, `95%`) alongside raw base plates.

## Provenance

Independent synthesis and original stdlib Python tooling (`png_decode.py`,
`check_pixel_contrast.py`) informed by Google Gemini DemoLab's Apache-2.0
[`nano-banana-parallax`](https://github.com/google-gemini/demolab/blob/482f4ef/skills/nano-banana-parallax/SKILL.md)
and [`prompt-recipes.md`](https://github.com/google-gemini/demolab/blob/482f4ef/skills/nano-banana-parallax/references/prompt-recipes.md)
(`482f4ef`, observed December 8, 2026); `@google/genai` Nano Banana 3 API asset generation stays
outside this portable catalog.
