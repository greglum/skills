# The brief

Each thread sees only its brief and the repository. Send the lane's prompt, its rules, and the
coordinator context as three distinct parts so the thread can tell the task from the facts.

```text
<lane prompt from lanes.md, adapted for report-only or push-approval if needed>

Rules:
<every rule listed for the lane, plus the shared audit rules or shared edit rules below>

---
Context from the coordinator (not part of the prompt)

- Revision: <branch> @ <short SHA>, checked <date and time>.
- Authority: You may <edit in this worktree, push and open pull requests / edit and commit in this
  worktree, then ask before pushing / report only>. Always ask <user> before merging, deploying,
  closing or commenting on issues or pull requests, spending, paid model calls, signing up for
  services, or editing machine-wide settings, skills or instructions. Stricter repository rules win.
  Report possible security problems privately to <user>; never include them in public issues or pull
  requests.
- Clearance and ownership: <discovery only until coordinator clears edits / edits cleared on
  <surfaces>>. You own: <surfaces>. Others own: <surface: lane or thread>. Check open pull requests
  and neighboring lane notes in <run-dir> before choosing work; do not repeat covered work.
- Facts: <CI location, backlog size, relevant baselines or docs, only what this lane needs>.
- Pull requests and queues: <omit PR slots for report-only lanes> <merge owner> merges after <user>
  approves. You have <n> open-PR slot(s) from the run cap (a slot paces CI and grants no extra push
  authority); when full, finish the branch, report it ready and continue authorized work. Run whole
  suites or timed runs through <queue command, or check with the coordinator first>.
- Machine and testing: <load/cores, free disk; include browser/device info only if relevant>. Record
  machine load with every timing.
- Usage and stop limit: <account and remaining usage if relevant; subagent cap and allowed
  providers>. Stop at the lane's own stop rule, <n> rounds, <n> hours or <n>% usage left, whichever
  comes first (or earlier when no candidate remains). List what remains.
- Progress: write your notes to <run-dir>/<lane>.md (outside the checkout) so a stopped run can
  resume and neighboring lanes can read them. Keep sensitive or security findings out of shared
  notes.
- Challenger routing: <coordinator routes findings to independent challenger / not applicable>.
- Report to <coordinator thread ID / tool or file> when done, blocked or needing a decision:
  Start with DONE, BLOCKED or DECISION and a one-sentence result (finding nothing is a valid DONE).
  Give compact evidence rows: claim or change, `file:line` or link, command or trace, revision
  checked, and whether it ran in the target runtime, was simulated or is unverified. For platform or
  event-order fixes, replay the trigger in a safe local instance of the target runtime and state how
  you proved the trigger occurred independently of the expected result (even when the fix suppresses
  an effect); if unavailable, say why, what substitute ran and what remains unverified. End with
  coverage, what you did not check, any decision needed with a recommendation, and any lesson for
  future runs.
```

## Shared edit rules

Include these in every brief that allows repository edits (including fixes from reliability audits):

- **Pre-edit evidence:** before editing, record the trigger or baseline, the smallest meaningful
  check, and what would disprove the finding or reject the change (or document why reproduction is
  unavailable).
- **Fix root causes, keep cold fixes simple:** do not mask slow or broken code behind a cache,
  retry, longer timeout or lower limit unless the cause is outside this repository or the underlying
  path is already lean. Preserve protective safety limits, retries and timeouts. Any new cache needs
  a stated reason and invalidation rule. Go deep on measured hot paths; keep cold-path fixes small.

## Check each brief before sending

- **No contradictions:** in `report-only` mode, the prompt itself must say report-only, with no
  shared edit rules or rule asking to edit files, open PRs or measure "after" changes.
- **Concrete limits:** put real numbers in the stop limit (default: 3 rounds or 3 hours).
- **Borrowed prompts:** strip external prompts' deadlines, vendor names and unauthorized actions
  (such as "merge easy wins yourself").
- **Privacy:** leave out secrets, private transcripts and facts the thread does not need.

## Host notes

- **Parallel thread hosts (such as T3 Code):** pass the target project/repo so threads open in the
  right place, and remember that completion notifications may fire only once.
- **Single-session or file-based hosts:** if threads cannot message each other, have each write its
  report to `<run-dir>/<lane>.md`. If the host cannot run agents in parallel, run lanes in order in
  one session and note that they shared one context. If no independent second agent is available,
  mark findings unresolved and report the review as blocked.
