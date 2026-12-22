#!/usr/bin/env python3
"""Global Git core.hooksPath resolution and static dispatcher inspection inside a home boundary."""

from __future__ import annotations

import os
import subprocess
import tempfile
from contextlib import nullcontext
from pathlib import Path
from typing import Any

from harness_fs import ContainmentError, HomeBoundary, read_external_regular_file

MAX_INCLUDE_DEPTH = 10
MAX_CONFIG_FILES = 64


def _boundary_ctx(target: Path | HomeBoundary):
    if isinstance(target, HomeBoundary):
        return nullcontext(target)
    return HomeBoundary(target)


def _strip_shell_comment(line: str) -> str:
    quote: str | None = None
    escaped = False
    for idx, ch in enumerate(line):
        if escaped:
            escaped = False
            continue
        if quote != "'" and ch == "\\":
            escaped = True
            continue
        if ch in ('"', "'"):
            if quote is None:
                quote = ch
            elif quote == ch:
                quote = None
            continue
        if ch == "#" and quote is None and (idx == 0 or line[idx - 1].isspace() or line[idx - 1] in ";&|()<>"):
            return line[:idx]
    return line


def _active_hook_lines(text: str) -> str:
    kept: list[str] = []
    for line in text.splitlines():
        cleaned = _strip_shell_comment(line).strip()
        if cleaned:
            kept.append(cleaned)
    return "\n".join(kept)


def _parse_git_config_bytes(raw: bytes, env: dict[str, str], empty_cwd: str) -> list[tuple[str, str | None]]:
    proc = subprocess.run(
        ["git", "config", "--no-includes", "--file", "-", "--null", "--list"],
        input=raw,
        env=env,
        cwd=empty_cwd,
        capture_output=True,
        timeout=5,
        check=False,
    )
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", errors="replace").strip()
        raise ContainmentError(f"git config failed (exit {proc.returncode}): {err}")
    items: list[tuple[str, str | None]] = []
    for rec in proc.stdout.split(b"\x00"):
        if not rec:
            continue
        if b"\n" in rec:
            key_b, val_b = rec.split(b"\n", 1)
            items.append((os.fsdecode(key_b).lower(), os.fsdecode(val_b)))
        else:
            items.append((os.fsdecode(rec).lower(), None))
    return items


def _eval_git_config(
    hb: HomeBoundary,
    cfg_rel: tuple[str, ...],
    depth: int,
    state: dict[str, Any],
    *,
    collect_values: bool,
) -> None:
    if depth > MAX_INCLUDE_DEPTH:
        raise ContainmentError("git config include depth exceeded")
    state["visits"] += 1
    if state["visits"] > MAX_CONFIG_FILES:
        raise ContainmentError("git config include count exceeded")
    loaded = hb.read_file_contained(cfg_rel)
    if loaded is None:
        return
    for key, val in _parse_git_config_bytes(loaded[0], state["env"], state["cwd"]):
        if key == "include.path" or (key.startswith("includeif.") and key.endswith(".path") and len(key) > len("includeif..path")):
            if val is None:
                raise ContainmentError(f"git config missing value for {key!r}")
            if val:
                if val.startswith("%(prefix)/"):
                    raise ContainmentError(f"git config include uses install prefix: {val}")
                inc_rel = hb.resolve_relative_ref(cfg_rel[:-1], val)
                _eval_git_config(
                    hb,
                    inc_rel,
                    depth + 1,
                    state,
                    collect_values=collect_values and key == "include.path",
                )
        elif key == "core.hookspath" and collect_values:
            if val is None:
                raise ContainmentError("git config missing value for 'core.hookspath'")
            state["hooks_path"] = val


