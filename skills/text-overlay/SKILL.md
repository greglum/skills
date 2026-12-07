---
name: text-overlay
description: "Render crisp typography, lower thirds, badges, and UI cards onto visual masters via HTML/CSS templates, PNG export with metadata, ffmpeg compositing, and safe zones. Not for UI layout (web-app-design), thumbnails (thumbnail-production), full films (motion-film), or clip cuts (repurpose-long-video)."
compatibility: "Requires Python 3.10+ (stdlib only) for templating, payload validation, and PNG tEXt metadata; Chromium or Playwright chrome-headless-shell for PNG capture (falls back to --html-only when absent); ffmpeg and ffprobe for still/video compositing (when absent, deliver overlay.png and mark compositing unavailable)."
---

# Text Overlay and Multi-Format Compositing

Keep source imagery and video **text-free** at generation/render time. Set headlines, prices, URLs, legal lines, badges, and lower thirds afterward with real typography and deterministic layout so spelling never garbles and every derivative placement renders cleanly from the master.

## Format derivation ladder

Before rendering text for a new channel aspect ratio, pick the lowest-effort rung that stays clean:

1. **Resize cleanly** when the aspect ratio matches the master and pixels just scale up or down.
2. **Center-crop within safe margins** on near-neighbor ratios (for example 16:9 to 1.85:1) when no subject sits on the cropped edges.
3. **Reframe / extend canvas cleanly** on moderate ratio shifts (for example 1:1 to 4:5 or 16:9 to 4:5).
4. **Recompose natively** for extreme aspect shifts (banner 728x90, 9:16 tall video from 16:9 hero) rather than squeezing text or distorting geometry.
5. **Composite text at final size last** using [placement dimensions and safe zones](references/placement-specs.md). Lettering before scaling blurs hairline glyphs.

## Quick workflow

1. **Define an overlay JSON payload** per [the payload schema](references/payloads.md). Keep all mutable copy in `variables` so headlines localize or swap without rewriting templates.
2. **Render transparent PNG (with embedded payload JSON):**
   ```sh
   python3 -B -I <skill-dir>/scripts/render_overlay.py --payload card.json --out overlay.png
   ```
   Optional flags: `--no-google-fonts` (offline/system font mode), `--html-only` (write debuggable HTML), `--inspect overlay.png` (recover embedded payload JSON), `--browser <path>`, `--force`.
   If Chromium or Playwright `chrome-headless-shell` is unavailable, run with `--html-only` to validate the payload and emit HTML, and mark PNG rasterization and overflow shrink checks `UNAVAILABLE`.
3. **Composite onto base still or video:**
   ```sh
   python3 -B -I <skill-dir>/scripts/composite_overlay.py base.mp4 overlay.png final.mp4 --start 1.2 --end 5.0
   ```
   `composite_overlay.py` refuses mismatched base/overlay canvas sizes unless `--allow-scale` is passed, preserves BT.709 color tags, and keeps original audio intact.
   If `ffmpeg` or `ffprobe` is unavailable, deliver the verified `overlay.png` (plus `--inspect` metadata receipt) and placement spec, and mark still/video compositing `UNAVAILABLE` / `NOT RUN`.

## Safety and quality contracts

- **Strict Mustache templates:** `scripts/template_strict.py` raises `MissingVariableError` on any undefined top-level `{{variable}}` rather than silently shipping blank copy, and rejects duplicate keys in `variables`.
- **Overflow discipline (`text_template`):** use `"overflow": "shrink"` when localized copy length varies inside a fixed badge or lower third; Chromium runs a DOM binary search between `size` and `4px` and fails cleanly if copy overflows even at minimum size.
- **Reproducible PNGs:** `render_overlay.py` embeds the exact payload JSON into a CRC-verified PNG `tEXt` chunk (`text-overlay:payload`). Inspect or extract any past overlay with `--inspect`.
- **Safe Chromium selection:** `find_browser()` uses Playwright `chrome-headless-shell`, Chromium, `$TEXT_OVERLAY_BROWSER`, or `$CHROME_PATH`, and explicitly rejects installed `Google Chrome.app` / `google-chrome` on macOS (avoiding Chromium issue 577651758).
- **Non-overwrite guard:** both `render_overlay.py` and `composite_overlay.py` refuse to overwrite an existing output without `--force`.

## Completion

Report delivered artifact paths (`overlay.png`, HTML debug output, or composited media), safe-zone/overflow checks, and verification receipts separating `PASS`, `FAIL`, `UNAVAILABLE`, and `NOT RUN` with exact commands and exit codes (`render_overlay.py`, `--inspect`, and `composite_overlay.py`, plus `UNAVAILABLE` notes when Chromium or `ffmpeg`/`ffprobe` was absent).

## Provenance

See [adaptation sources](references/sources.md).
