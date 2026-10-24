---
name: polish-animations
description: >-
  Run the whole animation loop on a web app with parallel subagents: find opportunities,
  build each with animate, then review and fix in bounded rounds until no Block findings
  remain, and verify in the running app. Explicit only. Edits code in the current workspace;
  never commits. Arguments: an optional scope path, max=N rows, rounds=N, or plan-only.
disable-model-invocation: true
---

# Polish animations

Orchestrate `find-animation-opportunities`, `animate`, and `review-animations` across an
application. You are the parent: you bind scope, split work, recheck claims, and integrate.
Workers do the domain work by invoking those skills. All three must be installed; `ui-motion`
is optional and supplies the rendered review method.

## Arguments and authority

- `scope`: a path or surface name; default is the app's interactive UI.
- `max=N`: rows to build, default 5, at most 7.
- `rounds=N`: review rounds per row, default 3, at most 3.
- `plan-only`: stop after the ledger.

Invoking this skill authorizes reading, local edits inside the scope, and local checks. It
does not authorize commits, pushes, dependency installs, deployment, or deleting or weakening
tests. Stop and ask before any of those.

## State file

Keep run state in `polish-animations/state.md` under the directory that
`git rev-parse --git-dir` prints, so it is never committed. Without Git, use the harness
scratchpad and say so. It holds the base revision, scope, preflight facts, the ledger with a
status per row (`accepted`, `building`, `reviewing`, `approved`, `blocked`, `dropped`), a
round log, and check results. Update it at the end of each phase and each row transition.

On start, if a state file exists for the same scope and base revision, resume at the first
unfinished row. Otherwise rename the old file with a timestamp suffix and start fresh.

## Workers

- Give each worker one self-contained task: the skill to invoke, the original evidence (the
  ledger row or finding text verbatim, file paths, preflight facts), the files it owns, and
  what to return. Never pass another worker's summary as evidence.
- Ask each worker to mark anything it could not confirm and say where it looked.
- A reviewer never reviews its own build. Keep at most four workers running at once.
- In Claude Code use subagents, with worktree isolation for parallel builders when offered.
  In Codex use its subagent support. With no subagent capability, run each phase yourself in
  order, re-reading the diff cold before each review, and report the review as same-agent,
  not independent.

## Phases

1. **Preflight.** Confirm this is an application workspace: a package manifest with a UI
   framework and source for the scope. If not, stop and say so. Fetch and compare the branch
   with its default remote branch; if it is behind and the user did not name this branch, run
   on the current default branch in a fresh worktree and say so. Read the repository
   instructions, design system, motion tokens and runtime, reduced-motion policy, the
   verification workflow, and the required gates. Record files already dirty; never edit or
   revert them outside a row's owned lines. Run the required gates once and record existing
   failures so they are not attributed to this run. Done when the state file holds these facts.
2. **Discover.** For one view or a small app, invoke `find-animation-opportunities` yourself.
   Otherwise split the scope by app area across up to four read-only workers, each invoking
   that skill on its area with the preflight facts and returning ledger rows only. Recheck
   every returned row at its `file:line`, merge duplicates and rows that share an owner, and
   cap at `max`. Keep every rejected candidate. Write the ledger to the state file and show it
   to the user. With `plan-only`, report and stop. Otherwise continue with the ranked rows; a
   user who is present may narrow them.
3. **Settle shared decisions.** Before any build, decide every new token the rows need and
   which file owns it. Record these in the state file and pass them to every builder, so no
   two workers invent the same token.
4. **Build.** Group rows whose owned files overlap; a group runs serially in one worker.
   Disjoint groups may run in parallel workers in isolated worktrees, merged back one at a
   time. An isolated worktree must start at the run's base revision with the same
   uncommitted state; harness isolation often cuts from the default branch, so have each
   worker confirm its row's cited code before building. Take each worker's diff yourself when
   its sandbox blocks Git. Without that, build one group at a
   time in the current checkout. Each builder invokes `animate` with its
   row verbatim, the preflight facts, the shared decisions, and its owned files. Its own
   `review-animations` call in `animate` is a pre-check; the independent review in phase 5
   decides. It returns the diff, its choices ledger, and checks run. Done when every accepted row is `reviewing`,
   `dropped` (the gate rejected it), or `blocked` with a stated reason.
5. **Review rounds.** For each row, a fresh worker invokes `review-animations` on that row's
   diff with the row text. Recheck each Block and Fix finding at its location; drop what you
   cannot confirm, and move feel questions to the human checklist. Send confirmed findings
   verbatim to a builder invoking `animate`, then review again. A row is `approved` at zero
   confirmed Block findings with Fix findings fixed or listed. A finding that says the motion
   should not exist drops the row and removes its edits. If Block findings remain after
   `rounds`, save the row's diff as a patch beside the state file, revert only this run's
   edits for that row, and mark it `blocked`.
6. **Integrated review.** One worker invokes `review-animations` on the whole run's diff for
   cross-cutting problems: mixed timing families, simultaneous motions competing, reduced-motion
   gaps, token drift. Fix confirmed Block and Fix findings in one more round under the same
   rules.
7. **Verify.** Run the required gates and compare with the preflight baseline. Run the app
   through its verification workflow, or `ui-motion`'s rendered review, and exercise every
   approved row: normal speed, rapid repeat and reversal, reduced motion, keyboard, and the
   narrowest supported width. A failure reopens that row for one fix round. Anything you
   cannot run is listed as unverified.
8. **Report.** Put first what needs the user: blocked rows with their saved patches, and the
   feel checks only a person can make. Then the ledger with final statuses, rejected
   candidates, files changed, rounds and findings fixed per row, the combined choices ledger
   (least confident first), and every check as passed, failed, or not run. Name the state file.
   Leave the changes uncommitted for the user to review.

Done when every accepted row is `approved`, `dropped`, or `blocked`, the integrated review has
no Block finding, verification has run or its gaps are listed, and the report is delivered.
