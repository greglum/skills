---
name: declutter-ui
description: >-
  Audit or fix noisy, redundant screens in any web, desktop, or mobile app: stacked tabs and
  switchers, the same fact or action twice on one screen, and excess chrome, judged one whole
  screen at a time. Audits edit nothing. Not for AI-look polish (deslop-ui), width fit
  (fit-surface), defect sweeps (audit-web-ui), or new direction (web-app-design).
license: MIT
compatibility: Source review needs file access. scripts/switcher_scan.py needs Python 3.10+ and no network. Rendered proof needs the project's own way to run and capture the app (browser automation, simulator, or desktop screenshots); without it, report rendered acceptance unverified. Optional companions (deslop-ui, fit-surface, audit-web-ui, ios-ui-check) can be skipped when absent.
metadata:
  version: "1.0.0"
---

# Declutter UI

Outcome: every screen in scope reads as one decision about what this user came to do. Each
level of navigation has one owner, each fact and action appears once per screen unless a
repeat has a stated user reason, and the chrome around the content is no heavier than the job
needs. Nothing the user could do before is lost, and every claim rests on a rendered capture or
a file and line.

Noise is rarely one bad component. It is a tab strip under a tab strip, a count in the header
that repeats the chart headline below it, four bordered bands before the first row of data.
Each piece looks fine in isolation, so review the whole screen and the screens around it, not
component by component.

Two modes. **Audit** changes nothing; use it when asked to review, audit, or check, and as the
first pass over any screen. **Edit** applies the fixes; use it when asked to simplify, declutter,
consolidate, or fix. Edit mode does not authorize commits, pushes, merges, or deploys.

## Procedure

1. **Ground.** Read the project's design authority (DESIGN.md, design system docs, tokens,
   primitives, platform guidelines it follows) and its product context: who uses each area and
   for what primary job. Find the source of truth for navigation (route registry, nav graph,
   storyboard, window/menu model). Record the platforms and form factors in scope. If nothing
   can render, say so and continue from source, marking every visual claim unverified.
2. **Inventory before judging.** Build two tables with
   [references/ledger.md](references/ledger.md), complete for the scope before any verdict:
   - a **navigation map**: every screen, how it is reached, and each switching layer on it
     (global destination, section view, in-screen switcher, filter, disclosure);
   - a **screen ledger** per screen: every fact shown (counts, totals, statuses, names), every
     action, every label, and every band of chrome from the top edge to the first content.
   Run `python3 -B -I scripts/switcher_scan.py PATHS` from this skill's directory against the
   project source for candidates (files with several switcher kinds or a destination control
   beside an in-screen switcher). Candidates are leads, not findings; confirm each in the
   render. Write the acceptance criteria down now, before reading the results, so the verdicts
   cannot drift toward what is easy.
3. **Whole-screen pass.** Render each screen at the form factors in scope, in its typical,
   empty, and dense states, and every in-screen view (a route sweep sees only the default one).
   Read top to bottom against [references/rules.md](references/rules.md): navigation (N),
   redundancy (R), chrome (C), hierarchy (H). Then compare neighbors: the same job should use
   the same control and the same label everywhere, and one label should not name two
   different things. Record each finding with the rule ID, evidence (capture path, file:line,
   measured value), severity (P0 blocks the job, P1 slows it, P2 noise, P3 polish), and the
   smallest fix.
4. **Decide.** The burden of proof is on removal. A repeat stays when the user needs it to act
   right there, it serves a different role, or it summarizes and links to the full version;
   otherwise consolidate. Pick each control by how the content relates, using the control
   table in the rules. Verdicts: Keep (reason), Align (same source, same name), Consolidate,
   Remove, or Needs owner decision. Anything that removes a capability, renames a destination,
   or changes a URL people may have saved is an owner decision.
5. **Fix (edit mode).** Highest severity first, smallest change inside the existing design
   system. Before removing or moving anything, write a parity checklist: where each action,
   filter, export, link, and deep link now lives, for each role. Redirect retired routes with
   their parameters. Kept repeats read from one shared definition, query, and component. Fix a
   pattern in its shared primitive once rather than on every screen. Never add a dependency, a
   new visual idea, or a new feature to remove noise; the fix is subtraction or re-placement.
6. **Verify.** Re-render the same cells and keep before and after captures side by side. Walk
   the parity checklist on the render. Run the project's own checks (types, lint, tests,
   accessibility), rerun the scanner, and confirm focus order, labels, and contrast on every
   changed control. Then give the after captures to a fresh reviewer (a subagent, when
   available) with a neutral prompt that names no expected problem; parent-verify each thing it
   raises. After merge, check the shipped build, not the branch: audit notes and branch
   captures can describe changes that never landed.
7. **Report.** Navigation map and ledger summaries; findings by rule with evidence and verdict;
   the parity checklist with each item checked; covered and uninspected cells; checks run with
   results; owner decisions as short yes/no questions.

Where the project lets it, propose turning settled verdicts into checks so the noise does not
return: navigation derived from one registry, a limit on visible switching layers, one primary
action per region, no ad-hoc tab widgets outside shared primitives, and a test that retired
links redirect.

## Completion

Done when every screen in scope has a ledger, every finding carries a verdict with evidence, the
parity checklist passes on the render, the project's checks pass, and the report is delivered.
In audit mode, done when the report lists every finding with rule, evidence, severity, and
proposed fix, and offers the edit. Without rendering, deliver the source audit with rendered
acceptance explicitly unverified.

## Companions

Use `deslop-ui` for generic AI-looking visuals once structure is settled, `fit-surface` for
overflow and width, `audit-web-ui` for keyboard and form defects, and `ios-ui-check` for native
iOS assistive checks. When absent, do the checks those skills would add by hand or name them
unrun.

## Scripts

- `scripts/switcher_scan.py PATH...` scans web, Apple, Android, Flutter, and Windows source for
  navigation and switcher controls and prints, per file, the kinds found and a lead when one file
  holds two or more in-screen switcher kinds or a destination control beside one. Exit 0 when the
  scan ran (with or without leads) and 2 on a missing path or unreadable input. `--json` prints
  machine-readable output. It reads one file at a time, so layers split between a shell or layout
  file and a page show up only in the navigation map, not in the scan.
