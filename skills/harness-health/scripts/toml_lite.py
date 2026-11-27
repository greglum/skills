#!/usr/bin/env python3
"""Minimal validating Python 3.10 stdlib TOML parser for harness config inspection."""

from __future__ import annotations

import re
from datetime import date as dt_date
from datetime import datetime as dt_datetime
from datetime import time as dt_time
from typing import Any

MAX_DEPTH = 64
BARE_KEY_RE = re.compile(r"[A-Za-z0-9_-]+")
INT_RE = re.compile(
    r"^[+-]?(?:0|[1-9](?:_?[0-9])*)$|^0x[0-9A-Fa-f](?:_?[0-9A-Fa-f])*$"
    r"|^0o[0-7](?:_?[0-7])*$|^0b[01](?:_?[01])*$"
)
FLOAT_RE = re.compile(
    r"^[+-]?(?:0|[1-9](?:_?[0-9])*)(?:\.[0-9](?:_?[0-9])*(?:[eE][+-]?[0-9](?:_?[0-9])*)?"
    r"|[eE][+-]?[0-9](?:_?[0-9])*)$|^[+-]?(?:inf|nan)$"
)
DATETIME_RE = re.compile(
    r"^(\d{4}-\d{2}-\d{2})(?:[Tt ](\d{2}:\d{2}:\d{2})(?:\.(\d+))?(?:([Zz])|([+-]\d{2}:\d{2}))?)?$"
)
TIME_RE = re.compile(r"^(\d{2}:\d{2}:\d{2})(?:\.(\d+))?$")
TIME_CONT_RE = re.compile(r"\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:[Zz]|[+-]\d{2}:\d{2})?")
HEX_RE = re.compile(r"^[0-9A-Fa-f]+$")
SIMPLE_ESCAPES = {
    "b": "\b",
    "t": "\t",
    "n": "\n",
    "f": "\f",
    "r": "\r",
    '"': '"',
    "\\": "\\",
}


def _bad_ctrl(ch: str) -> bool:
    code = ord(ch)
    return (code < 0x20 and ch != "\t") or code == 0x7F


