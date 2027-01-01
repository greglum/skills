# Assessment of `emilkowalski/skills` v2

Date: 2027-01-01
Source: [`emilkowalski/skills`](https://github.com/emilkowalski/skills) at
`68bb9f8d35d914dc699e2e2e0540ab88d80f3717` (v2.1.0, MIT License, Copyright 2026 Emil Kowalski),
prompted by the author's [v2 post](https://x.com/emilkowalski/status/2139034329032356136) and
[changelog](https://aiforui.dev/skills/changelog).
Read in full: `improve-animations` (all files), `emil-design-eng`, `ui-research`,
`fix-layout-shift`, and the eval-fix commits `2438e23` and `cb56188`. For skills already reviewed
in November at `64eb3deb9a5f`, read the changes since that revision. Read in part:
`find-me-a-prompt`, `mobile-native`, `ask-emil`, `choreograph`.

## What v2 changed

23 skills became 17. Six motion skills that answered the same request became modes of one,
behind a table that says which modes edit code, with one rule file instead of copied rules. Two
later commits fixed defects the author's evals found. The author also says more
implementation-detail skills no longer pay off much as models improve.

## Author-reported results

These are the author's numbers, from pull requests that are open and not in v2.1.0. We did not
reproduce them.

- [PR 86](https://github.com/emilkowalski/skills/pull/86): on 16 requests, pages built with the
  skills then on main lost to pages built without them, 5 to 11. With its changes, two judges
  picked the skills on 22 and 27 of 32 requests, at about 1.5 times the cost.
- [PR 83](https://github.com/emilkowalski/skills/pull/83): higher ratings with about 19,000
  lines of bundled code, at two to four and a half times the cost. PR 86 says it replaces this
  one because it was too big.

The useful lesson is that a well-written skill can still lose to no skill, and only a comparison
shows it.

## What we found here

- Our motion skills had the shape v2 removed: five skills, three copies of the duration bands,
  and three copies of the purpose and frequency gate.
- Before the merge, 42% of automatic description text (11,107 of 26,587 characters, 84 skills) was
  exclusions. After it, 43% is (11,032 of 25,936, 82 skills). This counts from the first "not for",
  in any case, to the end of each description, so the merge did not fix the problem. One Claude Code session on
  January 1, 2027 listed dozens of these skills by name only, with no description.
- We still taught one rule upstream retracted: that a burst of toasts restarts keyframes. A new
  toast is a new element. Only an element that changes target mid-motion restarts.

## Dispositions

| Upstream idea | Decision |
| --- | --- |
| One skill with modes, an edits column, and shared rules | Adopted. `ui-motion` absorbs `review-animations`, `find-animation-opportunities`, and `polish-animations`. `animate` stays the builder. |
| `remove` and `interrupt` procedures | Adopted as `remove.md` and the interruption table in `fix.md`, in our wording. |
| Eval fixes: closed-state visibility, reduced-motion cascade, paste-ready fixes, hold timer, cancelled and reversed gestures, short frequent toasts | Adopted in `motion-rules.md`, `review.md`, `recipes.md`, and `fluid-gestures.md`. |
| Motion 14.2 accelerates independent transforms | Adopted after checking Motion's own changelog. |
| A requested showcase should not get a polite fade; `[open]` exit collapse (PR 86) | Adopted as ideas from an open pull request. |
| `audit` plan files with `execute` and `reconcile` | Rejected. Task trackers and `to-spec` own plans. |
| Fixed values that outrank the project | Rejected. Project tokens still win. |
| `ask-emil` router, `find-me-a-prompt` | Rejected. `docs/workflows.md` is the router, and `repo-tuneup` holds prompts. |
| `ui-research` | No change. `web-app-design` owns reference work. Its rule that memory says where to look, never what you saw, is worth testing there. |
| `fix-layout-shift` | No change. `fit-surface` already covers slow cold loads, late shifts, causes, and what the browser API misses. |
| `mobile-native`: a safe-area inset adds to a bar's height, so count it once | Adopted in `fit-surface/references/mobile-fit.md`. |
| `animate-expo` and `apple-design` corrections | No change. We do not carry the recipes they correct. |
| `test-ui` (PR 86) | Watch. `app-verifier`, `ui-property-fuzz`, and rendered review cover parts of it. |

## Evidence

**Routing.** 17 requests, twice each, on Claude Sonnet with the old and the merged catalog. 14 of
the requests were about motion. The old catalog loaded a fitting skill in about 25 of 28 motion
runs, and the merged one in 26 of 28. That gap is noise. Three non-motion controls behaved the
same in both. In the merged catalog, one "row #3" run and one theme-change run loaded no skill.

**Review.** `/review-animations` against `/ui-motion review`, three runs each, on a small fixture
with planted defects, named explicitly and run on Claude Sonnet without a browser.

| What was graded | Old skill | Merged skill |
| --- | --- | --- |
| Six planted defects: closed menu still active, reduced-motion rule that loses, keyboard palette, `transition: all`, ungated hover, cancel that deletes | 6 of 6 in 3 runs | 6 of 6 in 3 runs |
| Trap: one-shot toast keyframes that are correct | Not flagged in 3 runs | Not flagged in 3 runs |
| Left the code unedited | 3 of 3 | 3 of 3 |
| Gave replacement code for the closed menu and its reduced-motion rule together | 1 of 3 | 3 of 3 |

One `remove` run only subtracted, and listed the closed-menu defect for a later `fix`. One `fix`
run made a cancelled swipe return to rest.

**What this supports.** The merge lost nothing that these checks can see. It does not show better
reviews: both arms found every defect, so the fixture was too easy to separate them. We graded
our own runs, knew which arm was which, and had no run without a skill. Nothing was rendered.

**After the trial.** Two rounds of independent review found what the trial could not: an
assessment request could reach the editing modes, the drag and hold examples could commit by
accident, and a Motion spring resolved from `duration` ignores release velocity. We then ran both
examples against simulated pointer events: taps, cancels, lost capture, rests, reversals,
re-grabs, and unmounting. On the fixed text, two assessment requests left the code unedited, one
whole-app request fixed the planted defects and reported its unrun checks, and one review edited
nothing. Routing was not rerun, because no description changed. Real touch input is untested.

## Next candidates

Proposals only. Usage counts cannot settle them: they see Claude `Skill` calls, not skills Codex
reads from disk, and some names collide.

1. The five `retro` skills: decided, keep all five. Each has a distinct focus (three share one
   history collector), and making them explicit-only would stop Claude from starting
   them through `retro`. Their descriptions were trimmed instead (next section).
2. `review-pr`, `review-pending-changes`, and `review-recent-commits`: one verdict on three diff
   sources. All are explicit-only, so a merge saves files, not session context.
3. `deslop-ui` and `declutter-ui`: both audit or fix an existing screen.

Compare routing and outcomes before each merge, as here.

## Description trim

Long "Not for" lists cost context in every session, and some named skills that only a person can
start. We shortened fifteen descriptions, from 5,041 to 2,943 characters, and kept the exclusions
that separate close neighbors. No skill body changed.

Routing was compared on 40 requests written before the run, twice each, on Claude Sonnet, with the
whole catalog installed in both arms. Each run recorded the first skill the model asked for, and
stopped there or at the eighth assistant message. The table counts expected first choices.

| Requests | Old descriptions | Trimmed |
| --- | --- | --- |
| Plain request for a trimmed skill (13) | 22 of 26 | 25 of 26 |
| Request near a boundary between skills (25) | 34 of 50 | 36 of 50 |
| Request that needs no skill (2) | 4 of 4 | 4 of 4 |

Every miss in both arms was a run with no skill request in that window; no first request named a
wrong skill. Totals did not fall, but three boundary requests (`compare-experiments`,
`map-data-source`, and `find-docs`) each went from two correct to one, while seven others rose.
With two runs per request, neither direction is reliable. The probe did not check that a skill
finished loading, or what a longer run would have done. We wrote the requests and the expected
answers. Codex and Antigravity routing were not tested.

## Recheck triggers

Recheck when upstream merges PR 86, publishes a release after v2.1.0, or a real motion task picks
the wrong mode.