def _dispatcher_gate(home: Path | HomeBoundary, directory: tuple[str, ...]) -> bool:
    """Recognize the shared Bash dispatcher's guarded call without executing hook code."""
    with _boundary_ctx(home) as hb:
        dispatcher = hb.read_file_contained((*directory, "_dispatch"))
        if not dispatcher or not dispatcher[2] & 0o111:
            return False
        active = _active_hook_lines(dispatcher[0].decode("utf-8", errors="replace"))
        guard = 'if [ "$hook" = "pre-commit" ]; then'
        call = '"$hooks_dir/check-staged-size" || exit $?'
        lines = active.splitlines()
        if (guard, call) not in zip(lines, lines[1:]):
            return False
        gate = hb.read_file_contained((*directory, "check-staged-size"))
        return bool(gate and gate[2] & 0o111 and gate[0].strip())


def _inspect_hooks(
    pre_commit_raw: bytes,
    pre_commit_mode: int,
    pre_commit_label: str,
    pre_push_info: tuple[bytes, int, str] | None,
    home: Path | HomeBoundary,
    directory: tuple[str, ...],
) -> dict[str, Any]:
    if not (pre_commit_mode & 0o111):
        return {
            "check": "global_hooks",
            "status": "fail",
            "detail": f"pre-commit missing or not executable: {pre_commit_label}",
        }
    pc_text = pre_commit_raw.decode("utf-8", errors="replace")
    pc_active = _active_hook_lines(pc_text)
    top_lines = "\n".join(pc_text.splitlines()[:10])
    if "LEFTHOOK" in top_lines and "check-staged-size" not in pc_active:
        return {
            "check": "global_hooks",
            "status": "fail",
            "detail": f"pre-commit appears overwritten by hook manager without check-staged-size: {pre_commit_label}",
        }

    push_note = "pre-push absent"
    if pre_push_info is not None:
        pp_raw, pp_mode, pp_label = pre_push_info
        if not (pp_mode & 0o111):
            return {
                "check": "global_hooks",
                "status": "fail",
                "detail": f"pre-push missing target or not executable: {pp_label}",
            }
        pp_text = pp_raw.decode("utf-8", errors="replace")
        pp_active = _active_hook_lines(pp_text)
        pp_top = "\n".join(pp_text.splitlines()[:10])
        if "LEFTHOOK" in pp_top and "hooks/" not in pp_active and "_chain" not in pp_active:
            return {
                "check": "global_hooks",
                "status": "fail",
                "detail": f"pre-push appears overwritten by hook manager without repo hook chaining: {pp_label}",
            }
        push_note = "pre-push checked"

    if pc_active == 'exec "$(dirname "$0")/_dispatch" "pre-commit" "$@"':
        try:
            valid = _dispatcher_gate(home, directory)
        except OSError as exc:
            return {"check": "global_hooks", "status": "fail", "detail": f"dispatcher error: {exc}"}
        return {
            "check": "global_hooks",
            "status": "pass" if valid else "fail",
            "detail": f"{pre_commit_label} via _dispatch ({push_note}): "
                      + ("size gate found" if valid else "missing executable dispatcher, guarded call or size gate"),
        }
    if "check-staged-size" not in pc_active:
        return {
            "check": "global_hooks",
            "status": "warn",
            "detail": f"heuristic: pre-commit lacks active check-staged-size call ({push_note}): {pre_commit_label}",
        }
    return {
        "check": "global_hooks",
        "status": "pass",
        "detail": f"heuristic: size gate marker active in {pre_commit_label} ({push_note})",
    }


