#!/usr/bin/env python3
"""CommonMark fence, HTML block, leaf-interrupter, and container helpers."""

from __future__ import annotations

import re
from dataclasses import dataclass

BACKTICK_FENCE_RE = re.compile(r"^ {0,3}(`{3,})([^`]*)$")
TILDE_FENCE_RE = re.compile(r"^ {0,3}(~{3,})(.*)$")
HTML_TAG = (
    r"</[A-Za-z][A-Za-z0-9-]*\s*>"
    r"|<[A-Za-z][A-Za-z0-9-]*(?:\s+[A-Za-z_:][A-Za-z0-9_.:-]*"
    r"(?:\s*=\s*(?:[^\s\"'=<>`]+|'[^']*'|\"[^\"]*\"))?)*\s*/?>"
)
THEMATIC_BREAK_PART = r"(?:(?:\*[ \t]*){3,}|(?:_[ \t]*){3,}|(?:-[ \t]*){3,})[ \t]*$"
BLOCK_START = (
    r" {0,3}(?:#{1,6}(?:[ \t]|$)|>|[*+-](?:[ \t]|$)|1[.)](?:[ \t]|$)|"
    r"<(?:!--|\?|![A-Za-z]|!\[CDATA\[)|" + THEMATIC_BREAK_PART + r")"
)
INTERRUPT_RE = re.compile(
    r" {0,3}(?:#{1,6}(?:[ \t]|$)|>|[*+-](?:[ \t]|$)|1[.)](?:[ \t]|$)|"
    r"<(?:!--|\?|![A-Za-z]|!\[CDATA\[)|=+|-+|" + THEMATIC_BREAK_PART + r")"
)
TABLE_INTERRUPT_RE = re.compile(BLOCK_START)
THEMATIC_BREAK_RE = re.compile(r" {0,3}" + THEMATIC_BREAK_PART)
LEAF_START_RE = re.compile(r" {0,3}(?:#{1,6}(?:[ \t]|$)|" + THEMATIC_BREAK_PART + r")")
SETEXT_RE = re.compile(r" {0,3}(?:=+|-+)[ \t]*$")
LIST_ITEM_RE = re.compile(r" {0,3}(?:[*+-]|\d{1,9}[.)])(?:[ \t]|$)")
LIST_INTERRUPT_RE = re.compile(r" {0,3}(?:[*+-]|1[.)])[ \t]+(?=[^ \t])")
SPACE_RUN_RE = re.compile(r"[ \t]*")
BQ_PREFIX_RE = re.compile(r" {0,3}>")
MAX_DEPTH = 32

HTML_RAW_RE = re.compile(r" {0,3}<(?:pre|script|style|textarea)(?:[ \t>]|$)", re.IGNORECASE)
HTML_RAW_END_RE = re.compile(r"</(?:pre|script|style|textarea)>", re.IGNORECASE)
HTML_COMMENT_RE = re.compile(r" {0,3}<!--")
HTML_PI_RE = re.compile(r" {0,3}<\?")
HTML_DECL_RE = re.compile(r" {0,3}<![A-Za-z]")
HTML_CDATA_RE = re.compile(r" {0,3}<!\[CDATA\[")
HTML_BLOCK_RE = re.compile(
    r" {0,3}</?(?:address|article|aside|base|basefont|blockquote|body|caption|center|col|colgroup|dd|"
    r"details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|frame|frameset|h[1-6]|head|"
    r"header|hr|html|iframe|legend|li|link|main|menu|menuitem|nav|noframes|ol|optgroup|option|p|param|"
    r"search|section|summary|table|tbody|td|tfoot|th|thead|title|tr|track|ul)(?:[ \t>]|/>|$)",
    re.IGNORECASE,
)
HTML_TAG_LINE_RE = re.compile(rf" {{0,3}}(?:{HTML_TAG})[ \t]*$")
HTML_BLOCK_STATES = frozenset({"raw", "-->", "?>", ">", "]]>", "blank"})


@dataclass(frozen=True)
class _MdState:
    containers: tuple[tuple[str, int, bool], ...] = ()
    html: str | None = None
    html_depth: int = 0
    fence_depth: int = 0
    in_para: bool = False


def html_block_start(text: str, *, allow_type7: bool, include_comment: bool = True) -> str | None:
    """Return the CommonMark HTML block kind opened by ``text``, or None."""
    if HTML_RAW_RE.match(text):
        return "raw"
    if include_comment and HTML_COMMENT_RE.match(text):
        return "-->"
    if HTML_PI_RE.match(text):
        return "?>"
    if HTML_DECL_RE.match(text):
        return ">"
    if HTML_CDATA_RE.match(text):
        return "]]>"
    if HTML_BLOCK_RE.match(text) or (allow_type7 and HTML_TAG_LINE_RE.match(text)):
        return "blank"
    return None


