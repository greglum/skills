---
name: creative-direction
description: >-
  Run structured creative direction with seeded wildcard cards, mutually exclusive concept
  directions, role-tagged moodboards, and a brand identity spec. Not for UI/tokens
  (design-system-craft, web-app-design), target-image iteration (match-visual-target), film
  builds (motion-film), or SVG coding (svg-illustration).
compatibility: "Requires Python 3.10+ for scripts/wildcard.py (standard library only, no network or external dependencies)."
---

# Creative Direction

When asked for creative ideas without direction, models average toward predictable defaults. Even when told to "be original," they settle on the second most obvious cliché. Replace guessing with four deliberate phases: **prime**, **widen**, **choose**, and **lock board & spec**.

## Quick reference

| Phase | Action | Output / Script |
| --- | --- | --- |
| 1. Prime | Lock constraints, list both reflex clichés to ban, state what counts as a hit | Written hit criteria and constraints |
| 2. Widen | Sample far domains via seeded operator cards instead of random brainstorming | `scripts/wildcard.py` |
| 3. Choose | Define one open axis and 3-4 mutually exclusive positions on it, plus cuts | Ranked directions and eliminated candidates |
| 4. Lock Board & Spec | Keep 3-6 role-tagged references in one lighting world; write exact brand spec | [Brand Identity Spec](references/brand-spec.md) |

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
3. **Define the hit line:** write one objective test that any winning direction must pass (for example: "regions still separate cleanly at 200px grayscale" or "logo reads cleanly at 24px single-color").

## Phase 2: Widen with operator wildcards

Randomize the **operator** (strategy, constraint, light, palette, material, technique, camera, mood), never the user's subject.

1. Run `python3 -B -I <skill-dir>/scripts/wildcard.py --count 4` to sample across distinct domain clusters without repeating any cluster or facet. Record the printed `--seed` so a good spread can be reproduced or avoided in follow-up draws (`--exclude-clusters` prunes worn-out clusters).
2. Extract structural lessons from the wildcards (joinery, lighting contrast, print misregistration, hierarchy) and keep near, middle, and far fits rather than forcing the strangest card verbatim.
3. Ask the user (when interactive) for three existing works they genuinely admire and one visual trope they refuse to use. When unattended, infer anti-references from the task scope and keep going.

## Phase 3: Choose across mutually exclusive directions

- Name **one open axis** first (e.g., spatial depth vs. flat schematic print, tactile craft vs. optical instrument, sparse signal vs. dense ledger).
- Propose **3 or 4 directions** that sit meaningfully apart on that axis. Four color variations of the same layout are one direction, not four.
- For each candidate, state: **title**, **one-sentence intent**, **where it wins**, **when it breaks**, and **what gets cut** if another wins.
- Explicitly name **what you already eliminated** and why. Showing cuts proves range and stops rejected defaults from creeping back in.
- Force a decision: ask which direction leads and which single element (if any) to borrow from another, plus an explicit "none of these, push along X" escape hatch. Unattended, pick the option that scores highest against Phase 1's hit line, label it provisional, and continue.

## Phase 4: Lock moodboard and brand spec

- **Trim the board to 3-6 references total.** Eighteen unsorted images contradict each other.
- **Keep moodboard intake clean and rights-safe:** inspect third-party references to summarize their layout, lighting, texture, and palette in one written Style Anchor sentence, and feed image files into generation tools only for your own rendered base plates or project-owned assets.
- **Give every surviving item a single job:** `light`, `palette`, `material`, `silhouette`, `typography`, or `composition`, plus one explicit anti-reference ("use this metal texture; do not adopt its studio glare").
- Search the reference library for each decision when available. Inspect previews, cite the cards used and record what to adopt or avoid.
- **Enforce one lighting world** per board (never mix soft overcast sky with hard on-camera strobe in one direction).
- When establishing a visual identity, complete [the brand identity spec](references/brand-spec.md) before drafting SVG logos (`svg-illustration`), web surfaces (`web-app-design`), 3D lookdev (`blender-scene`), graded film plates (`video-color-grade`), or composited type (`text-overlay`). Use the motion and diagram sections when the identity needs them.

## Common mistakes

- Brainstorming directly from the prompt's noun phrases without running Phase 1 or `wildcard.py`.
- Presenting four minor palette swaps as "distinct concept directions."
- Keeping an ambiguous reference on a board without naming the single attribute it owns.
- Shipping an undirected middle-ground default (centered subject, flat front light, rounded sans-serif, gradient sheen) because an axis was left unnamed.

## Completion

Deliver the Phase 1 hit line, the `wildcard.py` command with its `--seed` and exit code, the chosen direction (with eliminated candidates and why they were cut), the 3-6 role-tagged board items in one lighting world, and the completed brand identity spec path (or provisional selection when unattended). Separate `PASS`, `FAIL`, `UNAVAILABLE`, and `NOT RUN` checks explicitly; if Python 3.10+ is absent, mark `wildcard.py` `UNAVAILABLE` and note manual domain sampling.

## Provenance

See [adaptation sources](references/sources.md).
