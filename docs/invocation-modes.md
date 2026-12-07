# Invocation modes

[Docs hub](README.md) · [Catalog](catalog.md) · [Workflows](workflows.md) · [greglum.com/learn/skills](https://greglum.com/learn/skills)

The [skill catalog](catalog.md) marks each skill with one of two modes:

- **Automatic:** the agent can select the skill from its `description`.
- **By name:** requires explicit invocation: `/name` in Claude Code (`/<pack>:<name>` for `/plugin` installs), `$name` in Codex, or in Antigravity `/name` or naming the skill in your prompt.

Antigravity has no automatic-suppression key, so keep its installed set curated. Codex-only skills can shadow a project's own skills; the installer skips their Claude Code and Antigravity links ([harnesses.json](../harnesses.json) lists them). Each bundle includes the references and scripts it needs; extra runtime tools appear in its `compatibility` field.
