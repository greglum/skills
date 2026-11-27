"""Harness limits, and the Codex project-doc settings a repository ships in `.codex/config.toml`.

Reads text through the Tree passed in; runs nothing.
"""

from __future__ import annotations

import re
from typing import Any

from antigravity_rules import ANTIGRAVITY_FILE_BYTES, ANTIGRAVITY_GLOBAL_TOKENS

CODEX_DEFAULT_BYTES = 32 * 1024
CLAUDE_IMPORT_HOPS = 4
CLAUDE_ON_DEMAND_CHARS = 40_000
CLAUDE_MAX_FILE_BYTES = 4 * 1024 * 1024
CLAUDE_LINE_TARGET = 200
TOML_INT = re.compile(r"\+?(0|[1-9](_?[0-9])*)|0x[0-9A-Fa-f](_?[0-9A-Fa-f])*|0o[0-7](_?[0-7])*|0b[01](_?[01])*")


def codex_config(tree: Any, limit_arg: int | None, fallback_args: list[str]) -> dict[str, Any]:
    """Top-level project_doc_max_bytes and project_doc_fallback_filenames, read without tomllib (3.10)."""
    top = re.split(r"(?m)^\s*\[", tree.text(".codex/config.toml"), maxsplit=1)[0]
    source = ".codex/config.toml at ref; applies only to a trusted project"
    limit, limit_source = limit_arg, "argument"
    if limit is None:
        match = re.search(r"(?m)^[ \t]*project_doc_max_bytes[ \t]*=([^#\n]*)", top)
        token = match.group(1).strip() if match else ""
        if TOML_INT.fullmatch(token):
            limit, limit_source = int(token.replace("_", ""), 0), source
        else:
            limit, limit_source = CODEX_DEFAULT_BYTES, "documented default"
            if match:
                limit_source += "; .codex/config.toml value is not a non-negative TOML integer"
    if limit == 0:
        by = "argument" if limit_source == "argument" else ".codex/config.toml"
        limit_source = f"disabled by {by}"
    names, names_source = list(fallback_args), "argument"
    if not names:
        match = re.search(r"(?ms)^\s*project_doc_fallback_filenames\s*=\s*\[(.*?)\]", top)
        for line in match.group(1).splitlines() if match else []:
            for token in re.findall(r"\"[^\"\n]*\"|'[^'\n]*'|#.*", line):
                if token[0] == "#":
                    break
                names.append(token[1:-1])
        names = [n for n in names if re.fullmatch(r"[\w.-]{1,64}", n)][:8]
        names_source = source if names else "none"
    return {"limit": limit, "limit_source": limit_source, "fallbacks": names, "fallback_source": names_source}


def reported_limits(cfg: dict[str, Any]) -> dict[str, Any]:
    """The `limits` block of the inventory: each applied limit, its source and what is not measured."""
    return {"codex_project_doc_max_bytes": cfg["limit"], "codex_limit_source": cfg["limit_source"],
            "codex_fallback_filenames": cfg["fallbacks"], "codex_fallback_source": cfg["fallback_source"],
            "claude_import_hops": CLAUDE_IMPORT_HOPS, "claude_on_demand_file_chars": CLAUDE_ON_DEMAND_CHARS,
            "claude_max_file_bytes": CLAUDE_MAX_FILE_BYTES, "claude_line_target": CLAUDE_LINE_TARGET,
            "claude_assumptions": "session starts at the repository root with a 200K context window; root "
                                  "CLAUDE.md files and their imports load at launch, nested ones on demand",
            "antigravity_file_bytes": ANTIGRAVITY_FILE_BYTES,
            "unmeasured": "the user's global instruction files and harness settings; Antigravity's "
                          f"{ANTIGRAVITY_GLOBAL_TOKENS:,}-token budget for global and always-on rules; "
                          "nested .codex/config.toml overrides and Gemini CLI @file imports"}
