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
  DOM. Exercise long labels, realistic row counts, and narrow widths where supported. For phone
  widths (~390px or 320px), set viewport metrics through Playwright/CDP (`viewport`,
  `setViewportSize`, or `Emulation.setDeviceMetricsOverride`) rather than Chromium CLI
  `--window-size` alone, which can clamp layout near 500px and crop instead of triggering mobile
  breakpoints; verify measured `innerWidth` matches the target width.
- **Accessibility.** Measure the composited contrast of each surface and text pair in use
  (including translucent tinted badges and banners, muted/tertiary labels, and input placeholders)
  across both light and dark themes, and report any pair under 4.5:1 for body text, even one the
  design contract specifies. Check visible focus. Run axe-core through the existing UI test setup or available
  browser tooling. Exercise keyboard navigation, overlay dismissal and focus return, forms, and
  primary actions; automated accessibility checks do not prove usability.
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
  each feature.
- **Metadata and share cards.** On public or shareable pages, verify one metadata owner per
  route (no duplicate title, description, canonical, or robots tags), agreement between canonical
  URL and `og:url`, absolute Open Graph/Twitter image URLs, `noindex` on staging or preview
  deployments where intended, valid `html[lang]`, and JSON-LD strictly matching rendered content.
- **Performance.** Measure relevant performance when the change affects it, including any
  costly effect; a screenshot or use of transform/opacity does not prove smoothness or speed.

Source notes observed **2026-11-25**, **2026-11-27**, and **2026-12-06**: narrow-viewport emulation guidance
verified against Chromium DevTools Protocol `Emulation.setDeviceMetricsOverride` and Playwright
viewport documentation; form recovery cycle and visual-evidence receipt verification
(`scripts/verify_visual_evidence.py`, original stdlib Python) informed by UIZZE's `anti-ui-slop`
v1.4.0 (`uizze-visual-verification.md` and `verify-visual-evidence.mjs`, Apache-2.0); muted/tertiary
and placeholder contrast reminder informed by `Leonxlnx/taste-skill` (`v2.5.3` notes, MIT);
public metadata and share-card checks informed by `ibelick/skills` `fixing-metadata` (`aa3806d98178`,
MIT, observed December 6, 2026). Recheck when target browser automation behavior changes.
