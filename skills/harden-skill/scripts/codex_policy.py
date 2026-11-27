#!/usr/bin/env python3
"""Validate Codex agents/openai.yaml sidecar structure and invocation policy."""

from __future__ import annotations

import re
from pathlib import Path

from skill_frontmatter import BLOCK_SCALAR_RE, Field, Finding, _is_yaml_non_string, add, strip_inline_comment, unquote_scalar

POLICY_KEY_RE = re.compile(r"^([A-Za-z0-9_]+):(?:[ \t]+(.*)|[ \t]*)$")
BARE_BOOL_RE = re.compile(r"^(true|false)(?:[ \t]+#.*)?[ \t]*$")
TOP_LEVEL_KEYS = {"interface", "policy", "dependencies"}
INTERFACE_FIELDS = {"display_name", "short_description", "icon_small", "icon_large", "brand_color", "default_prompt"}
DEPENDENCY_FIELDS = {"tools"}
TOOL_FIELDS = {"type", "value", "description", "transport", "command", "url", "oauth"}
PRODUCTS = {"chatgpt", "codex", "atlas", "CHATGPT", "CODEX", "ATLAS"}
OAUTH_PORT_KEYS = {"callbackPort", "callback_port"}


def _err(findings: list[Finding], path: Path, line: int, message: str, code: str = "codex-policy-syntax") -> bool:
    add(findings, "error", code, message, path, line)
    return True


def _line_indent(line: str) -> int | None:
    leading = line[: len(line) - len(line.lstrip())]
    return None if "\t" in leading else len(leading)


def _skip_block_scalar(lines: list[str], index: int, base_indent: int) -> int:
    index += 1
    while index < len(lines):
        indent = _line_indent(lines[index]) if lines[index].strip() else base_indent + 1
        if indent is None or indent <= base_indent:
            break
        index += 1
    return index


def _validate_string_entry(
    key: str, rest: str, lines: list[str], index: int, indent: int, path: Path, findings: list[Finding], label: str
) -> tuple[bool, int]:
    if BLOCK_SCALAR_RE.fullmatch(strip_inline_comment(rest.strip())):
        return True, _skip_block_scalar(lines, index, indent)
    val, val_style = unquote_scalar(rest)
    if _is_yaml_non_string(val, val_style) or (val_style == "plain" and (": " in val or ":\t" in val or val.endswith(":"))):
        return not _err(findings, path, index + 1, f"{label}.{key} must be a string"), index + 1
    nxt = lines[index + 1] if index + 1 < len(lines) else ""
    nxt_indent = _line_indent(nxt) if nxt.strip() else None
    if nxt_indent is not None and nxt_indent > indent:
        return not _err(findings, path, index + 2, f"unexpected nested content under {label}.{key}"), index + 1
    return True, index + 1


def _validate_products(rest: str, lines: list[str], index: int, indent: int, path: Path, findings: list[Finding]) -> tuple[bool, int]:
    """Validate policy.products as a flow or block sequence; return the next line."""
    line_no, text = index, strip_inline_comment(rest.strip())
    shape = "policy.products must be a non-empty sequence of product names"
    items: list[tuple[int, str]] = []
    if text[:1] == "[" and text[-1:] == "]":
        parts = text[1:-1].split(",") if text[1:-1].strip() else []
        items = [(line_no, part) for part in parts[: -1 if len(parts) > 1 and not parts[-1].strip() else None]]
    elif text:
        return not _err(findings, path, line_no, shape), index
    item_indent: int | None = None
    while not text and index < len(lines):
        raw = lines[index]
        body, sub = raw.lstrip(" "), _line_indent(raw)
        if raw.strip() and not body.startswith("#"):
            if sub is not None and (sub < indent or (sub == indent and not body.startswith("-"))):
                break
            item_indent = sub if item_indent is None else item_indent
            if sub is None or sub != item_indent or not (body == "-" or body.startswith("- ")):
                return not _err(findings, path, index + 1, shape), index + 1
            items.append((index + 1, strip_inline_comment(body[1:].strip())))
        index += 1
    ok = bool(items) or not _err(findings, path, line_no, shape)
    for item_line, item in items:
        val, style = unquote_scalar(item)
        if style == "invalid-quoted" or val not in PRODUCTS:
            ok = not _err(findings, path, item_line, f"unsupported policy.products entry {val!r}; use chatgpt, codex, or atlas")
    return ok, index


