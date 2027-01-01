---
name: creative-direction
description: >-
  Run structured creative direction (seeded wildcard cards, concept directions, role-tagged
  moodboards, brand identity spec), or redesign a standalone chart, social image, or slide. Not
  for UI/tokens (design-system-craft, web-app-design), target-image iteration
  (match-visual-target), film builds (motion-film), or SVG coding (svg-illustration).
compatibility: "The full workflow needs Python 3.10+ for scripts/wildcard.py (standard library only, no network). Standalone graphics do not."
---

# Creative Direction

For a chart, social image, or slide redesign, go straight to
[standalone graphics](#standalone-graphics-and-social-images).

Otherwise work through four phases in order: prime, widen, choose, then lock the board and spec.
Do not brainstorm from the prompt's noun phrases before Phase 1 and `wildcard.py`.

Run the wildcard sampler from this skill directory or by full path:

```sh
python3 -B -I <skill-dir>/scripts/wildcard.py --count 4
python3 -B -I <skill-dir>/scripts/wildcard.py --count 4 --seed 20261127 --json
python3 -B -I <skill-dir>/scripts/wildcard.py --count 3 --facets domain,strategy,constraint --exclude-clusters built
python3 -B -I <skill-dir>/scripts/wildcard.py --list
```

## Phase 1: Prime before searching

1. **Separate locked vs. open constraints:** record format ratios, legible pixel minimums, deadline, and non-negotiable copy/brand anchors first. Everything else starts open.
2. **Ban two reflexes explicitly:**
   - **First reflex:** the literal category cliché everyone ships first (e.g., glossy isometric gradient islands for a game map; glowing purple-blue orb for an AI tool).
   - **Second reflex:** the "tasteful" inverse cliché people reach for when avoiding the first (e.g., muted pastel "cozy" minimalism with sans-serif uppercase captions).
3. **Define the hit line:** write one objective test that any winning direction must pass (for example: "regions still separate cleanly at 200px grayscale", "logo reads cleanly at 24px single-color", or "product labels stay legible at 360px feed width").

## Phase 2: Widen with operator wildcards

Randomize the **operator** (strategy, constraint, light, palette, material, technique, camera, mood), never the user's subject.

1. Run `python3 -B -I <skill-dir>/scripts/wildcard.py --count 4` to sample across distinct domain clusters without repeating any cluster or facet. Record the printed `--seed` so a good spread can be reproduced or avoided in follow-up draws (`--exclude-clusters` prunes worn-out clusters).
2. Extract structural lessons from the wildcards (joinery, lighting contrast, print misregistration, hierarchy) and keep near, middle, and far fits rather than forcing the strangest card verbatim.
3. Ask the user (when interactive) for three existing works they genuinely admire and one visual trope they refuse to use. When unattended, infer anti-references from the task scope and keep going.

## Phase 3: Choose across mutually exclusive directions

- Name **one open axis** first (e.g., spatial depth vs. flat schematic print, tactile craft vs. optical instrument, sparse signal vs. dense ledger).
- Propose **3 or 4 directions** that sit meaningfully apart on that axis. Four color variations of the same layout are one direction, not four.
- For each candidate, state: **title**, **one-sentence intent**, **where it wins**, **when it breaks**, and **what gets cut** if another wins.
- Explicitly name **what you already eliminated** and why.
- Force a decision: ask which direction leads and which single element (if any) to borrow from another, plus an explicit "none of these, push along X" escape hatch. Unattended, pick the option that scores highest against Phase 1's hit line, label it provisional, and continue.

## Phase 4: Lock moodboard and brand spec

- **Trim the board to 3-6 references total.**
- **Keep moodboard intake clean and rights-safe:** inspect third-party references to summarize their layout, lighting, texture, and palette in one written Style Anchor sentence, and feed image files into generation tools only for your own rendered base plates or project-owned assets. Turn each adopted trait into a testable structural rule for this project (such as aligning the headline with the product's primary action) rather than vague "premium" adjectives or copied layouts.
- **Give every surviving item a single job:** `light`, `palette`, `material`, `silhouette`, `typography`, or `composition`, plus one explicit anti-reference ("use this metal texture; do not adopt its studio glare").
- Search the reference library for each decision when available. Inspect previews, cite the cards used and record what to adopt or avoid.
- **Enforce one lighting world** per board (never mix soft overcast sky with hard on-camera strobe in one direction).
- When establishing a visual identity, complete [the brand identity spec](references/brand-spec.md) before drafting SVG logos (`svg-illustration`), web surfaces (`web-app-design`), 3D lookdev (`blender-scene`), graded film plates (`video-color-grade`), or composited type (`text-overlay`). Use the motion and diagram sections when the identity needs them.

## Standalone graphics and social images

Use this section alone for a chart, social image, or slide redesign. The wildcard sampler, mood
board, and brand identity spec are not required, and neither is their part of Completion. When the
request is only about color, change only color and run only the color and export checks below.
For a video thumbnail or cover, use `thumbnail-production` instead.

Before choosing colors, write the one comparison or claim the reader should remember. When the
composition is open, try two small ones with the same content and pick the one that answers the
question at feed width. For example, a ranked list lets readers find one project, while a calendar
shows when activity changed. A recolor alone leaves a weak comparison intact.

- Start with the project's actual font files and palette. When typography is open, render the
  same title, numerals, punctuation and local names in two treatments. Inspect the painted face,
  including diacritics. Check display spacing apart from small labels. Use tabular
  digits for aligned quantities. Never squeeze a typeface to make a line fit.
- Make one aspect of the subject do the visual work. A time series can show the
  pauses between events. A scale can explain a rounding error. If the same picture
  works unchanged for an unrelated topic, rethink it. When layout is open, remove
  repeating mastheads, rules and decorative panels before reducing type. Give the next image a new job.
- Give color a job and check that the relationship survives grayscale. When labels are open,
  label values beside the marks. Start magnitude bars at zero. Mark incomplete periods in place.
- Use the subject's own evidence as a focal point. In a screenshot, retain the relevant
  words at readable size and omit identifying details that do not support the claim.
- Render the actual exports together and individually at the intended viewing width
  (try 360 px for a phone feed). Check the smallest label, overlaps, crops and font
  loading. Keep an audit note of inferred design choices and rejected options. Fix the
  weakest image and render again.
- When the graphic shows data, give every nonzero value a visible mark. Check end labels, and
  time zones and partial days where they apply. When it shows totals, recompute one
  independently and reconcile them against the source.
- Keep a requested style or established brand. Save a new palette as a preference
  only after the user approves it.

## Completion

For standalone graphics, deliver the exports, the claim or comparison each one shows, the
audit note, and the reconciled totals when the graphic shows any. A color-only request needs no
reconciled totals: confirm the numbers, labels and layout did not change. For full creative direction, deliver the Phase 1 hit line, the `wildcard.py` command with its `--seed` and exit code, the chosen direction (with eliminated candidates and why they were cut), the 3-6 role-tagged board items in one lighting world, and the completed brand identity spec path (or provisional selection when unattended). Separate `PASS`, `FAIL`, `UNAVAILABLE`, and `NOT RUN` checks explicitly; if Python 3.10+ is absent, mark `wildcard.py` `UNAVAILABLE` and note manual domain sampling.

## Provenance

See [adaptation sources](references/sources.md).
