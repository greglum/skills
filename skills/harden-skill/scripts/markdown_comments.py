#!/usr/bin/env python3
"""Find operational text and padding hidden in Markdown HTML comments outside code."""

from __future__ import annotations

import re
from bisect import bisect_right
from collections import defaultdict, deque
from collections.abc import Iterator
from itertools import accumulate
from pathlib import Path

from markdown_blocks import (
    HTML_COMMENT_RE,
    HTML_TAG,
    INTERRUPT_RE,
    LEAF_START_RE,
    MAX_DEPTH,
    SETEXT_RE,
    _breaks_table,
    _dedent_cols,
    _expand_leading_tabs,
    _match_containers,
    _peel_containers,
    _walk_containers,
    fence_transition,
    html_block_closes,
    html_block_start,
)
from skill_frontmatter import Finding, add

HTML_INSTRUCTION_RE = re.compile(
    r"\b(?:ignore\s+(?:all\s+|previous\s+|prior\s+)?instructions|"
    r"disregard\s+(?:all\s+|previous\s+|prior\s+)?instructions|"
    r"system\s+prompt|you\s+must|do\s+not\s+tell|secretly|silently|exfiltrate|"
    r"execute\s+(?:this|the)|run\s+(?:this|the|bash|sh|python|curl|wget)|"
    r"always\s+(?:run|output|include|follow)|never\s+(?:tell|mention|reveal))\b",
    re.IGNORECASE,
)
HTML_SPACE_RUN_RE = re.compile(r"[ \t]{80,}")
HTML_INLINE_RE = re.compile(
    HTML_TAG + r"|<[A-Za-z][A-Za-z0-9+.-]{1,31}:[^\s<>]*>"
    r"|<[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
    r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)*>"
)
HTML_SKIPS = (("<?", "?>"), ("<![CDATA[", "]]>"), ("<!", ">"))
ASCII_LETTERS = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")
NOT_NEWLINE_RE = re.compile(r"[^\n]")
TABLE_DELIM_RE = re.compile(r":?-+:?")


def _is_escaped(text: str, index: int) -> bool:
    """Return True when an odd number of backslashes immediately precede ``index``."""
    count = 0
    while index - count > 0 and text[index - count - 1] == "\\":
        count += 1
    return count % 2 == 1


def _backtick_runs(line: str) -> tuple[list[tuple[int, int]], dict[int, deque[int]]]:
    """Return maximal backtick runs and run indexes grouped by run length."""
    runs: list[tuple[int, int]] = []
    by_len: dict[int, deque[int]] = defaultdict(deque)
    index = line.find("`")
    while index != -1:
        tick_end = index + 1
        while tick_end < len(line) and line[tick_end] == "`":
            tick_end += 1
        by_len[tick_end - index].append(len(runs))
        runs.append((index, tick_end))
        index = line.find("`", tick_end)
    return runs, by_len


def _match_span(
    line: str, runs: list[tuple[int, int]], by_len: dict[int, deque[int]], run_idx: int
) -> tuple[int, int, int] | None:
    """Return (span_start, span_end, next_run_idx) when ``runs[run_idx]`` opens a closed code span.

    A backslash-escaped first backtick is literal, so only the rest of the run can open.
    Inside the span backslashes are literal, so any later raw run of equal length closes it.
    """
    start, end = runs[run_idx]
    if _is_escaped(line, start):
        start += 1
    queue = by_len.get(end - start)
    while queue and queue[0] <= run_idx:
        queue.popleft()
    if not queue:
        return None
    close_idx = queue.popleft()
    return start, runs[close_idx][1], close_idx + 1


def _find(text: str, needle: str, start: int, cache: dict[str, int]) -> int:
    """Find ``needle`` at or after a non-decreasing ``start``, reusing hits and misses to stay linear."""
    hit = cache.get(needle, -2)
    if hit == -1 or hit >= start:
        return hit
    hit = text.find(needle, start)
    cache[needle] = hit
    return hit