def _validate_oauth(rest: str, lines: list[str], index: int, indent: int, path: Path, findings: list[Finding]) -> tuple[bool, int]:
    """Validate a dependencies.tools[].oauth mapping holding one callback port; return the next line."""
    line_no, label = index + 1, "dependencies.tools.oauth"
    ok = not strip_inline_comment(rest.strip()) or not _err(findings, path, line_no, f"{label} must be a block mapping")
    seen = False
    index += 1
    while index < len(lines):
        raw, sub = lines[index], _line_indent(lines[index])
        index += 1
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if sub is not None and sub <= indent:
            index -= 1
            break
        match = POLICY_KEY_RE.match(raw.lstrip(" "))
        port = strip_inline_comment((match.group(2) or "").strip()) if match else ""
        if not match or match.group(1) not in OAUTH_PORT_KEYS or sub is None:
            ok = not _err(findings, path, index, f"{label} supports only callbackPort or callback_port")
            continue
        if seen:
            ok = not _err(findings, path, index, f"duplicate {label} callback port", "codex-policy-duplicate")
        elif not re.fullmatch(r"[1-9]\d{0,4}", port) or int(port) > 65535:
            ok = not _err(findings, path, index, f"{label} callback port must be an integer from 1 to 65535")
        seen = True
    if ok and not seen:
        ok = not _err(findings, path, line_no, f"{label} must be a non-empty mapping")
    return ok, index


def _validate_tool_field(key: str, rest: str, lines: list[str], index: int, indent: int, path: Path, findings: list[Finding]) -> tuple[bool, int]:
    if key == "oauth":
        return _validate_oauth(rest, lines, index, indent, path, findings)
    return _validate_string_entry(key, rest, lines, index, indent, path, findings, "dependencies.tools")


def _collect_section(lines: list[str], start: int) -> tuple[list[tuple[int, str]], int]:
    items: list[tuple[int, str]] = []
    index = start
    while index < len(lines):
        line = lines[index]
        if not line.strip() or line.lstrip().startswith("#"):
            index += 1
            continue
        if not line[0].isspace():
            break
        items.append((index + 1, line))
        index += 1
    return items, index


def _validate_interface(
    lines: list[str], start: int, path: Path, findings: list[Finding]
) -> tuple[bool, int]:
    section_items, next_index = _collect_section(lines, start)
    bad = False
    if not section_items:
        _err(findings, path, start, "interface must be a non-empty mapping")
        return False, next_index
    seen: set[str] = set()
    section_indent: int | None = None
    index = start
    while index < next_index:
        line = lines[index]
        line_no = index + 1
        index += 1
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent = _line_indent(line)
        if indent is None:
            bad = _err(findings, path, line_no, "tabs are not valid indentation under interface")
            continue
        if section_indent is None:
            section_indent = indent
        if indent != section_indent:
            bad = _err(findings, path, line_no, "inconsistent indentation under interface")
            continue
        stripped = line.lstrip(" ")
        if stripped == "-" or stripped.startswith("- "):
            bad = _err(findings, path, line_no, "interface must be a mapping, not a sequence")
            continue
        match = POLICY_KEY_RE.match(stripped)
        if not match:
            bad = _err(findings, path, line_no, "malformed entry under interface")
            continue
        key, rest = match.group(1), match.group(2) or ""
        if key in seen:
            bad = _err(findings, path, line_no, f"duplicate interface.{key} key", "codex-policy-duplicate")
        seen.add(key)
        if key not in INTERFACE_FIELDS:
            bad = _err(findings, path, line_no, f"unsupported interface field {key!r}")
            continue
        ok, index = _validate_string_entry(key, rest, lines, line_no - 1, indent, path, findings, "interface")
        bad = bad or not ok
    return not bad, next_index


