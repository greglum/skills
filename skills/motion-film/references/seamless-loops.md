# Seamless Motion Loops

Use Canvas 2D deterministic loops ([loop-template.html](../assets/loop-template.html)) for looping brand backgrounds, bumper cards, animated plates, and masked subject composites. Because `draw(ctx, w, h, t, P)` is a pure function of time `t`, frames render in any order for sub-frame motion blur and supersampling without AI flicker or frame drift.

## Tile contract

1. **Period divisibility:** every cycle period must divide `LOOP` (default `12` seconds: `1`, `1.5`, `2`, `3`, `4`, `6`, `12`). Sample phase with `M.phase(t, period, offset)`.
2. **Whole repeats on scrolls:** advance periodic scrolls an exact integer number of motif repeats per cycle so frame `LOOP` matches frame `0` pixel-for-pixel.
3. **Pure determinism:** sample pseudo-random variation only via `M.rand(i, salt)` or `M.loopNoise(t, seed, period)`. Never call `Math.random()`, `Date.now()`, or mutate cross-frame state.
4. **Aspect-independent sizing:** measure strokes and shapes from `u = h / 100` and spread counts from `w`, so the same loop works across 16:9, 9:16 vertical, and 1:1 square.
5. **Brand token discipline:** derive colors strictly from `P` (`bg`, `fg`, `fg2`, `mid`, `accent`, `paper`, `ink`) populated from `BRAND`. Switch visual tone via `?tone=dark|accent|light`.

## Checking, encoding, and QA

```sh
node <motion-film>/scripts/render_loop.mjs loop.html --check
node <motion-film>/scripts/render_loop.mjs loop.html --stills stills --at 0,3,6,9
node <motion-film>/scripts/render_loop.mjs loop.html --out loop.mp4
node <motion-film>/scripts/render_loop.mjs --qa loop.mp4
```

- `--check` verifies same-`t` determinism, `t = LOOP` vs `t = 0` closure, and seam velocity without launching FFmpeg. Requires Playwright installed in the working tree; on macOS never pass `--channel chrome` (use Playwright Chromium or `--executable` pointing to Chromium / `chrome-headless-shell`).
- `--qa` runs standalone with Node + `ffmpeg`/`ffprobe` only, checking seam continuity, catching duplicate end-frames (`frame N == frame 0` stutter), and enforcing full BT.709 color tagging (`color_space`, `color_primaries`, `color_transfer` = `bt709`).
- Encoding applies full BT.709 limited-range tagging via `setparams` and x264 `-colorspace`/`-color_primaries`/`-color_trc` flags, plus `-movflags +faststart`.
