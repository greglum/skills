---
name: design-system-craft
description: >-
  Author or audit a reusable palette, theme, or original typeface and publish a verifiable design
  kit (tokens, font builds, public DESIGN.md). Audits edit nothing. Not for building product
  screens (web-app-design) or brand/narrative campaign art direction (creative-direction).
compatibility: Requires the target project's build and browser tools for rendered proof. Use a local OpenType builder and shaping tools for font work. If either is absent, report which claims remain unverified.
metadata:
  author: Greg Lum
---

# Design System Craft by Greg Lum

Start with the repository's current token source, design brief, specimens, and license. Record the
color and type behavior you are changing, the intended readers, and the formats people will take away.
If the task revives an earlier identity, measure the old tokens and compare current and candidate
screens in the same content, viewport, and theme.

Respect the requested mode: **Audit** requests inspect tokens, contrast, font builds, showcase
coverage, and exports and report findings without modifying files; **Author/apply** requests edit
authorized token, font, or documentation files only (never commit, push, or publish without explicit
authority).

Read [type and export checks](references/checks.md) before selecting a font tool, shipping a
showcase/lint check, or claiming format conformance. Use an existing checker when it can prove the
required behavior.

1. **Assign roles.** Map surfaces, text, secondary text, action, text on action, focus, input edge,
   and status to named roles before choosing values. Try the palette in perceptual space, constrain
   for the target gamut, and measure the exported values in the supported themes. Pair roles with
   every surface where they occur, including hover and graphics. Measure composited results for
   transparent or photo-backed text, and for `mix-blend-mode` text such as `plus-lighter` over dark
   saturated or gradient surfaces. There, put `isolation: isolate` on the colored container, verify
   contrast from sampled pixels (static checkers and `axe-core` cannot prove blended colors), ship an
   opaque fallback with the blend behind `@supports`, and override to normal blending with an opaque
   color on light themes, where additive blending washes text toward white. Record an intentional
   failing pair to prove the checker works.
2. **Draw and prove type.** Write a specimen with difficult pairs and real language samples. Shape
   original editable outlines, set spacing before kerning, and declare the supported characters.
   Keep narrow display fonts off long text and label fallbacks. Build desktop and web files from the
   same source. Inspect the exact glyph coverage, shape composed and decomposed test words, and
   confirm the browser painted the intended font using the tools and provenance in `references/checks.md`.
3. **Assign icon roles when in scope.** Compare search, disclosure, external links, file actions,
   and statuses from candidate sets on the actual surfaces. Test at the smallest used size in both
   themes. Record the selected family, weight, size tiers, license, and permitted exceptions in the
   project's design rules. Establish which icons change with state, keep accessible button names,
   and verify the bundled cost of named imports.
4. **Export from one source.** New CSS, design token JSON, and public rules share an owner.
   Generated files include the same license and build location. A public DESIGN.md explains role
   choices, handling of states, type use, and one concrete example. Publish a deliberate public
   document if the internal spec contains names or plans a visitor should never see.
5. **Review use.** Compare a live sample in both themes. Exercise keyboard focus, readable text,
   320px reflow, reduced motion when present, and one downstream import or download. When shipping a
   component kit or Tailwind tokens, verify showcase coverage and token lint contracts per
   `references/checks.md`. Use agents for independent variants and critique. Keep machine
   measurements, rendered judgments, and licensing evidence distinct. State the supported scope and
   any untested behavior.

## Completion

Deliver the token/font/export scope, design and licensing decisions, and verification receipts
separating `PASS`, `FAIL`, `UNAVAILABLE`, and `NOT RUN` with exact commands and exit codes (contrast
pairs, font build/shaping, showcase/token lint, browser checks, and downstream import). Audits must
leave the working tree unmodified; missing font or browser tools leave affected claims unverified.