def _resolve_git_hooks_dir(hb: HomeBoundary) -> tuple[str, Any]:
    try:
        with tempfile.TemporaryDirectory() as empty_cwd:
            env = {
                "HOME": empty_cwd,
                "XDG_CONFIG_HOME": empty_cwd,
                "GIT_CONFIG_GLOBAL": os.devnull,
                "GIT_CONFIG_SYSTEM": os.devnull,
                "GIT_CONFIG_NOSYSTEM": "1",
                "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            }
            state: dict[str, Any] = {"env": env, "cwd": empty_cwd, "visits": 0, "hooks_path": None}
            for cfg in ((".config", "git", "config"), (".gitconfig",)):
                _eval_git_config(hb, cfg, 0, state, collect_values=True)
    except subprocess.TimeoutExpired:
        return "fail", "git config timed out reading core.hooksPath"
    except FileNotFoundError:
        return "skip", "git unavailable"
    except OSError as exc:
        return "fail", f"git config invalid: {exc}"
    raw_val = state["hooks_path"]
    if raw_val is None:
        return "skip", "core.hooksPath is not set"
    if not raw_val:
        return "skip", "core.hooksPath is empty"
    if raw_val.startswith("%(prefix)/"):
        return "fail", f"core.hooksPath uses Git install prefix outside home: {raw_val!r}"
    if not raw_val.startswith("~") and not Path(raw_val).is_absolute():
        return "warn", (
            f"core.hooksPath is relative ({raw_val!r}); Git resolves relative hooks paths per repository"
        )
    return "ok", raw_val


def check_global_hooks(home: Path | HomeBoundary, explicit_hooks_path: str | None) -> dict[str, Any]:
    """Verify configured global git pre-commit and pre-push dispatchers and size gate."""
    if explicit_hooks_path:
        hooks_dir = Path(explicit_hooks_path).expanduser()
        if not hooks_dir.is_dir():
            return {"check": "global_hooks", "status": "fail", "detail": f"missing hooks dir: {hooks_dir}"}
        pre_commit = hooks_dir / "pre-commit"
        try:
            pc_raw, pc_mode = read_external_regular_file(pre_commit)
            if not os.access(pre_commit, os.X_OK):
                pc_mode = 0
        except FileNotFoundError:
            return {"check": "global_hooks", "status": "fail", "detail": f"pre-commit missing: {pre_commit}"}
        except OSError as exc:
            return {"check": "global_hooks", "status": "fail", "detail": f"pre-commit error: {exc}"}
        pre_push = hooks_dir / "pre-push"
        pp_info: tuple[bytes, int, str] | None = None
        try:
            os.lstat(pre_push)
            pp_present = True
        except FileNotFoundError:
            pp_present = False
        except OSError as exc:
            return {"check": "global_hooks", "status": "fail", "detail": f"pre-push error: {exc}"}
        if pp_present:
            try:
                pp_raw, pp_mode = read_external_regular_file(pre_push)
                if not os.access(pre_push, os.X_OK):
                    pp_mode = 0
                pp_info = (pp_raw, pp_mode, str(pre_push))
            except OSError as exc:
                return {"check": "global_hooks", "status": "fail", "detail": f"pre-push error: {exc}"}
        return _inspect_hooks(pc_raw, pc_mode, str(pre_commit), pp_info, hooks_dir, ())

    with _boundary_ctx(home) as hb:
        kind, payload = _resolve_git_hooks_dir(hb)
        if kind != "ok":
            return {"check": "global_hooks", "status": kind, "detail": str(payload)}
        try:
            hooks_rel = hb.rel_from_home(str(payload))
            hooks_fd = hb.open_dir_contained(hooks_rel)
        except OSError as exc:
            return {"check": "global_hooks", "status": "fail", "detail": f"hooks dir error: {exc}"}
        if hooks_fd is None:
            return {"check": "global_hooks", "status": "fail", "detail": f"missing hooks dir: {payload}"}
        os.close(hooks_fd)

        pc_rel = (*hooks_rel, "pre-commit")
        try:
            pc_loaded = hb.read_file_contained(pc_rel)
        except OSError as exc:
            return {"check": "global_hooks", "status": "fail", "detail": f"pre-commit error: {exc}"}
        if pc_loaded is None:
            return {"check": "global_hooks", "status": "fail", "detail": f"pre-commit missing: {'/'.join(pc_rel)}"}
        pc_raw, _, pc_mode, _ = pc_loaded

        pp_rel = (*hooks_rel, "pre-push")
        pp_info = None
        try:
            pp_loaded = hb.read_file_contained(pp_rel)
            if pp_loaded is not None:
                pp_info = (pp_loaded[0], pp_loaded[2], "/".join(pp_rel))
        except OSError as exc:
            return {"check": "global_hooks", "status": "fail", "detail": f"pre-push error: {exc}"}
        return _inspect_hooks(pc_raw, pc_mode, "/".join(pc_rel), pp_info, hb, hooks_rel)