def html_block_closes(state: str, text: str) -> bool:
    """Return True when ``text`` closes an open CommonMark HTML block ``state``."""
    if state == "blank":
        return not text.strip(" \t")
    if state == "raw":
        return bool(HTML_RAW_END_RE.search(text))
    return state in text


def fence_transition(
    line: str, active: tuple[str, int] | None
) -> tuple[tuple[str, int] | None, bool]:
    """Track CommonMark fenced code blocks by delimiter char and minimum closing length."""
    if active is None:
        match = BACKTICK_FENCE_RE.match(line) or TILDE_FENCE_RE.match(line)
        if match:
            marker = match.group(1)
            return (marker[0], len(marker)), True
        return None, False
    char, min_len = active
    if re.match(rf"^ {{0,3}}{re.escape(char)}{{{min_len},}}[ \t]*$", line):
        return None, True
    return active, True


def _dedent_cols(text: str, cols: int, start_col: int = 0) -> tuple[str, int] | None:
    """Consume ``cols`` columns with CommonMark tab stops, expanding partial tabs to spaces."""
    pos, col, target = 0, start_col, start_col + cols
    while col < target:
        if pos >= len(text) or text[pos] not in " \t":
            return None
        col += 4 - (col % 4) if text[pos] == "\t" else 1
        pos += 1
    rem = text[pos:]
    if col > target:
        rem = (" " * (col - target)) + rem
    return rem, target


def _expand_leading_tabs(text: str, start_col: int) -> str:
    """Expand leading spaces and tabs from ``start_col`` with CommonMark 4-column tab stops."""
    pos, col, has_tab = 0, start_col, False
    while pos < len(text) and text[pos] in " \t":
        if text[pos] == "\t":
            has_tab = True
            col += 4 - (col % 4)
        else:
            col += 1
        pos += 1
    return (" " * (col - start_col)) + text[pos:] if has_tab else text


def _coerce_state(html_state: bool | str | _MdState) -> _MdState:
    if isinstance(html_state, _MdState):
        return html_state
    if html_state is True:
        return _MdState(html="-->")
    if isinstance(html_state, str) and html_state:
        if html_state in HTML_BLOCK_STATES:
            return _MdState(html=html_state)
        return _MdState(in_para=(html_state == "para"))
    return _MdState()


def markdown_transition(
    line: str, fence: tuple[str, int] | None, html_state: bool | str | _MdState
) -> tuple[tuple[str, int] | None, bool | str | _MdState, bool]:
    """Return fence state, container/HTML state, and whether ``line`` is fenced code.

    Tracks enclosing quotes and list items so fenced code and HTML blocks inside containers obey
    CommonMark container-exit rules and never leave trailing top-level lines marked as code.
    """
    st = _coerce_state(html_state)
    if fence is not None:
        kept, rest, col = _walk_containers(line, list(st.containers[: st.fence_depth]))
        kept_tokens = tuple((k, w, False) for k, w, _ in st.containers[:kept])
        if kept == st.fence_depth:
            new_fence, inside = fence_transition(_expand_leading_tabs(rest, col), fence)
            next_depth = st.fence_depth if new_fence is not None else 0
            return new_fence, _MdState(
                containers=kept_tokens,
                fence_depth=next_depth,
            ), inside
        st = _MdState(containers=kept_tokens)

    if st.html is not None:
        kept, inner, col = _walk_containers(line, list(st.containers[: st.html_depth]))
        kept_tokens = tuple((k, w, False) for k, w, _ in st.containers[:kept])
        inner_exp = _expand_leading_tabs(inner, col)
        if kept == st.html_depth and not (st.html == "blank" and not inner_exp.strip(" \t")):
            closes = st.html != "blank" and html_block_closes(st.html, inner_exp)
            return None, _MdState(
                containers=kept_tokens,
                html=None if closes else st.html,
                html_depth=0 if closes else st.html_depth,
            ), False
        st = _MdState(containers=kept_tokens)

    kept, rest, col = _walk_containers(line, list(st.containers))
    all_matched = kept == len(st.containers)
    allow_any_list = (not st.in_para) or (not all_matched)
    new, inner, inner_col = _peel_containers(rest, col, max(0, MAX_DEPTH - kept), allow_any_list=allow_any_list)
    inner_exp = _expand_leading_tabs(inner, inner_col)
    inner_blank = not inner_exp.strip(" \t")
    has_content = not inner_blank or bool(new)
    kept_tokens = tuple((k, w, False) if has_content else (k, w, e) for k, w, e in st.containers[:kept])
    active = (*kept_tokens, *new)

    started = html_block_start(inner_exp, allow_type7=(not st.in_para or bool(new)))
    if started is not None:
        closes = started != "blank" and html_block_closes(started, inner_exp)
        return None, _MdState(
            containers=active,
            html=None if closes else started,
            html_depth=0 if closes else len(active),
        ), False

    new_fence, inside = fence_transition(inner_exp, None)
    if inside:
        return new_fence, _MdState(
            containers=tuple((k, w, False) for k, w, _ in active),
            fence_depth=len(active),
        ), True

    is_setext = st.in_para and all_matched and not new and bool(SETEXT_RE.match(inner_exp))
    is_leaf = bool(LEAF_START_RE.match(inner_exp)) or is_setext
    indented = (not st.in_para or bool(new)) and not inner_blank and _dedent_cols(inner_exp, 4, 0) is not None
    lazy_para = st.in_para and not all_matched and not new and not inner_blank and not is_leaf
    if lazy_para:
        active = st.containers
    is_para = lazy_para or not (inner_blank or is_leaf or indented)
    return None, _MdState(
        containers=active,
        in_para=is_para,
    ), False


