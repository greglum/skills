# Authoring skills

Run `python3 scripts/check.py`, `python3 scripts/check_comments.py`, and `sh scripts/verify.sh` to validate all skills, links, manifests, and bundled tests.
Follow existing skill patterns in `skills/`. Keep changes scoped; never commit, push, merge, or delete live tests without explicit user authorization.

Before adding a skill, check whether an existing one answers the same request. If two automatic
skills compete for one request, merge them rather than adding another "Not for" exclusion: keep
one description, give each job a mode with an "edits code" column, and load one reference per
mode. Put rules the modes share in one file. Keep skills apart when their jobs, authority, or
final artifacts differ; an explicit-only skill must not fold into an automatic one unless its
gate is no longer needed. Compare routing on a fixed query set before and after the merge.

When renaming or retiring a skill, check the catalog, packs, evals, slash commands,
hooks and scheduled jobs for callers that still use its old name. Update the
[migration guide](../migrations.md). Keep archived copies outside skill discovery
folders so agents cannot load them under another name.
