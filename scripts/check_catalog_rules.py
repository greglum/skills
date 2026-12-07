"""Executable catalog rules converted from authoring prose.

Loaded by scripts/check.py via its verified O_NOFOLLOW helper loader.
"""

from __future__ import annotations

import json
import os
import re
import stat
from pathlib import Path

BUNDLE_FILE_LIMIT = 200
EM_DASH = "\u2014"
SCRIPT_SUFFIXES = {".py", ".mjs", ".js", ".sh"}
CATALOG_ROW_RE = re.compile(r"^\[`?([^`\]]+)`?\]\(\.\./skills/([^/)]+)/SKILL\.md\)$")
WORKFLOW_LINK_RE = re.compile(r"\(\.\./skills/([a-z0-9-]+)/SKILL\.md(?:#[^)]*)?\)")
DELIMITER_CELL_RE = re.compile(r"^:?-{3,}:?$")


def _split_md_cells(stripped: str) -> list[str]:
    """Split a Markdown table row on unescaped pipe separators."""
    inner = stripped[1:] if stripped.startswith("|") else stripped
    if inner.endswith("|") and not inner.endswith("\\|"):
        inner = inner[:-1]
    cells: list[str] = []
    buf: list[str] = []
    escaped = False
    for ch in inner:
        if escaped:
            buf.append(ch)
            escaped = False
        elif ch == "\\":
            buf.append(ch)
            escaped = True
        elif ch == "|":
            cells.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    cells.append("".join(buf).strip())
    return cells


def _is_delimiter_row(cells: list[str]) -> bool:
    """Return True when every cell is a valid Markdown table delimiter (e.g. --- or :---)."""
    return bool(cells) and all(DELIMITER_CELL_RE.match(c) for c in cells)


def _is_script_test(path: Path) -> bool:
    """Match the exact test-file naming convention enforced by scripts/verify.sh."""
    return (path.name.startswith("test_") and path.suffix == ".py") or (
        path.name.startswith("test") and path.suffix == ".mjs"
    )


def _default_transition(line: str, fence: tuple[str, int] | None, html_block: bool):
    """Fallback Markdown fence/comment tracker when caller omits markdown_transition."""
    s = line.strip()
    if html_block:
        return fence, "-->" not in s, True
    if fence is not None:
        ch, width = fence
        if s.startswith(ch * width) and set(s) == {ch}:
            return None, False, True
        return fence, False, True
    if s.startswith("<!--"):
        return None, "-->" not in s, True
    for ch in ("`", "~"):
        if s.startswith(ch * 3):
            width = len(s) - len(s.lstrip(ch))
            return (ch, width), False, True
    return None, False, False


def check_bundle_file_limit(skill: Path) -> list[str]:
    """Enforce the 200-file single-bundle upload cap."""
    count = sum(
        1
        for f in skill.rglob("*")
        if f.is_file() and not f.is_symlink() and "__pycache__" not in f.relative_to(skill).parts and f.name != ".DS_Store"
    )
    if count > BUNDLE_FILE_LIMIT:
        return [f"{skill}: {count} files in bundle; limit is {BUNDLE_FILE_LIMIT}"]
    return []


def check_skill_script_tests(skill: Path) -> list[str]:
    """Require at least one top-level verify.sh-discoverable test whenever scripts/ ships code."""
    scripts_dir = skill / "scripts"
    if not scripts_dir.is_dir() or scripts_dir.is_symlink():
        return []
    code_files: list[Path] = []
    top_level_tests: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(scripts_dir, followlinks=False):
        dirnames[:] = [d for d in dirnames if d != "__pycache__" and not (Path(dirpath) / d).is_symlink()]
        cur = Path(dirpath)
        for fname in filenames:
            fpath = cur / fname
            if fpath.is_symlink() or not fpath.is_file():
                continue
            if _is_script_test(fpath):
                if cur == scripts_dir:
                    top_level_tests.append(fpath)
            elif fpath.suffix.lower() in SCRIPT_SUFFIXES:
                code_files.append(fpath)
    if not code_files or top_level_tests:
        return []
    names = ", ".join(sorted(str(f.relative_to(scripts_dir)) for f in code_files)[:3])
    return [
        f"{scripts_dir}: ships script(s) ({names}) without a top-level test_*.py or test*.mjs file; "
        f"add a planted-defect test"
    ]


