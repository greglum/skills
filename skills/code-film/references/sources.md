# Sources and Attribution

## Primary technical specifications

- **W3C HTML Canvas 2D Context (`CanvasRenderingContext2D.getTransform`, `DOMMatrix`, `TextMetrics`):** Screen-space projection of rotated/scaled text bounds via corner transforms (`transformBox`) and glyph box measurement (`actualBoundingBoxLeft/Right/Ascent/Descent`), plus `document.fonts.ready` synchronization prior to frame capture.
- **ITU-R BT.709 / H.264 TV Range:** Standard HD video colorimetry tags (`-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv`, `yuv420p`, `+faststart`) verified post-encode via `ffprobe`.
- **Playwright Chromium & Chrome Headless Shell:** Isolated headless browser automation following repository ADR 0010 (headless-shell binary via `CHROME_PATH`, installed Google Chrome excluded), ADR 0012 (regular local file snapshots and loopback path confinement), and ADR 0028 (exclusive output creation and staged replacement).
- **FFmpeg & WebP Tools (`image2pipe`, `libx264`, `libwebp` / `img2webp`):** Lossless PNG pipe capture to CFR H.264 and 3-act animated WebP highlights under a 5 MB byte ceiling.

## Clean-room design synthesis

- Architectural lessons (three-layer deterministic stage, pure `seekTo(t)` contract, CTM projected text bounds, `PMREMGenerator.fromScene` procedural reflections with immediate teardown, and 3-act WebP preview budgeting) were evaluated from [`kaomei/explainer-video`](https://github.com/kaomei/explainer-video) (MIT, commit `dde4483be8b1276cc06ebeeaae5a454604dfe6f8`) and implemented clean-room without copying upstream source code, media assets, Chrome discovery paths, or ungrounded tagline templates.
- **Recheck trigger:** Revisit this skill when `kaomei/explainer-video` lands a tagged release changing stage/CTM architecture, when Playwright updates Chromium headless-shell launch flags, or when FFmpeg changes `image2pipe` or `libwebp` defaults.
