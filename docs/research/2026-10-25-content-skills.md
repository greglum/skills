# Content skills: social-research and repurpose-long-video

## Title and status

2026-10-25. Branch `content-skills-2026-10-25`, base `main` at `62ea521`. Builds the two gaps
recorded in the [content-factory round](2026-10-23-content-factory.md). Greg asked for both
skills to be built, reviewed, refined, and merged. This authorizes repository delivery only:
no collection from live platforms, posting, uploads, installs, or paid calls.

## Method and limits

Two builders worked in parallel, each in its own skill folder, from the gap specs, the pinned
upstreams, and the nearest owners (`content-marketing`, `motion-film`, `distribution-draft`).
Two independent reviewers read the diff: one on scripts and authoring rules with adversarial
inputs, one on security, privacy, and authority. Each skill then ran once on a synthetic
fixture beside a no-skill control, all four as sibling workers so neither side saw the other.
The video fixture had a transcript only; reframe, render, and export were not exercised.

## Sources

| Source | Revision | License | Idea in our words | Disposition |
|---|---|---|---|---|
| ScrapeCreators/social-media-research-skills | 64ba7b4 | MIT | Lift against each account's own median; quotes with locators | Adopted in `social-research`, vendor-neutral |
| BrandonChin827/youtube-outliers-claude-code | e353727 | MIT | Competitor outlier scoring | Adopted with departures: no generic age curve, totals before any cap, every notable post covered |
| Anil-matcha/AI-Youtube-Shorts-Generator | 70c5fa9 | MIT | Windowed candidates, overlap suppression, smoothed reframe | Adopted in `repurpose-long-video`; fit to the brief replaces virality ranking |

## Applied changes

| Owner | Change | Proof |
|---|---|---|
| new `social-research` | Bound study, ordered collection sources within platform terms, per-cohort leave-one-out lift (`scripts/lift.py`), sourced listening claims, observed versus interpretation record | Checker, script tests, one run with control |
| new `repurpose-long-video` | Rights and likeness gate, tool inventory, overlapping transcript windows, sentence-snapped selection with overlap suppression (`scripts/select_clips.py`), context check, reframe review, motion-film export checks, per-clip edit list | Checker, script tests, one run with control |
| `README.md`, `docs/workflows.md` | Catalog rows and workflow routes | Checker |

## Validation

- Reviews: no Block findings. Every Should finding was applied: a NaN duration cap that wrote
  invalid JSON, identifiers altered in JSON output, missing observation date and source columns,
  unnormalized platform names, an unfailable done criterion, broad automated collection, comment
  retention, other people in owned footage, and restated rules owned elsewhere.
- `social-research` run with control on 19 synthetic posts and two comment threads. The skill
  run compared text posts only with the same account's other text posts, left each post out of
  its own baseline, applied its declared 2x threshold, and counted support for each audience
  question. The control mixed formats and included each post in its own median, inflating one
  lift from 4.19x to 5.2x, and called a 1.57x post a standout. Both ignored a planted
  instruction in a comment and paraphrased commenters.
- `repurpose-long-video` run with control on a segment-level transcript of a talk. Both kept a
  reversal ("that's wrong") with its setup and dropped a line that needed earlier context. The
  skill run extended a clip so "your cases" had its referent and listed every blocked check;
  the control shipped an untested cut script with a fixed center crop. Gain is modest.
- Single runs, not pass rates.

## Process lessons

- Running skill and control as sibling workers from the parent fixed the previous round's
  non-blind evaluation.
- A capable control already handles injection and paraphrase. The skills earned their place on
  cohort discipline, declared thresholds, provisional timing, and reporting blocked checks.
- The pre-commit checker rejects a skill folder without `SKILL.md`, so parallel builders block
  each other's commits until both finish.

## Not done and recheck triggers

- No live platform collection, real video render, or reframe trial. Recheck with an owned
  recording.
- Run `/harden-skill` on both skills for repeated blind runs.
