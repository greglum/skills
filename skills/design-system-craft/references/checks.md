# Type and export checks

References checked November 29, 2026. Recheck versioned formats and published tooling when changing
a build or interchange contract.

- [CSS Color 4](https://www.w3.org/TR/css-color-4/) defines OKLCH and gamut mapping. Use perceptual
  steps for exploration and assess the actual exported colors. [USWDS](https://designsystem.digital.gov/design-tokens/color/overview/)
  shows why roles and palette ramps serve different jobs. [WCAG 2.2](https://www.w3.org/TR/WCAG22/)
  sets a 4.5:1 AA floor for ordinary text and 3:1 for qualifying large text and required non-text
  boundaries. Those ratios do not measure a whole page's accessibility.
- **Composited blend-mode contrast:** Added December 15, 2026. A declared foreground color is not
  the painted color under `mix-blend-mode`, so a static checker or `axe-core` result is not proof.
  Scope additive modes such as `plus-lighter` to dark themes and set `isolation: isolate` on the
  colored container so the blend cannot reach the page behind it. Declare an opaque color first and
  apply the blend inside `@supports (mix-blend-mode: plus-lighter)`. On light themes, override to
  `mix-blend-mode: normal` with an opaque color. In the rendered page, sample solid glyph pixels
  (not anti-aliased edges) and the background behind them (capture again with the text hidden), then
  compute the ratio at the lowest-contrast gradient stops and states. Name the browsers sampled.
- [Glyphs spacing](https://glyphsapp.com/learn/spacing) puts spacing before pair fixes.
  [Google Fonts build tools](https://googlefonts.github.io/gf-guide/build.html) support editable
  UFO, Glyphs, or designspace sources. A single code-authored cut can use
  [FontTools FontBuilder](https://github.com/fonttools/fonttools/blob/main/Lib/fontTools/fontBuilder.py). Pin tools,
  set reproducible timestamps, inspect the cmap and GPOS, compare desktop and web shaping with
  [HarfBuzz](https://harfbuzz.github.io/utilities.html), and review a type proof at its intended sizes.
  A font validator cannot tell whether a letter is beautiful or whether a line is readable.
- Reuse an existing licensed family only with permission to modify and redistribute it. Read the
  [SIL OFL](https://openfontlicense.org/) and any reserved names when using that license. Original
  contours still need a license, owner and provenance. Check native font distribution rights
  separately from naming an installed system face in a CSS stack.
- [DTCG 2025.10](https://www.w3.org/community/reports/design-tokens/CG-FINAL-format-20251028/) is a
  stable Community Group report. Colors use structured values with a color space and components.
  Separate theme files are a simple path. Use the
  [Resolver module](https://www.designtokens.org/TR/2025.10/resolver/) when a consumer needs contexts.
- [Google Labs DESIGN.md](https://github.com/google-labs-code/design.md) is a draft interchange
  format. Pin a revision before claiming conformance, run its linter, and compare its exported
  values against the runtime. An internal file with the same name can have a different schema.
- **Showcase coverage, non-invasive canvases, and design-system linting:** Observed December 2
  and December 6, 2026. When shipping a component kit or interactive showcase canvas, wrap
  production components through their public APIs without modifying component source, styles, or
  portal roots, compare one prop or state axis at a time while holding copy, size, and theme
  constant, and declare `@font-face` in the main document `<head>` when mounting Shadow DOM
  specimens (browsers ignore or diverge on `@font-face` inside shadow roots). For shadcn-compatible
  kits, check that every installed UI primitive appears in the showcase or catalog (for example
  via the upstream `shadcn` skill's `showcase-coverage.mjs` check, pinned in
  [`shadcn-ui/ui`](https://github.com/shadcn-ui/ui/tree/4233ed1caded/skills/shadcn), MIT) without
  copying vendor scripts into this bundle. Pair token exports with an agent-first design-system
  linter such as [`@shadcn/lint`](https://github.com/shadcn-ui/lint/tree/529de36e1852) (MIT)
  where Tailwind rules can enforce semantic tokens and primitive restyle boundaries. Non-invasive
  canvas isolation and single-axis comparison notes informed by
  [`ibelick/skills`](https://github.com/ibelick/skills/tree/aa3806d9817883d1c9d7a0a31d14d22d2da06571)
  `component-canvas` and `extract-taste` (`aa3806d98178`, MIT). Recheck when upgrading shadcn CLI,
  `@shadcn/lint`, or Tailwind major versions.
