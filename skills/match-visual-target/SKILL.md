---
name: match-visual-target
description: >-
  Run a target-image visual convergence loop (dream loop) for web UI, 3D scenes, Blender renders,
  SVG art, or film stills: lock target, capture fixed views, score with fresh blind visual
  judges, pair close rounds, and pivot on plateau. Not for code/benchmark loops
  (loop-engineering), UI direction (web-app-design), or film edits (motion-film).
compatibility: >-
  scripts/target_loop.py uses Python 3.10+ stdlib only (no network, no local HTTP server, no
  Pillow). Captures reuse the project browser or renderer rig; independent critique uses fresh
  vision subagents when available (otherwise single-agent critique stays unverified). Paid image
  generation requires explicit user authorization.
---

# Match visual target

Converge a rendered UI, 3D scene, SVG illustration, or still frame toward a locked visual target
through comparable captures, fresh blind visual critique, blind A/B pairing, and plateau pivots.
Coordinate code/benchmark iteration with `loop-engineering`.

## 1. Lock the target and rubric (target ladder)

Acquire one concrete visual target before changing product code, following this order:
1. User-supplied target image or design plate.
2. High-sample offline look-dev render (`blender-scene`), prior best capture, or chosen variant
   from `web-app-design`.
3. Authorized image generation (record exact model/provider, reference rights per
   `creative-direction` Style Anchor rules, and an explicit spend cap; never override a user
   download/spend restriction or retry paid calls silently).
4. If no target exists and generation is unauthorized, stop and ask the user for one.

Ask for an actual rendered frame look (never generic "concept art"), hash the target(s), and
freeze the weighted rubric before Round 1:

```sh
python3 -B -I <skill-dir>/scripts/target_loop.py lock \
  --state .visual-loop/state.json \
  --target hero=target_hero.png \
  --rubric rubric.json \
  --context capture_contract.json
```

Read [critic rubric and capture contract](references/critic-rubric-and-capture.md) for rubric
scale normalization, anchored 0-2 / 0-3 scoring bands, and `capture_contract.json` fields.

Done when target SHA-256 digests, rubric criteria, bar, step, and noise margin are frozen.

## 2. Freeze the capture contract and baseline

- Lock named camera/route views (`hero`, `detail`, `mobile`), exact viewport, DPR, theme, UI
  state, deterministic seed, readiness wait condition, and deterministic render flags before
  capturing (fixed sample count and denoiser settings for offline 3D, fixed frame/time index and
  quality tier in a lightweight local renderer if a local 3D routing skill provides one, and
  explicit software/hardware WebGL flags for browser targets so repeated captures of unchanged
  inputs match).
- Use Playwright bundled Chromium or `CHROME_PATH` (never installed Google Chrome), headless
  Blender (`blender-scene`), a lightweight local renderer (if a local 3D routing skill provides
  one), or the project's native test runner. Do not spin up an unauthenticated localhost capture
  upload server.
- Save frozen baseline captures (`before`) and source revision before Round 1 edits.
- Pair visual capture checks with separate runtime gates (zero console errors, working controls,
  zero idle frames for 3D) so a still frame never hides broken interaction.

Done when baseline captures pass comparability and runtime health checks.

## 3. Build one focused step and capture progress

- Address the highest-cost visual discrepancy (or one object/region) per round. Never change
  unrelated layout or lighting globally when targeting one area.
- Keep local rollback checkpoints (or commits only when authorized) after each improving round so
  regressions revert cleanly instead of compounding.
- **Screen-recording rule:** if two text-driven rounds fail to resolve a temporal defect (shadow
  crawling, flicker, animation lag), capture a frame strip or short recording rather than
  repeating text descriptions.

Done when comparable captures exist for every locked view.

## 4. Run fresh blind dual-judge critique and decide deterministically

- **Declared checks and limits only ("no declared limit means no verdict"):** compare target vs
  candidate only on checks and numeric limits declared in the frozen rubric or capture contract
  before the round. When a metric has no declared limit, report its measured value as an
  observation only and emit no pass/fail verdict on it.
- **Separate alpha/silhouette facts from heuristic guesses:** record objective pixel, alpha, and
  silhouette facts (alpha coverage, non-empty silhouette bounds, frame-edge clipping, and
  alignment offsets) separately from subjective rubric scores or heuristic pass/fail guesses;
  never turn an undeclared heuristic into a pass/fail verdict.
- Dispatch **two fresh vision-capable judges** (preferring distinct model families) with **zero
  builder notes or source code**: pass only the locked target, current captures, frozen rubric,
  and explicit ignore list. (A prior round's verdict may be passed for scale calibration only,
  never as an instruction to match prior scores.) If fresh subagents are unavailable, record
  `independent_panel: false` and label the round `unverified`.
- Require each fault to cite `view`, `region`, `problem`, and `concrete_fix`, ordered by visual
  impact. Record verdicts and run the deterministic gate (which recomputes sums, takes
  `min(judge_scores)` without rounding up, and checks plateau/noise rules):

```sh
python3 -B -I <skill-dir>/scripts/target_loop.py record \
  --state .visual-loop/state.json \
  --round 1 \
  --captures round1_captures.json \
  --judges round1_judges.json
```

Act strictly on `decide` output:
- `done`: score >= `bar` (and runtime gates pass); advance to Step 5.
- `keep`: score beats `best_score`; retain checkpoint and target remaining top faults.
- `revert`: score drops below `best_score - noise`; restore best checkpoint.
- `pair-needed`: round delta <= `noise` or inter-judge spread > `noise`; run blind X/Y pairing
  (`target_loop.py pair`, keeping `--key-out` strictly outside the judge packet directory) and
  judge blind before unblinding with `target_loop.py unpair`.
- `pivot`: `stall_rounds` (default 2) consecutive rounds below `step` gain, or the same top
  fault repeats twice; stop micro-tweaking and switch to a structural/architectural change.
- `stalled-ask-user` or `stop-at-bound`: a structural pivot failed to break the plateau, or
  `max_rounds` was reached; stop and present the evidence board and concrete rebuild options.

## 5. Generate offline evidence board and report honestly

Build the self-contained offline comparison board (target, baseline, best/after per view, and score
trajectory; zero external requests or Pillow dependencies):

```sh
python3 -B -I <skill-dir>/scripts/target_loop.py board \
  --state .visual-loop/state.json \
  --out .visual-loop/board.html
```

Report target SHA-256 digests, capture contract, round-by-round scores and dispositions, judge
model/family independence, objective alpha/silhouette facts and runtime checks separately from
aesthetic scores and declared-limit verdicts, and any plateau or remaining gaps without rounding
up incomplete scores.
