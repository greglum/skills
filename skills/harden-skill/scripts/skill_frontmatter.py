#!/usr/bin/env python3
"""Parse Agent Skill frontmatter and record structural findings."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from frontmatter_blocks import (
    BLOCK_SCALAR_RE,
    METADATA_KEY_RE,
    check_block_scalar,
    check_nested_tabs,
    decode_block_scalar,
    strip_inline_comment,
)
from markdown_blocks import markdown_transition  # noqa: F401

TOP_LEVEL_RE = re.compile(r"^([A-Za-z0-9_-]+):(?:[ \t]+(.*)|[ \t]*)$")
LINE_END_RE = re.compile(r"\r\n|\r|\n")
YAML_NUM_RE = re.compile(
    r"[-+]?(?:0b[01_]+|0o[0-7_]+|0[0-7_]+|0|[1-9][0-9_]*|0x[0-9A-Fa-f_]+|[1-9][0-9_]*(?::[0-5]?\d)+)"
    r"|[-+]?(?:[0-9][0-9_]*\.[0-9_]*|\.[0-9][0-9_]*)(?:[eE][-+]?\d+)?"
    r"|[-+]?[0-9][0-9_]*(?::[0-5]?\d)+\.[0-9_]*|[-+]?\.(?:inf|Inf|INF)|\.(?:nan|NaN|NAN)"
    r"|\d{4}-\d\d?-\d\d?(?:(?:[Tt]|[ \t]+)\d\d?:\d\d:\d\d(?:\.\d*)?(?:[ \t]*(?:Z|[-+]\d\d?(?::\d\d)?))?)?"
)
YAML_NON_STRING_WORDS = {"true", "false", "null", "yes", "no", "on", "off", "~", "=", "<<"}
ALLOWED_TOOL_RE = re.compile(r"^[A-Za-z0-9_.*:/-]+(?:\([^()]+\))?$")
SCALAR_FIELDS = ("name", "description", "license", "compatibility")
YAML_INDICATOR_PREFIXES = set("[]{}*&!%@`?,|>\"'")
YAML_CTRL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\u2028\u2029\ufffe\uffff]")


def _split_lf(raw: str) -> list[str]:
    return raw.split("\n") if raw else []


@dataclass(frozen=True)
class Finding:
    """One structural result."""

    severity: str
    code: str
    message: str
    path: str
    line: int | None = None


@dataclass(frozen=True)
class Field:
    """A minimally parsed top-level frontmatter field."""

    value: str
    style: str
    line: int


def add(
    findings: list[Finding],
    severity: str,
    code: str,
    message: str,
    path: Path,
    line: int | None = None,
) -> None:
    """Append a finding with a stable path representation."""
    findings.append(Finding(severity, code, message, str(path), line))


def unquote_scalar(value: str) -> tuple[str, str]:
    """Resolve the small quoted-scalar subset needed for metadata checks."""
    value = strip_inline_comment(value.strip(" \t"))
    if len(value) >= 2 and value[0] == value[-1] == "'":
        inner = value[1:-1]
        if "'" in inner.replace("''", ""):
            return value, "invalid-quoted"
        return inner.replace("''", "'"), "quoted"
    if len(value) >= 2 and value[0] == value[-1] == '"':
        try:
            resolved = json.loads(value)
        except json.JSONDecodeError:
            return value, "invalid-quoted"
        return str(resolved), "quoted"
    return value, "plain"


def split_frontmatter(text: str, path: Path, findings: list[Finding]) -> tuple[str, str]:
    """Return raw frontmatter and body, reporting delimiter failures."""
    lines = LINE_END_RE.split(text) if text else []
    if lines and not lines[-1]:
        lines.pop()
    if not lines or lines[0].strip(" \t") != "---":
        add(findings, "error", "frontmatter-missing", "SKILL.md must start with ---", path, 1)
        return "", text
    for index in range(1, len(lines)):
        if lines[index].rstrip(" \t") == "---" and lines[index][0] not in " \t":
            return ("\n".join(lines[1:index]) + "\n" if index > 1 else ""), "\n".join(lines[index + 1 :])
    add(findings, "error", "frontmatter-unclosed", "frontmatter has no closing ---", path, 1)
    return "\n".join(lines[1:]), ""


def _collect_block_scalar(lines: list[str], start: int, base: int, hdr: str) -> tuple[list[str], int]:
    dig = [c for c in hdr if c.isdigit()]
    bw = (base + int(dig[0])) if dig else None
    raw_block: list[str] = []
    idx = start
    while idx < len(lines):
        bl = lines[idx]
        if bl.strip(" \t"):
            bs = bl.lstrip(" ")
            bind = len(bl) - len(bs)
            if not bs.startswith("\t") and bind <= base:
                break
            if bw is not None and bs.startswith("#") and bind < bw:
                break
            if bw is None and not bs.startswith("\t"):
                bw = bind
        raw_block.append(bl)
        idx += 1
    return raw_block, idx


def parse_frontmatter(raw: str, path: Path, findings: list[Finding]) -> dict[str, Field]:
    """Parse top-level YAML scalars and block scalars without accepting silent drift."""
    ends_nl = raw.endswith("\n")
    lines = _split_lf(raw[:-1] if ends_nl else raw)
    err = lambda c, m, ln: add(findings, "error", c, m, path, ln)
    for idx, raw_line in enumerate(lines, 2):
        if YAML_CTRL_RE.search(raw_line):
            err("frontmatter-syntax", "frontmatter contains disallowed YAML control character", idx)
    fields: dict[str, Field] = {}
    i = 0
    while i < len(lines):
        line, ln = lines[i], i + 2
        if not line.strip(" "):
            i += 1
            continue
        lead = line.lstrip(" ")
        if lead.startswith("\t"):
            err("frontmatter-syntax", "tab indentation is not allowed in YAML", ln)
            i += 1
            continue
        if lead.startswith("#"):
            i += 1
            continue
        if line[0] in " \t":
            err("frontmatter-indent", "unexpected indented content outside a top-level field", ln)
            i += 1
            continue
        match = TOP_LEVEL_RE.match(line)
        if not match:
            err("frontmatter-syntax", "invalid top-level YAML field", ln)
            i += 1
            continue
        key, raw_value = match.group(1), (match.group(2) or "")
        if key in fields:
            err("frontmatter-duplicate", f"duplicate field {key!r}", ln)
        hdr = strip_inline_comment(raw_value.strip(" \t"))
        if BLOCK_SCALAR_RE.fullmatch(hdr):
            style = "folded" if hdr.startswith(">") else "literal"
            raw_block, i = _collect_block_scalar(lines, i + 1, 0, hdr)
            w = check_block_scalar(raw_block, hdr, 0, key, ln, err)
            val = decode_block_scalar(raw_block, hdr, w, has_final_break=(i < len(lines)) or ends_nl)
            fields[key] = Field(val, style, ln)
            continue
        if hdr == "":
            nested: list[str] = []
            col0_seq: bool | None = None
            i += 1
            while i < len(lines):
                nl = lines[i]
                if not nl.strip(" \t"):
                    nested.append(nl)
                elif nl[0] in " \t":
                    if col0_seq is None and not nl.lstrip(" ").startswith("#"):
                        col0_seq = False
                    nested.append(nl)
                elif (nl == "-" or nl.startswith("- ")) and col0_seq is not False:
                    col0_seq = True
                    nested.append(nl)
                elif nl.startswith("#"):
                    j = i + 1
                    while j < len(lines) and (not lines[j].strip(" \t") or lines[j].lstrip(" ").startswith("#")):
                        j += 1
                    if j < len(lines) and (lines[j][0] in " \t" or (col0_seq is not False and (lines[j] == "-" or lines[j].startswith("- ")))):
                        nested.append(nl)
                    else:
                        break
                else:
                    break
                i += 1
            while nested and not nested[-1].strip(" "):
                nested.pop()
            if key not in {"metadata", "allowed-tools"}:
                check_nested_tabs(nested, key, ln, err)
            fields[key] = Field("\n".join(nested), "mapping", ln)
            continue
        val, style = unquote_scalar(raw_value)
        if style == "invalid-quoted":
            err("frontmatter-quote", f"invalid quoted value for {key!r}", ln)
        if style == "plain" and (": " in val or ":\t" in val):
            err("frontmatter-colon", f"plain scalar for {key!r} contains ': ' or ':\\t'; quote it or use a block scalar", ln)
        if style == "plain" and val and (val[0] in YAML_INDICATOR_PREFIXES or val == "-" or val.startswith(("- ", "-\t")) or val.endswith(":") or val in {"=", "<<"}):
            err("frontmatter-indicator", f"plain scalar for {key!r} starts with a YAML indicator or ends with ':'; quote it or use a block scalar", ln)
        fields[key] = Field(val, style, ln)
        i += 1
    return fields


def _is_yaml_non_string(raw_value: str, style: str) -> bool:
    if style == "invalid-quoted":
        return True
    if style != "plain":
        return False
    if not raw_value:
        return True
    return bool(
        raw_value[0] in YAML_INDICATOR_PREFIXES
        or raw_value == "-"
        or raw_value.startswith(("- ", "-\t"))
        or raw_value.lower() in YAML_NON_STRING_WORDS
        or YAML_NUM_RE.fullmatch(raw_value)
    )


def _validate_metadata(field: Field, path: Path, findings: list[Finding]) -> None:
    if field.style != "mapping" or not field.value.strip(" \t"):
        add(findings, "error", "metadata-type", "metadata must be a mapping of string keys to string values", path, field.line)
        return
    lines, idx, map_ind, keys, seen = _split_lf(field.value), 0, None, 0, set()
    err = lambda c, m, n=field.line: add(findings, "error", c, m, path, n)
    while idx < len(lines):
        line, ln = lines[idx], field.line + 1 + idx
        if not line.strip(" "):
            idx += 1
            continue
        s = line.lstrip(" ")
        ind = len(line) - len(s)
        if s.startswith("\t"):
            return err("frontmatter-syntax", "metadata cannot use tab indentation", ln)
        if s.startswith("#"):
            idx += 1
            continue
        if map_ind is not None and ind != map_ind:
            msg = "wrapped or over-indented metadata lines must use a block scalar ('|' or '>') or quotes" if ind > map_ind else "metadata keys must share the same indentation level"
            return err("frontmatter-indent", msg, ln)
        if s == "-" or s.startswith(("- ", "-\t")):
            return err("metadata-type", "metadata must map string keys to string values, not a sequence", ln)
        match = METADATA_KEY_RE.match(s)
        if not match:
            return err("metadata-type", "metadata must map string keys to string values", ln)
        if map_ind is None:
            map_ind = ind
        keys += 1
        kr = match.group(1)
        kv, ks = unquote_scalar(kr)
        if ks == "invalid-quoted":
            return err("frontmatter-quote", f"invalid quoted metadata key {kr!r}", ln)
        if ks == "plain" and (kv.lower() in YAML_NON_STRING_WORDS or YAML_NUM_RE.fullmatch(kv)):
            return err("metadata-type", f"metadata key {kr!r} must be a string", ln)
        if kv in seen:
            return err("frontmatter-duplicate", f"duplicate metadata key {kv!r}", ln)
        seen.add(kv)
        raw_val = strip_inline_comment((match.group(2) or "").strip(" \t"))
        if BLOCK_SCALAR_RE.fullmatch(raw_val):
            raw_blk, idx = _collect_block_scalar(lines, idx + 1, ind, raw_val)
            check_block_scalar(raw_blk, raw_val, ind, kr, ln, err)
            continue
        if not raw_val:
            return err("metadata-type", f"metadata value for {kr!r} must be a string", ln)
        val, vs = unquote_scalar(raw_val)
        if vs == "plain" and (": " in val or ":\t" in val or val.endswith(":")):
            return err("frontmatter-colon", f"plain metadata value for {kr!r} contains a colon; quote it", ln)
        if _is_yaml_non_string(val, vs):
            return err("metadata-type", f"metadata value for {kr!r} must be a string", ln)
        idx += 1
    if keys == 0:
        err("metadata-type", "metadata must be a mapping of string keys to string values")


def _split_tool_tokens(text: str, *, allow_comma: bool = False) -> list[str] | None:
    tokens, cur, depth = [], [], 0
    for ch in text:
        if ch == "(":
            depth += 1
            cur.append(ch)
        elif ch == ")":
            depth -= 1
            if depth < 0:
                return None
            cur.append(ch)
        elif depth == 0 and (ch in {";", "\n", "\r"} or (not allow_comma and ch == ",")):
            return None
        elif depth == 0 and allow_comma and ch == ",":
            tok = "".join(cur).strip(" \t")
            if not tok:
                return None
            tokens.append(tok)
            cur.clear()
        elif depth == 0 and not allow_comma and ch in " \t":
            if cur:
                tokens.append("".join(cur))
                cur.clear()
        else:
            cur.append(ch)
    if depth != 0:
        return None
    tail = "".join(cur).strip(" \t") if allow_comma else "".join(cur)
    if allow_comma and not tail:
        return None
    if tail:
        tokens.append(tail)
    return tokens


def _parse_yaml_tool_list(raw_value: str) -> list[str] | None:
    tokens, item_ind = [], None
    for line in _split_lf(raw_value):
        if not line.strip(" "):
            continue
        s = line.lstrip(" ")
        ind = len(line) - len(s)
        if s.startswith("\t"):
            return None
        if s.startswith("#"):
            continue
        if not s.startswith("- ") or (item_ind is not None and ind != item_ind):
            return None
        item_ind = ind if item_ind is None else item_ind
        val, vs = unquote_scalar(strip_inline_comment(s[2:].strip(" \t")))
        if vs == "invalid-quoted" or not val or _is_yaml_non_string(val, vs) or (vs == "plain" and (": " in val or ":\t" in val or val.endswith(":"))) or not ALLOWED_TOOL_RE.fullmatch(val):
            return None
        tokens.append(val)
    return tokens or None


def _validate_allowed_tools(field: Field, path: Path, profile: str, findings: list[Finding]) -> None:
    permissive = profile in {"claude", "auto"}
    err = lambda c, m: add(findings, "error", c, m, path, field.line)
    if field.style == "mapping":
        if not permissive:
            err("field-type", "'allowed-tools' must be a scalar string, not a mapping or sequence")
        elif _parse_yaml_tool_list(field.value):
            add(findings, "warning", "allowed-tools-portability", "allowed-tools uses a YAML list; space-delimited strings are more portable across Agent Skills clients", path, field.line)
        else:
            err("allowed-tools-invalid", "allowed-tools must be a non-empty list of valid tool tokens")
        return
    if field.style == "plain" and _is_yaml_non_string(field.value, "plain"):
        return err("field-type", "'allowed-tools' must be a string; quote YAML booleans, nulls, numbers, and dates")
    text = field.value.strip(" \t")
    toks = _split_tool_tokens(text) if text else None
    if toks and all(ALLOWED_TOOL_RE.fullmatch(t) for t in toks):
        return
    if permissive and text:
        ctoks = _split_tool_tokens(text, allow_comma=True)
        if ctoks and all(ALLOWED_TOOL_RE.fullmatch(t) for t in ctoks):
            add(findings, "warning", "allowed-tools-portability", "allowed-tools uses comma-separated formatting; space-delimited tokens are more portable across Agent Skills clients", path, field.line)
            return
    err("allowed-tools-invalid", "allowed-tools must be a non-empty space-delimited list of tool tokens")


def validate_field_types(fields: dict[str, Field], path: Path, findings: list[Finding], profile: str = "catalog") -> None:
    """Validate Agent Skills frontmatter field value types and shapes."""
    err = lambda c, m, f: add(findings, "error", c, m, path, f.line)
    for key in SCALAR_FIELDS:
        field = fields.get(key)
        if field and field.style == "mapping":
            err("field-type", f"{key!r} must be a scalar string, not a mapping or sequence", field)
        elif field and field.style == "plain" and _is_yaml_non_string(field.value, "plain"):
            err("field-type", f"{key!r} must be a string; quote YAML booleans, nulls, numbers, and dates", field)
    desc = fields.get("description")
    if desc and desc.style != "mapping" and not desc.value.strip(" \t\n"):
        err("description-empty", "description must not be empty", desc)
    compat = fields.get("compatibility")
    if compat and compat.style != "mapping":
        if not compat.value.strip(" \t\n"):
            err("compatibility-empty", "compatibility must be 1-500 characters when present", compat)
        elif len(compat.value) > 500:
            err("compatibility-long", f"compatibility is {len(compat.value)} characters; maximum is 500", compat)
    if fields.get("metadata"):
        _validate_metadata(fields["metadata"], path, findings)
    if fields.get("allowed-tools"):
        _validate_allowed_tools(fields["allowed-tools"], path, profile, findings)
