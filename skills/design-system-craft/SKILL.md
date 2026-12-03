---
name: design-system-craft
description: >-
  Author a reusable palette, theme, or original typeface and publish a verifiable design kit.
  Use for semantic color roles, glyph source and font builds, or matching CSS, token JSON, and public
  DESIGN.md exports. For designing product screens from an existing system, use web-app-design.
compatibility: Requires the target project's build and browser tools for rendered proof. Use a local OpenType builder and shaping tools for font work. If either is absent, report which claims remain unverified.
metadata:
  author: Greg Lum
---

# Design System Craft by Greg Lum

Start with the repository's current token source, design brief, specimens, and license. Record the
color and type behavior you are changing, the intended readers, and the formats people will take away.
If the task revives an earlier identity, measure the old tokens and compare current and candidate
screens in the same content, viewport, and theme.

1. **Assign roles.** Map surfaces, text, secondary text, action, text on action, focus, input edge,
   and status to named roles before choosing values. Try the palette in perceptual space, constrain
   for the target gamut, and measure the exported values in the supported themes. Pair roles with
   every surface where they occur, including hover and graphics. Measure composited results for
   transparent or photo-backed text. Record an intentional failing pair to prove the checker works.
2. **Draw and prove type.** Write a specimen with difficult pairs and real language samples. Shape
   original editable outlines, set spacing before kerning, and declare the supported characters.
   Keep narrow display fonts off long text and label fallbacks. Build desktop and web files from the
   same source. Inspect the exact glyph coverage, shape composed and decomposed test words, and
   confirm the browser painted the intended font. Read [type and export checks](references/checks.md)
   for practical tools and provenance.
3. **Export from one source.** New CSS, design token JSON, and public rules share an owner.
   Generated files include the same license and build location. A public DESIGN.md explains role
   choices, handling of states, type use, and one concrete example. Publish a deliberate public
   document if the internal spec contains names or plans a visitor should never see.
4. **Review use.** Compare a live sample in both themes. Exercise keyboard focus, readable text,
   320px reflow, reduced motion when present, and one downstream import or download. When shipping a
   component kit or Tailwind tokens, verify showcase coverage and token lint contracts as listed
   in [type and export checks](references/checks.md). Use agents
   for independent variants and critique. Keep machine measurements, rendered judgments, and
   licensing evidence distinct. State the supported scope and any untested behavior.

Read [type and export checks](references/checks.md) before selecting a font tool or claiming format
conformance. Use an existing checker when it can prove the required behavior.
