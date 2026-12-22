---
name: code-film
description: "Build, seek-verify, and render deterministic HTML, Canvas 2D, and optional WebGL code-driven explainer films (16:9 and 9:16) with CTM safe-zone QA and BT.709 H.264 plus 3-act WebP delivery. Not for timeline audio/clip editing (motion-film), live web Three.js apps (interactive-3d), or Blender assets (blender-scene)."
compatibility: "Node.js 18+, Playwright Chromium or chrome-headless-shell via CHROME_PATH (never installed Google Chrome), and local ffmpeg/ffprobe (plus libwebp or img2webp for --webp-preview)."
metadata:
  owner: "greg"
  version: "0.1.0"
---

# Code Film

Build deterministic, code-driven explainer scenes in HTML and Canvas 2D (plus optional dynamic Three.js WebGL), verify safe-zone layout and seek repeatability before capture, and stream frames directly into constant-cadence BT.709 H.264 MP4 and compact animated WebP previews.

## When to use and route elsewhere

- Use `code-film` when the deliverables are programmatic explainer motion, animated code or architecture walkthroughs, deterministic HTML/Canvas/WebGL scenes driven by `seekTo(t)`, dual-aspect (`16:9` and `9:16`) explainer exports, or deterministic browser-to-FFmpeg MP4/WebP capture.
- Route to `motion-film` for mixed timeline assembly, audio stem ducking, word retiming, live screen recordings, and post-encode clip verification.
- Route to `interactive-3d` for real-time interactive Three.js or WebGPU web apps, shaders, and scroll pages without deterministic video capture.
- Route to `blender-scene` for authored 3D meshes, rigs, UV/PBR look-dev, and GLB/FBX/USDZ exports.
- Route to `sound-design` and `text-overlay` for synthesized Foley cues and lower-third card specs, or `produce-film` when coordinating a full multi-department film production.

## Before capture

Use a trusted local Playwright installation and a reviewed stage in a dedicated directory containing only the files needed for the film. Both commands execute the supplied module and stage code. The loopback server exposes the stage directory during capture. Request filtering helps keep renders reproducible but cannot isolate untrusted code.

Publication requires a writable account home. Processes running as the same user share locks in `~/.code-film-publish-locks` even when their temporary directories differ. Finish any running exports before upgrading because earlier versions used a different lock directory.

## Non-negotiable rules

1. **Deterministic pure `seekTo(t)` clock.** Render every visual, transform, particle, and caption from `t` and a per-frame seeded PRNG (`createStage` / `mixSeed`). Never depend on `Date.now()`, `performance.now()`, CSS transitions, or unseeded `Math.random()`.
2. **Wait for fonts and stage readiness.** Await `document.fonts.ready` and `window.__CODE_FILM_STAGE__?.ready === true` before measuring or capturing any frame. Prefer system fonts and local assets; block non-loopback network requests during checks and renders.
3. **Zero fabricated telemetry or metrics.** Ground every claim, statistic, file path, symbol, and quote strictly in user-provided input or checked repository facts. See [payload.md](references/payload.md).
4. **Honest browser, input, and output safety.** Follow ADR 0010 (`CHROME_PATH` rejects installed Google Chrome and aliases; pass only `{ headless: true }` or `{ headless: true, executablePath }` unless `--swiftshader` is explicitly requested), ADR 0012 (regular files only; localhost loopback static server confines paths inside the stage directory), and ADR 0028 (stage into temporary files and never create or overwrite destinations on failure without `--force` after passing checks).
5. **No hidden WebGL buffers interactively.** Pass `preserveDrawingBuffer: true` inside `physical-world.mjs` only when `captureMode: true`, and dispose temporary `PMREMGenerator` rooms and geometries immediately after baking environment textures.

## Workflow

1. **Ground the story payload:**
   Read [payload.md](references/payload.md) and [archetypes.md](references/archetypes.md). Lock the 3-act beat list, exact spoken or caption strings, and visual facts from verified user or repo sources before authoring scene code.
