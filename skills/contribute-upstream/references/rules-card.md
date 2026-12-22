# Rules card

Read the current upstream contribution guide, README, roadmap, templates, governance,
automation configuration and maintainer decisions. Cite a URL or path and lines for
each finding. Separate written rules from observed preferences. Record absent rules
as “none found” with the sources checked. Resolve conflicting requirements before
affected work. A maintainer invitation never authorizes an action on the user's behalf.

| Record | Check |
| --- | --- |
| Scope | Accepted change types, invited areas, freezes, exclusions and auto-close list |
| Eligibility | Vouch or allow lists, membership, CLA, DCO and sign-off requirements |
| Issue first | Required issue, discussion, assignment, claim or maintainer acceptance |
| Limits | Per-author open cap, draft treatment, rate limits and waiting periods |
| AI | Bans on assistance or generated code, allowed tasks, model and disclosure requirements |
| Proof | Reproduction, regression check, required commands, screenshots and release notes |
| Submission | Base branch, branch naming, title format, template, linking and draft rules |

Stop where assistance is banned. Never invent eligibility, sign agreements for the
user or guess a model identity. Block affected work when permission is unclear.

## Inventory

Run from the target checkout with the installed skill's absolute path.

```sh
python3 -B -I <skill-dir>/scripts/pr_budget.py OWNER/REPO --budget 5
```

Replace 5 with the user's nonnegative limit. For a project with a lower
limit, add `--repo-cap N` for a documented
open cap, including zero. Apply rate limits and other restrictions separately.
Verify the returned viewer and upstream. Inspect open (including drafts), merged
and closed-unmerged lists. Null checks or reviews and unknown conflicts need live
inspection. A CI rollup alone cannot establish required checks passed.

The effective cap is the smallest of the user limit, any repository cap and one
when no PR has merged. Free slots are the cap minus all open PRs, floored at zero.
A closed PR consumes no slot and earns no merge credit. Do not replace a closed
first contribution in the same run. Count planned picks against available slots.
Refresh before each publication. A snapshot reserves nothing. Coordinate concurrent
publishers or stop if the remaining capacity is uncertain.

## Recover a moving count

Exit 2 means invalid input, incomplete inventory or tool failure. Report the JSON
error. If only the repository PR count changed, discard the partial pages. Run
the supplied search or its equivalent with the verified upstream and viewer:

```text
repo:OWNER/REPO is:pr author:LOGIN
```

Search all states and paginate. Match unique PR numbers to the author search’s
result count. The repository-wide total includes other authors.
Split capped results into disjoint date ranges. Check drafts, states, merge dates
and heads directly. Reconcile known PRs and refresh the helper before publication.
Search can lag. Report a provisional count separately if the inventory still
disagrees. Never infer zero or grant a slot from incomplete results. A changed
account or repository requires rebinding before any fallback.

Without the helper, reproduce the same complete paginated inventory and
calculation through a read-only connector. Never infer zero from missing evidence.
