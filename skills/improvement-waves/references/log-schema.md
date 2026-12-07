# Run state ledger and tracked summary schema

## Live run state (parent-owned, untracked)

Store active run state outside the tracked tree at
`<git-common-dir>/improvement-waves/state.md` (from `git rev-parse --git-common-dir`; use
the harness scratchpad without Git). In default or `plan-only` mode, keep this state in
memory and write nothing to disk.

Write this ledger on every slice state transition (`queued` -> `building` -> `verifying`
-> `reviewing` -> `local-ready` | `pr-open` -> `merge-pending-check` -> `merged` |
`reverted`; any active state may transition to `blocked`).

On resume, reconcile every non-terminal slice (`queued`, `building`, `verifying`,
`reviewing`, `local-ready`, `pr-open`, `merge-pending-check`) and scan `git worktree list`
plus agent branches for orphaned work before planning the next wave. Drop or re-rank stale
`queued` rows against the refreshed `base_sha`, finish any `merge-pending-check`
post-merge check before any new merge, route ready `pr-open` slices directly to the merge
gate in step 6 (reusing their recorded PR, or returning to step 4/5 if their head
changed), and reconfirm the user's granted authority boundary.

### Allowed slice statuses

- `queued`: selected with acceptance and falsification checks defined; worktree not yet cut
- `building`: worktree/branch created and builder active
- `verifying`: checks and probes running on `head_sha`
- `reviewing`: blind review active on `head_sha`
- `local-ready`: verified and reviewed locally (terminal under `local` or remote-less runs)
- `pr-open`: pushed with PR URL recorded (terminal under `pr`, awaits merge under `merge`)
- `merge-pending-check`: merge submitted/accepted; post-merge default-branch check pending
- `merged`: post-merge default-branch check confirmed green and local branch/worktree removed
- `reverted`: post-merge failure traced to this slice and revert landed
- `blocked`: hit rework cap, outside-scope conflict, or external blocker

```markdown
# Improvement Waves State

- **Baseline commit:** `<short-sha>` (`<YYYY-MM-DD>`)
- **Pinned base:** `<remote/branch or branch>` @ `<base_sha>`
- **Active surfaces:** `<backend | concurrency | ui | cli | ci-harness>`
- **Required gates (`base_sha`):** `<exact commands>` | **CI status:** `<configured | absent | pending | unavailable>`
- **Authority boundary:** `<plan-only | local | pr | merge>`
- **Delegation/provider grant:** `<providers/models or same-agent only>` | **Review waiver:** `<none | explicit user waiver>`
- **Budget:** `<N waves | unlimited (stop-rule bounded)>` | **Waves completed:** `0`
- **Scope:** `<paths or full repo>` | **Max open unmerged:** `5`
- **Pre-existing dirty files:** `<list or none>`
- **Empty-wave streak:** `0/3` (completed angles: none)

## Slices

| Slice | Wave | Theme | Base SHA | Head SHA | Branch | Worktree | PR URL | Merge SHA | Owned Paths | Status | Reviewer |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 | 1 | `<short title>` | `<sha>` | `<sha>` | `<branch>` | `<path or removed>` | `<url or none>` | `<sha or none>` | `src/...` | `merged` | `<model (independent|same-provider|self)>` |

## Ranked Backlog

| Priority | Theme | Lens | Owned Paths | Status | Evidence |
|---|---|---|---|---|---|
| 1 | `<short title>` | `systems` | `src/...` | `queued` | `<path:line>` |

## Decision and Rejection Log

- `<YYYY-MM-DD>` **Rejected:** `<claim>` | **Source:** `<scout or reviewer>` | **Evidence:** `<path:line or command output>`

## Completed Empty Audit Rounds

- **Wave N (empty):** Angle: `<angle/scope>` | Coverage: `<complete>` | Concurrence: `<advisor model or same-agent confirmation>`

## Wave Receipts

### Wave 1 / Slice S1: `<theme>`
- **Acceptance condition:** `<observable condition>`
- **Falsification check:** `<command that failed before fix or proved non-vacuous coverage>`
- **Verification receipts (`base=<sha>`, `head=<sha>`):**
  - `<exact command>` -> exit `0`
- **Review outcome:** `<clean | N confirmed fixed, M rejected with evidence>`
- **Learnings:** `<one-line durable takeaway>`
```

## Optional tracked repository summary

Only when `local` or higher is granted and the repository maintains a tracked summary
(`docs/improvement-log.md` or the repository's existing improvement log), update it once
at stop (or in `merge` mode, through its own serialized parent-owned post-merge change) at
the active authority boundary. Never edit a tracked summary inside parallel slice branches
and never dirty the user's checkout.

### Archiving rule

Before a tracked summary nears repository file-size or pre-commit token limits (typically
above 300 lines), move older completed waves into a sibling archive file (for example
`docs/improvement-log-archive-<YYYY-MM>.md`) and keep a single link plus the active header,
backlog, decision log, and latest 3 waves in the main file.