def _validate_policy(
    lines: list[str], start: int, path: Path, findings: list[Finding]
) -> tuple[bool, str | None, int]:
    _, next_index = _collect_section(lines, start)
    bad = False
    value: str | None = None
    policy_indent: int | None = None
    seen: set[str] = set()
    prev_key: str | None = None
    index = start

    while index < next_index:
        line = lines[index]
        line_no = index + 1
        index += 1
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent = _line_indent(line)
        if indent is None:
            bad = _err(findings, path, line_no, "tabs are not valid indentation under policy")
            continue
        if policy_indent is None:
            policy_indent = indent
        if indent < policy_indent:
            bad = _err(findings, path, line_no, "inconsistent indentation under policy")
            continue
        if indent > policy_indent:
            if prev_key in {"allow_implicit_invocation", "products"}:
                bad = _err(findings, path, line_no, f"unexpected nested content under {prev_key}")
            continue
        stripped = line.lstrip(" ")
        if stripped == "-" or stripped.startswith("- "):
            bad = _err(findings, path, line_no, "policy must be a mapping, not a sequence")
            continue
        match = POLICY_KEY_RE.match(stripped)
        if not match:
            bad = _err(findings, path, line_no, "malformed entry under policy")
            continue
        key, rest = match.group(1), match.group(2) or ""
        prev_key = key
        if key in seen:
            bad = _err(findings, path, line_no, f"duplicate policy.{key} key", "codex-policy-duplicate")
            continue
        seen.add(key)
        if key == "products":
            ok, index = _validate_products(rest, lines, index, indent, path, findings)
            bad = bad or not ok
            continue
        if key != "allow_implicit_invocation":
            bad = _err(findings, path, line_no, f"unsupported policy field {key!r}")
            continue
        bool_match = BARE_BOOL_RE.fullmatch(rest)
        if not bool_match:
            bad = _err(findings, path, line_no, "policy.allow_implicit_invocation must be a bare true or false", "codex-policy-boolean")
        else:
            value = bool_match.group(1)

    if not seen:
        bad = _err(findings, path, start, "policy must be a non-empty mapping")
    return not bad, value, next_index


def _validate_dependencies(
    lines: list[str], start: int, path: Path, findings: list[Finding]
) -> tuple[bool, int]:
    section_items, next_index = _collect_section(lines, start)
    if not section_items:
        _err(findings, path, start, "dependencies must be a non-empty mapping")
        return False, next_index
    bad = False
    dep_indent: int | None = None
    seen_dep: set[str] = set()
    in_tools = False
    tools_indent: int | None = None
    item_indent: int | None = None
    item_seen: set[str] = set()
    index = start

    while index < next_index:
        line = lines[index]
        line_no = index + 1
        index += 1
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent = _line_indent(line)
        if indent is None:
            bad = _err(findings, path, line_no, "tabs are not valid indentation under dependencies")
            continue
        if dep_indent is None:
            dep_indent = indent
        stripped = line.lstrip(" ")
        if indent == dep_indent and not (
            in_tools
            and (stripped == "-" or stripped.startswith("- "))
            and tools_indent in {None, dep_indent}
        ):
            in_tools = False
            if stripped == "-" or stripped.startswith("- "):
                bad = _err(findings, path, line_no, "dependencies must be a mapping, not a sequence")
                continue
            match = POLICY_KEY_RE.match(stripped)
            if not match:
                bad = _err(findings, path, line_no, "malformed entry under dependencies")
                continue
            key, rest = match.group(1), strip_inline_comment((match.group(2) or "").strip())
            if key in seen_dep:
                bad = _err(findings, path, line_no, f"duplicate dependencies.{key} key", "codex-policy-duplicate")
            seen_dep.add(key)
            if key not in DEPENDENCY_FIELDS:
                bad = _err(findings, path, line_no, f"unsupported dependencies field {key!r}")
            elif rest not in {"", "[]"}:
                bad = _err(findings, path, line_no, "dependencies.tools must be a sequence")
            else:
                in_tools = rest == ""
                tools_indent = None
                item_indent = None
            continue

        if not in_tools or indent < dep_indent:
            bad = _err(findings, path, line_no, "unexpected indentation under dependencies")
            continue

        if tools_indent is None:
            tools_indent = indent
        if indent == tools_indent and stripped.startswith("-"):
            inline = stripped[1:].lstrip()
            gap = stripped[1 : len(stripped) - len(inline)]
            if (gap[:1] != " " and inline) or "\t" in gap:
                bad = _err(findings, path, line_no, "malformed sequence item under dependencies.tools")
                continue
            item_seen = set()
            inline = inline.rstrip()
            item_indent = indent + 1 + len(gap) if inline else None
            if inline:
                match = POLICY_KEY_RE.match(inline)
                if not match:
                    bad = _err(findings, path, line_no, "dependencies.tools items must be mappings")
                    continue
                tkey, trest = match.group(1), match.group(2) or ""
                item_seen.add(tkey)
                if tkey not in TOOL_FIELDS:
                    bad = _err(findings, path, line_no, f"unsupported tool dependency field {tkey!r}")
                    continue
                ok, index = _validate_tool_field(tkey, trest, lines, line_no - 1, item_indent, path, findings)
                bad = bad or not ok
                continue
            continue

        if indent <= tools_indent:
            bad = _err(findings, path, line_no, "dependencies.tools must be a sequence of mappings")
            continue

        if item_indent is None:
            item_indent = indent
        if indent != item_indent:
            bad = _err(findings, path, line_no, "inconsistent indentation in dependencies.tools item")
            continue
        match = POLICY_KEY_RE.match(stripped)
        if not match:
            bad = _err(findings, path, line_no, "malformed field in dependencies.tools item")
            continue
        tkey, trest = match.group(1), match.group(2) or ""
        if tkey in item_seen:
            bad = _err(findings, path, line_no, f"duplicate dependencies.tools.{tkey} key", "codex-policy-duplicate")
        item_seen.add(tkey)
        if tkey not in TOOL_FIELDS:
            bad = _err(findings, path, line_no, f"unsupported tool dependency field {tkey!r}")
            continue
        ok, index = _validate_tool_field(tkey, trest, lines, line_no - 1, indent, path, findings)
        bad = bad or not ok
    return not bad, next_index