def check_disallowed_portability_fields(fm: dict[str, str], md: Path) -> list[str]:
    """Reject non-portable Claude-only trigger fields in catalog skills."""
    if "when_to_use" in fm:
        return [
            f"{md}: 'when_to_use' is ignored by Codex and Antigravity; "
            f"keep trigger text in 'description'"
        ]
    return []


def _container_kinds(state) -> tuple[str, ...]:
    """Return container kind signatures from markdown_transition state."""
    return tuple(c[0] for c in getattr(state, "containers", ()))


def _line_is_html_block(prev_state, new_state, stripped: str) -> bool:
    """Return True when the current line belongs to an HTML block without leaking past container exits."""
    if isinstance(new_state, bool):
        return new_state or (isinstance(prev_state, bool) and prev_state and "-->" in stripped) or stripped.startswith("<!--")
    if getattr(new_state, "html", None) is not None:
        return True
    prev_html = getattr(prev_state, "html", None)
    if prev_html is not None:
        prev_depth = getattr(prev_state, "html_depth", 0)
        prev_prefix = _container_kinds(prev_state)[:prev_depth]
        new_prefix = _container_kinds(new_state)[:prev_depth]
        if len(new_prefix) == prev_depth and new_prefix == prev_prefix and prev_html != "blank":
            return True
    return stripped.startswith("<!--")


def check_catalog_modes(
    root: Path,
    explicit_skills: set[str],
    codex_only: set[str],
    markdown_transition=_default_transition,
) -> list[str]:
    """Verify each docs/catalog.md row's Runs column matches SKILL.md and harnesses.json."""
    path = root / "docs/catalog.md"
    if not path.is_file() or path.is_symlink():
        return []
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return []
    errors: list[str] = []
    fence, html_block = None, False
    state = "idle"
    runs_idx = -1
    header_cols = 0
    for line_no, line in enumerate(text.splitlines(), 1):
        prev_html = html_block
        fence, html_block, inside_block = markdown_transition(line, fence, html_block)
        stripped = line.strip()
        if inside_block or _line_is_html_block(prev_html, html_block, stripped):
            if state == "body":
                break
            state = "idle"
            runs_idx = -1
            continue
        if stripped.startswith("|") and len(line) - len(line.lstrip(" ")) <= 3:
            cells = _split_md_cells(stripped)
            if state == "idle":
                if cells and cells[0].lower() == "skill":
                    runs_cols = [i for i, c in enumerate(cells) if c.lower() == "runs"]
                    if len(runs_cols) != 1:
                        errors.append(
                            f"{path}:{line_no}: catalog table must define exactly one 'Runs' column"
                        )
                        runs_idx = -1
                    else:
                        runs_idx = runs_cols[0]
                    header_cols = len(cells)
                    state = "header"
            elif state == "header":
                if len(cells) == header_cols and _is_delimiter_row(cells):
                    state = "body"
                else:
                    state = "idle"
                    runs_idx = -1
            elif state == "body" and runs_idx >= 0 and cells:
                match = CATALOG_ROW_RE.match(cells[0])
                if not match or match[1] != match[2]:
                    continue
                name = match[1]
                runs_col = cells[runs_idx] if len(cells) > runs_idx else ""
                is_explicit = name in explicit_skills
                is_codex = name in codex_only
                if is_explicit and is_codex:
                    expected = "By name, Codex only"
                elif is_explicit:
                    expected = "By name"
                elif is_codex:
                    expected = "Automatic, Codex only"
                else:
                    expected = "Automatic"
                if runs_col != expected:
                    errors.append(
                        f"{path}:{line_no}: '{name}' lists Runs '{runs_col}', expected '{expected}'"
                    )
        elif state == "body":
            break
        elif state == "header":
            state = "idle"
            runs_idx = -1
    return errors


