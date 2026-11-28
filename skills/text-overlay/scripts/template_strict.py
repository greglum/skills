"""Pure-stdlib strict Mustache template renderer for overlay payloads.

Supports {{var}} (HTML-escaped), {{{var}}} / {{&var}} (raw), {{#sec}}...{{/sec}},
{{^sec}}...{{/sec}}, and {{! comment }}. Raises MissingVariableError when any
top-level {{var}} references an undefined key.
"""

from __future__ import annotations

import html
import re

_TAG_RE = re.compile(r"(\{\{\{[\s\S]*?\}\}\}|\{\{[\s\S]*?\}\})")


class MissingVariableError(ValueError):
    """Raised when a top-level template variable has no matching input key."""


def variables_to_dict(variables: list[dict]) -> dict:
    """Collapse [{key, value}, ...] into a dict, failing on duplicate keys."""
    out: dict = {}
    for entry in variables:
        key = entry["key"]
        if key in out:
            raise ValueError(f"duplicate variable key: {key!r}")
        out[key] = entry["value"]
    return out


def _parse_tag(raw: str) -> tuple[str, str, bool]:
    if raw.startswith("{{{") and raw.endswith("}}}"):
        body = raw[3:-3].strip()
        return "", body, True
    inner = raw[2:-2].strip()
    if not inner:
        return "", "", False
    sigil = inner[0]
    if sigil in ("#", "^", "/", "!", "&"):
        return sigil, inner[1:].strip(), sigil == "&"
    return "", inner, False


def _tokenize(template: str) -> list[tuple[str, str, bool]]:
    tokens: list[tuple[str, str, bool]] = []
    pos = 0
    for match in _TAG_RE.finditer(template):
        if match.start() > pos:
            tokens.append(("text", template[pos:match.start()], False))
        sigil, body, raw_mode = _parse_tag(match.group(1))
        if sigil != "!":
            tokens.append((sigil or "var", body, raw_mode))
        pos = match.end()
    if pos < len(template):
        tokens.append(("text", template[pos:], False))
    return tokens


def _parse_nodes(
    tokens: list[tuple[str, str, bool]], idx: int = 0, stop_name: str | None = None
) -> tuple[list[tuple], int]:
    nodes: list[tuple] = []
    while idx < len(tokens):
        kind, body, raw_mode = tokens[idx]
        if kind == "/":
            if stop_name is None:
                raise ValueError(f"unexpected closing section tag {{{{/{body}}}}}")
            if body != stop_name:
                raise ValueError(f"mismatched closing tag {{{{/{body}}}}}, expected {{{{/{stop_name}}}}}")
            return nodes, idx + 1
        if kind in ("#", "^"):
            children, idx = _parse_nodes(tokens, idx + 1, stop_name=body)
            nodes.append(("section", kind == "^", body, children))
            continue
        nodes.append((kind, body, raw_mode))
        idx += 1
    if stop_name is not None:
        raise ValueError(f"unclosed section tag {{{{#{stop_name}}}}}")
    return nodes, idx


def _referenced_top_level(nodes: list[tuple]) -> set[str]:
    names: set[str] = set()
    for node in nodes:
        if node[0] == "var":
            body = node[1]
            if body and body != ".":
                names.add(body.split(".", 1)[0])
    return names


def _resolve_in_stack(stack: list, path: str) -> tuple[bool, object]:
    if path == ".":
        return (bool(stack), stack[-1] if stack else "")
    parts = path.split(".")
    for frame in reversed(stack):
        if not isinstance(frame, dict):
            continue
        if parts[0] not in frame:
            continue
        cur: object = frame
        found = True
        for part in parts:
            if isinstance(cur, dict) and part in cur:
                cur = cur[part]
            else:
                found = False
                break
        if found:
            return True, cur
    return False, ""


def _render_nodes(nodes: list[tuple], stack: list) -> str:
    out: list[str] = []
    for node in nodes:
        kind = node[0]
        if kind == "text":
            out.append(node[1])
        elif kind == "var":
            _, body, raw_mode = node
            if not body:
                continue
            found, val = _resolve_in_stack(stack, body)
            rendered = "" if (not found or val is None) else str(val)
            out.append(rendered if raw_mode else html.escape(rendered, quote=True))
        elif kind == "section":
            _, inverted, body, children = node
            found, val = _resolve_in_stack(stack, body)
            if inverted:
                truthy = found and bool(val)
                if not truthy:
                    out.append(_render_nodes(children, stack))
            else:
                if not found or not val:
                    continue
                if isinstance(val, list):
                    for item in val:
                        out.append(_render_nodes(children, [*stack, item]))
                elif isinstance(val, dict):
                    out.append(_render_nodes(children, [*stack, val]))
                else:
                    out.append(_render_nodes(children, stack))
    return "".join(out)


def render_strict(template: str, variables: dict) -> str:
    """Render a Mustache template after asserting all top-level variables exist."""
    tokens = _tokenize(template)
    nodes, _ = _parse_nodes(tokens)
    missing = sorted(name for name in _referenced_top_level(nodes) if name not in variables)
    if missing:
        raise MissingVariableError(
            f"template references undefined variable(s): {', '.join(missing)}"
        )
    return _render_nodes(nodes, [variables])
