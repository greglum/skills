---
name: improvement-waves
description: >-
  Run continuous, graph-orchestrated repository improvement waves using parallel subagent
  swarms, isolated worktrees, non-vacuous verification, blind independent review, and a
  resumable run ledger until a stop rule fires. Explicit only. Not for single-contract
  optimization (loop-engineering), housekeeping sweeps (repo-housekeeping), architectural
  convergence (converge-architecture), ad-hoc delegation (orchestrate-agents), scored
  baselines (codebase-metrics), or animation polish (polish-animations).
compatibility: >-
  Uses Git and the repository's build, test, and CI tools. Parallel subagents, worktree
  isolation, forge PR APIs, and cross-provider review require harness support and user
  authorization; falls back to sequential execution, single checkout, local branches, or
  same-provider review when unavailable. Installs no scheduler or daemon.
disable-model-invocation: true
---

# Improvement waves

Invocation guard: Run this workflow only when the user explicitly invokes
`/improvement-waves`, `$improvement-waves`, or names `improvement-waves`. If selected
implicitly, stop without taking action and tell the user to invoke it by name.

Orchestrate continuous improvement waves as a directed state graph: you own scope,
splitting, integration, and gates; subagent swarms do bounded discovery, building,
verification, and blind review. Once authorized for mutating waves, do not pause between
waves; a wave summary is not a stopping point.

Order governs presentation, never disclosure: report an urgent finding (such as exposed
credentials, active data loss, or a broken default branch) to the user immediately instead
of waiting for the final report.

## Authority and arguments

Skill text never widens authority. Resolve and record the user's granted boundary before
any write, fetch, push, or delegation, and reconfirm it when resuming a prior run:

- **Default or `plan-only`:** strictly read-only. Do not run `git fetch`, write files, or
  run build/test commands that mutate repository files. Keep state in memory and return
  the ranked backlog (or empty audit report) after step 2.
- **Local grant (`local`):** create branches and isolated worktrees, edit, commit, run
  checks, and delete only your own temporary worktrees and merged local branches.
- **Delivery grant (`pr` or `merge`):** push branches and open PRs (`pr`), and merge into
  the default branch after the merge gate passes (`merge` only when explicitly granted).
- **Delegation and providers:** spawn subagents and cross-provider models only when
  authorized by the user; record authorized providers and wave budget (`budget=N`, or
  `unlimited (stop-rule bounded)` when omitted).
- **Optional arguments:** `budget=N` (max waves), `scope=<paths>`, `max-open=N` (cap on
  unmerged `local-ready` and `pr-open` slices, default 5).

Always stop and ask before: deploys or releases, production data writes, secret or
credential changes, force-pushes or history rewrites (including on agent-owned pushed
branches unless explicitly granted), bypassing branch protection, `--no-verify`, deleting
remote or unrelated branches, or deleting, skipping, or weakening tests and checks.

## State ledger and swarm roster

Under `local` or higher, keep live parent-owned run state outside tracked files at
`<git-common-dir>/improvement-waves/state.md` (from `git rev-parse --git-common-dir`, or
harness scratchpad without Git) using [references/log-schema.md](references/log-schema.md).
Write the ledger on every slice state transition so crashes never orphan branches,
worktrees, or pending post-merge checks. Never write run state inside parallel slice
branches or dirty the user's checkout. When the repository maintains a tracked summary
(`docs/improvement-log.md` or existing log), update it only once at stop (or in `merge`
mode, via its own serialized parent-owned post-merge change), gated on the active
authority boundary.

Give every worker one self-contained brief using **progressive disclosure** and clear
**information scent**: point to the index, pinned base revision, owned files, and exact
return contract rather than dumping raw histories. Never pass another worker's summary as
primary evidence.

- **Audit Swarm (read-only fan-out):** Dispatch up to 3 parallel scouts using only the
  active lenses in [references/audit-rubric.md](references/audit-rubric.md) (Systems and
  Correctness; conditional UX, Feel, and Legibility; Security, Hygiene, and Simplification).
- **Builder Swarm (worktree-isolated):** One builder per strictly disjoint slice, cut from
  the pinned base revision. Builders never wait on each other: disjoint `owned_paths` and
  no cross-branch dependencies.
- **Verifier Swarm (parallel checks):** Runs focused tests, live failure-path probes, and
  required repository gates, checking that no passing gate is **vacuously true**.
- **Independent Advisor and Reviewer:** Never review code with the builder that wrote it.
  Prefer an authorized independent frontier model from another provider or family; apply
  **graceful degradation** on quota or provider failures by failing over to another
  authorized independent model, or falling back to a fresh read-only same-provider
  reviewer. If no separate reviewer exists, run a cold self-precheck labeled
  `self-review (not independent)` and stop before `merge` unless the user explicitly
  waived independent review (recorded in the ledger). Sanitize diffs and receipts before
  external transfer so secret values never leave the workspace.