def check_workflows_placement(
    root: Path,
    catalog: set[str],
    explicit_skills: set[str],
    markdown_transition=_default_transition,
) -> list[str]:
    """Ensure explicit-only skills sit in a visible Explicit request table, not Outcome/Start here."""
    path = root / "docs/workflows.md"
    if not path.is_file() or path.is_symlink():
        return []
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return []
    fence, html_block = None, False
    pending_table: str | None = None
    pending_cols = 0
    active_table: str | None = None
    saw_explicit_table = False
    main_start: dict[str, int] = {}
    explicit_listed: dict[str, int] = {}
    for line_no, line in enumerate(text.splitlines(), 1):
        prev_html = html_block
        fence, html_block, inside_block = markdown_transition(line, fence, html_block)
        stripped = line.strip()
        if inside_block or _line_is_html_block(prev_html, html_block, stripped):
            pending_table = active_table = None
            continue
        if not stripped.startswith("|") or len(line) - len(line.lstrip(" ")) > 3:
            pending_table = active_table = None
            continue
        cells = _split_md_cells(stripped)
        if pending_table is not None:
            if len(cells) == pending_cols and _is_delimiter_row(cells):
                active_table = pending_table
                if active_table == "explicit":
                    saw_explicit_table = True
            else:
                active_table = None
            pending_table = None
            continue
        lowered = [c.lower() for c in cells]
        if len(lowered) >= 2 and lowered[0] == "outcome" and lowered[1] == "start here":
            pending_table = "main"
            pending_cols = len(cells)
            active_table = None
            continue
        if len(lowered) >= 2 and lowered[0] == "explicit request" and lowered[1] == "skill":
            pending_table = "explicit"
            pending_cols = len(cells)
            active_table = None
            continue
        if active_table is None or len(cells) < 2:
            continue
        for name in WORKFLOW_LINK_RE.findall(cells[1]):
            if active_table == "main":
                main_start.setdefault(name, line_no)
            elif active_table == "explicit":
                explicit_listed.setdefault(name, line_no)
    errors: list[str] = []
    for name in sorted(explicit_skills):
        if name in main_start:
            errors.append(
                f"{path}:{main_start[name]}: explicit skill '{name}' belongs in the "
                f"'Explicit request' table, not 'Outcome | Start here'"
            )
    if explicit_skills and not saw_explicit_table:
        errors.append(f"{path}: missing visible 'Explicit request | Skill' table for explicit skills")
    elif saw_explicit_table:
        for name in sorted(explicit_skills - set(explicit_listed)):
            errors.append(
                f"{path}: explicit skill '{name}' is missing from the 'Explicit request' table"
            )
        for name in sorted((set(explicit_listed) & catalog) - explicit_skills):
            errors.append(
                f"{path}:{explicit_listed[name]}: automatic skill '{name}' should not be in "
                f"the 'Explicit request' table"
            )
    return errors


def _read_json_object_safe(path: Path) -> dict:
    """Read a regular UTF-8 JSON object without following symlinks, blocking on FIFOs, or allowing duplicate keys."""
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    fd = os.open(path, flags)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError(f"{path}: must be a regular file")
        with os.fdopen(fd, "rb") as handle:
            fd = -1
            raw = handle.read().decode("utf-8")
    finally:
        if fd >= 0:
            os.close(fd)

    def unique_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
        obj: dict[str, object] = {}
        for key, val in pairs:
            if key in obj:
                raise ValueError(f"{path}: duplicate JSON key '{key}'")
            obj[key] = val
        return obj

    data = json.loads(raw, object_pairs_hook=unique_pairs)
    if not isinstance(data, dict):
        raise ValueError(f"{path}: top-level JSON must be an object")
    return data


