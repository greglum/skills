---
name: harness-health
description: "Audit local user-home coding-agent harness health: global git hooks (core.hooksPath and size gates), broken skill symlinks, expanded rule byte caps, MCP server counts, and LSP binaries. Read-only. Not for repo context history (retro-agent-context), session log friction (retro-agent-friction), or repo setup edits (agent-readiness)."
compatibility: Needs Python 3.10+ and optional Git CLI to inspect global core.hooksPath. Read-only against local user config under the selected home directory; installs nothing and makes no network or model calls.
---

# Harness health

Verify that shared git hooks, skill directories, rule budgets, MCP registrations, and enabled
language servers are intact and within harness limits across coding clients.

## 1. Run the bundled read-only checker

From this skill's directory, inspect the current home setup (or a test fixture home):

```sh
python3 -B -I scripts/check_harness_health.py
python3 -B -I scripts/check_harness_health.py --json
python3 -B -I scripts/check_harness_health.py --home /path/to/home --hooks-path /path/to/hooks --path-env "$PATH" --json
```

Exit codes: `0` when zero failing checks exist (warnings still allow `0`), `1` when any check
fails, and `2` on invalid CLI arguments or missing/unreadable `--home`.

## 2. What the checker verifies

1. **Global git hooks (`global_hooks`):** Evaluates `~/.config/git/config`, `~/.gitconfig`, and
   contained `[include]` files via `git config --no-includes --file -` outside any repository
   (requiring every referenced file and hooks directory to stay inside `--home`) or inspects an
   explicitly supplied `--hooks-path` directory; warns on relative `core.hooksPath`; runs static
   non-comment heuristic checks on `pre-commit` (`check-staged-size` or third-party hook-manager
   overwrite), including the shared `_dispatch` wrapper, its pre-commit branch and executable size gate. It checks `pre-push` when present.
2. **Broken skill symlinks (`skill_symlinks`):** Scans shared and per-harness skill folders
   (`~/.agents/skills`, `~/.claude/skills`, `~/.codex/skills`, `~/.gemini/skills`,
   `~/.gemini/config/skills`) without looping, failing on dangling directory or entry symlinks.
3. **Instruction byte budgets (`rule_budgets`):** Measures canonical `AGENTS.md` and expanded
   Antigravity inline `@[label](path)` includes inside `--home` (outside fenced and inline code;
   bare `@filename` references do not inline) against the `20,000`-byte warning threshold,
   `24,000`-byte Antigravity file cap, and `32,768`-byte (`32 KiB`) Codex instruction budget.
4. **Startup MCP counts (`mcp_counts`):** Counts enabled MCP servers across Claude, Codex, and
   Antigravity config files, failing on malformed JSON/TOML or invalid entry shapes and warning
   when enabled server counts exceed `10`.
5. **Enabled LSP server binaries (`lsp_binaries`):** Maps enabled Claude LSP plugins
   (`typescript-lsp`, `pyright-lsp`, `jdtls-lsp`, `rust-analyzer-lsp`, `swift-lsp`) and fails
   when any enabled plugin's server binary is missing on `PATH` or is not an executable regular file.

## 3. Report and repair safely

Report PASS, WARN, FAIL, and SKIP rows separately with exact paths and measured byte/server
counts. When repository-level context drift or session hook errors are in scope, hand off to
`retro-agent-context` or `retro-agent-friction` if installed. Back up any global configuration
before restoring hooks, pruning broken links, trimming unused MCP servers, or installing missing
LSP binaries under explicit user authorization.
