# Deterministic Capture, CTM Checks, and Encoding

## Stage runtime contract (`assets/stage/stage.mjs`)

A stage page integrates with `check_layout.mjs` and `render_code_film.mjs` by exposing `window.__CODE_FILM_STAGE__`:

- `ready`: boolean (`true` once initial DOM canvases and assets are mounted).
- `width`, `height`, `fps`, `duration`, `aspect`, `seed`, `safe`: locked stage parameters parsed from query params (`width`, `height`, `fps`, `duration`, `aspect`, `seed`).
- `seekTo(timeSec)`: async or synchronous deterministic seek to `[0, duration]`. Clears dynamic canvases, seeds per-frame RNG via `mixSeed(seed, frameIndex)`, renders the exact visual state for `t`, and returns `getLayout()`.
- `getLayout()`: returns `{ schema: 1, width, height, aspect, fps, duration, frame, t, safe, items }`, where each item holds screen-space AABB coordinates (`x, y, width, height, right, bottom`) projected through the active canvas Current Transformation Matrix (`ctx.getTransform()`), plus `role`, `text`, `fontSize`, `lineCount`, `lineLengths`, `balanced`, and `clipped`.

## Optional Three.js physical world (`assets/stage/physical-world.mjs`)

Keep Three.js optional and user-supplied via dynamic `import(threeModuleUrl)` so scenes have zero bundled external bloat or CDN calls:

- **Zero-HDRI look-dev:** synthesize environment reflections procedurally with `THREE.PMREMGenerator.fromScene(envScene)` and dispose the helper meshes, materials, geometries, and `PMREMGenerator` immediately after capturing `envRT`.
- **Linear data textures:** set `texture.colorSpace = THREE.NoColorSpace` on synthetic bump/roughness `DataTexture` maps.
- **Capture-only readback buffer:** pass `preserveDrawingBuffer: true` ONLY when `captureMode === true`.
- **Clean teardown:** expose `dispose()` to release `WebGLRenderer`, `RenderTarget`, geometries, materials, and textures cleanly.

## Pre-encode layout and determinism checks (`scripts/check_layout.mjs`)

1. Rejects unsafe `CHROME_PATH` values (installed Google Chrome binaries, aliases, non-executables, directories) before creating output directories or invoking Playwright. Under `--force`, refuses to replace a non-empty directory unless it holds a prior `schema: 1` `report.json`.
2. Validates regular local HTML files (`lstatSync` rejects symlinks/FIFOs/directories) and starts an ephemeral `127.0.0.1` loopback HTTP server confined to `realpath(dirname(entryFile))` with `O_NOFOLLOW | O_NONBLOCK` + `fstat` descriptor reads and dotfile blocking.
3. Filters routed page requests outside the exact stage origin (`scheme://host:port`) during verification unless `--allow-remote` is supplied.
4. Evaluates canvas `drawText`/`drawCaptions` items (with CTM-scaled `effectiveFontSizeFromTransform`) and multi-line DOM text rects across sampled timestamps for `TEXT_OFFSCREEN`, `SAFE_ZONE_VIOLATION`, `TEXT_OVERLAP`, `FONT_TOO_SMALL`, `TEXT_CLIPPED`, `CAPTION_OVERFLOW`, and `CAPTION_UNBALANCED`.
5. Executes a `0 -> mid -> end -> mid -> 0` seek-determinism sequence and compares raw decompressed RGBA PNG pixels and reported layout geometry (`NONDETERMINISTIC_SEEK`).

## Video and WebP encode contract (`scripts/render_code_film.mjs`)

- Streams per-frame PNG screenshots over `image2pipe` into FFmpeg with explicit `-map 0:v:0` stream selection:
  - Video filter & codec: `scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv`, `libx264`, `-preset medium -crf 18 -pix_fmt yuv420p`
  - Cadence: `-r <fps> -fps_mode cfr`
  - Color metadata: `-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv`
  - Container streaming: `-movflags +faststart`
  - Optional audio: regular file snapshot -> `ffprobe` verified `a:0` stream -> `-map 1:a:0 -af apad=whole_dur=<duration>` + `aac -b:a 192k -ar 48000 -ac 2 -shortest` (pads shorter audio cleanly with silence instead of truncating video frames).
- Verifies the staged MP4 via `ffprobe` (`h264`, `yuv420p`, `bt709` + `tv`, `avg_frame_rate`, `nb_frames`, plus AAC audio presence when `--audio` is supplied).
- When `--webp-preview` is given, rejects overlapping MP4/WebP output destinations, builds a 3-act animated WebP highlight from `[0..20%, 40..60%, 80..100%]` of the verified MP4 using `ffmpeg` (`libwebp_anim`/`libwebp`) when compiled in or FFmpeg PNG extraction + `img2webp` otherwise, verifies RIFF `ANIM` + `>= 2` `ANMF` chunks (`WEBP_NOT_ANIMATED`), and steps down resolution/fps/quality presets until file size is strictly below `--max-webp-bytes` (`5,000,000` bytes).
- Publishes MP4 and optional WebP transactionally (`publishStagedFiles`) only after all checks pass (`EXIT 0`), restoring any prior targets if either publish fails and preserving existing files untouched on failure (`EXIT 1` or `EXIT 2`).
