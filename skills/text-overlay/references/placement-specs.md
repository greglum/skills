# Placement Dimensions and Safe Zones

Observed reference defaults (checked 2026-11-27). Platform crops and store
UI shift over time; confirm contractual deliverables against the target
platform's published documentation and test final text legibility at thumbnail
distance.

Recheck trigger: update this table whenever shipping a campaign targeting a
changed storefront spec or social feed aspect ratio.

## Social feeds and short video

| Placement | Ratio | Pixels | Notes |
| --- | --- | --- | --- |
| Instagram square feed | 1:1 | 1080x1080 | |
| Instagram portrait feed | 4:5 | 1080x1350 | Grid view center-crops to 1:1; center key elements |
| Instagram story / reel | 9:16 | 1080x1920 | Keep text inside the 9:16 safe band below |
| TikTok vertical video | 9:16 | 1080x1920 | Keep right rail clear for action icons and bottom caption overlay |
| YouTube thumbnail | 16:9 | 1280x720 | Judge readability at 10% scale; keep bottom-right clear for timestamp |
| YouTube channel banner | 16:9 | 2560x1440 | Only central ~1546x423 band shows across mobile and TV |
| X in-feed card | 16:9 | 1200x675 | |
| X header | 3:1 | 1500x500 | Lower-left avatar overlaps banner |
| LinkedIn link / feed | 1.91:1 | 1200x627 | |
| Open Graph link preview | 1.91:1 | 1200x630 | Keep type large; feeds downscale previews |
| Profile avatar | 1:1 | 400x400+ | Cropped to circle by UI |

### 9:16 short-video safe zone (Reels, TikTok, Shorts)

Leave clear margins around platform chrome:
- Top ~14% (status bar, camera/back controls)
- Bottom ~35% (captions, handle, CTA button, progress bar)
- Sides ~6% left / ~13% right (reaction stack on right edge)

Keep titles, lower thirds, prices, and logos inside the central safe band so one
master overlay passes across Reels, Shorts, and TikTok without collision.

### Caption and title typography hygiene

- **Balanced one- or two-line captions:** split multi-word captions into balanced lines of near-equal
  width before shrinking font size so short hanging orphan lines do not widen boxes unnecessarily.
- **Proportional font fitting:** scale font size proportionally to fit `maxWidth` rather than
  horizontally squashing glyph advance widths.
- **Minimum readable sizes and ink bounds:** hold a readable size floor (body >= 2.6% of short
  side, ~28 px at 1080p) and verify measured glyph ink bounds (`actualBoundingBox` / `getBoundingClientRect`
  projected through any active transform) stay inside the declared safe zone rather than relying on
  nominal font metrics alone.

## Storefronts, hero frames, and banners

| Placement | Ratio | Pixels | Notes |
| --- | --- | --- | --- |
| HD frame / video cover | 16:9 | 1920x1080 | |
| UHD frame | 16:9 | 3840x2160 | |
| Website hero | variable | ~1920x600 | Keep subject in center third across breakpoints |
| Steam header capsule | ~2.14:1 | 920x430 | Must read at 460x215 half size |
| Steam main capsule | ~1.75:1 | 1232x706 | |
| Steam library hero | ~3.1:1 | 3840x1240 | Ship wordmark as separate transparent PNG layer |
| App Store screenshot | ~9:19.5 | 1290x2796 class | Match active device class from store spec |
| Play Store feature graphic | ~2:1 | 1024x500 | |
| Podcast / music cover | 1:1 | 3000x3000 | Minimum 1400x1400 for most feeds |
| IAB display rectangles | fixed | 300x250, 728x90, 300x600 | Recompose natively and overlay text at final size |
| Print (A4 / US Letter at 300 dpi) | 210x297 mm / 8.5x11 in | 2480x3508 / 2550x3300 | Add 3 mm (0.125 in) bleed; keep type >= 5 mm inside trim |
