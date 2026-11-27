#!/usr/bin/env python3
"""Block-scalar and nested YAML tab/quote validation helpers for skill frontmatter."""

from __future__ import annotations

import re
from typing import Callable

METADATA_KEY_RE = re.compile(
    r'^([A-Za-z0-9_.-]+|"(?:[^"\\]|\\.)*"|\'(?:[^\']|\'\')*\'):(?:[ \t]+(.*)|[ \t]*)$'
)
BLOCK_SCALAR_RE = re.compile(r"[|>](?:[1-9][-+]?|[-+][1-9]?)?")


def strip_inline_comment(value: str) -> str:
    """Strip a YAML comment outside simple single or double quotes."""
    if value.startswith('"'):
        i = 1
        while i < len(value):
            if value[i] == "\\":
                i += 2
                continue
            if value[i] == '"':
                return value[: i + 1] if value[i + 1 :].lstrip(" \t").startswith("#") else value.rstrip(" \t")
            i += 1
        return value.rstrip(" \t")
    if value.startswith("'"):
        i = 1
        while i < len(value):
            if value[i] == "'":
                if i + 1 < len(value) and value[i + 1] == "'":
                    i += 2
                    continue
                return value[: i + 1] if value[i + 1 :].lstrip(" \t").startswith("#") else value.rstrip(" \t")
            i += 1
        return value.rstrip(" \t")
    for index, char in enumerate(value):
        if char == "#" and (index == 0 or value[index - 1] in " \t"):
            return value[:index].rstrip(" \t")
    return value.rstrip(" \t")


def check_block_scalar(
    raw_block: list[str],
    hdr: str,
    base: int,
    key: str,
    ln: int,
    on_error: Callable[[str, str, int], None],
) -> int:
    """Validate YAML block-scalar indentation widths and leading blank lines."""
    digits = [c for c in hdr if c.isdigit()]
    f_idx, first = next(((i, it) for i, it in enumerate(raw_block) if it.strip(" ")), (-1, ""))
    width = (base + int(digits[0])) if digits else (len(first) - len(first.lstrip(" ")) if first else base + 1)
    bad = (
        width <= base or (not digits and (any(len(it) > width for it in raw_block[:f_idx]) or first.lstrip(" ").startswith("\t")))
        or any((it.strip(" ") and not it.startswith(" " * width)) or "\t" in it[:width] for it in raw_block)
    ) if first else any("\t" in it for it in raw_block)
    if bad:
        on_error("frontmatter-syntax", f"invalid block scalar indentation for {key!r}", ln)
    return width


def scan_yaml_val_state(text: str, q: str | None, flow: int, can_q: bool = True) -> tuple[str | None, int, bool]:
    """Track YAML multiline quote and flow-collection state across lines."""
    i = 0
    while i < len(text):
        ch = text[i]
        if q == '"':
            if ch == "\\":
                i += 2
                continue
            if ch == '"':
                q, can_q = None, False
        elif q == "'":
            if ch == "'":
                if i + 1 < len(text) and text[i + 1] == "'":
                    i += 2
                    continue
                q, can_q = None, False
        else:
            if ch == "#" and (i == 0 or text[i - 1] in " \t"):
                break
            if ch in "[{":
                flow, can_q = flow + 1, True
            elif ch in "]}":
                flow, can_q = max(0, flow - 1), False
            elif flow > 0 and ch in ",:":
                can_q = True
            elif can_q and ch in ('"', "'"):
                q, can_q = ch, False
            elif can_q and ch in "&!":
                while i + 1 < len(text) and text[i + 1] not in " \t":
                    i += 1
                can_q = True
            elif ch not in " \t":
                can_q = False
        i += 1
    return q, flow, can_q