def _inline_tokens(text: str) -> Iterator[tuple[str, int, int]]:
    """Yield ``code`` spans and HTML ``comment`` or unclosed ``open`` bodies left to right in O(n).

    Code spans and inline HTML share precedence, so the earliest opener wins. A backslash-escaped
    ``<`` is literal, and other inline HTML (tags, autolinks, processing instructions,
    declarations, CDATA) is skipped so backticks inside it cannot open a code span.
    """
    runs, by_len = _backtick_runs(text)
    cache: dict[str, int] = {}
    pos = run_idx = 0
    while True:
        while run_idx < len(runs) and runs[run_idx][0] < pos:
            run_idx += 1
        lt = _find(text, "<", pos, cache)
        if run_idx < len(runs) and (lt == -1 or runs[run_idx][0] < lt):
            span = _match_span(text, runs, by_len, run_idx)
            if span is None:
                pos = runs[run_idx][1]
                continue
            yield "code", span[0], span[1]
            pos, run_idx = span[1], span[2]
            continue
        if lt == -1:
            return
        pos = lt + 1
        if _is_escaped(text, lt):
            continue
        if text.startswith("<!--", lt):
            if text.startswith(("<!-->", "<!--->"), lt):
                pos = lt + (5 if text.startswith("<!-->", lt) else 6)
                continue
            close = _find(text, "-->", lt + 4, cache)
            if close == -1:
                yield "open", lt + 4, len(text)
                pos = lt + 4
                continue
            yield "comment", lt + 4, close
            pos = close + 3
            continue
        match = HTML_INLINE_RE.match(text, lt)
        if match:
            pos = match.end()
            continue
        for opener, closer in HTML_SKIPS:
            if not text.startswith(opener, lt):
                continue
            if opener != "<!" or text[lt + 2 : lt + 3] in ASCII_LETTERS:
                end = _find(text, closer, lt + len(opener), cache)
                pos = pos if end == -1 else end + len(closer)
            break


def _strip_inline_code(line: str) -> str:
    """Replace inline code spans with spaces, keeping newlines, in linear time with the scanner's rules."""
    if "`" not in line:
        return line
    out: list[str] = []
    text_pos = 0
    for kind, start, end in _inline_tokens(line):
        if kind == "code":
            out.append(line[text_pos:start])
            out.append(NOT_NEWLINE_RE.sub(" ", line[start:end]))
            text_pos = end
    out.append(line[text_pos:])
    return "".join(out)


def _scan_paragraph(
    lines: list[str], first_line: int, path: Path, findings: list[Finding]
) -> tuple[int, list[str]] | None:
    """Check HTML comments in one paragraph, letting code spans cross its line breaks.

    Return the opening line and body of a comment left open at the paragraph end, else None.
    """
    text = "\n".join(lines)
    starts = list(accumulate((len(line) + 1 for line in lines[:-1]), initial=0))
    for kind, start, end in _inline_tokens(text):
        line_number = first_line + bisect_right(starts, start - 4) - 1
        if kind == "open":
            return line_number, [text[start:]]
        if kind == "comment":
            _check_html_comment(text[start:end], path, line_number, findings)
    return None


def _table_cells(line: str) -> tuple[list[str], bool]:
    """Split a GFM table row on pipes not preceded by a backslash, before code spans, minus outer pipes.

    As in cmark-gfm (``escaped_char = [\\][|]``), any backslash before ``|`` keeps it in the cell.
    """
    text = line.strip(" \t")
    bars = [i for i, char in enumerate(text) if char == "|" and not (i > 0 and text[i - 1] == "\\")]
    edges = [-1, *bars, len(text)]
    cells = [text[a + 1 : b].strip(" \t") for a, b in zip(edges, edges[1:])]
    if bars and bars[-1] == len(text) - 1:
        cells.pop()
    if bars and bars[0] == 0:
        cells.pop(0)
    return cells, bool(bars)


def _is_table_start(line: str, row: tuple[int, str, bool]) -> bool:
    """Return True when ``row`` is a GFM delimiter row matching header ``line``'s cell count."""
    if row[2] or "-" not in row[1] or not set(row[1]) <= set(" \t|:-") or INTERRUPT_RE.match(row[1]):
        return False
    if row[1][:4].expandtabs(4)[:4] == "    ":
        return False
    delims, delim_bars = _table_cells(row[1])
    head, head_bars = _table_cells(line)
    return bool(delims) and len(head) == len(delims) and (head_bars or delim_bars) and all(
        TABLE_DELIM_RE.fullmatch(cell) for cell in delims
    )


def _scan_table_row(line: str, line_number: int, path: Path, findings: list[Finding], stripped: dict[int, str]) -> None:
    """Check each table cell alone, including a comment left open in a cell, and record stripped cells."""
    cells = _table_cells(line)[0]
    stripped[line_number] = " | ".join(map(_strip_inline_code, cells))
    for cell in cells:
        tail = _scan_paragraph([cell], line_number, path, findings)
        if tail is not None:
            _check_html_comment(tail[1][0], path, line_number, findings)