def _peel_containers(
    rest: str, col: int = 0, room: int = MAX_DEPTH, *, allow_any_list: bool = True
) -> tuple[list[tuple[str, int, bool]], str, int]:
    """Peel up to ``room`` quote and list markers in O(n); list tokens track indent and initial blankness."""
    raw_tokens: list[tuple[str, int]] = []
    while len(raw_tokens) < room:
        list_re = LIST_ITEM_RE if (allow_any_list or raw_tokens) else LIST_INTERRUPT_RE
        exp = _expand_leading_tabs(rest, col)
        if match := BQ_PREFIX_RE.match(exp):
            after = exp[match.end() :]
            col += match.end()
            if after and after[0] in " \t":
                res = _dedent_cols(after, 1, col)
                assert res is not None
                after, col = res
            raw_tokens.append(("bq", 0))
            rest = after
        elif not THEMATIC_BREAK_RE.match(exp) and (match := list_re.match(exp)):
            mark_end = len(match.group(0).rstrip(" \t"))
            after_mark = exp[mark_end:]
            mark_col = col + mark_end
            gap = SPACE_RUN_RE.match(after_mark).end()
            end_col = mark_col
            for ch in after_mark[:gap]:
                end_col += 4 - (end_col % 4) if ch == "\t" else 1
            space_cols = end_col - mark_col
            if gap == len(after_mark):
                raw_tokens.append(("list", mark_end + 1))
                rest, col = "", mark_col + 1
            elif space_cols > 4:
                res = _dedent_cols(after_mark, 1, mark_col)
                assert res is not None
                rest, col = res
                raw_tokens.append(("list", mark_end + 1))
            else:
                raw_tokens.append(("list", mark_end + space_cols))
                rest, col = after_mark[gap:], end_col
        else:
            break
    blank_tail = not rest.strip(" \t")
    tokens: list[tuple[str, int, bool]] = []
    for kind, width in reversed(raw_tokens):
        if kind == "bq":
            tokens.append(("bq", 0, False))
            blank_tail = False
        else:
            tokens.append(("list", width, blank_tail))
            blank_tail = False
    tokens.reverse()
    return tokens, rest, col


def _walk_containers(line: str, tokens: list[tuple[str, int, bool]]) -> tuple[int, str, int]:
    """Return matched prefix count, remaining content (with expanded partial tabs), and column."""
    rest, col = line, 0
    is_blank = not rest.strip(" \t")
    for count, (kind, width, empty) in enumerate(tokens):
        if kind == "bq":
            exp = _expand_leading_tabs(rest, col)
            match = BQ_PREFIX_RE.match(exp)
            if not match:
                return count, rest, col
            after = exp[match.end() :]
            col += match.end()
            if after and after[0] in " \t":
                res = _dedent_cols(after, 1, col)
                assert res is not None
                after, col = res
            rest = after
            is_blank = not rest.strip(" \t")
        else:
            if is_blank:
                if empty:
                    return count, rest, col
                rest, col = "", col + width
                continue
            res = _dedent_cols(rest, width, col)
            if res is None:
                return count, rest, col
            rest, col = res
            is_blank = not rest.strip(" \t")
    return len(tokens), rest, col


def _match_containers(line: str, tokens: list[tuple[str, int, bool]]) -> str | None:
    """Return ``line`` inside all ``tokens``, else None."""
    count, rest, _ = _walk_containers(line, tokens)
    return rest if count == len(tokens) else None


def _breaks_table(inner: str, strict: bool) -> bool:
    """Return True when container-stripped text cannot be a table row; ``strict`` adds block starts.

    Setext underlines cannot interrupt a table, so ``==`` and ``--`` rows stay in it.
    """
    if not inner.strip(" \t") or HTML_RAW_RE.match(inner) or HTML_BLOCK_RE.match(inner):
        return True
    return strict and bool(
        HTML_TAG_LINE_RE.match(inner) or TABLE_INTERRUPT_RE.match(inner) or LIST_ITEM_RE.match(inner)
    )
