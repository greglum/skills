# Draft and publish

Use the applicable upstream template and title convention. Preserve required
sections and leave unsupported boxes unchecked. Without a template, write:

- **Problem.** Expected and observed behavior, affected users and issue link.
- **Reproduction.** Minimal steps and the failing result on the base.
- **Change.** What fixes the cause, what stays out and any compatibility risk.
- **Verification.** Commands, before/after results and required evidence. Distinguish
  passed, failed, unavailable and unrun checks. Never imply local checks prove CI.
- **Disclosure.** Follow the rules card for assistance, tools and model details.

Avoid closing keywords unless the fix fully resolves the issue and policy allows
them. Preview the title, literal body, attachments, draft status, base and fork
refs, full SHAs and complete merge-base diff. Exclude unrelated work and private data.

## Approval

Reuse permission already given in this task. Ask only for missing decisions.
Give each proposed action a distinct ID, even within one contribution. Show
the recommended IDs, destinations, expected and proposed heads, exact public
text where relevant, checks and risks. Identify dependencies and keep blocked
items outside the approval request.

One reply can authorize several IDs. For example, A1 pushes a repair to its
existing PR branch, B1 pushes a new branch and B2 opens the reviewed PR after
B1 succeeds. “Approve A1 and B1” leaves B2 pending. A push never includes a
reply, metadata edit or thread resolution. Silence grants nothing. If the user
authorizes B2 alone, verify the branch already has the approved commit or ask
only for B1. Follow an explicit request to decide actions one at a time.

Recheck each action just before execution. If scope, head, target, public
content or material risk changes, renew approval only for affected actions.
After interruption, read back what already happened and resume at the first
unfinished authorized action. Never repeat an uncertain write blindly.

## Publishing from a fork

If the session cannot display a required approval, preserve the commit and
draft. Report the blocked step and resume in a session that supports approval.
Do not change rules or use another tool to bypass a denial.

Verify the fork's push URL separately from the upstream fetch URL. A combined
push-and-create tool can select the upstream repository even after a separate
push to a fork. Check the branch's tracking ref, branch push remote and
`remote.pushDefault`. Use an explicit fork refspec and verify the remote SHA.
For a new topic branch, `git push --set-upstream` with the verified fork and
refspec records the destination. Preserve intentional tracking on existing
branches. Use a client that can identify the fork head and upstream base.

## After approval

1. Recheck rules, duplicate searches, claims, base, head, gates and live inventory
   before pushing and again before creating. Stop on drift, incomplete evidence,
   or failed required gates. Check for automatic merge effects. For a new PR, stop
   if no slot remains or another PR was submitted today. An approved repair
   uses its existing slot.
2. For a repair, verify the PR is still open on the expected fork head and that
   the proposed commit descends from it. If already published, skip the push
   and verify the PR. A different remote head requires reassessment.
   Push only the approved commit to the verified fork branch with an explicit
   refspec. Never force a rejected push. Verify the remote SHA. For a repair,
   confirm the existing PR now points there and skip creation. On denial, report
   the tested local SHA and unchanged or unverified remote SHA. Leave review
   threads open and stop dependent actions.
3. Check for an existing PR by exact head repository, branch and upstream base.
   Return its URL if found. Otherwise use the approved GitHub client with explicit
   upstream, base, fork head, title, literal body and draft choice. With
   `create-pr`, use `--no-push` after the verified push. Never silently substitute
   a ready PR for a draft. On uncertain results, read back before any retry.
4. Verify URL, repositories, refs, head SHA, body and state. Refresh the count.
   Hand off the pinned head and base, unresolved items and stop condition to the
   watcher. For a first-result watch, use the same stop rule as `monitor-pr`:
   check immediately, then stop at the first completed job for this head or
   the deadline measured from publication. Report monitoring limits. Investigate
   failures within scope and apply the approval rules before further writes.
