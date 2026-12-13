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

## After approval

1. Recheck rules, duplicate searches, claims, base, head, gates and live inventory
   before pushing and again before creating. Stop on drift, incomplete evidence,
   or failed required gates. Check for automatic merge effects. For a new PR, stop
   if no slot remains or another PR was submitted today. An approved repair
   uses its existing slot.
2. Push only the approved commit to the verified fork branch with an explicit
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
   watcher. For a first-result watch, record the deadline from publication and
   stop on the first completed CI result for that head or the deadline. Exclude
   old runs. Report approval blocks, head changes or lost monitoring explicitly.
   Separate one completed job from the overall result. Never post replies as
   part of watching.