## Before wave 1 (Initializer)

1. Resolve authority, budget, scope, `max-open`, and authorized providers from the user's
   request.
2. Detect the repository root, target remote (if configured), default branch, active
   surfaces (backend, concurrency/state, UI/CLI, CI/harness), and required check commands.
   Pin one base revision (`base_sha`): under `local` or higher with a remote, fetch the
   target remote's default branch; in default/`plan-only` or remote-less repos, pin the
   local default branch without running `git fetch`.
3. Read repository instructions (`AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING`), ADRs, and any
   existing improvement log. Record pre-existing dirty and untracked files; never modify,
   stage, stash, or revert them. Worktrees cut from `base_sha` omit uncommitted local
   work. If worktrees are unavailable and the checkout is dirty, stop and ask before
   switching branches.
4. Capture baseline check status bound to `base_sha` (`configured`, `absent`, `pending`,
   or `unavailable`). Under `local` or higher, run required checks once on `base_sha`; in
   default/`plan-only`, run only side-effect-free checks or mark mutating checks `not run`.
5. Under `local` or higher, if `<git-common-dir>/improvement-waves/state.md` exists,
   reconcile all non-terminal slices (`queued`, `building`, `verifying`, `reviewing`,
   `local-ready`, `pr-open`, `merge-pending-check`) and scan `git worktree list` plus
   agent branches for orphaned work. Drop or re-rank stale `queued` rows against the
   refreshed `base_sha`. Finish any `merge-pending-check` post-merge check before any new
   merge or wave, and route ready `pr-open` slices directly to the merge gate in step 6
   (reusing their recorded PR, or returning to step 4/5 if their head changed) before
   auditing new work. Otherwise initialize the ledger.

**Ready:** authority, pinned `base_sha`, baseline check status for `base_sha`, surface
map, dirty-file list, and reconciled run state are recorded.

## Wave graph (Repeat continuously)

```text
[1. Sync & Audit Fan-Out] -> [2. Reduce, Rank & Define Done]
                                 |                |
               (0 worthy items)  v                v (1..K disjoint slices, K <= remaining cap)
                        [Record Angle &   [3. Build Fan-Out (Worktrees)]
                         Stop Check]              |
                              | (streak < 3)      v
                              +---------> [1] [4. Verify & Probe Fan-Out]
                                                  |
                                          (fail)  +---> back to [3] (cap: 2)
                                          (pass)  v
                                          [5. Blind Independent Review]
                                                  |
                                     (confirmed)  +---> back to [3] + re-verify + re-review
                                         (clean)  v
                                          [6. Push / Open PR / Serialized Merge Gate]
                                                  |
                                                  v
                                          [7. Close Wave & Next Wave] -> [1]
```

1. **Sync and audit fan-out:** On wave 1, reuse the initializer's pinned `base_sha`. On
   wave 2+, refresh `base_sha` from the target remote (when `local` or higher and remote
   access exists); if `base_sha` moved, invalidate prior baseline receipts and re-run
   required checks on the new `base_sha` (or record them `not run`/`unavailable`). Inspect
   open PRs and recent merges (without forge access, compare against remote/local branches
   and mark open PRs unchecked). Pick an audit angle and scope not yet exhausted since the
   last accepted slice, pass active unmerged slices and their `owned_paths` as exclusions,
   and dispatch scouts with the matching sections of
   [references/audit-rubric.md](references/audit-rubric.md).
2. **Reduce, rank, and define done:** Open every cited `file:line` on `base_sha` yourself.
   Drop duplicates, settled ADR tradeoffs, overlapping unmerged paths, and cosmetic churn.
   Consult the independent advisor when the top two candidates share a priority tier with
   comparable impact.
   - In default or `plan-only` mode, return the ranked backlog (or empty audit report) and
     wave-1 proposal and stop here.
   - If no worthy item remains, record the completed audit angle, coverage, and advisor
     concurrence (or labeled same-agent confirmation when no separate advisor is available)
     in the ledger, increment both `Waves completed` and the empty-wave streak, and check
     stop rules (including `budget=N`) before looping.
   - Otherwise, reset the empty-wave streak. If open `local-ready` + `pr-open` slices leave
     zero remaining capacity under `max-open`, fire `Open-slice cap` before building; else
     select at most `max-open - current_open` strictly disjoint slices. Before editing,
     write each slice's acceptance condition, exact verification command, and non-vacuous
     falsification check, and record every slice as `queued` in the ledger.
