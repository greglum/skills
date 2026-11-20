# Fixes for guided-review

Mean 9.38, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 8: Add to the description: 'For PR stack ordering use plan-pr-stack; for a defect verdict run review-pr or review-pending-changes.' At SKILL.md:10, name those siblings in place of the generic defect-review workflow.
- **token_economy** 8.5: Delete SKILL.md:46-48 and keep the commands at 37-39. Keep the chapter field list in one file, with only a one-line pointer in the other. Keep the checkbox rule only in guide-format.md.
- **procedural_clarity** 9: Move SKILL.md:46-48 above the 'Complete when' line in step 1. Add a default output rule, for example: 'If no destination is named, return the guide in chat; write a file only at a path the user names.'
- **calibrated_freedom** 9: Name the read-only commands for the filter check, for example `git config --get-regexp '^filter\..*\.(clean|process)$'` and `git check-attr filter -- <paths>` under the same GIT_NO_LAZY_FETCH settings, and say what output means 'a filter applies'.
- **evaluation_readiness** 7: Add an evals file with a small fixture diff that includes a rename, a deletion, a binary file, a generated file and a filter-attributed path. Pair it with assertions: every hunk has a disposition, totals match the diff, the guide has no approval verdict or checked boxes, base and head SHAs are recorded, and the working tree is unchanged. Record one with/without comparison.
