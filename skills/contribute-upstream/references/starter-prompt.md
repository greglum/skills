# Reusable contribution prompt

Paste this as written. To choose the work yourself, add “Stop at the ranked
ledger and wait for my picks.” To narrow the search, add an area, label or issue.

```text
Run $contribute-upstream (/contribute-upstream in Claude Code) on this repository.

Focus: Use your judgment. Cap my open PRs at 5 per repository including drafts (use --repo-cap 3 for a project with a three-PR limit), subject to stricter limits.
In Codex, use review-pending-changes before committing and create-pr for approved new PRs.
Use subagents for independent work when useful. Keep integration, verification and approvals with the lead agent.

I delegate local selection. Handle actionable repairs first, then choose at most one small, well-supported new fix if eligible. Skip uncertain proposals. Show your ranked picks and proceed through local commits, checks and drafts without waiting for routine decisions.

Group ready remote actions into one numbered request. Recommend the exact IDs I should approve. I can approve several in one reply. Carry out only explicitly authorized actions, in dependency order, without asking again for unchanged approvals.

Watch each new or updated PR until its first completed CI job on the published head or 30 minutes after publication, whichever comes first.

Lead with what you need from me and your recommendation. Include PR status, remaining budget, verified results, risks, links and commit SHAs.
Label evidence as source reading, local repro, third-party report or confirmed runtime. Mark checks PASS / FAIL / BLOCKED / NOT RUN.
```
