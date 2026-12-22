# Authoring skills

Run `python3 scripts/check.py`, `python3 scripts/check_comments.py`, and `sh scripts/verify.sh` to validate all skills, links, manifests, and bundled tests.
Follow existing skill patterns in `skills/`. Keep changes scoped; never commit, push, merge, or delete live tests without explicit user authorization.

When renaming or retiring a skill, check the catalog, packs, evals, slash commands,
hooks and scheduled jobs for callers that still use its old name. Update the
[migration guide](../migrations.md). Keep archived copies outside skill discovery
folders so agents cannot load them under another name.