def check_claude_marketplace(
    root: Path,
    catalog: set[str],
    codex_only: set[str],
    load_json_object_unique=_read_json_object_safe,
) -> list[str]:
    """Verify .claude-plugin/marketplace.json exists and matches packs.json minus codex_only skills."""
    plugin_dir = root / ".claude-plugin"
    if plugin_dir.is_symlink():
        return [f"{plugin_dir}: marketplace directory must not be a symbolic link"]
    path = plugin_dir / "marketplace.json"
    if not os.path.lexists(path):
        return [f"{path}: missing Claude Code marketplace manifest"]
    if path.is_symlink():
        return [f"{path}: marketplace manifest must not be a symbolic link"]
    reader = load_json_object_unique or _read_json_object_safe
    try:
        data = reader(path)
    except ValueError as error:
        return [str(error)]
    except (OSError, UnicodeDecodeError) as error:
        return [f"{path}: invalid JSON: {error}"]
    if not isinstance(data, dict):
        return [f"{path}: top-level JSON must be an object"]
    errors: list[str] = []
    if not isinstance(data.get("name"), str) or not data["name"].strip():
        errors.append(f"{path}: missing non-empty 'name'")
    owner = data.get("owner")
    if not isinstance(owner, dict) or not isinstance(owner.get("name"), str) or not owner["name"].strip():
        errors.append(f"{path}: missing non-empty 'owner.name'")
    plugins = data.get("plugins")
    if not isinstance(plugins, list) or not plugins:
        return errors + [f"{path}: 'plugins' must be a non-empty list"]
    packs_path = root / "packs.json"
    expected_packs: dict[str, set[str]] | None = None
    if os.path.lexists(packs_path) and not packs_path.is_symlink():
        try:
            packs_doc = reader(packs_path)
            if isinstance(packs_doc, dict) and isinstance(packs_doc.get("packs"), dict):
                expected_packs = {}
                for pname, slist in packs_doc["packs"].items():
                    if isinstance(pname, str) and isinstance(slist, list):
                        expected_packs[pname] = {s for s in slist if isinstance(s, str) and s not in codex_only}
        except (OSError, UnicodeDecodeError, ValueError):
            expected_packs = None
    seen_plugins: set[str] = set()
    for idx, plugin in enumerate(plugins, 1):
        if not isinstance(plugin, dict):
            errors.append(f"{path}: plugins[{idx}] must be an object")
            continue
        pname = plugin.get("name")
        if not isinstance(pname, str) or not pname.strip():
            errors.append(f"{path}: plugins[{idx}] missing non-empty 'name'")
            continue
        if pname in seen_plugins:
            errors.append(f"{path}: duplicate plugin '{pname}'")
            continue
        seen_plugins.add(pname)
        if plugin.get("source") != "./" or plugin.get("strict") is not False:
            errors.append(f"{path}: plugin '{pname}' must set source='./' and strict=false")
        if not isinstance(plugin.get("description"), str) or not plugin["description"].strip():
            errors.append(f"{path}: plugin '{pname}' missing non-empty 'description'")
        raw_skills = plugin.get("skills")
        if not isinstance(raw_skills, list) or not raw_skills:
            errors.append(f"{path}: plugin '{pname}' must list non-empty 'skills'")
            continue
        plugin_skills: set[str] = set()
        for item in raw_skills:
            if not isinstance(item, str) or not item.startswith("./skills/") or "/" in item[len("./skills/") :]:
                errors.append(f"{path}: plugin '{pname}' invalid skill path '{item}'")
                continue
            sname = item[len("./skills/") :]
            if sname in plugin_skills:
                errors.append(f"{path}: plugin '{pname}' duplicates skill '{sname}'")
            elif sname not in catalog:
                errors.append(f"{path}: plugin '{pname}' references unknown skill '{sname}'")
            elif sname in codex_only:
                errors.append(f"{path}: plugin '{pname}' must not include Codex-only skill '{sname}'")
            plugin_skills.add(sname)
        if expected_packs is not None:
            if pname not in expected_packs:
                errors.append(f"{path}: unexpected plugin '{pname}' not defined in packs.json")
            elif plugin_skills != expected_packs[pname]:
                missing = sorted(expected_packs[pname] - plugin_skills)
                extra = sorted(plugin_skills - expected_packs[pname])
                errors.append(f"{path}: plugin '{pname}' drifted from packs.json (missing={missing}, extra={extra})")
    if expected_packs is not None:
        for pname in sorted(set(expected_packs) - seen_plugins):
            errors.append(f"{path}: missing plugin for pack '{pname}'")
    return errors


def check_reader_doc_prose(paths: list[Path], markdown_lines, markdown_transition) -> list[str]:
    """Enforce the same plain-punctuation (no em dash outside fenced code) rule used by check.py."""
    errors: list[str] = []
    for path in paths:
        try:
            body = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        fence, html_block = None, False
        for line_no, line in enumerate(markdown_lines(body), 1):
            fence, html_block, inside = markdown_transition(line, fence, html_block)
            if not inside and EM_DASH in line:
                errors.append(f"{path}:{line_no}: em dash in prose; use plain punctuation")
    return errors
