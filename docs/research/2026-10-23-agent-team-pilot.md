# A shared work protocol for Codex and Claude Code

Prepared October 23, 2026; edited October 24. This is a proposed manual pilot, not an
installed skill or active automation. It grants no authority and reports no measured gains.
The [research assessment](2026-10-23-grok-workflow-review.md) explains its sources and limits.

## Fit the task into existing owners

Read AGENTS.md, relevant skills, and the existing task record. The
[workflow map](../workflows.md) helps find an owner. Keep project commands, checks, and
release rules in the project. Use its issue or working notes; add one task file only when
it has no suitable record. Keep private evidence out of public repositories.

One human chooses priorities and accepts outcomes. One agent owns delivery. Either Codex
or Claude Code can build or verify. Use an independent verifier for material changes when
permitted. For this pilot, add at most one concurrent specialist, for a distinct deliverable.
Routine edits can stay with one agent. These are responsibilities, not permanent identities.

## Use one task record

Adapt this to the existing record, omitting irrelevant fields. Keep ownership, authority,
completion evidence, and unresolved work.

```text
Task and intended outcome:
Repository, base revision, worktree, current head:
Delivery owner; coordinator if different:
Allowed paths, actions, target, and authority source:
Inputs, evidence paths, dependencies:
Deliverable, non-goals, acceptance checks, required gates:
Deadline or time budget; available usage or unknown:
Status and active assignments:
Verification: check, PASS/FAIL/UNAVAILABLE/NOT RUN, revision, time, evidence:
Open questions, remaining work, next action:
```

The delivery owner integrates returned results and updates canonical status. Assign files
before writing. An elapsed deadline does not release another active writer's work.

## Run and verify a coherent slice

Trace current behavior and invariants, then use the simplest fitting owner. Keep source
locators and terms that could change the conclusion. Reuse evidence only while its revision,
scope, date, and recheck condition fit; refresh affected claims when inputs change.

Give concurrent writers separate worktrees and separately owned ports, synthetic data, and
mutable fixtures. Worktrees do not isolate shared services, credentials, or permissions.
Delegate only when the user and applicable instructions allow it.

Save recoverable checkpoints. After a failed operation, change the input or approach. This
pilot allows one targeted retry before recording the error and next decision; stronger
repository rules prevail. Inspect an uncertain write outcome before repeating it.

Run required gates and the smallest sufficient behavior proof. Existing test policy governs
new tests. A verifier receives the original request, applicable rules, base/head, diff, and
evidence paths, with no desired verdict. It checks the source and proof itself. A different
model or a fresh conversation can help independence but cannot establish it alone.

Accept the delivered revision only when required checks pass. A required unknown remains
unresolved. Edits and integration invalidate affected proof. Deliver within existing action
authority; role labels and task status cannot authorize publication, messages, deployment,
spending, permission changes, production writes, or destructive cleanup.

## Handoff across harnesses

Use paths both harnesses can read. A local path is not automatically available in a cloud
clone. Preserve this in the task record before switching sessions:

```text
Task, goal, owner:
Repository/worktree, base, current head:
Completed work and artifact paths:
Checks and evidence tied to revision:
Failed, unavailable, and unrun checks:
Decisions, uncertainty, authority, remaining operation:
Next action:
```

A saved handoff does not clear an existing conversation's context or deliver a message to
another chat. Use a fresh session at a useful task boundary, and send a handoff only with
the required authorization.

## Measure before promotion

For a cost-focused trial, use the [cost-control assessment](2026-10-24-agent-cost-controls.md)
to check the proposed mechanism before adding a tool:

- Put waiting and change detection in existing deterministic tools where possible. Record
  what event warrants a model call, the maximum acceptable delay, and how a failed check
  differs from an unchanged source. A scheduled model turn is still a paid check.
- Name what is reused: fetched content, a completed task result, a generated answer, or a
  provider's prompt prefix. These have different validity rules. Bind reuse to the relevant
  inputs, source revision, task/prompt version, access scope, and expiry or revalidation.
  Similar wording alone does not establish that an answer is reusable. Reusing a result
  does not authorize repeating its external effects.
- Count attempts across the agent, SDK, gateway, and queue together. Give one layer ownership
  of recovery and keep a total attempt/deadline limit. Backoff or a circuit breaker alone
  does not bound retries across layers. Preserve the uncertain-write check above.
- Verify which calls actually pass through a proposed budget, router, or cache. Count calls
  that bypass it separately. Test filtering or routing against the same acceptance criteria
  before claiming lower cost; keep the user's chosen model/provider unless authorized.

Proposed sample: five comparable, manually supervised software tasks, with baseline records
when available. This small sample can reveal waste; it cannot establish a broad multiplier.
Retain failed and abandoned tasks. Include review, coordination, setup, specialist calls,
retries, and human repairs in total effort.

Track accepted outcomes, human correction time, elapsed time, review escapes, and exposed
provider usage. Keep cached input, other input, output, and tool/hosting costs distinct.
Missing subscription usage remains unknown. Keep delegation only when quality holds and the
extra coordination has a justified benefit. Recheck when task mix, model, harness, or gates
change. Save a repeatable method into its existing skill owner only after evidence supports it.

Before proposing automation, exercise these failure cases. They are proposed checks, not
passed runtime evidence:

| Case | Expected response |
| --- | --- |
| Source is unavailable | Preserve accepted work; leave dependent conclusions unresolved |
| Head changes after review | Refresh affected verdicts and proof |
| Two writers claim the same work | Resolve ownership before more writes |
| A write times out | Inspect its effect before retrying |
| Evidence expires | Refresh affected claims; retain the old observation date |
| Budget is exhausted | Save progress and remaining work without lowering acceptance |

Scheduling needs a separate request with target, cadence, time zone, budget, failure
handling, and an end or review date. This proposal enables no schedule.

## Starter prompt for either harness

```text
Use the shared work protocol for <outcome>. Read AGENTS.md, relevant existing skills,
and the current task record. Establish one owner, scope, authority, acceptance checks,
source revision, and a time budget. Use the existing project workflow and required gates.

Start with one agent. I authorize bounded subagents for distinct tasks in this assignment
when the tools and repository rules permit it. Use an independent verifier for material
changes and at most one additional concurrent specialist. Do not message other existing
chats without the required authorization.

Give writers separate worktrees and mutable resources. Keep revision-bound handoffs,
inspect uncertain writes before retrying, and preserve checkpoints. Allow one targeted
retry after changing the approach, then report any unresolved blocker. Record total effort
and available usage. Report PASS, FAIL, UNAVAILABLE, and NOT RUN separately. Return the
result, evidence, unresolved work, and next action. Existing action authority is unchanged.
```

The delegation sentence applies only if the user submits it as an instruction. This saved
example does not authorize agents, external messages, or any other action by itself.