def openai_policy(path: Path, findings: list[Finding], *, required: bool = False) -> bool | None:
    """Validate agents/openai.yaml structure and return policy.allow_implicit_invocation."""
    if not path.is_file():
        return None
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        add(findings, "error", "encoding", "agents/openai.yaml is not valid UTF-8", path)
        return None

    lines = text.splitlines()
    seen_top: set[str] = set()
    value: str | None = None
    bad = False
    index = 0

    while index < len(lines):
        line = lines[index]
        line_no = index + 1
        index += 1
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0].isspace():
            bad = _err(findings, path, line_no, "unexpected top-level indentation in agents/openai.yaml")
            continue
        stripped = line.strip()
        if stripped == "-" or stripped.startswith("- "):
            bad = _err(findings, path, line_no, "agents/openai.yaml must be a mapping, not a sequence")
            continue
        match = POLICY_KEY_RE.match(strip_inline_comment(line))
        if not match:
            bad = _err(findings, path, line_no, "invalid top-level YAML entry in agents/openai.yaml")
            continue
        key, rest = match.group(1), (match.group(2) or "").strip()
        if key in seen_top:
            bad = _err(findings, path, line_no, f"duplicate {key} mapping in agents/openai.yaml", "codex-policy-duplicate")
        seen_top.add(key)
        if key not in TOP_LEVEL_KEYS:
            bad = _err(findings, path, line_no, f"unsupported top-level key {key!r} in agents/openai.yaml")
            _, index = _collect_section(lines, index)
            continue
        if rest:
            bad = _err(findings, path, line_no, f"{key} must be a YAML mapping")
            _, index = _collect_section(lines, index)
            continue
        if key == "interface":
            ok, index = _validate_interface(lines, index, path, findings)
            bad = bad or not ok
        elif key == "policy":
            ok, found_val, index = _validate_policy(lines, index, path, findings)
            bad = bad or not ok
            if ok and found_val is not None:
                value = found_val
        elif key == "dependencies":
            ok, index = _validate_dependencies(lines, index, path, findings)
            bad = bad or not ok

    if value is None and (required or not bad):
        message = "agents/openai.yaml has no policy.allow_implicit_invocation value"
        add(findings, "error" if required else "warning", "codex-policy-missing", message, path)
    return None if bad or value is None else value == "true"


def check_invocation_extensions(
    directory: Path,
    fields: dict[str, Field],
    profile: str,
    findings: list[Finding],
) -> None:
    """Detect contradictory or incomplete cross-harness invocation wiring."""
    sidecar = directory / "agents" / "openai.yaml"
    disable_field = fields.get("disable-model-invocation")
    claude_disabled = bool(disable_field and disable_field.value.lower() == "true")
    implicit = openai_policy(sidecar, findings, required=claude_disabled and profile == "codex")
    if claude_disabled and implicit is True:
        add(findings, "error", "invocation-conflict", "Claude disables model invocation but Codex explicitly allows implicit invocation", sidecar)
    if claude_disabled and not sidecar.is_file():
        severity = "error" if profile == "codex" else "warning"
        add(findings, severity, "codex-policy-absent", "Claude explicit-only metadata has no Codex agents/openai.yaml counterpart", sidecar)
    if implicit is False and not claude_disabled:
        add(findings, "warning", "invocation-asymmetry", "Codex is explicit-only while Claude Code metadata does not suppress model invocation", sidecar)