3. **Build fan-out:** Record each slice as `building` (with branch and worktree path) in
   the ledger before cutting its isolated worktree from `base_sha` (or building
   sequentially in a clean checkout when worktrees are unavailable). Decide first whether
   a clean rebuild of the slice is simpler than patching.
4. **Verify and probe fan-out:** Mark slices `verifying`. Run focused tests, throwaway
   runtime or failure-path probes (cleaning up temp files and spawned processes afterward),
   and all required repository gates on each slice's exact `head_sha`. Confirm no passing
   check is **vacuously true** (skipped tests exiting 0, unexecuted assertions,
   empty-collection checks, or over-mocked paths bypassing the real bug). Record exact
   commands, exit codes, and `head_sha` in the ledger; never write "tests pass."
5. **Blind independent review:** Mark slices `reviewing`. Send each slice's sanitized
   diff, check receipts, and acceptance condition with zero author opinion. Ask the
   reviewer to hunt for regressions, edge cases, and non-vacuous test proof. Verify every
   finding against source code or an empirical check before acting. Fix confirmed
   findings, rerun step 4, re-review any non-trivial fix, and log rejected findings with
   evidence.
6. **Push, open PR, and serialized merge gate:**
   - Under `local`, or under `pr`/`merge` when no target remote or forge PR route exists,
     mark each passing slice `local-ready` in the ledger and record any missing remote or
     forge route explicitly.
   - Under `pr` or `merge` with forge access, if the slice does not already have a
     recorded `pr-open` URL, push the branch, open a PR bound to `(base_sha, head_sha)`,
     and immediately record `pr-open` with the PR URL and SHAs in the ledger. Under `pr`,
     stop the slice here. Resumed `pr-open` slices under `merge` reuse their recorded PR
     and enter the merge gate below directly.
   - Under `merge`, serialize merges one at a time onto the default branch using the
     repository's merge queue or host current-base + head-SHA guard. When a branch falls
     behind, update it using the repository's method (never force-push a pushed branch
     unless explicitly granted). Resolve conflicts only inside `owned_paths`; otherwise
     mark the slice `blocked`. After any head change, invalidate stale receipts, rerun
     step 4, and rerun step 5 if logic changed. Merge only when required hosted CI is
     green on the exact `head_sha` (record `absent` if no CI is configured; never merge
     while required CI is `pending` or `unavailable`) and either independent review passed
     or the user's explicit waiver is recorded alongside the cold self-precheck.
   - Record `merge-pending-check` in the ledger before merging and update the merge SHA as
     soon as the forge accepts the merge. Confirm the default branch stays green after
     merge, then mark `merged` and delete only your own merged local branch and temporary
     worktree. If the default branch turns red, freeze all other merges immediately: if
     the failure traces to our merge commit, open a revert slice through steps 4 to 6
     before any other work (marking the slice `reverted`); if pre-existing or external,
     record it and fire `External blocker`.
7. **Close wave and continue:** Increment `Waves completed` in the ledger and start the
   next wave immediately until a stop rule fires.

**Ready (per wave):** every selected slice is `merged`, `pr-open`, `local-ready`,
`reverted`, or `blocked`, with per-transition `(base_sha, head_sha)` receipts in the
ledger.

## Loop health and stop rules

Protect swarm **liveness** and **deadlock freedom**: cap rework at 2 fix rounds per slice
without a new hypothesis (then mark the slice `blocked`), retry once after one CI poll
interval or provider backoff before failing over via **graceful degradation**, and cancel
stalled workers cleanly.

Stop when any rule fires and state which one:

- **3 consecutive empty waves:** Three consecutive completed audits across 3 distinct,
  applicable angles produce no worthy slice, with independent advisor concurrence (or
  labeled same-agent confirmation when no separate advisor is authorized or available).
  Incomplete or blocked audits never increment the streak.
- **Repeated failure:** The same failure recurs across 2 slices with no new hypothesis, or
  every remaining candidate slice is `blocked`.
- **Open-slice cap:** Unmerged `local-ready` or `pr-open` slices reach `max-open`.
- **External blocker:** Progress requires credentials, permissions, a user decision, or
  fixing an external red default branch (list exactly what is needed).
- **Budget:** Completed waves reach `budget=N`.

## Final report

If the repository maintains a tracked improvement summary and `local` or higher was
granted, deliver one final serialized summary update at the active authority boundary (or
report it as uncommitted).

Deliver: baseline vs final commit, delivered slices (branches, PR links, base/head/merge
SHAs), open or rejected items with evidence, checks reported separately (`passed`,
`failed`, `blocked`, `not run`, plus CI `configured`/`absent`/`pending`/`unavailable`),
reviewer independence and any failovers or waivers, ledger path, and exact next steps.

Read [references/sources.md](references/sources.md) only when checking provenance,
external references, or intentional departures from outside loop patterns.