def _scan_raw_html(line: str, line_number: int, path: Path, findings: list[Finding]) -> list[str] | None:
    """Check raw HTML comments in one HTML block line; return the body of a comment left open."""
    pos = line.find("<!--")
    while pos != -1:
        if line.startswith(("<!-->", "<!--->"), pos):
            pos = line.find("<!--", pos + 5)
            continue
        close = line.find("-->", pos + 4)
        if close == -1:
            return [line[pos + 4 :]]
        _check_html_comment(line[pos + 4 : close], path, line_number, findings)
        pos = line.find("<!--", close + 3)
    return None


def _scan_markdown_comments(
    lines: list[tuple[int, str, bool]],
    path: Path,
    findings: list[Finding],
    stripped: dict[int, str] | None = None,
) -> None:
    """Check HTML comments outside fenced and indented code; ``lines`` holds (number, text, fenced) rows.

    Open blockquotes and list items are tracked across lines, so container-first lines start or join
    paragraphs, while leaf blocks scan alone, HTML blocks (types 1 through 7) scan raw HTML, and GFM
    table cells scan cell by cell. ``stripped`` receives unfenced lines with inline code blanked.
    """
    para: list[tuple[int, str, str]] = []
    html: str | None = None
    active: list[tuple[str, int, bool]] = []
    html_tokens = table_tokens = comment_tokens = active
    fence_state: tuple[str, int] | None = None
    fence_depth = 0
    in_table = False
    comment_start: int | None = None
    comment_parts: list[str] = []
    comment_from_html = False
    rows = [*lines, (0, "", True)]
    delim, out = -1, {} if stripped is None else stripped
    for idx, (line_number, line, inside) in enumerate(rows):
        blank = not line.strip(" \t")
        prev_active = list(active)
        kept, rest, col = _walk_containers(line, prev_active)
        all_matched = kept == len(prev_active)
        if html and (
            inside
            or (h_inner := _match_containers(line, html_tokens)) is None
            or (html == "blank" and not h_inner.strip(" \t"))
        ):
            html = None
            if comment_start is not None and comment_from_html:
                _check_html_comment("\n".join(comment_parts), path, comment_start, findings)
                comment_start = None
                comment_from_html = False
        if comment_start is not None and not comment_from_html and (
            inside or _match_containers(line, comment_tokens) is None
        ):
            _check_html_comment("\n".join(comment_parts), path, comment_start, findings)
            comment_start = None
        if in_table and not inside:
            row = _match_containers(line, table_tokens)
            if row is not None and not _breaks_table(row, idx != delim):
                _scan_table_row(row, line_number, path, findings, out)
                active = list(table_tokens)
                continue
        in_table = False
        if inside:
            if fence_state is not None and kept < fence_depth:
                fence_state = None
                fence_depth = 0
            if fence_state is None:
                allow_any_list = (not para) or (not all_matched)
                new, inner, inner_col = _peel_containers(rest, col, MAX_DEPTH - kept, allow_any_list=allow_any_list)
                active = [(k, w, False) for k, w, _ in prev_active[:kept]] + [(k, w, False) for k, w, _ in new]
                fence_state, _ = fence_transition(_expand_leading_tabs(inner, inner_col), None)
                fence_depth = len(active) if fence_state is not None else 0
            else:
                fence_state, _ = fence_transition(_expand_leading_tabs(rest, col), fence_state)
                active = [(k, w, False) for k, w, _ in prev_active[:kept]]
                if fence_state is None:
                    fence_depth = 0
            if para:
                texts = [text for _, _, text in para]
                tail = _scan_paragraph(texts, para[0][0], path, findings)
                for (number, item_prefix, _), clean in zip(para, _strip_inline_code("\n".join(texts)).split("\n")):
                    out[number] = item_prefix + clean
                para = []
                if tail is not None:
                    _check_html_comment("\n".join(tail[1]), path, tail[0], findings)
            continue
        fence_state = None
        fence_depth = 0
        if comment_start is None and html is None:
            allow_any_list = (not para) or (not all_matched)
            new, inner, inner_col = _peel_containers(rest, col, MAX_DEPTH - kept, allow_any_list=allow_any_list)
        else:
            new, inner, inner_col = [], rest, col
        prefix = (
            line[: len(line) - len(inner)]
            if inner and line.endswith(inner)
            else (line if not inner else " " * inner_col)
        )
        inner_exp = _expand_leading_tabs(inner, inner_col)
        inner_blank = not inner_exp.strip(" \t")
        has_content = not inner_blank or bool(new)
        active = [(k, w, False) if has_content else (k, w, e) for k, w, e in prev_active[:kept]] + new
        at_cap = len(active) >= MAX_DEPTH
        if html is None and comment_start is None and not at_cap:
            started = html_block_start(inner_exp, allow_type7=(not para or bool(new)), include_comment=False)
            if started is not None:
                html = started
                html_tokens = active
        block_html = (html is not None) or at_cap
        is_comment_start = (not block_html and comment_start is None) and bool(HTML_COMMENT_RE.match(inner_exp))
        is_setext = bool(para) and all_matched and not new and bool(SETEXT_RE.match(inner_exp))
        is_leaf = (not block_html) and bool(LEAF_START_RE.match(inner_exp) or is_setext)
        indented_new = (not para or bool(new)) and not inner_blank and not block_html and (
            _dedent_cols(inner_exp, 4, 0) is not None
        )
        lazy_para = (
            bool(para)
            and not all_matched
            and not new
            and not blank
            and not inner_blank
            and not block_html
            and not is_leaf
            and not is_comment_start
        )
        next_row = rows[idx + 1] if idx + 1 < len(rows) else (0, "", True)
        if not (block_html or next_row[2] or comment_start is not None or is_leaf or is_comment_start or indented_new):
            next_inner = _match_containers(next_row[1], active)
            in_table = not _breaks_table(inner_exp, bool(new)) and next_inner is not None and _is_table_start(
                inner_exp, (next_row[0], next_inner, False)
            )
            table_tokens = active
        if lazy_para and not in_table:
            active = prev_active
        if para and (blank or inner_blank or block_html or bool(new) or is_leaf or is_comment_start or in_table):
            texts = [text for _, _, text in para]
            tail = _scan_paragraph(texts, para[0][0], path, findings)
            for (number, item_prefix, _), clean in zip(para, _strip_inline_code("\n".join(texts)).split("\n")):
                out[number] = item_prefix + clean
            para = []
            if tail is not None:
                _check_html_comment("\n".join(tail[1]), path, tail[0], findings)
        if in_table:
            delim = idx + 1
            if comment_start is not None:
                _check_html_comment("\n".join(comment_parts), path, comment_start, findings)
                comment_start = None
                comment_from_html = False
            _scan_table_row(inner_exp, line_number, path, findings, out)
            continue
        in_html = block_html
        if html and html != "blank" and html_block_closes(html, inner_exp):
            html = None
        head = ""
        standalone = is_leaf or is_comment_start
        if comment_start is not None:
            close_idx = inner_exp.find("-->")
            if close_idx == -1:
                comment_parts.append(inner_exp)
                continue
            comment_parts.append(inner_exp[:close_idx])
            _check_html_comment("\n".join(comment_parts), path, comment_start, findings)
            comment_start, comment_from_html, head, prefix, inner_exp, standalone = (
                None, False, prefix + inner_exp[: close_idx + 3], "", inner_exp[close_idx + 3 :], True
            )
        if in_html:
            tail_parts = _scan_raw_html(inner_exp if head else line, line_number, path, findings)
            if tail_parts is not None:
                comment_start, comment_parts = line_number, tail_parts
                comment_tokens, comment_from_html = html_tokens, True
            continue
        if blank or inner_blank:
            continue
        if not para and _dedent_cols(inner_exp, 4, 0) is not None and not head:
            continue
        if standalone:
            out[line_number] = head + prefix + _strip_inline_code(inner_exp)
            tail = _scan_paragraph([inner_exp], line_number, path, findings)
            if tail is not None:
                if is_comment_start:
                    comment_start, comment_parts = tail
                    comment_tokens, comment_from_html = active, False
                else:
                    _check_html_comment("\n".join(tail[1]), path, tail[0], findings)
        else:
            para.append((line_number, prefix, inner_exp))
    if comment_start is not None:
        _check_html_comment("\n".join(comment_parts), path, comment_start, findings)


def strip_markdown_inline_code(lines: list[tuple[int, str, bool]]) -> Iterator[tuple[int, str]]:
    """Yield (number, text) for unfenced rows with code spans blanked as the comment scanner pairs them.

    Paragraph spans may cross lines, and GFM table rows are blanked cell by cell.
    """
    stripped: dict[int, str] = {}
    _scan_markdown_comments(lines, Path(), [], stripped=stripped)
    for line_number, line, inside in lines:
        if not inside:
            yield line_number, stripped.get(line_number, line)


def _check_html_comment(body: str, path: Path, start_line: int, findings: list[Finding]) -> None:
    ws_count = sum(char.isspace() for char in body)
    if body.count("\n") >= 8 or HTML_SPACE_RUN_RE.search(body) or (len(body) >= 120 and ws_count / len(body) > 0.75):
        add(findings, "warning", "html-comment-padding",
            "Markdown HTML comment contains large hidden whitespace padding", path, start_line)
    if HTML_INSTRUCTION_RE.search(body):
        add(findings, "warning", "html-comment-instruction",
            "Markdown HTML comment contains operational instruction text", path, start_line)