class _Parser:
    def __init__(self, text: str) -> None:
        self.text = text.replace("\r\n", "\n")
        self.n = len(self.text)
        self.pos = 0
        self.depth = 0
        self.defined_tables: set[int] = set()
        self.closed_tables: set[int] = set()
        self.dotted_tables: set[int] = set()
        self.static_arrays: set[int] = set()

    def error(self, msg: str) -> ValueError:
        line = self.text.count("\n", 0, self.pos) + 1
        return ValueError(f"TOML line {line}: {msg}")

    def _skip_hspace(self) -> None:
        while self.pos < self.n and self.text[self.pos] in " \t":
            self.pos += 1

    def _consume_comment(self) -> None:
        self.pos += 1
        while self.pos < self.n and self.text[self.pos] != "\n":
            ch = self.text[self.pos]
            if _bad_ctrl(ch):
                raise self.error("control character in TOML comment")
            self.pos += 1
        if self.pos < self.n and self.text[self.pos] == "\n":
            self.pos += 1

    def _skip_ws_and_comments(self) -> None:
        while self.pos < self.n:
            ch = self.text[self.pos]
            if ch in " \t\n":
                self.pos += 1
            elif ch == "#":
                self._consume_comment()
            elif _bad_ctrl(ch):
                raise self.error("unexpected control character")
            else:
                break

    def _expect_line_end(self) -> None:
        self._skip_hspace()
        if self.pos >= self.n:
            return
        ch = self.text[self.pos]
        if ch == "#":
            self._consume_comment()
            return
        if ch == "\n":
            self.pos += 1
            return
        raise self.error(f"unexpected trailing character {ch!r}")

    def _read_escape(self) -> str:
        if self.pos >= self.n:
            raise self.error("unterminated escape sequence")
        esc = self.text[self.pos]
        self.pos += 1
        if esc in SIMPLE_ESCAPES:
            return SIMPLE_ESCAPES[esc]
        if esc in ("u", "U"):
            width = 4 if esc == "u" else 8
            hex_part = self.text[self.pos : self.pos + width]
            if len(hex_part) != width or not HEX_RE.fullmatch(hex_part):
                raise self.error("invalid unicode escape")
            cp = int(hex_part, 16)
            if 0xD800 <= cp <= 0xDFFF or cp > 0x10FFFF:
                raise self.error("unicode surrogate in string")
            self.pos += width
            return chr(cp)
        raise self.error(f"invalid escape \\{esc}")

    def _read_basic_str(self) -> str:
        self.pos += 1
        out: list[str] = []
        while self.pos < self.n:
            ch = self.text[self.pos]
            if ch == '"':
                self.pos += 1
                return "".join(out)
            if ch == "\n" or _bad_ctrl(ch):
                raise self.error("invalid character in basic string")
            if ch == "\\":
                self.pos += 1
                out.append(self._read_escape())
            else:
                out.append(ch)
                self.pos += 1
        raise self.error("unterminated basic string")

    def _read_literal_str(self) -> str:
        self.pos += 1
        out: list[str] = []
        while self.pos < self.n:
            ch = self.text[self.pos]
            if ch == "'":
                self.pos += 1
                return "".join(out)
            if ch == "\n" or _bad_ctrl(ch):
                raise self.error("invalid character in literal string")
            out.append(ch)
            self.pos += 1
        raise self.error("unterminated literal string")

    def _read_ml_basic(self) -> str:
        self.pos += 3
        if self.pos < self.n and self.text[self.pos] == "\n":
            self.pos += 1
        out: list[str] = []
        while self.pos < self.n:
            if self.text.startswith('"""', self.pos):
                run = 3
                while self.pos + run < self.n and self.text[self.pos + run] == '"' and run < 5:
                    run += 1
                out.append('"' * (run - 3))
                self.pos += run
                return "".join(out)
            ch = self.text[self.pos]
            if ch == "\\":
                self.pos += 1
                if self.pos < self.n and self.text[self.pos] in " \t\n":
                    save = self.pos
                    while self.pos < self.n and self.text[self.pos] in " \t":
                        self.pos += 1
                    if self.pos < self.n and self.text[self.pos] == "\n":
                        while self.pos < self.n and self.text[self.pos] in " \t\n":
                            self.pos += 1
                        continue
                    self.pos = save
                out.append(self._read_escape())
            elif ch != "\n" and _bad_ctrl(ch):
                raise self.error("control character in multiline basic string")
            else:
                out.append(ch)
                self.pos += 1
        raise self.error("unterminated multiline basic string")

    def _read_ml_literal(self) -> str:
        self.pos += 3
        if self.pos < self.n and self.text[self.pos] == "\n":
            self.pos += 1
        out: list[str] = []
        while self.pos < self.n:
            if self.text.startswith("'''", self.pos):
                run = 3
                while self.pos + run < self.n and self.text[self.pos + run] == "'" and run < 5:
                    run += 1
                out.append("'" * (run - 3))
                self.pos += run
                return "".join(out)
            ch = self.text[self.pos]
            if ch != "\n" and _bad_ctrl(ch):
                raise self.error("control character in multiline literal string")
            out.append(ch)
            self.pos += 1
        raise self.error("unterminated multiline literal string")

    def _read_key_part(self) -> str:
        self._skip_hspace()
        if self.pos >= self.n:
            raise self.error("expected key")
        ch = self.text[self.pos]
        if ch == '"':
            if self.text.startswith('"""', self.pos):
                raise self.error("multiline string not allowed as key")
            return self._read_basic_str()
        if ch == "'":
            if self.text.startswith("'''", self.pos):
                raise self.error("multiline literal string not allowed as key")
            return self._read_literal_str()
        match = BARE_KEY_RE.match(self.text, self.pos)
        if not match:
            raise self.error(f"invalid key starting with {ch!r}")
        self.pos = match.end()
        return match.group(0)

    def _read_dotted_key(self) -> list[str]:
        parts = [self._read_key_part()]
        while True:
            self._skip_hspace()
            if self.pos < self.n and self.text[self.pos] == ".":
                self.pos += 1
                parts.append(self._read_key_part())
            else:
                return parts

    def _validate_temporal(self, token: str) -> str:
        m_dt = DATETIME_RE.fullmatch(token)
        if m_dt:
            date_part, time_part, frac, z_part, off_part = m_dt.groups()
            dt_date.fromisoformat(date_part)
            if time_part is not None:
                dt_time.fromisoformat(time_part)
                if frac:
                    frac = frac[:6].ljust(6, "0")
                norm = f"{date_part}T{time_part}" + (f".{frac}" if frac else "")
                if z_part:
                    norm += "+00:00"
                elif off_part:
                    oh, om = int(off_part[1:3]), int(off_part[4:6])
                    if oh > 23 or om > 59:
                        raise self.error(f"invalid timezone offset {off_part!r}")
                    norm += off_part
                dt_datetime.fromisoformat(norm)
            return token
        m_tm = TIME_RE.fullmatch(token)
        if m_tm:
            dt_time.fromisoformat(m_tm.group(1))
            return token
        raise self.error(f"invalid TOML value {token!r}")

    def _read_value(self) -> Any:
        self._skip_hspace()
        if self.pos >= self.n or self.text[self.pos] in "\n#":
            raise self.error("missing value after '='")
        ch = self.text[self.pos]
        if self.text.startswith('"""', self.pos):
            return self._read_ml_basic()
        if self.text.startswith("'''", self.pos):
            return self._read_ml_literal()
        if ch == '"':
            return self._read_basic_str()
        if ch == "'":
            return self._read_literal_str()
        if ch == "[":
            return self._read_array()
        if ch == "{":
            return self._read_inline_table()
        start = self.pos
        while self.pos < self.n and self.text[self.pos] not in " \t\n#,]}":
            self.pos += 1
        token = self.text[start:self.pos]
        if not token:
            raise self.error("empty value")
        if token == "true":
            return True
        if token == "false":
            return False
        if INT_RE.match(token):
            return int(token.replace("_", ""), 0)
        if FLOAT_RE.match(token):
            return float(token.replace("_", ""))
        if DATETIME_RE.fullmatch(token) and len(token) == 10 and self.pos < self.n and self.text[self.pos] == " ":
            save = self.pos
            end_t = self.pos + 1
            while end_t < self.n and self.text[end_t] not in " \t\n#,]}":
                end_t += 1
            cand = self.text[self.pos + 1 : end_t]
            if TIME_CONT_RE.fullmatch(cand):
                self.pos = end_t
                return self._validate_temporal(self.text[start:self.pos])
            self.pos = save
        return self._validate_temporal(token)

    def _read_array(self) -> list[Any]:
        self.depth += 1
        if self.depth > MAX_DEPTH:
            raise self.error("TOML array nesting exceeds maximum depth")
        self.pos += 1
        items: list[Any] = []
        try:
            while True:
                self._skip_ws_and_comments()
                if self.pos >= self.n:
                    raise self.error("unterminated array")
                if self.text[self.pos] == "]":
                    self.pos += 1
                    self.static_arrays.add(id(items))
                    return items
                items.append(self._read_value())
                self._skip_ws_and_comments()
                if self.pos >= self.n:
                    raise self.error("unterminated array")
                if self.text[self.pos] == ",":
                    self.pos += 1
                elif self.text[self.pos] != "]":
                    raise self.error("expected ',' or ']' in array")
        finally:
            self.depth -= 1

    def _read_inline_table(self) -> dict[str, Any]:
        self.depth += 1
        if self.depth > MAX_DEPTH:
            raise self.error("TOML inline table nesting exceeds maximum depth")
        self.pos += 1
        table: dict[str, Any] = {}
        try:
            self._skip_hspace()
            if self.pos < self.n and self.text[self.pos] == "}":
                self.pos += 1
                self.closed_tables.add(id(table))
                return table
            while True:
                keys = self._read_dotted_key()
                self._skip_hspace()
                if self.pos >= self.n or self.text[self.pos] != "=":
                    raise self.error("expected '=' in inline table")
                self.pos += 1
                val = self._read_value()
                _assign_path(table, keys, val, self)
                self._skip_hspace()
                if self.pos >= self.n:
                    raise self.error("unterminated inline table")
                if self.text[self.pos] == "}":
                    self.pos += 1
                    self.closed_tables.add(id(table))
                    return table
                if self.text[self.pos] == ",":
                    self.pos += 1
                    self._skip_hspace()
                    continue
                raise self.error("expected ',' or '}' in inline table")
        finally:
            self.depth -= 1

    def parse(self) -> dict[str, Any]:
        root: dict[str, Any] = {}
        cur = root
        while True:
            self._skip_ws_and_comments()
            if self.pos >= self.n:
                return root
            if self.text.startswith("[[", self.pos):
                self.pos += 2
                path = self._read_dotted_key()
                self._skip_hspace()
                if not self.text.startswith("]]", self.pos):
                    raise self.error("expected ']]' closing array table header")
                self.pos += 2
                self._expect_line_end()
                cur = _open_array_table(root, path, self)
            elif self.text[self.pos] == "[":
                self.pos += 1
                path = self._read_dotted_key()
                self._skip_hspace()
                if self.pos >= self.n or self.text[self.pos] != "]":
                    raise self.error("expected ']' closing table header")
                self.pos += 1
                self._expect_line_end()
                cur = _open_table(root, path, self)
            else:
                path = self._read_dotted_key()
                self._skip_hspace()
                if self.pos >= self.n or self.text[self.pos] != "=":
                    raise self.error("expected '=' after key")
                self.pos += 1
                val = self._read_value()
                self._expect_line_end()
                _assign_path(cur, path, val, self)


