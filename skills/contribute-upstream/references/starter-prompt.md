# Reusable contribution prompt

Paste this in Codex. In Claude Code, start with `/contribute-upstream` and omit
the Codex-only sentence. Replace the focus line or leave it as written.

```text
Run $contribute-upstream on this repository.
Focus on small, well-supported fixes. Tend my existing PRs first.
Cap my open PRs, including drafts, at three or the stricter applicable limit.
In Codex, use review-pending-changes before committing and create-pr for approved new PRs.

Start read-only. Verify the signed-in account, upstream, fork and current base.
If the repository PR count moves, search this repo by my verified author across
all states. Never assume zero. Block publication while counts are uncertain.

Lead with what you need from me. Rank repairs and eligible new work by ID.
Separate confirmed failures, source-only findings and maintainer blockers.
Show overlap, evidence, the smallest useful check and why each deferred item waits.
At capacity, focus on repairs. Stop at the ledger and wait for my picks.

Build only selected rows locally. Preserve existing branches, credit and tests.
Show the exact changes, head, checks, destination and proposed text.
Ask separately before each push, PR, issue, claim or reply. Wait for each answer.
Never merge, close or enable auto-merge.

Watch each published or updated PR until its first CI result on the approved
head or 30 minutes, whichever comes first. Report any monitoring limits.
```
