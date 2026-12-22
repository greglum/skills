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

## Motion grammar

Add this section when the identity will move (film, product animation, interface). Write
values, not adjectives. Mark each value `measured` (read from a reference), `estimated`, or
`proposed`.

| Field | Rule |
| --- | --- |
| Holds | Shortest readable hold for a title and for a payoff, in seconds or frames |
| Eases | Named curves for enter, exit, and emphasis, with control points or durations |
| Transitions | The two or three allowed types (cut, mask, shared object, fade) and one that is banned |
| Pacing beats | Rhythm of the main sequence: setup, change, payoff, with approximate seconds for each |
| Physical cause | Concrete object, force, or state change that triggers motion (avoid unmotivated UI slides) |
| Visible consequence | Observable change in scale, mass, containment, or light that proves the point on screen |
| Material response | How matte paper, stone, metal, or glass surfaces catch shadows and specular highlights during motion |
| Lighting progression | Intentional shifts in sun angle, key intensity, or cyclorama exposure within one coherent lighting world |
| Type budget | Strict cap per beat (one primary phrase or number plus one short guide; ban decorative eyebrow clutter) |
| Never | One motion the brand must not use, such as bounce on data or full-screen whip pans |

For explainer and product films, verify the motion grammar with a two-second text-hidden comprehension check: hide all labels for 2 seconds and confirm lighting, scale, and physical cause still communicate the scene's central tension.

## Diagram grammar

Add this section when the identity includes diagrams, system maps, or explainers.

| Field | Rule |
| --- | --- |
| Line weight | Stroke widths for structure, connection, and emphasis, in px at the stated viewBox |
| Node shapes | Which shape means which kind of thing, and the corner radius |
| Label rules | Font role, size floor, placement against the node, and maximum words per label |
| Color use | Which spec roles may carry meaning, and a note that color never carries it alone |
| Never | One diagram habit to refuse, such as unlabeled arrows or decorative gradients on nodes |
