"""List the instruction and control files present at the analyzed ref."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from git_evidence import git

INSTRUCTION_NAMES = {
    name.casefold()
    for name in (
        "AGENTS.md", "AGENTS.override.md", "CLAUDE.md", "CLAUDE.local.md", "GEMINI.md", "REVIEW.md",
        "copilot-instructions.md",
    )
}
RULE_FILE = re.compile(
    r"(^|/)(\.(claude|agents|agent)/rules/.+\.md|\.github/instructions/[^/]+\.instructions\.md|\.cursor/rules/.+\.mdc)$",
    re.IGNORECASE,
)
SKILL_ROOT = re.compile(r"(^|/)\.(agents|agent|claude|gemini|github)/skills(?=/)", re.IGNORECASE)
INDEX_DIRS = (".codegraph", ".serena")


CASE_SENSITIVE_CONTROLS = (
    r"(^|/)(check|verify|ci)[^/]*\.(sh|py|mjs|js|ts)$",
    r"(^|/)(check|local_check|validate)_[^/]*\.(sh|py|mjs|js|ts)$",
    r"(^|/)scripts/(check|verify|ci)[^/]*$",
)
CONTROL_PATTERNS = tuple(
    re.compile(pattern, re.IGNORECASE)
    for pattern in (
        r"(^|/)(Makefile|justfile|package\.json|pyproject\.toml|Package\.swift|pom\.xml)$",
        r"(^|/)(build\.gradle(\.kts)?|Cargo\.toml|go\.mod|lefthook\.ya?ml)$",
        r"(^|/)\.pre-commit-config\.yaml$",
        r"^\.github/workflows/.+\.ya?ml$",
        r"^\.gitlab-ci\.yml$",
        r"(^|/)(\.?eslint|\.oxlintrc|biome|ruff|\.swiftlint|knip|\.golangci|checkstyle)[^/]*$",
        r"(^|/)[^/]*baseline[^/]*\.json$",
        r"(^|/)\.mcp\.json$",
        r"(^|/)\.claude/settings\.json$",
        r"(^|/)\.claude/agents/.+\.md$",
        r"(^|/)\.codex/config\.toml$",
        r"(^|/)\.agents?/(hooks|mcp_config|rules)\.json$",
        r"(^|/)\.(cursor|vscode)/mcp\.json$",
        r"(^|/)\.gemini/settings\.json$",
        r"(^|/)\.vscode/tasks\.json$",
    )
) + tuple(re.compile(pattern) for pattern in CASE_SENSITIVE_CONTROLS)


def repo_controls(repo: Path, ref: str) -> dict[str, Any]:
    """List instruction and control files as they exist at the analyzed ref."""
    entries: list[tuple[str, str]] = []
    for item in git(repo, "ls-tree", "-r", "-z", "--long", ref).split("\0"):
        if "\t" not in item:
            continue
        meta, path = item.split("\t", 1)
        entries.append((path, meta.split()[-1]))
    instructions = [
        {"path": path, "bytes": int(size) if size.isdigit() else None}
        for path, size in entries
        if Path(path).name.casefold() in INSTRUCTION_NAMES or RULE_FILE.search(path)
    ]
    controls = [path for path, _ in entries if any(p.search(path) for p in CONTROL_PATTERNS)]
    roots = {path[: match.end()] for path, _ in entries if (match := SKILL_ROOT.search(path))}
    return {
        "instruction_files": instructions[:40],
        "instruction_files_clipped": len(instructions) > 40,
        "control_files": controls[:120],
        "control_files_clipped": len(controls) > 120,
        "skill_roots": sorted(roots),
        "checkout_has_code_index": any((repo / name).exists() for name in INDEX_DIRS),
    }
