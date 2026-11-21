# Private development and public snapshots

The private skills repository owns development, research and its working history.
`greglum/agent-toolkit` receives one reviewed snapshot commit per release batch.
This workflow is run on request. It does not schedule releases or grant future publication.
Keep the existing public history; never merge or push private Git refs into the public repo.

## Review the private batch

1. Fetch current private main. Inventory every worktree's HEAD, dirty files, untracked files
   and unpublished commits. Include existing draft PRs. Preserve the original worktrees.
2. Freeze the base and use a separate integration branch. Compare patch content with current
   main because squash merges defeat ancestry-only checks. Retain newer integrated guidance;
   carry unique work with its source and rights notes. Record each draft's disposition.
3. Review and revise the resulting diff. Keep incomplete prototypes in private draft branches.
   Run `sh scripts/verify.sh`, relevant tool/browser trials, `git diff --check`, workflow syntax
   checks and a Gitleaks content scan. Keep full logs outside the public export.
4. Push the private branch, create a PR, inspect exact-head checks and merge through the
   repository's gates. Stop dependent publication on a failed prerequisite. Hosted checks that
   cannot run are unavailable, never passing. Recheck main after merging and freeze its SHA.

## Prepare one public commit

Fetch the public checkout and start a new release branch from its latest `origin/main`.
Inspect public commits since the previous sync first. Bring intentional public fixes into
the private owner before proceeding; a snapshot otherwise replaces them.
The destination must have origin `greglum/agent-toolkit` and be clean.

Run from the private checkout, using the frozen private main commit and public clone path:

```sh
python3 docs/maintainers/test_sync_public.py  # Includes verify.sh on the exported form of HEAD.
python3 docs/maintainers/sync_public.py "$source_commit" "$public_checkout"
python3 docs/maintainers/sync_public.py "$source_commit" "$public_checkout" --apply
```

The public tree excludes maintainer docs and private delivery tooling (`.gitattributes`); the
public `.github/workflows/check.yml` is public-only and is never removed (`PUBLIC_ONLY`).
Preview is the default. The helper archives through a temporary bare Git context, using only
the committed `.gitattributes`. Checkout-local, global and system attribute overrides cannot
change that export. The temporary clone borrows source objects only until extraction ends;
it never changes or removes the source store.
It copies file bytes and executable modes, removes only obsolete tracked public files, and
refuses dirty targets, unexpected remotes, symlinks, ignored-file collisions and internal
research/maintainer content. It never commits or pushes. Retain the printed receipt privately.
Source edits and untracked drafts are excluded until committed and reviewed.

Inspect every public changed path and deletion, bundled provenance and licenses. Check for
private repository links, personal paths, credentials, session URLs and internal records.
Run `sh scripts/verify.sh`, `git diff --check`, `actionlint` and
`gitleaks dir . --redact --no-banner` in the public checkout. Run relevant runtime checks
against these exact files, or verify that they are byte-identical to the checked private files.

Before committing, set the public clone's local author name and GitHub noreply email.
Inspect `git var GIT_AUTHOR_IDENT` and `git var GIT_COMMITTER_IDENT`; machine defaults may
contain a personal address. After committing, inspect `git log -1 --format=fuller` before
pushing. Keep personal addresses, session URLs and assistant trailers out of public metadata.

Commit the complete snapshot once, with a short public description of the useful changes.
Push that public branch and create one PR. Review its diff and checks, then squash merge with
the reviewed head guard. Do not force push, mirror, reset main or copy private commit messages.
No content difference means no public commit and no release PR.

## Verify and record

Fetch both main branches. Verify the public merge revision, hosted check results and one
public commit added for the batch. Preview the same private snapshot against a clean checkout
of that public main: both `changed` and `removed` must be empty. Verify source executable modes
and absence of exported internal directories. Keep the private source SHA, public merge SHA,
PR links, check statuses and any deferred work in the private batch record. Add a verified
row to the private [release ledger](releases.md) so each public head can be traced to its source.

Close superseded private draft PRs only after their changes are integrated and checked.
Leave original dirty worktrees, stashes and recovery branches intact unless cleanup is requested.
Installed skill links and website catalogs are separate consumers; update them only within
their authorized scope and gates. When updating GregLum.com (`/learn/skills`), sync from
`greglum/agent-toolkit` via `scripts/learn/sync-skills.mjs` into
`apps/portfolio/src/content/skills.json` in a separate authorized website worktree and UX
check; keep private research, release records and agent reports out of site assets and
metadata, and link only the `https://greglum.com/` homepage from public catalog docs.
