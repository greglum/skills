# Land PR Edge Cases and Output Template

## Database gate behind committed schema

If a database gate fails solely because the local database lags behind the committed schema, report it as `failed` alongside the repository's documented database update command. Run that command only after explicit user authorization and after backing up the database first, then rerun the gate.

## Moved-base overlap check and patch-id fast path

When branch protection does not require up-to-date branches, GitHub can report `mergeStateStatus == "CLEAN"` even after new commits on `<remote>/<base>` modified a path the PR also touches.

After fetching `<remote>/<base>`:

1. Run `git diff --name-only <merge-base>..<remote>/<base>` and compare against the PR's changed paths. If any path overlaps, treat the branch as `BEHIND`.
2. Update the branch only when the PR is not mergeable, branch protection requires an up-to-date branch, or a moved base overlaps a PR-changed path, and only under the user's explicit request to ship, merge, or land.
3. Record `git diff <remote>/<base>...HEAD | git patch-id --stable`, then run `git merge <remote>/<base>`. On any conflict, run `git merge --abort` and stop for the user.
4. Push with a plain `git push` and recompute the patch-id against the same fetched ref. If the patch-id is unchanged, the latest verdict applies to the new head SHA. If it changed, re-review the new diff from step 2 and count it as a revision cycle. Rerun every required gate on the new head.

## Non-gh PR clients and post-merge verification

When using a non-`gh` PR client, preserve the exact head-SHA precondition, allowed merge method, and queue rules. After any merge command (even on non-zero exit), verify the remote PR state (`gh pr view <n> --json state,mergeCommit,mergedAt` or equivalent) to confirm `MERGED` (or queued) and check whether remote and local topic branches were removed. If remote verification fails, report the merge as unverified rather than landed. Never force-delete a local branch, remove a worktree, or touch another branch owned by another worktree; report incomplete local cleanup accurately.

## Output template

```markdown
## Land PR (<merged | paused | blocked | read-only>): PR #<n> (<head> -> <base>)
- **Review verdict:** <initial> -> <final after N revision cycles> (<independent | same-agent>)
- **Revisions applied:** <count and themes, pushed as <sha> | none>
- **Reported, not applied:** <count outside permitted surface or deferred to follow-up PR | none>
- **Gates:** <command: pass | fail | unavailable | not run, one per item>
- **Merge:** merged as <sha> | queued | paused: <condition and next action> | blocked: <condition> | read-only: not attempted
- **Branch cleanup:** remote and local deleted | incomplete: <ref and safe next action> | not attempted
```
