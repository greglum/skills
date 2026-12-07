"""Audit replicate transcripts for opened context files and contamination leaks."""

from __future__ import annotations

import json
import posixpath
import re
import shlex
from pathlib import Path
from typing import Any

from ablation_packets import is_text, load_json, require, validate_runs

GIT_OPT = r"(?:\s+(?:--[A-Za-z0-9-]+(?:=\S+)?|-[A-Za-z](?:\S+|\s+\S+)))*"
GIT_HISTORY_PEEK_RE = re.compile(
    rf"\bgit\b{GIT_OPT}\s+(?:log|show|cat-file|rev-list|whatchanged|reflog|branch|tag|worktree|ls-tree|archive|stash)\b"
    rf"|\bgit\b{GIT_OPT}\s+diff\b[^\n]*(?:HEAD~|\.\.|origin/|@\{{)"
)
DOT_GIT_PATH_RE = re.compile(r"(?:^|[/\s\"'])\.git(?:/|$|\s|[\"'])")
def _split_shell_segments(cmd: str) -> list[str] | None:
    """Split a shell command on unquoted separators, stripping only POSIX word-start comments."""
    segments: list[str] = []
    buf: list[str] = []
    in_sq = False
    in_dq = False
    at_word_start = True
    i = 0
    n = len(cmd)
    while i < n:
        ch = cmd[i]
        if in_sq:
            buf.append(ch)
            if ch == "'":
                in_sq = False
            at_word_start = False
            i += 1
        elif in_dq:
            if ch == "\\" and i + 1 < n:
                buf.append(cmd[i : i + 2])
                i += 2
            else:
                buf.append(ch)
                if ch == '"':
                    in_dq = False
                i += 1
            at_word_start = False
        else:
            if ch == "#" and at_word_start:
                while i < n and cmd[i] != "\n":
                    i += 1
                continue
            if ch == "\\" and i + 1 < n and cmd[i + 1] == "\n":
                i += 2
                continue
            if ch == "\\" and i + 1 < n:
                buf.append(cmd[i : i + 2])
                at_word_start = False
                i += 2
            elif ch == "'":
                in_sq = True
                buf.append(ch)
                at_word_start = False
                i += 1
            elif ch == '"':
                in_dq = True
                buf.append(ch)
                at_word_start = False
                i += 1
            elif ch in ";|&\n":
                seg = "".join(buf).strip()
                if seg:
                    segments.append(seg)
                buf = []
                at_word_start = True
                i += 1
                if ch in "|&" and i < n and cmd[i] == ch:
                    i += 1
            else:
                buf.append(ch)
                at_word_start = ch in " \t\r"
                i += 1
    if in_sq or in_dq:
        return None
    seg = "".join(buf).strip()
    if seg:
        segments.append(seg)
    return segments


def _tokenize_shell(cmd: str) -> list[list[str]] | None:
    """Split a shell command into pipeline/list segments while respecting quotes."""
    raw_segments = _split_shell_segments(cmd)
    if raw_segments is None:
        return None
    segments: list[list[str]] = []
    for seg in raw_segments:
        try:
            tokens = shlex.split(seg, comments=False, posix=True)
        except ValueError:
            return None
        if tokens:
            segments.append(tokens)
    return segments


def _scrub_rg_negated_git_globs(cmd: str) -> str:
    """Remove only complete negated ripgrep glob arguments before '--', fail-closed on parse errors."""
    body = cmd[2:] if cmd.startswith("$ ") else cmd
    segments = _tokenize_shell(body)
    if segments is None:
        return cmd
    scrubbed_segments: list[str] = []
    for tokens in segments:
        if len(tokens) >= 3 and posixpath.basename(tokens[0]) in ("sh", "zsh", "bash") and tokens[1] in ("-c", "-lc"):
            scrubbed_segments.append(_scrub_rg_negated_git_globs(tokens[2]))
            continue
        cmd_idx = 0
        if tokens[0] == "env":
            cmd_idx = 1
            while cmd_idx < len(tokens) and ("=" in tokens[cmd_idx] or tokens[cmd_idx].startswith("-")):
                cmd_idx += 1
        if cmd_idx >= len(tokens) or posixpath.basename(tokens[cmd_idx]) != "rg":
            scrubbed_segments.append(" ".join(tokens))
            continue
        kept: list[str] = list(tokens[: cmd_idx + 1])
        i = cmd_idx + 1
        end_opts = False
        while i < len(tokens):
            tok = tokens[i]
            if end_opts:
                kept.append(tok)
                i += 1
                continue
            if tok == "--":
                end_opts = True
                kept.append(tok)
                i += 1
                continue
            if tok in ("-g", "--glob", "--iglob") and i + 1 < len(tokens):
                arg = tokens[i + 1]
                if arg.startswith("!"):
                    i += 2
                    continue
                kept.extend((tok, arg))
                i += 2
                continue
            if tok.startswith("-g") and len(tok) > 2 and tok[2] == "!":
                i += 1
                continue
            if (tok.startswith("--glob=") or tok.startswith("--iglob=")) and tok.split("=", 1)[1].startswith("!"):
                i += 1
                continue
            kept.append(tok)
            i += 1
        scrubbed_segments.append(" ".join(kept))
    return " ; ".join(scrubbed_segments)

