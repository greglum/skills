# 0005: Preserve Installed Copies, Deduplicate Symlinked Harness Roots, and Support Direct Single-Harness Installs

- Status: Accepted
- Date: 2026-11-20

## Context

scripts/install.py links catalog skills into Codex, Claude Code, and Antigravity skill directories that may already contain user directories, directory-level symlinks across harnesses, stale links, or a missing/invalid packs.json.

## Decision

Roll back archived directories if symlink creation fails; deduplicate resolved harness roots in stale-link scans; flush stdout before writing unknown-skill errors to stderr so stale links appear first on merged pipes; fall back to empty packs for plain installs only when packs.json is absent; and link single-harness Claude or Antigravity installs directly to the catalog without creating ~/.agents/skills.

## Consequences

Failed installs restore the archived skill copy (or keep the complete archive intact if a cross-filesystem restore copy fails), shared harness directories are counted once, piped diagnostics stay deterministically ordered, and single-harness users avoid unwanted cross-harness directories.

## Code References

- `scripts/install.py:61` (`load_packs`, called at `339`)
- `scripts/install.py:171` (`link_agents` delegating to `scripts/install_links.py:450` `link_agents_locked` and `409` `restore_archived_dir`)
- `scripts/install.py:189` (`link_mirror` direct link mode; `check_destination_roots` at `299`, called at `371`)
- `scripts/install.py:245` (`stale_links` delegating to `scripts/install_links.py:95` root dedup at `120-122`)
- `scripts/install.py:286` (`report_unknown` stdout flush before stderr at `290`)
