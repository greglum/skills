# Contribution ledger

Start with open PRs. Give each URL, head, CI, review, conflicts, labels, unresolved
requests and proposed action. Show the cap calculation and recent submission dates.

## Assess a repair

- Pin the live fork head, current upstream tip and merge base separately. Check
  local worktrees for unpublished fixes. Compare the original diff and tests with
  current callers and tests, including tests outside the original diff. Compare
  inputs and outputs before calling another PR a duplicate. An assertion about
  old behavior alone does not establish maintainer intent.
- Separate requested changes from observations. Distinguish failing CI from
  missing checks, skipped jobs and workflows awaiting maintainer approval. Record
  the blocking actor. A green run can still have unresolved review threads.
- Label source inspection, local reproduction and third-party reports separately.
  For a reported slowdown, compare the same workload and build settings on both
  revisions. Label smaller proxies and noisy comparisons as inconclusive.
- Rank actionable review requests and confirmed failures first. For each conflict,
  name the behavior to preserve and the smallest check that proves it. Wait when
  only the maintainer can act. Explain what would unblock each deferred row.
- After selection, run the regression on the current base, then alongside upstream
  regressions on the repair. Check docs, schema and runtime together. Run
  path-specific gates even if the ordinary suite passes. Compare the repaired
  diff against current upstream and the original intent. Record any changed tests.
  If the remote head is not an ancestor of the repair, flag the history rewrite
  and stop before pushing. Prefer a local integration that preserves both histories.
- Compare unexplained failures with the unchanged base using the same toolchain.
  Check the CI environment before changing code to fix a local dependency mismatch.
  If a queued check stalls, verify its state and continue independent checks.
  Count replacement evidence only for the exact checks it ran. Keep required
  gates and machine scheduling rules intact.

## Screen new work

Look for help requests, accepted issues, roadmap invitations and small failures in
current behavior. Trace a reachable example to source and an existing contract.
Search upstream issues and PRs across all authors and states by symptom, alternate
terms, affected symbol, error text and issue number. Inspect linked branches,
assignments, claims, merged fixes and reasons for closure. Check the current base.
Record queries and links, including searches with no matches. Incomplete searches
leave the candidate unverified.

Exclude duplicates, work in progress, declined proposals without new evidence,
unsolicited features and changes barred by the rules. Defer unmet prerequisites.
Rank the rest by explicit maintainer demand, reproducible impact, strength of the
before/after check and small review scope. Prefer one clear bug over a bundle.
A roadmap entry alone does not establish permission to implement a feature.

| ID | Problem and source | Invitation or contract | Duplicate evidence | Smallest fix and proof | Decision |
| --- | --- | --- | --- | --- | --- |
| A | Empty input drops the last item, path:line | Accepted issue link | Searches and related PR | Guard one path, rerun boundary case | First pick |

Replace the example with verified evidence. Include rejected rows with reasons.
Keep siblings separate unless the same fix covers them. Avoid same-day batches.
If a PR was already submitted today, defer further openings to a later review.
Do not schedule or automatically refill slots.