PATH_KEYS = {"path", "file", "file_path", "target_file", "Path", "filename", "filepath"}
LIST_PATH_KEYS = {"paths", "files", "paths_or_globs"}
COMMAND_KEYS = {"command", "cmd", "CommandLine", "shell", "bash", "script", "raw_line"}
JSON_ARG_KEYS = {"arguments", "input", "args", "tool_input", "function_arguments"}
TOOL_RESULT_TYPES = {"tool_result", "function_call_output", "tool_output"}


def _load_transcript_events(path: Path) -> list[Any]:
    raw = path.read_text(encoding="utf-8", errors="replace").strip()
    if not raw:
        return []
    if raw.startswith(("[", "{")):
        try:
            parsed = json.loads(raw)
            return parsed if isinstance(parsed, list) else [parsed]
        except json.JSONDecodeError:
            pass
    events: list[Any] = []
    for line in raw.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        try:
            events.append(json.loads(stripped))
        except json.JSONDecodeError:
            events.append({"raw_line": stripped})
    return events


def _walk_transcript(node: Any, paths_out: list[str], commands_out: list[str]) -> None:
    if isinstance(node, dict):
        if node.get("type") in TOOL_RESULT_TYPES:
            return
        for key, val in node.items():
            if key in PATH_KEYS and isinstance(val, str):
                paths_out.append(val)
            elif key in LIST_PATH_KEYS and isinstance(val, list):
                for item in val:
                    if isinstance(item, str):
                        paths_out.append(item)
                    else:
                        _walk_transcript(item, paths_out, commands_out)
            elif key in COMMAND_KEYS:
                if isinstance(val, str):
                    commands_out.append(val)
                elif isinstance(val, list) and all(isinstance(x, str) for x in val):
                    commands_out.append(" ".join(val))
                else:
                    _walk_transcript(val, paths_out, commands_out)
            elif key in JSON_ARG_KEYS and isinstance(val, str):
                stripped = val.strip()
                if stripped.startswith(("{", "[")):
                    try:
                        _walk_transcript(json.loads(stripped), paths_out, commands_out)
                        continue
                    except json.JSONDecodeError:
                        pass
                commands_out.append(val)
            else:
                _walk_transcript(val, paths_out, commands_out)
    elif isinstance(node, list):
        for item in node:
            _walk_transcript(item, paths_out, commands_out)


def _norm_fs_path(raw: str) -> str:
    cleaned = posixpath.normpath(raw.strip().replace("\\", "/"))
    prefix = "/private"
    if cleaned.startswith(prefix + "/"):
        tail = cleaned[len(prefix) :]
        if tail.startswith(("/tmp/", "/var/")):
            return tail
    return cleaned


def _expand_root_variants(path_str: str) -> set[str]:
    variants = {_norm_fs_path(path_str).rstrip("/")}
    try:
        variants.add(_norm_fs_path(str(Path(path_str).resolve())).rstrip("/"))
    except OSError:
        pass
    return {v for v in variants if v and v != "/"}


def _match_path_longest(candidate: str, sorted_targets: list[str], own_roots: set[str]) -> str | None:
    norm = _norm_fs_path(candidate)
    for root in own_roots:
        if norm.startswith(root + "/"):
            norm = norm[len(root) + 1 :]
            break
    if norm in sorted_targets:
        return norm
    for target in sorted_targets:
        if norm == target or norm.endswith("/" + target):
            return target
    return None


def _cmd_mentions_path(cmd: str, rel_path: str) -> bool:
    return re.search(rf"(?<![A-Za-z0-9_./-]){re.escape(rel_path)}(?![A-Za-z0-9_./-])", cmd) is not None