def check_nested_tabs(
    nested: list[str],
    key: str,
    start: int,
    on_error: Callable[[str, str, int], None],
) -> None:
    """Reject YAML tab indentation inside nested structures outside block or quoted scalars."""
    b_ind = b_wid = quote = None
    b_exp, b_seq, b_compact, b_blank, flow, can_q = False, False, False, 0, 0, False
    empty_map_inds: set[int] = set()
    for off, nline in enumerate(nested, 1):
        if quote is not None:
            quote, flow, can_q = scan_yaml_val_state(nline, quote, flow, False)
            continue
        if not nline.strip(" "):
            if b_ind is not None and b_wid is None and not b_exp:
                b_blank = max(b_blank, len(nline))
            continue
        s = nline.lstrip(" ")
        ind, tab_err = len(nline) - len(s), s.startswith("\t")
        if b_ind is not None:
            compact_close = b_compact and (
                METADATA_KEY_RE.match(s) is not None or s in {"?", ":"} or s.startswith(("? ", ": "))
            )
            closes_struct = ind < b_ind or (
                ind == b_ind and (not b_seq or s == "-" or s.startswith("- ") or compact_close)
            )
            if not tab_err and closes_struct:
                b_ind = b_wid = None
                b_seq = b_compact = False
                b_blank = 0
            elif not tab_err and s.startswith("#") and (
                ind == b_ind or (b_wid is not None and (b_wid < 0 or ind < b_wid))
            ):
                b_wid = -1
                continue
            elif b_wid is not None and b_wid < 0:
                if tab_err:
                    on_error("frontmatter-syntax", f"tab indentation is not allowed in {key!r}", start + off)
                else:
                    on_error("frontmatter-syntax", f"invalid block scalar indentation for {key!r}", start + off)
                return
            else:
                if b_wid is None and not (not b_exp and tab_err):
                    if ind <= b_ind or (not b_exp and b_blank > ind):
                        on_error("frontmatter-syntax", f"invalid block scalar indentation for {key!r}", start + off)
                        return
                    b_wid = ind
                if b_wid is None or ind < b_wid:
                    if tab_err or (b_wid is not None and "\t" in nline[:b_wid]):
                        on_error("frontmatter-syntax", f"tab indentation is not allowed in {key!r}", start + off)
                    else:
                        on_error("frontmatter-syntax", f"invalid block scalar indentation for {key!r}", start + off)
                    return
                continue
        if tab_err:
            on_error("frontmatter-syntax", f"tab indentation is not allowed in {key!r}", start + off)
            return
        if s.startswith("#"):
            continue
        is_seq = s == "-" or s.startswith("- ")
        empty_map_inds = {x for x in empty_map_inds if x < ind or (x == ind and is_seq)}
        cand = s
        seq_base = ind
        while cand.startswith("- "):
            seq_base = len(nline) - len(cand)
            cand = cand[2:].lstrip(" ")
        km = METADATA_KEY_RE.match(cand)
        exp_kv = cand in {"?", ":"} or cand.startswith(("? ", ": "))
        if km or is_seq or exp_kv or flow > 0:
            val_txt = ((km.group(2) or "") if km else (cand[2:] if exp_kv else cand)).strip(" \t")
            hdr = strip_inline_comment(val_txt)
            if flow == 0 and km and (hdr == "" or re.fullmatch(r"(?:[&!][^ \t]*[ \t]*)+", hdr)):
                empty_map_inds.add(len(nline) - len(cand))
            if flow == 0 and (km or is_seq or exp_kv) and BLOCK_SCALAR_RE.fullmatch(hdr):
                dig = [c for c in hdr if c.isdigit()]
                base = (len(nline) - len(cand)) if km else seq_base
                b_ind, b_exp, b_seq, b_blank = base, bool(dig), (is_seq and not km and not exp_kv), 0
                b_compact = b_seq and base in empty_map_inds
                b_wid = (base + int(dig[0])) if dig else None
            else:
                quote, flow, can_q = scan_yaml_val_state(val_txt, None, flow, True if (km or is_seq or exp_kv) else can_q)


def decode_block_scalar(
    raw_block: list[str], hdr: str, width: int, *, has_final_break: bool = True
) -> str:
    """Decode a YAML literal or folded block scalar preserving whitespace and chomp semantics."""
    folded = hdr.startswith(">")
    chomp = "-" if "-" in hdr else ("+" if "+" in hdr else "")
    has_explicit = any(c.isdigit() for c in hdr)
    if not has_explicit and not any(it.strip(" ") for it in raw_block):
        lines = [""] * len(raw_block)
    else:
        lines = [it[width:] if not it[:width].strip(" ") else it.lstrip(" ") for it in raw_block]
    trail = 0
    while lines and lines[-1] == "":
        lines.pop()
        trail += 1
    if not lines:
        return "\n" * max(0, trail - (0 if has_final_break else 1)) if chomp == "+" else ""
    if not folded:
        body = "\n".join(lines)
    else:
        out: list[str] = []
        blanks = 0
        prev: str | None = None
        for line in lines:
            if line == "":
                blanks += 1
                continue
            if prev is None:
                out.append("\n" * blanks + line)
            elif prev[0] in " \t" or line[0] in " \t":
                out.append("\n" * (blanks + 1) + line)
            elif blanks:
                out.append("\n" * blanks + line)
            else:
                out.append(" " + line)
            prev = line
            blanks = 0
        body = "".join(out)
    if chomp == "-":
        return body
    if chomp == "+":
        return body + "\n" * ((1 + trail) if has_final_break else trail)
    return body + ("\n" if (has_final_break or trail > 0) else "")
