# The brief

Each thread sees only its brief and the repository. Send the lane's prompt, its rules, and the
coordinator context as three distinct parts so the thread can tell the task from the facts.

```text
<lane prompt from lanes.md, adapted for report-only or push-approval if needed>

Rules:
<every rule listed for the lane, plus shared audit rules when applicable>

---
Context from the coordinator (not part of the prompt)

- Revision: <branch> @ <short SHA>, checked <date and time>.
- Authority: You may <edit in this worktree, push and open pull requests / edit and commit in this
  worktree, then ask before pushing / report only>. Always ask <user> before merging, deploying,
  closing or commenting on issues or pull requests, spending, paid model calls, signing up for
  services, or editing machine-wide settings, skills or instructions. Stricter repository rules win.
  Report possible security problems privately to <user>; never include them in public issues or pull
  requests.
- You own: <surfaces>. Others own: <surface: lane or thread>. Check open pull requests and
  neighboring lanes before choosing work; do not repeat covered work.
- Facts: <CI location, backlog size, relevant baselines or docs, only what this lane needs>.
- Pull requests: <omit for report-only lanes> <merge owner> merges after <user> approves. At most
  <n> PRs from this run may be open at once; check with the coordinator before opening one or
  running full checks (for pacing, not user approval).
- Machine and testing: <load/cores, free disk, queue command if any; include browser/device info
  only if relevant>. Record machine load with every timing.
- Usage and limit: <account and remaining usage if relevant; subagent cap and allowed providers>.
  Stop after <n> rounds or <n> hours (or when usage hits <n>% left), whichever comes first.
- Progress: save intermediate findings in <folder outside the checkout> so a stopped run can resume.
- Report to <coordinator thread ID / tool or file> when done, blocked or needing a decision:
  result, evidence, links, any decision needed, and any lesson for future runs. Identify the
  revision or patch each check covered. For platform or event-order fixes, distinguish tests
  in the target runtime from simulations and name any gaps. When replaying a trigger, say how
  you verified it occurred, even if the result stayed the same.
```

## Check each brief before sending

- **No contradictions:** in `report-only` mode, the prompt itself must say report-only, with no
  rule asking to edit files, open PRs or measure "after" changes. Leave out the Pull requests line.
- **Concrete limits:** put real numbers in the limit line (default: 3 rounds or 3 hours).
- **Borrowed prompts:** if the user adds an external prompt, strip its author's deadlines, vendor
  names and unauthorized instructions (such as "merge the easy wins yourself").
- **Privacy:** leave out secrets, private transcripts and facts the thread does not need.

## Host notes

- **Parallel thread hosts (such as T3 Code):** check available providers and models first, look for
  already-running lanes across projects, set model and effort explicitly when overriding defaults,
  pass the target project/repo so threads open in the right place, and give editing lanes isolated
  worktrees from the default branch. Remember that completion notifications may fire only once.
- **Single-session or file-based hosts:** if threads cannot message each other, have each write its
  report to an agreed file outside the checkout. If the host cannot run agents in parallel, run
  lanes in order in one session and note that they shared one context. If no independent second
  agent is available, mark findings unresolved and report the review as blocked.
