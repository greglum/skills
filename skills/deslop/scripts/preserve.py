#!/usr/bin/env python3
"""Compare original and revised prose for preserved facts.

Checks multiset equality of numbers, URLs, code spans, and caveat words.
Lexical equality cannot prove a semantic rewrite preserved meaning.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import stat
import sys


CLASSES = ("numbers", "urls", "code", "caveats")
NOTE = "Lexical checking cannot prove a semantic rewrite preserved meaning."

_FENCE_OPEN = re.compile(r"^( {0,3})(`{3,}|~{3,})(.*)$")
_FENCE_CLOSE = re.compile(r"^( {0,3})(`{3,}|~{3,})[ \t]*$")
_URL = re.compile(r"https?://[^\s<>`'\"]+")
_REF_DEF = re.compile(r"^[ ]{0,3}\[[^\]\n]+\]:[ \t]+(?:<([^>\n]+)>|([^\s]+))", re.MULTILINE)
_NUMBER = re.compile(
    r"(?<![A-Za-z0-9_])(?:"
    r"\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})?)?"
    r"|-?[$€£¥]\s?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?"
    r"|-?\d+(?:\.\d+)?\s?(?:USD|EUR|GBP|JPY)\b"
    r"|-?v?\d+\.\d+\.\d+(?:[-+][0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?"
    r"|-?\d+(?:\.\d+)?[eE][+-]?\d+"
    r"|-?\d{1,3}(?:,\d{3})+(?:\.\d+)?%?"
    r"|-?\d+(?:\.\d+)?(?:x\d+(?:\.\d+)?)?(?:%|(?:\s?(?:px|em|rem|pt|ms|kg|g|lb|oz|mb|gb|kb|tb|hz|khz|mhz|ghz|cm|mm|km|mi|ft)\b))?"
    r")(?![A-Za-z0-9_])",
    re.IGNORECASE,
)
_CAVEAT = re.compile(
    r"\b(?:at\s+least|at\s+most|up\s+to|approximately|cannot|only|never|unless|except|about|might|must|may|not)\b",
    re.IGNORECASE,
)


def _line_starts(text: str) -> list[int]:
    starts = [0]
    for index, char in enumerate(text):
        if char == "\n":
            starts.append(index + 1)
    return starts


def _line_of(starts: list[int], offset: int) -> int:
    lo, hi = 0, len(starts) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if starts[mid] <= offset:
            lo = mid + 1
        else:
            hi = mid - 1
    return hi + 1


def _line_spans(text: str) -> list[tuple[int, int]]:
    spans: list[tuple[int, int]] = []
    start = 0
    for index, char in enumerate(text):
        if char == "\n":
            spans.append((start, index + 1))
            start = index + 1
    if start <= len(text):
        spans.append((start, len(text)))
    return spans


def _overlaps(spans: list[tuple[int, int]], start: int, end: int) -> bool:
    return any(start < stop and end > begin for begin, stop in spans)


def _fenced_regions(text: str) -> list[tuple[int, int, str]]:
    """Return (occupy_start, occupy_end, code_body) for each fenced block."""
    lines = _line_spans(text)
    regions: list[tuple[int, int, str]] = []
    index = 0
    while index < len(lines):
        start, end = lines[index]
        opener = _FENCE_OPEN.match(text[start:end].rstrip("\r\n"))
        if not opener:
            index += 1
            continue
        marker = opener.group(2)
        char = marker[0]
        min_len = len(marker)
        close_at = None
        for cursor in range(index + 1, len(lines)):
            cstart, cend = lines[cursor]
            closer = _FENCE_CLOSE.match(text[cstart:cend].rstrip("\r\n"))
            if (
                closer
                and set(closer.group(2)) == {char}
                and len(closer.group(2)) >= min_len
            ):
                close_at = cursor
                break
        if close_at is None:
            content_start = lines[index + 1][0] if index + 1 < len(lines) else len(text)
            regions.append((start, len(text), text[content_start:]))
            break
        content_start = lines[index + 1][0] if close_at > index + 1 else lines[close_at][0]
        if close_at == index + 1:
            body = ""
        else:
            body = text[content_start:lines[close_at][0]]
        regions.append((start, lines[close_at][1], body))
        index = close_at + 1
    return regions


def _code_body(content: str) -> str:
    if content.endswith("\n"):
        return content[:-1]
    return content


def _trim_url(token: str) -> str:
    cleaned = token.rstrip(".,;:!?")
    while cleaned.endswith(")") and cleaned.count(")") > cleaned.count("("):
        cleaned = cleaned[:-1].rstrip(".,;:!?")
    while cleaned.endswith("]") and cleaned.count("]") > cleaned.count("["):
        cleaned = cleaned[:-1].rstrip(".,;:!?")
    return cleaned


def _inline_code_spans(text: str, occupied: list[tuple[int, int]]) -> list[tuple[int, int, str]]:
    """Scan CommonMark backtick runs of matching length, including multiline spans."""
    spans: list[tuple[int, int, str]] = []
    length = len(text)
    index = 0
    while index < length:
        if text[index] != "`":
            index += 1
            continue
        run_end = index
        while run_end < length and text[run_end] == "`":
            run_end += 1
        tick_len = run_end - index
        if _overlaps(occupied, index, run_end):
            index = run_end
            continue
        cursor = run_end
        closed: int | None = None
        while cursor < length:
            if text[cursor] != "`":
                cursor += 1
                continue
            close_end = cursor
            while close_end < length and text[close_end] == "`":
                close_end += 1
            if close_end - cursor == tick_len:
                closed = cursor
                break
            cursor = close_end
        if closed is None:
            index = run_end
            continue
        end = closed + tick_len
        if _overlaps(occupied, index, end):
            index = run_end
            continue
        body = text[run_end:closed].replace("\n", " ")
        if len(body) >= 2 and body[0] == " " and body[-1] == " " and body.strip(" "):
            body = body[1:-1]
        spans.append((index, end, body))
        index = end
    return spans


def _markdown_targets(text: str, occupied: list[tuple[int, int]]) -> list[tuple[int, int, str]]:
    """Scan Markdown link targets supporting angle brackets, backslash escapes, and balanced parens."""
    results: list[tuple[int, int, str]] = []
    length = len(text)
    index = 0
    while index < length - 1:
        pos = text.find("](", index)
        if pos == -1:
            break
        cursor = pos + 2
        while cursor < length and text[cursor] in " \t":
            cursor += 1
        if cursor >= length or text[cursor] == "\n":
            index = pos + 2
            continue
        if text[cursor] == "<":
            end = text.find(">", cursor + 1)
            if end == -1 or "\n" in text[cursor + 1 : end]:
                index = pos + 2
                continue
            raw_target = text[cursor + 1 : end]
            span_start, span_end = cursor, end + 1
        else:
            span_start = cursor
            depth = 0
            while cursor < length:
                ch = text[cursor]
                if ch == "\\" and cursor + 1 < length:
                    cursor += 2
                    continue
                if ch in " \t\n":
                    break
                if ch == "(":
                    depth += 1
                elif ch == ")":
                    if depth == 0:
                        break
                    depth -= 1
                cursor += 1
            span_end = cursor
            raw_target = text[span_start:span_end]
        if raw_target and not _overlaps(occupied, span_start, span_end):
            results.append((span_start, span_end, raw_target))
        index = max(pos + 2, span_end)
    return results


def extract(text: str) -> dict[str, list[tuple[str, int]]]:
    """Pull normalized tokens and 1-based lines for each checked class."""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    starts = _line_starts(normalized)
    occupied: list[tuple[int, int]] = []
    code: list[tuple[str, int]] = []
    for begin, end, body in _fenced_regions(normalized):
        occupied.append((begin, end))
        token = _code_body(body)
        if token:
            code.append((token, _line_of(starts, begin)))
    for begin, end, body in _inline_code_spans(normalized, occupied):
        occupied.append((begin, end))
        if body:
            code.append((body, _line_of(starts, begin)))

    candidates: list[tuple[int, int, str]] = []
    for begin, end, target in _markdown_targets(normalized, occupied):
        candidates.append((begin, end, target))
    for match in _REF_DEF.finditer(normalized):
        group_index = 1 if match.group(1) is not None else 2
        begin, end = match.span(group_index)
        target = match.group(group_index)
        if target and not _overlaps(occupied, begin, end):
            candidates.append((begin, end, target))
    for match in _URL.finditer(normalized):
        if _overlaps(occupied, match.start(), match.end()):
            continue
        trimmed = _trim_url(match.group(0))
        if trimmed:
            candidates.append((match.start(), match.start() + len(trimmed), trimmed))
    candidates.sort(key=lambda item: (item[0], item[0] - item[1]))
    urls: list[tuple[str, int]] = []
    accepted: list[tuple[int, int]] = []
    for begin, end, token in candidates:
        if _overlaps(accepted, begin, end):
            continue
        accepted.append((begin, end))
        urls.append((token, _line_of(starts, begin)))
    occupied.extend(accepted)

    numbers: list[tuple[str, int]] = []
    for match in _NUMBER.finditer(normalized):
        if _overlaps(occupied, match.start(), match.end()):
            continue
        token = re.sub(r"\s+", "", match.group(0)).lower()
        numbers.append((token, _line_of(starts, match.start())))

    caveats: list[tuple[str, int]] = []
    for match in _CAVEAT.finditer(normalized):
        if _overlaps(occupied, match.start(), match.end()):
            continue
        token = re.sub(r"\s+", " ", match.group(0).lower())
        caveats.append((token, _line_of(starts, match.start())))

    return {"numbers": numbers, "urls": urls, "code": code, "caveats": caveats}


def _surplus(original: list[tuple[str, int]], revised: list[tuple[str, int]]) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    """Return removed and added token occurrences, ignoring line moves of equal counts."""
    remaining: dict[str, int] = {}
    for token, _line in revised:
        remaining[token] = remaining.get(token, 0) + 1
    removed: list[dict[str, object]] = []
    for token, line in original:
        if remaining.get(token, 0) > 0:
            remaining[token] -= 1
        else:
            removed.append({"token": token, "line": line})
    available: dict[str, int] = {}
    for token, _line in original:
        available[token] = available.get(token, 0) + 1
    added: list[dict[str, object]] = []
    for token, line in revised:
        if available.get(token, 0) > 0:
            available[token] -= 1
        else:
            added.append({"token": token, "line": line})
    return removed, added


def compare(original_path: Path, revised_path: Path, original: str, revised: str) -> dict[str, object]:
    """Build the preservation report for two already-loaded texts."""
    left = extract(original)
    right = extract(revised)
    drift: dict[str, dict[str, list[dict[str, object]]]] = {}
    ok = True
    for name in CLASSES:
        removed, added = _surplus(left[name], right[name])
        if removed or added:
            ok = False
        drift[name] = {"removed": removed, "added": added}
    return {
        "semantic_reword_checked": False,
        "note": NOTE,
        "ok": ok,
        "original": str(original_path),
        "revised": str(revised_path),
        "drift": drift,
    }


def _show(token: str) -> str:
    return token.replace("\\", "\\\\").replace("\n", "\\n")


def format_report(report: dict[str, object]) -> str:
    """Render a one-line-per-token report."""
    lines = [
        "semantic_reword_checked: false",
        str(report["note"]),
    ]
    drift = report["drift"]
    if not isinstance(drift, dict):
        raise ValueError("report drift must be an object")
    for name in CLASSES:
        bucket = drift[name]
        removed = bucket["removed"]
        added = bucket["added"]
        if not removed and not added:
            lines.append(f"{name}: match")
            continue
        lines.append(f"{name}: drift")
        for item in removed:
            lines.append(f"  removed line {item['line']}: {_show(str(item['token']))}")
        for item in added:
            lines.append(f"  added line {item['line']}: {_show(str(item['token']))}")
    return "\n".join(lines) + "\n"


def read_text(path: Path) -> str:
    """Read UTF-8 prose via O_NOFOLLOW|O_NONBLOCK, refusing symlinks and non-regular files."""
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    fd = -1
    try:
        fd = os.open(path, flags)
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise OSError(f"cannot read file: {path}")
        with os.fdopen(fd, "rb") as handle:
            fd = -1
            data = handle.read()
    except OSError as exc:
        message = str(exc)
        if message.startswith("cannot read file:"):
            raise
        raise OSError(f"cannot read file: {path}") from exc
    finally:
        if fd >= 0:
            os.close(fd)
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise OSError(f"cannot read file: {path}") from exc


def main(argv: list[str] | None = None) -> int:
    """CLI entry. Exit 0 on a match, 1 on token drift, 2 on usage or a missing file."""
    parser = argparse.ArgumentParser(prog="preserve.py", description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("revised", type=Path)
    parser.add_argument("--json", action="store_true", help="print the report as JSON")
    args = parser.parse_args(argv)
    try:
        original = read_text(args.original)
        revised = read_text(args.revised)
    except OSError as exc:
        print(f"preserve.py: {exc}", file=sys.stderr)
        return 2
    report = compare(args.original, args.revised, original, revised)
    if args.json:
        json.dump(report, sys.stdout, indent=2, ensure_ascii=False)
        sys.stdout.write("\n")
    else:
        sys.stdout.write(format_report(report))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