2. **Author or adapt the deterministic stage:**
   Copy or extend the bundled clean-room template under `assets/stage/` (`index.html`, `stage.mjs`, `scene.mjs`, and optional `physical-world.mjs`):
   - Call `createStage({ root, width, height, fps, duration, aspect, seed, render })`.
   - Use `drawText` and `drawCaptions` on the HUD layer so transformed text bounds (CTM corners) and balanced 1-2 line captions are recorded cleanly for pre-encode QA.
   - Keep body copy legible (`>= 14 px`, practically `>= 20 px` at 1080p) and all text strictly inside `stage.safe` (`16:9` margins or `9:16` `14%` top, `max(35%, 220px)` bottom, `6%` left, `13%` right).
3. **Run layout and seek-determinism QA (`scripts/check_layout.mjs`):**
   Ensure the output parent directory exists (`mkdir -p out`) before running either script, because missing parent directories exit `2` (`INVALID_OUTPUT_PARENT`).
   ```sh
   CHROME_PATH=/path/to/chrome-headless-shell node scripts/check_layout.mjs \
     /path/to/playwright/index.mjs path/to/index.html out/layout-check \
     --width 1920 --height 1080 --fps 30 --duration 4.0 --aspect 16:9 --samples 5
   ```
   - Inspects sampled frames and runs a `0 -> mid -> end -> mid -> 0` seek-determinism check (`meanAbsDiff <= --max-pixel-diff`, matching layout boxes).
   - Flags `TEXT_OFFSCREEN`, `SAFE_ZONE_VIOLATION`, `TEXT_OVERLAP`, `FONT_TOO_SMALL`, `CAPTION_OVERFLOW`, `CAPTION_UNBALANCED`, `TEXT_CLIPPED`, `NONDETERMINISTIC_SEEK`, `PAGE_ERROR`, `CONSOLE_ERROR`, and `BLOCKED_NETWORK`.
   - Exit `0`: PASS (writes `report.json` and keyframe PNGs). Exit `1`: FAIL (preserves existing destinations). Exit `2`: UNAVAILABLE or invalid inputs.
4. **Render master MP4 and optional 3-act WebP (`scripts/render_code_film.mjs`):**
   ```sh
   CHROME_PATH=/path/to/chrome-headless-shell node scripts/render_code_film.mjs \
     /path/to/playwright/index.mjs path/to/index.html out/explainer.mp4 \
     --width 1920 --height 1080 --fps 30 --duration 4.0 --aspect 16:9 \
     --audio mix.wav --webp-preview out/preview.webp
   ```
   - Streams exact frame PNGs via FFmpeg `image2pipe` into CFR `libx264` (`yuv420p`, `bt709` space/primaries/transfer, limited range `tv`, `+faststart`, stereo `48 kHz` AAC when `--audio` is supplied).
   - Verifies the staged MP4 via `ffprobe` and steps down optional 3-act WebP quality until strictly under `--max-webp-bytes` (`5,000,000` bytes). See [capture.md](references/capture.md).
5. **Run post-encode film QA via `motion-film`:**
   After rendering, verify the encoded MP4 using the sibling `motion-film` checkers (`probe_export.py` with BT.709, cadence, and faststart flags; `check_motion.py` with cut-blink and audio-peak checks; and `check_dynamism.py`) before human spot-check and delivery.

## Output contract and exit codes

Both scripts emit JSON (`{ schema: 1, status, artifacts, metrics, findings }`) on stdout and diagnostics only on stderr:
- `0` (`PASS`): all checks succeeded and staged outputs published cleanly.
- `1` (`FAIL`): layout, determinism, encode contract, or WebP size budget failed; existing targets stay untouched even under `--force`.
- `2` (`ERROR` / `UNAVAILABLE`): invalid CLI arguments, banned `CHROME_PATH`, missing browser/`ffmpeg`/`ffprobe`, symlink/FIFO input, or output collision without `--force`.

## References

- [archetypes.md](references/archetypes.md): 3-act structure, dual-aspect (`16:9` and `9:16`) safe-zone geometry, and kinetic readability budgets.
- [payload.md](references/payload.md): Zero-fabrication payload grounding rules and source-citation requirements.
- [capture.md](references/capture.md): Deterministic clock API, optional Three.js setup, CTM verification, FFmpeg BT.709 flags, and 3-act WebP encoding.
- [sources.md](references/sources.md): Primary technical standards, upstream architectural synthesis notes, and recheck triggers.
