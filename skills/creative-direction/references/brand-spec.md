# Brand Identity Specification

Lock this short specification in writing before producing marks, templates,
plates, or motion assets. Without concrete hex values, type weights, and
rejection rules written down, each downstream generation or asset edit drifts
warm, cool, or generic on its own.

## Spec sheet fields

| Field | Rule |
| --- | --- |
| Core proposition | Category, target audience, core promise, and visual metaphor in two lines |
| Palette (4-6 hex colors) | Explicit hex values with fixed roles: `primary`, `ink`, `paper`, `accent`, plus optional `muted` and `surface`. Keep one `accent` so it reads clearly everywhere |
| Typography (2 families) | Named `display` and `body` font families available to local rendering (CSS/Chromium or SVG system/web fonts), with explicit weights and line-height roles |
| Voice line | One short, concrete phrase (not generic hype copy) paired with typography in real layouts |
| Mark rules | Clear space minimum (multiple of mark unit `x`), minimum legible pixel/print size (e.g. `24px` favicon / icon threshold), and permitted colorway backgrounds |
| Three "never" rules | Example: never stretch non-uniformly, never recolor outside spec hex values, never set the wordmark in another font |

## Vector-first workflow

1. **Master mark stays SVG:** build and review one editable SVG master first (`svg-illustration` for construction, clean closed paths, and viewBox hygiene). Do not rely on a single fixed-resolution raster image as the source of truth.
2. **Derive colorways locally:** create mono, reversed (dark ground), and paper-ground variants by editing SVG `fill` / `stroke` values directly against spec hex roles. Never regenerate a variant from a fresh prompt or draw from a screenshot mockup.
3. **Never confuse distinct variants:** verify each exported SVG variant differs in actual fills or background removal before saving; a dark-ground variant that keeps an opaque light box fails contrast checks on dark banners.
4. **Render at target size:** when rasterizing applications, render directly from the master SVG at the exact destination pixel size rather than upscaling a small PNG.
5. **Composite exact copy cleanly:** render taglines, handles, pricing, and CTAs with real typography (`text-overlay`) rather than relying on hand-drawn or approximated text shapes inside illustrations.

## Lighting-world discipline on moodboards

- Separate **lighting** references from **subject**, **composition**, **material**, **color**, and **typography** jobs.
- Keep **one lighting world** per active board (for example, soft overcast daylight OR single hard studio strobe). Mixing soft window light with hard direct flash produces contradictory shadow instructions when handed to a 3D scene (`blender-scene`), still artwork, or film grade (`video-color-grade`).
- Annotate each surviving reference (3 to 6 items max) with:
  - **Adopt:** the single attribute it owns (`light`, `palette`, `material`, `silhouette`, `type`).
  - **Avoid:** one explicit anti-reference describing what must not leak in from that sample.
