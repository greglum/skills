# Sources and Attribution

## Primary technical specifications

- **W3C HTML Canvas 2D Context (`CanvasRenderingContext2D.getTransform`, `DOMMatrix`, `TextMetrics`):** Screen-space projection of rotated/scaled text bounds via corner transforms (`transformBox`) and glyph box measurement (`actualBoundingBoxLeft/Right/Ascent/Descent`), plus `document.fonts.ready` synchronization prior to frame capture.
- **ITU-R BT.709 / H.264 TV Range:** Standard HD video colorimetry tags (`-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv`, `yuv420p`, `+faststart`) verified post-encode via `ffprobe`.
- **Playwright Chromium & Chrome Headless Shell:** Isolated headless browser automation following repository ADR 0010 (headless-shell binary via `CHROME_PATH`, installed Google Chrome excluded), ADR 0012 (regular local file snapshots and loopback path confinement), and ADR 0028 (exclusive output creation and staged replacement).
- **FFmpeg & WebP Tools (`image2pipe`, `libx264`, `libwebp` / `img2webp`):** Lossless PNG pipe capture to CFR H.264 and 3-act animated WebP highlights under a 5 MB byte ceiling.
