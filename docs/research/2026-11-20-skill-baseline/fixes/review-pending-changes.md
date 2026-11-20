# Fixes for review-pending-changes

Mean 9.28, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 8: Add to the description: 'Not for committed work (review-recent-commits), PRs (review-pr), commit/push (acp), or standards-file reviews (global-code-review).' In the body, route the AI-authoring checklist case to audit-ai-code. guided-review and review-pr already have description-level tie-breakers, so nothing was deducted for them.
- **procedural_clarity** 9: Use `git -c core.fsmonitor=false --no-optional-locks status --porcelain=v2 --untracked-files=all` in step 2, and reference it from step 1 as the scope-binding command.
- **calibrated_freedom** 9: Name the exact read-only commands, for example `git config --get-regexp '^filter\..*\.(clean|process)$'` and `git check-attr filter -- <paths>` (with the partial-clone env vars), plus the submodule equivalent via `git -C <sub>`.
- **completion_verification** 9: In step 1, also record `git -c core.fsmonitor=false ls-files -s` (and file hashes or mtimes for changed paths). In step 5, compare against that baseline.
- **evaluation_readiness** 7: Add an evals/ folder with 3 to 5 cases, each a small fixture repo plus assertions: credential finding first, filter driver detected and not executed, nested untracked files covered, `ls-files -s` unchanged, and the correct verdict. Add should and should-not prompts against acp, review-recent-commits and global-code-review.
- **writing_clarity** 9: Replace line 19 with 'Report security, data-loss and credential findings immediately; order the rest as below.' Split step 2 into short bullets: what to compare, the exact commands, and the special file types.
