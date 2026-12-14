---
name: refine-dataviz
description: >-
  Audit or improve the charts, KPI tiles, and dashboards already in a web, desktop, or mobile
  app, inside its own chart library: right form per question, honest scales, curated color,
  every data state, demo-ready. Audits edit nothing. Not for new standalone charts (dataviz),
  screen noise (declutter-ui), AI-look polish (deslop-ui), or width fit (fit-surface).
license: MIT
compatibility: Source review needs file access. scripts/chart_scan.py and scripts/palette_check.py need Python 3.10+ and no network. Rendered proof needs the project's own way to run and capture the app (browser automation, simulator, or desktop screenshots); without it, report rendered acceptance unverified. Optional companions (dataviz, declutter-ui, deslop-ui, fit-surface) can be skipped when absent.
metadata:
  version: "1.0.0"
---

# Refine dataviz

Outcome: every chart and KPI tile in scope answers one named question for the people who use
this screen, in the simplest form that answers it truthfully, with color that carries meaning,
values that read without hovering, and every state (loading, empty, zero, error, stale)
designed. The app keeps its chart library, data, and design system; the result looks chosen,
not generated, and every claim rests on a rendered capture, a file and line, or a check's output.

Most dashboards that read as AI slop have real data and a capable library. What they lack is a
question per chart, a hierarchy, and restraint: twelve equal cards, a rainbow, a donut for close
values, a number on every point, a gauge. The fix is usually subtraction and re-encoding, not a
new library or more charts.

Two modes. **Audit** changes nothing; use it when asked to review or check, and as the first
pass. **Edit** applies fixes; use it when asked to improve, modernize, or fix charts or a
dashboard. Edit mode does not authorize commits, pushes, merges, deploys, new dependencies, or
new metrics.

## Procedure

1. **Ground in the work, not the widgets.** Read the product context (README, docs, DESIGN.md,
   design tokens, agent context files) and the data layer behind each chart: the query or API,
   the metric's definition, its unit, grain, time window, and refresh. Name the audiences and
   the workflows each screen supports and the decisions they make there. Record the platforms,
   themes, and form factors in scope. With parallel agents available, split this across
   domain, data, and UI readers, then reconcile; one agent owns each file.
2. **Inventory.** Run `python3 -B -I scripts/chart_scan.py PATHS` from this skill's directory
   for the chart libraries in use and candidate tells per file (leads, not findings). Then
   fill the chart ledger in [references/ledger.md](references/ledger.md) for every chart and
   tile in scope: screen, question, audience, data job, current form, encoding, states
   handled, and issues. Render each one at the form factors and themes in scope, in typical,
   empty, and dense states. Write the acceptance criteria before judging.
3. **Pick a direction once.** Before fixing charts one by one, write a short direction brief
   (ledger template): the chart library and theme source to keep, one categorical order, one
   sequential and one diverging ramp, the reserved status colors, the KPI tile anatomy, and
   which screen leads the demo or the main workflow. Check the palette with
   `python3 -B -I scripts/palette_check.py --bg <surface> COLORS...` for each theme. Research
   current patterns only to fit this app's workflows, from primary sources, and adopt the
   simplest one that answers the question.
4. **Judge each chart** against [references/rules.md](references/rules.md): question and
   form (Q), KPI tiles (K), color (C), labels and chrome (L), layout (D), states (S), access
   (A), and build (B). Verdict per item: Keep, Refine (same form, better craft), Re-form
   (different chart answers it better), Merge, Remove (answers no question), or Add, only when a
   stated workflow question has no answer on screen and the data already exists. Severity:
   P0 misleads or breaks, P1 slows the decision, P2 noise or slop, P3 polish.
5. **Fix (edit mode).** Highest severity first, shared pieces first: fix the theme tokens,
   palette, number formatter, tile component, and chart wrapper once, then each chart. Stay in
   the existing library and design system; when the app has no chart library, add the platform
   default from [references/libraries.md](references/libraries.md) only with the owner's yes.
   Never invent, smooth, or re-scale data to look better; a missing value is shown as missing.
   Keep a parity list of every filter, drill-down, export, and link each changed chart had.
6. **Verify.** Re-render the same cells (light and dark, desktop and phone width or the
   platform's equivalents) and keep before and after captures side by side. Rerun both
   scripts, the project's checks (types, lint, tests, accessibility), and walk the parity list.
   Confirm values read without hover and each chart has a text alternative. Give the after
   captures to a fresh reviewer (a subagent, when available) with a neutral prompt naming no
   expected problem, and parent-verify what it raises.
7. **Report.** A per-chart table (screen, chart, verdict, rule IDs, before and after capture
   paths), palette check output per theme, checks run with results, what was kept and why,
   anything unrendered or unverified, and owner decisions as short yes or no questions.

When time is fixed (a demo tomorrow, a four-hour push), keep the order and cut the breadth:
the shared theme and tile fixes, then the screens the demo shows, top to bottom. Stop adding
before the window closes and leave time to verify and report.

## Completion

Done when every chart and tile in scope has a ledger row and a verdict with evidence, P0 and P1
items are fixed or carry an owner decision, the palette check passes for each theme (or each
failure is covered by direct labels and recorded), the parity list passes on the render, the
project's checks pass, and the report is delivered. In audit mode, done when the report lists
every item with rule, evidence, severity, and proposed fix, and offers the edit.

## Companions

Use `dataviz` (bundled in Claude Code) for mark-level craft when building a new chart form,
`declutter-ui` for navigation layers and facts repeated across a screen, `deslop-ui` for the
rest of the screen's visual tells, and `fit-surface` for overflow at each width. When absent,
apply the rules here by hand or name the checks unrun.

## Scripts

- `scripts/chart_scan.py PATH...` scans web, Apple, Android, Flutter, and .NET source for chart
  libraries and per-file leads: pie or donut, gauge, 3D, a second value axis, gradient fills,
  long hard-coded color lists, labels on every point, and charts with no visible empty state.
  Exit 0 when the scan ran and 2 on a missing path. `--json` prints machine-readable output.
- `scripts/palette_check.py --bg HEX COLOR...` checks each color's contrast against the
  surface (WCAG 2.2 non-text, 3:1 by default) and every pair's CIEDE2000 difference under
  normal vision and simulated protanopia, deuteranopia, and tritanopia (8 by default). Exit 0
  pass, 1 fail, 2 bad input. `--json` and `--min-contrast`, `--min-delta` are available.
