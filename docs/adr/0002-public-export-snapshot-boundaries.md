# 0002: Enforce Public Export Snapshot Boundaries via Isolated Bare Clones and Preflight Checks

- Status: Accepted
- Date: 2026-11-20

## Context

The private source repository exports snapshots to the public greglum/agent-toolkit checkout. The public repo carries hosted GitHub Actions workflows absent from the private source, while local checkout attributes or target symlinks could otherwise leak internal docs or overwrite unmanaged files.

## Decision

Keep PUBLIC_ONLY files (such as .github/workflows/check.yml) intact when syncing snapshots, build snapshots from a temporary bare shared clone with scrubbed GIT_* env and core.attributesFile=/dev/null, reject case- or Unicode-equivalent path collisions via check_case_collisions, and preflight-check every target ancestor via open_dir_nofollow for symlinks and unmanaged/ignored collisions before performing any write or deletion.

## Consequences

Local checkout attributes cannot alter exported trees, public-only CI workflows survive syncs, and invalid or symlinked targets abort cleanly before any public file is modified or removed.

## Code References

- `docs/maintainers/sync_public.py:27` (`PUBLIC_ONLY`)
- `docs/maintainers/sync_public.py:94` (`check_case_collisions`, called at `367` and `395`)
- `docs/maintainers/sync_public.py:112` (`open_dir_nofollow`)
- `docs/maintainers/sync_public.py:336` (`snapshot`)
- `docs/maintainers/sync_public.py:371` (`sync`)