def audit_transcripts(inventory_path: Path, runs_path: Path) -> dict[str, Any]:
    """Audit replicate transcripts for opened context files and contamination leaks."""
    inventory = load_json(inventory_path)
    require(isinstance(inventory, dict) and isinstance(inventory.get("files"), list), "invalid inventory JSON")
    runs = validate_runs(load_json(runs_path))

    inv_meta = {item["path"]: item for item in inventory["files"] if isinstance(item, dict) and is_text(item.get("path"))}
    inv_sorted = sorted(inv_meta.keys(), key=len, reverse=True)

    all_worktree_roots: set[str] = set()
    for wt in inventory.get("worktrees", []):
        if isinstance(wt, dict) and is_text(wt.get("worktree")):
            all_worktree_roots.update(_expand_root_variants(wt["worktree"]))
    for row in runs:
        if is_text(row.get("worktree_path")):
            all_worktree_roots.update(_expand_root_variants(row["worktree_path"]))

    opened_clean: set[str] = set()
    opened_by_condition: dict[str, set[str]] = {}
    run_audits: list[dict[str, Any]] = []
    contaminated_run_ids: list[str] = []

    for row in runs:
        run_id, cond = row["run_id"], row["condition"]
        excluded_sorted = sorted({posixpath.normpath(p) for p in (row.get("excluded_paths") or [])}, key=len, reverse=True)
        own_roots = _expand_root_variants(row["worktree_path"]) if is_text(row.get("worktree_path")) else set()
        other_roots = sorted(all_worktree_roots - own_roots, key=len, reverse=True)
        contaminations: list[dict[str, str]] = []
        opened: set[str] = set()

        t_raw = row.get("transcript_path")
        if not is_text(t_raw) or not Path(t_raw).is_file():
            contaminations.append({"kind": "missing_transcript", "detail": str(t_raw or "unset")})
        else:
            seen_paths: list[str] = []
            seen_cmds: list[str] = []
            _walk_transcript(_load_transcript_events(Path(t_raw)), seen_paths, seen_cmds)

            for raw_p in seen_paths:
                norm_p = _norm_fs_path(raw_p)
                if DOT_GIT_PATH_RE.search(norm_p):
                    contaminations.append({"kind": "git_history_peek", "detail": norm_p[:120]})
                if matched := _match_path_longest(raw_p, inv_sorted, own_roots):
                    opened.add(matched)
                if matched_ex := _match_path_longest(raw_p, excluded_sorted, own_roots):
                    contaminations.append({"kind": "excluded_file_opened", "detail": matched_ex})
                for wt_root in other_roots:
                    if norm_p == wt_root or norm_p.startswith(wt_root + "/"):
                        contaminations.append({"kind": "sibling_worktree_read", "detail": wt_root})

            for cmd in seen_cmds:
                scrubbed_cmd = _scrub_rg_negated_git_globs(cmd)
                if GIT_HISTORY_PEEK_RE.search(cmd) or DOT_GIT_PATH_RE.search(scrubbed_cmd):
                    contaminations.append({"kind": "git_history_peek", "detail": cmd[:120]})
                for inv in inv_sorted:
                    if _cmd_mentions_path(cmd, inv):
                        opened.add(inv)
                for ex_path in excluded_sorted:
                    if _cmd_mentions_path(cmd, ex_path):
                        contaminations.append({"kind": "excluded_file_opened", "detail": ex_path})
                norm_cmd = re.sub(r"/private(/(?:tmp|var)/)", r"\1", cmd)
                for wt_root in other_roots:
                    if wt_root in norm_cmd:
                        contaminations.append({"kind": "sibling_worktree_read", "detail": wt_root})

        dedup_contam = list({(c["kind"], c["detail"]): c for c in contaminations}.values())
        is_clean = not dedup_contam
        if is_clean:
            opened_clean.update(opened)
        else:
            contaminated_run_ids.append(run_id)
        opened_by_condition.setdefault(cond, set()).update(opened)
        run_audits.append(
            {
                "run_id": run_id,
                "condition": cond,
                "task_id": row["task_id"],
                "replicate": row["replicate"],
                "opened_files": sorted(opened),
                "contaminations": dedup_contam,
                "clean": is_clean,
            }
        )

    never_opened = [
        {
            "path": path,
            "category": inv_meta[path].get("category", "unknown"),
            "bytes": inv_meta[path].get("bytes", 0),
            "system_prompt_candidate": bool(inv_meta[path].get("system_prompt_candidate", False)),
        }
        for path in sorted(set(inv_meta.keys()) - opened_clean)
    ]

    return {
        "schema_version": 1,
        "total_runs": len(runs),
        "clean_run_count": len(runs) - len(contaminated_run_ids),
        "contaminated_run_count": len(contaminated_run_ids),
        "contaminated_run_ids": sorted(contaminated_run_ids),
        "opened_files_by_condition": {k: sorted(v) for k, v in sorted(opened_by_condition.items())},
        "never_opened_files": never_opened,
        "run_audits": run_audits,
    }