def _walk_parent(
    node: dict[str, Any], parts: list[str], parser: _Parser, *, from_dotted: bool = False
) -> dict[str, Any]:
    cur: Any = node
    for part in parts:
        if id(cur) in parser.closed_tables:
            raise parser.error(f"cannot extend closed inline table at {part!r}")
        if part not in cur:
            nxt: dict[str, Any] = {}
            if from_dotted:
                parser.dotted_tables.add(id(nxt))
            cur[part] = nxt
            cur = nxt
        else:
            existing = cur[part]
            if isinstance(existing, list):
                if from_dotted or id(existing) in parser.static_arrays or not existing or not isinstance(existing[-1], dict):
                    raise parser.error(f"invalid array table navigation at {part!r}")
                cur = existing[-1]
            elif isinstance(existing, dict):
                if id(existing) in parser.closed_tables:
                    raise parser.error(f"cannot extend closed inline table at {part!r}")
                if from_dotted:
                    if id(existing) in parser.defined_tables:
                        raise parser.error(f"cannot extend defined table {part!r} via dotted parent")
                    parser.dotted_tables.add(id(existing))
                cur = existing
            else:
                raise parser.error(f"key {part!r} redefined as table")
    return cur


def _open_table(root: dict[str, Any], path: list[str], parser: _Parser) -> dict[str, Any]:
    parent = _walk_parent(root, path[:-1], parser)
    leaf = path[-1]
    if leaf not in parent:
        table: dict[str, Any] = {}
        parent[leaf] = table
        parser.defined_tables.add(id(table))
        return table
    existing = parent[leaf]
    if isinstance(existing, dict):
        if id(existing) in (parser.defined_tables | parser.closed_tables | parser.dotted_tables):
            raise parser.error(f"cannot redefine table {leaf!r}")
        parser.defined_tables.add(id(existing))
        return existing
    raise parser.error(f"cannot reopen {leaf!r} as table")


def _open_array_table(root: dict[str, Any], path: list[str], parser: _Parser) -> dict[str, Any]:
    parent = _walk_parent(root, path[:-1], parser)
    leaf = path[-1]
    entry: dict[str, Any] = {}
    if leaf not in parent:
        parent[leaf] = [entry]
        return entry
    existing = parent[leaf]
    if isinstance(existing, list) and id(existing) not in parser.static_arrays:
        existing.append(entry)
        return entry
    raise parser.error(f"cannot append to non-dynamic array {leaf!r}")


def _assign_path(target: dict[str, Any], path: list[str], value: Any, parser: _Parser) -> None:
    cur = _walk_parent(target, path[:-1], parser, from_dotted=True)
    if id(cur) in parser.closed_tables:
        raise parser.error("cannot mutate closed inline table")
    leaf = path[-1]
    if leaf in cur:
        raise parser.error(f"duplicate key {leaf!r}")
    cur[leaf] = value


def loads(text: str) -> dict[str, Any]:
    """Parse TOML text into nested Python dicts using strict stdlib logic."""
    return _Parser(text).parse()
