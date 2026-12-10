# Rendered checks

Run the checks that apply to the changed surface in its requested conditions. The surface
table in `references/design-synthesis.md` (`Fit the surface to its job`) names what each
kind of surface needs beyond a tidy screenshot.

- **Comprehension.** From the rendered content, identify the current object, what needs
  attention, and the next action. Check whether truncation, competing emphasis, or a hidden
  explanation prevents that reading. Compare with the baseline under the same content and
  viewport; visual novelty alone does not establish improvement. Label agent judgment as
  such rather than claiming user-tested comprehension.
- **Geometry.** Measure wrapping, overflow, alignment, and sticky/overlay geometry from the
  DOM. Capture representative below-the-fold sections at the actual viewport height and
   check scrolled header separation. Exercise long labels, realistic row counts, and narrow
   widths where supported. For phone
  widths (~390px or 320px), set viewport metrics through Playwright/CDP (`viewport`,
  `setViewportSize`, or `Emulation.setDeviceMetricsOverride`) rather than Chromium CLI
  `--window-size` alone, which can clamp layout near 500px and crop instead of triggering mobile
  breakpoints; verify measured `innerWidth` matches the target width.
- **Accessibility.** Measure the composited contrast of each surface and text pair in use
  (including translucent tinted badges and banners, muted/tertiary labels, and input placeholders)
  across both light and dark themes, and report any pair under 4.5:1 for body text, even one the
  design contract specifies. Because DOM `axe-core` rules cannot inspect photography, gradients,
  `<canvas>`, or layered artwork, resolve CSS Color 4 colors (`oklch()`, `lab()`, `display-p3`)
  via a 1x1 `<canvas>` `getImageData` read and capture an 8-bit non-indexed sRGB PNG (`gAMA`
  non-sRGB, `iCCP`, and `cICP` profiles fail with `UNAVAILABLE`) with text hidden and layout
  preserved, then run:
  `python3 -B -I <skill-dir>/scripts/check_pixel_contrast.py contrast screenshot.png --boxes boxes.json --units px --scale 2`
  (setting `--scale` to `devicePixelRatio` when passing CSS pixels for a HiDPI capture, `--crop-x`
  and `--crop-y` for cropped captures, `--units norm` for explicit `[0, 1]` ratios, and
  `--backdrop <opaque-color>` for non-opaque PNGs, where `boxes.json` holds
  `{"boxes": [{"label", "color", "x0", "y0", "x1", "y1", "units", "fontSize", "fontWeight"}]}`).
  Percentiles screen boxes quickly (`median`, `p15`, `2x2`/`3x2` sub-cells for boxes `>= 30x16px`,
  bottom-30% `p20`, and background `bg_std`), and each box reports diagnostic `min_ratio`,
  `min_ratio_xy`, `below_required_px`, and `below_required_pct`. Because checking only the single
  lowest point can miss other failing stripes under glyphs, sign-off requires `--strict-min` to pass
  over the whole box OR verifying every below-threshold area against real glyph coverage. `--screen-composite` checks already-composited screenshots only (`<= 22%` per-patch ink
  cap across main, bottom-30%, and sub-cells) and requires confirmation on a text-hidden capture. Check visible focus. Run axe-core through
  the existing UI test setup or available browser tooling. Exercise keyboard navigation, overlay
  dismissal and focus return, forms, and primary actions; automated accessibility checks do not
  prove usability.
- **Visual-evidence receipts.** When recording before/after screenshot bundles against changed
  source files, verify SHA-256 source freshness, real PNG/JPEG/WebP dimensions, platform/tool
  coherence, and non-reused after captures using `scripts/verify_visual_evidence.py`.
- **Form recovery.** On forms, exercise invalid input, correction, and blur or submit, then leave
  and revisit the step when supported. Verify visible error text, error styling, and `aria-invalid`
  clear together on correction, and that navigation does not hide a message while leaving its
  error marker behind.
- **Pinned states.** To review hover, focus, active, disabled, loading, and invalid states side
  by side, extend the project's state selectors to also match a preview attribute and render a
  variant by state matrix. A state the contract says does not change stays visibly identical.
  Real pointer and keyboard checks still decide behavior.
- **Load position.** A fresh load starts at the top (`scrollY` 0) unless the route restores
  position by design; an offset points to a component that scrolls itself into view.
- **Motion and input.** Exercise the applicable normal and reduced-motion paths. Check touch
  or pointer input when those interactions are in scope; a small viewport alone does not prove
  touch behavior.
- **Matching a supplied image.** When the task is to match an image or mockup, measure it
  first, then record reference value, rendered value, delta, and pass, fix, or uncertain for
  each feature. For multi-iteration visual refinement against a locked target image or concept
  render with blind dual judging, hand off the iterative loop to `match-visual-target`.
- **Three-state progress captures.** When sharing before/after UI evidence of an interactive
  change, capture a comparable triplet at identical viewport, DPR, and revision: `before`,
  `input/active` (hover, drag, focus, or mid-transition state), and settled `result`. Note any
  transient state that still needs a short recording rather than a still.
- **Metadata and share cards.** On public or shareable pages, verify one metadata owner per
  route (no duplicate title, description, canonical, or robots tags), agreement between canonical
  URL and `og:url`, absolute Open Graph/Twitter image URLs, `noindex` on staging or preview
  deployments where intended, valid `html[lang]`, and JSON-LD strictly matching rendered content.
- **Performance.** Measure relevant performance when the change affects it, including any
  costly effect; a screenshot or use of transform/opacity does not prove smoothness or speed.

Source notes observed **2026-11-25**, **2026-11-27**, **2026-12-06**, and **2026-12-08**: narrow-viewport emulation guidance
verified against Chromium DevTools Protocol `Emulation.setDeviceMetricsOverride` and Playwright
viewport documentation; form recovery cycle and visual-evidence receipt verification
(`scripts/verify_visual_evidence.py`, original stdlib Python) informed by UIZZE's `anti-ui-slop`
v1.4.0 (`uizze-visual-verification.md` and `verify-visual-evidence.mjs`, Apache-2.0); muted/tertiary
and placeholder contrast reminder informed by `Leonxlnx/taste-skill` (`v2.5.3` notes, MIT);
public metadata and share-card checks informed by `ibelick/skills` `fixing-metadata` (`aa3806d98178`,
MIT, observed December 6, 2026); rendered WCAG contrast metrics, spatial sub-cells, bottom-30%
checks, and CSS Color 4 `<canvas>` probing (`scripts/check_pixel_contrast.py` and `scripts/png_decode.py`,
original stdlib Python) informed by `google-gemini/demolab` `nano-banana-parallax` (`482f4ef`, Apache-2.0,
observed December 8, 2026). Recheck when target browser automation behavior changes.
