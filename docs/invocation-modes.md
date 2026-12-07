# Invocation modes

The [skill catalog](catalog.md) marks each skill with one of these modes.

“Automatic” means the agent can select a skill from its description. “By name” requires
`/name` in Claude Code, `$name` in Codex, or naming the skill in Antigravity (which uses plain
skill names and has no automatic suppression key, so keep its installed set curated). Codex-only skills have names that could shadow a project's own skills; the installer skips their Claude Code and Antigravity links.
[harnesses.json](../harnesses.json) records those names. Each bundle includes the
references and tools it needs. Extra runtime tools are listed in its `compatibility` field.
