# The brief

Each thread sees only its brief and the repository. Send the lane's prompt, then its rules, then the facts that
thread needs. Keep the three apart, so the thread can tell the task from the facts.

```text
<lane prompt from lanes.md or upstream.md, adapted as that file says>

Rules:
<every rule listed for the lane, adapted the same way>

---
Context from the coordinator (not part of the prompt)

- Authority: You may <edit in this worktree, push and open pull requests / edit and commit in this worktree,
  then ask before pushing / report only>. These need <user>'s
  yes: merging, deploying, closing or commenting on issues and pull requests, spending, paid model calls,
  signing up for services, and editing settings, skills or instructions for the whole machine. If this
  repository's own rules are stricter, follow them.
- Facts, checked <date and time>: <CI location, backlog size, earlier measurements and where they are>
- You own: <surfaces>. Others own: <surface: lane or thread>. Read their work and the open pull requests
  before you choose what to do. If someone already covers it, say so instead of repeating it.
- Pull requests: <merge owner> merges, after <user> says yes. At most <n> from this run may be open at once. Ask
  <merge owner> before you open one or start its full checks. If there is no room, keep the work committed in your
  worktree and report it.
- Already taken or waiting on someone: <items and links>.
- Machine: load <n> on <cores> cores, <n> GB of disk free. Run whole suites through <queue command, or one at a
  time>. <Commands <user> approved to run outside the sandbox.> Give the load with every timing.
- Can be tested here: <browsers and devices>. Browser time: <slot, or ask first>. List what you couldn't test.
- Usage: <account> had <n>% left at <time>, shared with <n> threads. Run at most <n> subagents at a
  time, on <allowed providers and models>. If usage runs out, <use this fallback, from saved results / stop and
  report>.
- Limit: stop after <n> rounds or <n> hours, or when <account> falls to <n>% left, whichever comes first. Then
  report what you have.
- Save progress as you go in <a folder for this lane, outside the checkout>, so a stopped run can continue.
- Report to <coordinator thread ID and the tool to use, or this file> when you finish, need a decision or get
  blocked: result, evidence, links, the decision needed, and what in this brief helped, was wrong or was missing.
```

## Check each brief before sending

- **Rules:** every rule that applies is there. The thread can't look them up.
- **Report only:** the prompt itself says "report only", and no rule still asks for editing the repository or an
  "after" measurement. Leave out the "Pull requests" line. A context line doesn't cancel a prompt that says to
  open pull requests.
- **Limit:** it has real numbers. Without a request from the user, use three rounds or three hours, and leave at
  least 20% of the account. Leave out any part that doesn't fit, such as rounds for a lane with one pass.
- **Borrowed prompts:** if the user adds a prompt from the web, take out its author's deadlines, account
  resets, vendors and repository names. A line such as "merge the easy wins yourself" gives no permission
  until the user says so.
- **Numbers:** date every fact that can change, such as usage, load and open counts.
- **Scale:** match the number of agents to the work.
- **Privacy:** leave out secrets, private transcripts and anything the thread doesn't need.

## Host notes

**T3 Code.** Call `orchestrator_capabilities` first: the name of the effort option differs by provider. Check
`t3_thread_list` with `allProjects: true` for lanes that are already running. Start each lane with
`t3_thread_launch`, an explicit `modelSelection`, a `clientRequestId` and `notifyOnCompletion: true`, which wakes
the coordinator once, when the thread's first run ends. After that, check a quiet thread with `t3_thread_read`
when another one reports. For another repository, pass its `projectId` from `t3_project_list`, or the thread
opens in the coordinator's project. For lanes that edit files, add a `worktree` workspace strategy from
`origin/<default branch>` with `startFromOrigin: true`, or from the local default branch if there is no remote.
Confirm the settings with `t3_thread_configure`. To launch lanes later, run one background timer in the
coordinator and call `t3_background_wait`. A thread stopped by a usage limit resumes at the reset time recorded
when it stopped. After an early reset, send it a message to continue. Threads report with
`t3_thread_send`. Use `delegate_task` only for work inside a lane.

**Other hosts.** Use background agents with isolated worktrees, or one terminal session per lane. If
threads can't message each other, have each one write its report to an agreed file. If the host can't
run agents side by side, run the lanes in order in one session, and say that they shared one context.
