#!/usr/bin/env python3
"""Read-only checker for multi-harness git hooks, skill links, rule bytes, MCP counts, and LSP bins."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import stat
import sys
from contextlib import nullcontext
from pathlib import Path
from typing import Any

if sys.version_info < (3, 10):
    sys.exit(f"Python 3.10 or later is required; this python3 is {sys.version.split()[0]}.")

sys.path.insert(0, str(Path(__file__).resolve().parent))
import toml_lite  # noqa: E402
from git_hook_health import check_global_hooks  # noqa: E402
from harness_fs import (  # noqa: E402
    ContainmentError,
    HomeBoundary,
    is_exec_regular_file_path,
)

try:
    import tomllib as _tomllib
except ModuleNotFoundError:
    _tomllib = None

MD_INCLUDE_RE = re.compile(r"@\[[^\]\n]*\]\(([^)\s]*)\)")
FRONTMATTER_RE = re.compile(r"\A\ufeff?---[ \t]*\r?\n(?:.*?\n)??---[ \t]*(?:\r?\n|\Z)", re.DOTALL)
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")

LSP_PLUGIN_BINS = {
    "typescript-lsp": "typescript-language-server",
    "pyright-lsp": "pyright-langserver",
    "jdtls-lsp": "jdtls",
    "rust-analyzer-lsp": "rust-analyzer",
    "swift-lsp": "sourcekit-lsp",
}

ANTIGRAVITY_BYTE_CAP = 24_000
CODEX_BYTE_CAP = 32_768
RULE_WARN_BYTES = 20_000
MCP_WARN_THRESHOLD = 10
INCLUDE_HOPS = 4
INCLUDE_BUDGET_CHARS = 1_000_000

SKILL_DIR_PARTS = (
    (".agents", "skills"),
    (".claude", "skills"),
    (".codex", "skills"),
    (".gemini", "skills"),
    (".gemini", "config", "skills"),
)


def parse_toml_fallback(text: str) -> dict[str, Any]:
    """Validate and parse TOML on Python 3.10 via the stdlib fallback parser."""
    return toml_lite.loads(text)


def load_toml_text(text: str) -> dict[str, Any]:
    """Load TOML text using tomllib on 3.11+ or stdlib fallback on 3.10."""
    if _tomllib is not None:
        return _tomllib.loads(text)
    return parse_toml_fallback(text)


def _sub_inline_outside_backticks(line: str, replacer) -> str:
    if "`" not in line:
        return MD_INCLUDE_RE.sub(replacer, line)
    out: list[str] = []
    pos = 0
    while pos < len(line):
        tick_pos = line.find("`", pos)
        if tick_pos == -1:
            out.append(MD_INCLUDE_RE.sub(replacer, line[pos:]))
            break
        out.append(MD_INCLUDE_RE.sub(replacer, line[pos:tick_pos]))
        run_end = tick_pos + 1
        while run_end < len(line) and line[run_end] == "`":
            run_end += 1
        ticks = line[tick_pos:run_end]
        close = run_end
        found_close = -1
        while close < len(line):
            idx = line.find(ticks, close)
            if idx == -1:
                break
            after = idx + len(ticks)
            if (idx == 0 or line[idx - 1] != "`") and (after == len(line) or line[after] != "`"):
                found_close = after
                break
            close = idx + 1
        if found_close != -1:
            out.append(line[tick_pos:found_close])
            pos = found_close
        else:
            out.append(ticks)
            pos = run_end
    return "".join(out)


def _fence_step(line: str, fence: str | None) -> tuple[str | None, bool]:
    match = FENCE_RE.match(line)
    if not match:
        return fence, False
    mark, rest = match.group(1), line[match.end() :]
    if fence is None:
        return (None, False) if mark[0] == "`" and "`" in rest else (mark, True)
    if mark[0] == fence[0] and len(mark) >= len(fence) and not rest.strip():
        return None, True
    return fence, False


def _sub_includes_outside_code(text: str, replacer) -> str:
    fence: str | None = None
    out: list[str] = []
    for line in text.splitlines(keepends=True):
        nxt_fence, toggled = _fence_step(line.rstrip("\r\n"), fence)
        in_fence = fence is not None or nxt_fence is not None or toggled
        fence = nxt_fence
        out.append(line if in_fence else _sub_inline_outside_backticks(line, replacer))
    return "".join(out)


def _boundary_ctx(target: Path | HomeBoundary):
    if isinstance(target, HomeBoundary):
        return nullcontext(target)
    return HomeBoundary(target)


def _render_rule_text(
    hb: HomeBoundary,
    rel_parts: tuple[str, ...],
    stack: frozenset[tuple[int, int]],
    hops: int,
    budget: list[int],
) -> str | None:
    loaded = hb.read_file_contained(rel_parts)
    if loaded is None:
        return None
    raw, inode, _, _ = loaded
    if inode in stack:
        return None
    text = raw.decode("utf-8", errors="replace")
    budget[0] -= len(text)
    if hops:
        text = FRONTMATTER_RE.sub("", text, count=1)

    def include(match: re.Match[str]) -> str:
        raw_target = re.split(r"[#?]", match.group(1), maxsplit=1)[0].rstrip(".,;:").strip()
        if not raw_target or raw_target.startswith(("http://", "https://", "mailto:")):
            return match.group(0)
        if hops >= INCLUDE_HOPS or budget[0] <= 0:
            return match.group(0)
        inc_rel = hb.resolve_relative_ref(rel_parts[:-1], raw_target)
        inc_loaded = hb.read_file_contained(inc_rel)
        if inc_loaded is None:
            return match.group(0)
        inc_raw, inc_inode, _, _ = inc_loaded
        if inc_inode in stack or len(inc_raw) > budget[0]:
            return match.group(0)
        rendered = _render_rule_text(hb, inc_rel, stack | {inode}, hops + 1, budget)
        return match.group(0) if rendered is None else rendered

    return _sub_includes_outside_code(text, include)


def check_skill_symlinks(home: Path | HomeBoundary) -> dict[str, Any]:
    """Detect broken symlinks inside shared and harness skill folders."""
    broken: list[str] = []
    errors: list[str] = []
    scanned = 0
    with _boundary_ctx(home) as hb:
        for parts in SKILL_DIR_PARTS:
            label = "/".join(parts)
            try:
                dir_fd = hb.open_dir_contained(parts)
            except OSError as exc:
                errors.append(f"{label}: {exc}")
                continue
            if dir_fd is None:
                continue
            try:
                entries = sorted(os.listdir(dir_fd))
                for name in entries:
                    scanned += 1
                    try:
                        lst = os.stat(name, dir_fd=dir_fd, follow_symlinks=False)
                        if stat.S_ISLNK(lst.st_mode):
                            try:
                                os.stat(name, dir_fd=dir_fd, follow_symlinks=True)
                            except OSError:
                                broken.append(f"{label}/{name}")
                    except OSError as exc:
                        errors.append(f"{label}/{name}: {exc}")
            except OSError as exc:
                errors.append(f"{label}: {exc}")
            finally:
                os.close(dir_fd)

    if errors or broken:
        details = errors + ([f"{len(broken)} broken symlink(s): {', '.join(broken[:5])}"] if broken else [])
        res: dict[str, Any] = {"check": "skill_symlinks", "status": "fail", "detail": "; ".join(details)}
        if broken:
            res["broken"] = broken
        return res
    return {"check": "skill_symlinks", "status": "pass", "detail": f"{scanned} skill entries verified"}


def check_rule_budgets(home: Path | HomeBoundary) -> dict[str, Any]:
    """Measure canonical AGENTS.md and inline Markdown includes against harness byte caps."""
    with _boundary_ctx(home) as hb:
        try:
            codex_st = hb.lstat_entry((".codex", "AGENTS.md"))
        except OSError as exc:
            return {"check": "rule_budgets", "status": "fail", "detail": f".codex/AGENTS.md error: {exc}"}

        symlink_warn = codex_st is not None and not stat.S_ISLNK(codex_st.st_mode)
        if symlink_warn and not stat.S_ISREG(codex_st.st_mode):
            return {"check": "rule_budgets", "status": "fail", "detail": ".codex/AGENTS.md is not a regular file"}
        if not symlink_warn and codex_st is not None and stat.S_ISLNK(codex_st.st_mode):
            try:
                if hb.read_file_contained((".codex", "AGENTS.md")) is None:
                    return {"check": "rule_budgets", "status": "fail", "detail": ".codex/AGENTS.md is dangling"}
            except OSError as exc:
                return {"check": "rule_budgets", "status": "fail", "detail": f".codex/AGENTS.md link error: {exc}"}

        try:
            rendered = _render_rule_text(
                hb, (".agents", "AGENTS.md"), frozenset(), 0, [INCLUDE_BUDGET_CHARS]
            )
        except OSError as exc:
            return {"check": "rule_budgets", "status": "fail", "detail": f".agents/AGENTS.md error: {exc}"}
        if rendered is None:
            return {"check": "rule_budgets", "status": "skip", "detail": "no ~/.agents/AGENTS.md found"}
        expanded_bytes = len(rendered.encode("utf-8"))

    if expanded_bytes > CODEX_BYTE_CAP or expanded_bytes > ANTIGRAVITY_BYTE_CAP:
        status = "fail"
    elif symlink_warn or expanded_bytes >= RULE_WARN_BYTES:
        status = "warn"
    else:
        status = "pass"

    note = f"expanded_bytes={expanded_bytes} (agy_cap={ANTIGRAVITY_BYTE_CAP}, codex_cap={CODEX_BYTE_CAP})"
    if symlink_warn:
        note += "; .codex/AGENTS.md is not a symlink"
    return {"check": "rule_budgets", "status": status, "detail": note, "bytes": expanded_bytes}


def _count_json_servers(raw: bytes, label: str) -> int:
    data = json.loads(raw.decode("utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{label}: top-level JSON must be an object")
    servers = data.get("mcpServers", {})
    if not isinstance(servers, dict):
        raise ValueError(f"{label}: mcpServers must be an object")
    count = 0
    for name, entry in servers.items():
        if not isinstance(entry, dict):
            raise ValueError(f"{label}: server {name!r} must be an object")
        if "disabled" in entry and not isinstance(entry["disabled"], bool):
            raise ValueError(f"{label}: server {name!r} disabled must be boolean")
        if not entry.get("disabled", False):
            count += 1
    return count


def _count_codex_servers(raw: bytes) -> int:
    data = load_toml_text(raw.decode("utf-8"))
    if not isinstance(data, dict):
        raise ValueError("top-level TOML must be a table")
    servers = data.get("mcp_servers", {})
    if not isinstance(servers, dict):
        raise ValueError("mcp_servers must be a table")
    count = 0
    for name, entry in servers.items():
        if not isinstance(entry, dict):
            raise ValueError(f"server {name!r} must be a table")
        enabled = entry.get("enabled", True)
        if not isinstance(enabled, bool):
            raise ValueError(f"server {name!r} enabled must be boolean")
        if enabled:
            count += 1
    return count


def check_mcp_counts(home: Path | HomeBoundary) -> dict[str, Any]:
    """Count enabled MCP servers per harness config and flag malformed files or bloat."""
    counts: dict[str, int] = {}
    errors: list[str] = []
    specs = (
        ("claude", (".claude.json",), "claude.json", "json"),
        ("codex", (".codex", "config.toml"), "codex/config.toml", "toml"),
        ("antigravity", (".gemini", "config", "mcp_config.json"), "gemini/mcp_config.json", "json"),
    )
    with _boundary_ctx(home) as hb:
        for client, parts, label, kind in specs:
            try:
                loaded = hb.read_file_contained(parts)
                if loaded is None:
                    continue
                raw = loaded[0]
                counts[client] = _count_codex_servers(raw) if kind == "toml" else _count_json_servers(raw, label)
            except (OSError, ValueError, TypeError, RecursionError) as exc:
                errors.append(f"{label}: {exc}")

    if errors:
        return {"check": "mcp_counts", "status": "fail", "detail": "; ".join(errors), "counts": counts}
    if not counts:
        return {"check": "mcp_counts", "status": "skip", "detail": "no harness MCP configs found", "counts": {}}
    high = {k: v for k, v in counts.items() if v > MCP_WARN_THRESHOLD}
    status = "warn" if high else "pass"
    return {"check": "mcp_counts", "status": status, "detail": f"enabled counts={counts}", "counts": counts}


def check_lsp_binaries(home: Path | HomeBoundary, path_env: str | None) -> dict[str, Any]:
    """Verify executable regular binaries for enabled Claude LSP plugins on PATH."""
    with _boundary_ctx(home) as hb:
        try:
            loaded = hb.read_file_contained((".claude", "settings.json"))
        except (OSError, ContainmentError) as exc:
            return {"check": "lsp_binaries", "status": "fail", "detail": f"settings.json error: {exc}"}
    if loaded is None:
        return {"check": "lsp_binaries", "status": "skip", "detail": "no .claude/settings.json"}

    try:
        data = json.loads(loaded[0].decode("utf-8"))
        if not isinstance(data, dict):
            raise ValueError("top-level JSON must be an object")
        enabled = data.get("enabledPlugins", {})
        if not isinstance(enabled, dict):
            raise ValueError("enabledPlugins must be an object")
        for key, flag in enabled.items():
            if not isinstance(flag, bool):
                raise ValueError(f"enabledPlugins[{key!r}] must be boolean")
    except (ValueError, TypeError, RecursionError) as exc:
        return {"check": "lsp_binaries", "status": "fail", "detail": f"settings.json invalid: {exc}"}

    missing: list[str] = []
    checked = 0
    effective_path = os.environ.get("PATH", "") if path_env is None else path_env
    for plugin_key, flag in sorted(enabled.items()):
        if not flag:
            continue
        prefix = str(plugin_key).split("@", 1)[0]
        binary = LSP_PLUGIN_BINS.get(prefix)
        if not binary:
            continue
        checked += 1
        found = shutil.which(binary, path=effective_path)
        if found is None or not is_exec_regular_file_path(Path(found)):
            missing.append(f"{prefix}->{binary}")

    if checked == 0:
        return {"check": "lsp_binaries", "status": "skip", "detail": "no mapped LSP plugins enabled"}
    if missing:
        return {
            "check": "lsp_binaries",
            "status": "fail",
            "detail": f"missing LSP server(s): {', '.join(missing)}",
            "missing": missing,
        }
    return {"check": "lsp_binaries", "status": "pass", "detail": f"{checked} enabled LSP binary(ies) found"}


def run_checks(
    home: Path | HomeBoundary,
    *,
    hooks_path: str | None = None,
    path_env: str | None = None,
) -> list[dict[str, Any]]:
    """Run all five portable read-only harness health checks."""
    with _boundary_ctx(home) as hb:
        return [
            check_global_hooks(hb, hooks_path),
            check_skill_symlinks(hb),
            check_rule_budgets(hb),
            check_mcp_counts(hb),
            check_lsp_binaries(hb, path_env),
        ]


def main(argv: list[str] | None = None) -> int:
    """Parse arguments, execute read-only checks, and emit text or JSON status."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", default=None, help="Target user home directory (defaults to ~)")
    parser.add_argument("--hooks-path", default=None, help="Override global git hooks directory")
    parser.add_argument("--path-env", default=None, help="Override PATH used for LSP binary lookup")
    parser.add_argument("--json", action="store_true", help="Emit structured JSON output")
    args = parser.parse_args(argv)

    home = Path(args.home).expanduser() if args.home else Path.home()
    try:
        hb = HomeBoundary(home).open()
    except OSError as exc:
        sys.stderr.write(f"error: unreadable or missing home directory {home}: {exc}\n")
        return 2

    try:
        results = run_checks(hb, hooks_path=args.hooks_path, path_env=args.path_env)
    finally:
        hb.close()
    ok = all(item["status"] != "fail" for item in results)
    if args.json:
        print(json.dumps({"ok": ok, "home": str(home), "checks": results}, indent=2))
    else:
        for item in results:
            detail = str(item["detail"]).encode("utf-8", "surrogateescape").decode("utf-8", "backslashreplace")
            print(f"{item['status'].upper()}: {item['check']} - {detail}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
