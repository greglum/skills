# 0021: Document External Agent Harness Context Limits, Precedence Rules, and Mirror/Ancestor Index Semantics

- Status: Accepted
- Date: 2026-11-20

## Context

retro-agent-context/scripts/context_inventory.py, with its limits and Codex settings reader in context_config.py, models Codex and Claude Code instruction loading, skill mirrors, and code-index lookup rules based on vendor documentation observed on 2026-11-18.

## Decision

Encode the documented limits and rules: CODEX_DEFAULT_BYTES = 32 KiB (learn.chatgpt.com/docs/agent-configuration/agents-md, observed 2026-11-18, URL re-verified 2026-11-25), CLAUDE_IMPORT_HOPS = 4, CLAUDE_ON_DEMAND_CHARS = 40,000 (200K context cut), CLAUDE_MAX_FILE_BYTES = 4 MiB (hard per-file cap), and CLAUDE_LINE_TARGET = 200 advisory (code.claude.com/docs/en/memory); take the first non-empty candidate per directory for Codex; treat project_doc_max_bytes = 0 in .codex/config.toml as disabling Codex project docs (status disabled, no percentage); choose Claude-versus-AGENTS mode for Claude chains once, at the repository root: when the root has any of CLAUDE.md, .claude/CLAUDE.md or CLAUDE.local.md, read only those three names in every directory; otherwise read AGENTS.md and .claude/AGENTS.md at the root, and in each nested directory read its CLAUDE variants, falling back to its AGENTS variants only when it has no CLAUDE variant (so a nested CLAUDE.md does not hide the root AGENTS.md, and nested AGENTS.md files still count as on-demand context), and report each chain as claude-md, agents-md or mixed; detect cross-root skill mirrors by stripped body text (allowing differing frontmatter); and report ancestor code indexes only when the current checkout lacks its own. Bound what the inventory reads: MAX_BLOB_BYTES = 1 MiB per blob, MAX_TOTAL_BLOB_BYTES = 16 MiB across regular files, and a separate MAX_TOTAL_LINK_BYTES = 1 MiB across symlink targets, which load only when a lookup follows them. These three caps are this tool's own limits, not vendor limits.

## Consequences

Context audits match real harness behavior and preserve vendor-doc provenance and observation dates so future maintainers know when to re-verify limits.

## Code References

- `skills/retro-agent-context/scripts/context_config.py:13` (`CODEX_DEFAULT_BYTES`)
- `skills/retro-agent-context/scripts/context_config.py:14` (`CLAUDE_IMPORT_HOPS`)
- `skills/retro-agent-context/scripts/context_config.py:15` (`CLAUDE_ON_DEMAND_CHARS`)
- `skills/retro-agent-context/scripts/context_config.py:16` (`CLAUDE_MAX_FILE_BYTES`)
- `skills/retro-agent-context/scripts/context_config.py:17` (`CLAUDE_LINE_TARGET`)
- `skills/retro-agent-context/scripts/context_inventory.py:185` (`codex_chains`)
- `skills/retro-agent-context/scripts/context_inventory.py:241` (`claude_chains`, root mode at `244`, AGENTS.md fallback at `250-251`)
- `skills/retro-agent-context/scripts/context_inventory.py:319` (`skills`, mirror detection)
- `skills/retro-agent-context/scripts/context_commands.py:307` (`index_state`)
- `skills/retro-agent-context/scripts/context_config.py:21` (`codex_config`)
- `skills/retro-agent-context/scripts/context_inventory.py:41` (`MAX_BLOB_BYTES`)
- `skills/retro-agent-context/scripts/context_inventory.py:42` (`MAX_TOTAL_BLOB_BYTES`)
- `skills/retro-agent-context/scripts/context_inventory.py:43` (`MAX_TOTAL_LINK_BYTES`)
