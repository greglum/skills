"""Language-specific comment scanners and directive exemptions."""

from __future__ import annotations

from dataclasses import dataclass
import io
from pathlib import Path
import tokenize

SPECIAL_FILES = {".githooks/pre-commit"}
JS_SUFFIXES = {".js", ".ts", ".mjs", ".cjs"}

HASH_DIRECTIVES = (
    "noqa", "type: ignore", "pragma: no cover", "ruff:", "pylint:", "mypy:",
    "pyright:", "fmt:", "isort:", "shellcheck", "-*-", "coding:",
)
EXACT_HASH_DIRECTIVES = (
    "actionlint:ignore", "actionlint:ignore-next-line",
    "actionlint-ignore", "actionlint-ignore-next-line",
)
SLASH_DIRECTIVES = ("eslint-disable", "@ts-", "prettier-ignore", "biome-ignore")
BLOCK_DIRECTIVES = ("eslint-disable", "istanbul ignore", "c8 ignore", "v8 ignore")

REGEX_PREFIX_KEYWORDS = {
    "await", "case", "default", "delete", "do", "else", "export", "extends",
    "in", "instanceof", "new", "of", "return", "throw", "typeof", "void", "yield",
}
REGEX_PREFIX_OPS = set("([{:;,?=!~&|^+-*/%<>")
SH_BOUNDARY_CHARS = set(" \t\r\n;|&()<>")
SH_LITERAL_HASH_SCOPES = ("param", "arith", "arith_p")
SH_EXPANSION_SCOPES = (*SH_LITERAL_HASH_SCOPES, "arith_d")
SH_CASE_SCOPES = ("cmd", "cmd_p", "case")
SH_KEYWORD_LEADS = ("then", "do", "else", "!", "{")


@dataclass(frozen=True)
class CommentFinding:
    """A single comment found in a source file."""

    line: int
    end_line: int
    col: int
    text: str
    standalone_lines: int
    is_inline: bool
    exempt: bool


def _split_lf_lines(text: str) -> list[str]:
    """Split on LF only, so line indexes match the scanners' newline counting."""
    if not text:
        return []
    if text.endswith("\n"):
        text = text[:-1]
    return [line[:-1] if line.endswith("\r") else line for line in text.split("\n")]


def file_kind(rel_path: str) -> str | None:
    """Return the scanner kind for a code file, or None when unsupported."""
    if rel_path in SPECIAL_FILES:
        return "sh"
    suffix = Path(rel_path).suffix
    if suffix == ".py":
        return "py"
    if suffix == ".sh":
        return "sh"
    if suffix in JS_SUFFIXES:
        return "js"
    return None


def _matches_directive(body: str, prefixes: tuple[str, ...]) -> bool:
    for prefix in prefixes:
        if prefix.endswith((":", "-")):
            if body.startswith(prefix):
                return True
        elif body == prefix:
            return True
        elif body.startswith(prefix):
            next_char = body[len(prefix)]
            if not (next_char.isalnum() or next_char == "_"):
                return True
    return False


def _matches_exact_token(body: str, tokens: tuple[str, ...]) -> bool:
    for token in tokens:
        if body == token or (body.startswith(token) and body[len(token)] in (" ", "\t")):
            return True
    return False


def is_exempt_comment(text: str, line: int, kind: str) -> bool:
    """Return True when a comment is a line-1 shebang or an allowed tool directive."""
    if kind in ("py", "sh") and line == 1 and text.startswith("#!"):
        return True
    if kind in ("py", "sh"):
        body = text[1:].lstrip()
        return _matches_exact_token(body, EXACT_HASH_DIRECTIVES) or _matches_directive(body, HASH_DIRECTIVES)
    if text.startswith("//"):
        return _matches_directive(text[2:].lstrip(), SLASH_DIRECTIVES)
    if text.startswith("/*"):
        body = text[2:-2] if text.endswith("*/") else text[2:]
        return _matches_directive(body.strip(), BLOCK_DIRECTIVES)
    return False


def _line_offsets(text: str) -> list[int]:
    offsets = [0]
    for idx, ch in enumerate(text):
        if ch == "\n":
            offsets.append(idx + 1)
    return offsets


def _pos_to_line_col(offsets: list[int], pos: int) -> tuple[int, int]:
    lo, hi = 0, len(offsets) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if offsets[mid] <= pos:
            lo = mid + 1
        else:
            hi = mid - 1
    return hi + 1, pos - offsets[hi]


def _single_line_layout(lines: list[str], line: int, col: int, end_col: int | None = None) -> tuple[int, bool]:
    line_text = lines[line - 1]
    before_blank = line_text[:col].strip() == ""
    after_blank = True if end_col is None else line_text[end_col:].strip() == ""
    return (1, False) if (before_blank and after_blank) else (0, True)


def _block_layout(lines: list[str], start_line: int, start_col: int, end_line: int, end_col: int) -> tuple[int, bool]:
    if end_line > len(lines):
        end_line = len(lines)
        end_col = len(lines[-1]) if lines else 0
    if start_line == end_line:
        return _single_line_layout(lines, start_line, start_col, end_col)
    first_blank = lines[start_line - 1][:start_col].strip() == ""
    last_blank = lines[end_line - 1][end_col:].strip() == ""
    standalone = max(0, end_line - start_line - 1) + int(first_blank) + int(last_blank)
    return standalone, not (first_blank and last_blank)


def scan_python(text: str) -> list[CommentFinding]:
    """Extract Python comments using tokenize so docstrings and strings are ignored."""
    lines = _split_lf_lines(text)
    findings: list[CommentFinding] = []
    for tok in tokenize.generate_tokens(io.StringIO(text).readline):
        if tok.type != tokenize.COMMENT:
            continue
        line, col = tok.start
        standalone_lines, is_inline = _single_line_layout(lines, line, col)
        findings.append(CommentFinding(
            line, line, col, tok.string, standalone_lines, is_inline, is_exempt_comment(tok.string, line, "py"),
        ))
    return findings


def _parse_heredoc_delimiter(text: str, pos: int) -> tuple[str, bool, int] | None:
    """Parse the delimiter after <<, returning (word, strips tabs, end index) or None."""
    n = len(text)
    strip_tabs = pos < n and text[pos] == "-"
    pos += int(strip_tabs)
    while pos < n and text[pos] in " \t":
        pos += 1
    if pos >= n or text[pos] in "\r\n;|&()#<>":
        return None
    parts: list[str] = []
    has_quote = False
    while pos < n and text[pos] not in " \t\r\n;|&()<>":
        ch = text[pos]
        if ch == "'":
            has_quote = True
            close = text.find(ch, pos + 1)
            if close == -1 or "\n" in text[pos + 1:close]:
                return None
            parts.append(text[pos + 1:close])
            pos = close + 1
        elif ch == '"':
            has_quote = True
            pos += 1
            while pos < n and text[pos] != '"':
                if text[pos] == "\n":
                    return None
                if text[pos] == "\\" and pos + 1 < n and text[pos + 1] in ('"', "\\", "$", "`"):
                    parts.append(text[pos + 1])
                    pos += 2
                else:
                    parts.append(text[pos])
                    pos += 1
            if pos >= n:
                return None
            pos += 1
        elif ch == "\\" and pos + 1 < n:
            if text[pos + 1] != "\n":
                parts.append(text[pos + 1])
            pos += 2
        else:
            parts.append(ch)
            pos += 1
    if not parts and not has_quote:
        return None
    return "".join(parts), strip_tabs, pos


def _skip_heredoc_bodies(text: str, start: int, queue: list[tuple[str, bool]]) -> int:
    """Return the index just past every queued heredoc body that begins at start."""
    n, i = len(text), start
    for delimiter, strip_tabs in queue:
        while i < n:
            end = text.find("\n", i)
            if end == -1:
                return n
            candidate = text[i:end].rstrip("\r")
            i = end + 1
            if (candidate.lstrip("\t") if strip_tabs else candidate) == delimiter:
                break
    return i


def _sh_keyword(text: str, i: int) -> str:
    """Return case or esac when that reserved word starts a command at i, else an empty string."""
    word = text[i:i + 4]
    if word not in ("case", "esac") or (i + 4 < len(text) and text[i + 4] not in SH_BOUNDARY_CHARS):
        return ""
    j = i
    while j > 0 and (text[j - 1] in " \t" or text[max(j - 2, 0):j] == "\\\n"):
        j -= 2 if text[j - 1] == "\n" else 1
    if j == 0 or text[j - 1] in "(;|&\n":
        return word
    k = j
    while k > 0 and text[k - 1] not in SH_BOUNDARY_CHARS:
        k -= 1
    return word if text[k:j] in SH_KEYWORD_LEADS else ""


def scan_shell(text: str) -> list[CommentFinding]:
    """Extract POSIX/Bash comments outside quotes, heredoc bodies, and expansions.

    Double quotes live on the scope stack so ${...} and $(...) nest inside them.
    A bare (( stays arithmetic until a lone ) or a word-boundary # shows it was a
    nested subshell. A # right after the ) of $(...) or $((...)) stays in the word,
    as does a # after an escaped character or a continuation that joins a word.
    Inside $(...), case ... esac is a scope so pattern ) does not close the command.
    """
    lines = _split_lf_lines(text)
    offsets = _line_offsets(text)
    findings: list[CommentFinding] = []
    n, i, state, closed_at = len(text), 0, "normal", -1
    heredocs: list[tuple[str, bool]] = []
    scopes: list[str] = []

    while i < n:
        ch = text[i]
        if state == "single":
            state = "normal" if ch == "'" else state
            i += 1
            continue
        if state == "ansi":
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            state = "normal" if ch == "'" else state
            i += 1
            continue
        top = scopes[-1] if scopes else ""
        if ch == "\\" and i + 1 < n:
            glued = text[i + 1] != "\n" or closed_at == i or (i > 0 and text[i - 1] not in SH_BOUNDARY_CHARS)
            i += 2
            closed_at = i if glued else -1
            continue
        if ch == "\n" and heredocs and top != "dq":
            i = _skip_heredoc_bodies(text, i + 1, heredocs)
            heredocs.clear()
            continue
        if text.startswith("$((", i) or (
            text.startswith("((", i) and top != "dq" and not top.startswith("arith")
        ):
            scopes.append("arith" if ch == "$" else "arith_d")
            i += 3 if ch == "$" else 2
            continue
        if text.startswith("$(", i) or text.startswith("${", i):
            scopes.append("cmd" if text[i + 1] == "(" else "param")
            i += 2
            continue
        if top == "dq":
            if ch == '"':
                scopes.pop()
            i += 1
            continue
        if ch == "}" and top == "param":
            scopes.pop()
            i += 1
            continue
        keyword = _sh_keyword(text, i) if top in SH_CASE_SCOPES and ch in "ce" else ""
        if keyword == "case":
            scopes.append("case")
            i += 4
            continue
        if keyword == "esac" and top == "case":
            scopes.pop()
            i += 4
            continue
        if ch == "(" and top in ("arith", "arith_d", "arith_p", "cmd", "cmd_p"):
            scopes.append("arith_p" if top.startswith("arith") else "cmd_p")
            i += 1
            continue
        if ch == ")" and top in ("arith", "arith_d"):
            if text.startswith("))", i):
                scopes.pop()
                i += 2
                closed_at = i if top == "arith" else -1
                continue
            if top == "arith":
                scopes[-1] = "cmd"
            else:
                scopes.pop()
            i += 1
            continue
        if ch == ")" and top in ("arith_p", "cmd", "cmd_p"):
            scopes.pop()
            i += 1
            closed_at = i if top == "cmd" else -1
            continue
        if text.startswith("$'", i) or ch in ("'", '"'):
            if ch != '"' and top == "param" and [s for s in scopes if s != "param"][-1:] == ["dq"]:
                i += 1
            elif ch == '"':
                scopes.append("dq")
                i += 1
            else:
                state = "ansi" if ch == "$" else "single"
                i += 2 if ch == "$" else 1
            continue
        if text.startswith("<<<", i):
            i += 3
            continue
        if text.startswith("<<", i) and top not in SH_EXPANSION_SCOPES:
            parsed = _parse_heredoc_delimiter(text, i + 2)
            if parsed is None:
                i += 2
                continue
            delimiter, strip_tabs, i = parsed
            heredocs.append((delimiter, strip_tabs))
            continue
        prev = text[i - 1] if i > 0 else "\n"
        if ch == "#" and top not in SH_LITERAL_HASH_SCOPES and prev in SH_BOUNDARY_CHARS and closed_at != i:
            if top == "arith_d":
                scopes.pop()
            end = text.find("\n", i)
            end = n if end == -1 else end
            comment_text = text[i:end]
            line, col = _pos_to_line_col(offsets, i)
            standalone_lines, is_inline = _single_line_layout(lines, line, col)
            findings.append(CommentFinding(
                line, line, col, comment_text, standalone_lines, is_inline, is_exempt_comment(comment_text, line, "sh"),
            ))
            i = end
            continue
        i += 1
    return findings


def _scan_js_quoted(text: str, start: int, quote: str) -> int:
    n = len(text)
    i = start + 1
    while i < n:
        ch = text[i]
        if ch == "\\" and i + 1 < n:
            i += 2
            continue
        if ch == quote or ch == "\n":
            return i + 1
        i += 1
    return n


def _try_scan_js_regex(text: str, start: int) -> int | None:
    n = len(text)
    i = start + 1
    in_class = False
    while i < n:
        ch = text[i]
        if ch in ("\n", "\r"):
            return None
        if ch == "\\":
            if i + 1 < n and text[i + 1] not in ("\n", "\r"):
                i += 2
                continue
            return None
        if ch == "[" and not in_class:
            in_class = True
        elif ch == "]" and in_class:
            in_class = False
        elif ch == "/" and not in_class:
            i += 1
            while i < n and text[i].isalpha():
                i += 1
            return i
        i += 1
    return None


def scan_js(text: str) -> list[CommentFinding]:
    """Extract // and /* */ comments outside strings, template literals, and regex literals."""
    lines = _split_lf_lines(text)
    offsets = _line_offsets(text)
    findings: list[CommentFinding] = []
    n = len(text)
    i = 0
    mode_stack: list[tuple[str, int]] = []
    can_start_regex = True

    while i < n:
        if mode_stack and mode_stack[-1][0] == "template":
            ch = text[i]
            if ch == "\\" and i + 1 < n:
                i += 2
            elif text.startswith("${", i):
                mode_stack.append(("expr", 1))
                can_start_regex = True
                i += 2
            elif ch == "`":
                mode_stack.pop()
                can_start_regex = False
                i += 1
            else:
                i += 1
            continue

        ch = text[i]
        if ch in (" ", "\t", "\r", "\n", "\f", "\v"):
            i += 1
            continue

        if text.startswith("//", i):
            end = text.find("\n", i)
            if end == -1:
                end = n
            comment_text = text[i:end]
            line, col = _pos_to_line_col(offsets, i)
            standalone_lines, is_inline = _single_line_layout(lines, line, col)
            findings.append(CommentFinding(
                line, line, col, comment_text, standalone_lines, is_inline, is_exempt_comment(comment_text, line, "js"),
            ))
            i = end
            continue

        if text.startswith("/*", i):
            close_idx = text.find("*/", i + 2)
            end = n if close_idx == -1 else close_idx + 2
            comment_text = text[i:end]
            start_line, start_col = _pos_to_line_col(offsets, i)
            end_line, end_col = _pos_to_line_col(offsets, end)
            standalone_lines, is_inline = _block_layout(lines, start_line, start_col, end_line, end_col)
            findings.append(CommentFinding(
                start_line, end_line, start_col, comment_text, standalone_lines, is_inline, is_exempt_comment(comment_text, start_line, "js"),
            ))
            i = end
            continue

        if ch in ("'", '"'):
            i = _scan_js_quoted(text, i, ch)
            can_start_regex = False
            continue
        if ch == "`":
            mode_stack.append(("template", 0))
            i += 1
            continue
        if ch == "/" and can_start_regex:
            regex_end = _try_scan_js_regex(text, i)
            if regex_end is not None:
                i = regex_end
                can_start_regex = False
                continue

        if mode_stack and mode_stack[-1][0] == "expr" and ch in ("{", "}"):
            kind, depth = mode_stack[-1]
            if ch == "{":
                mode_stack[-1] = (kind, depth + 1)
                can_start_regex = True
            elif depth == 1:
                mode_stack.pop()
            else:
                mode_stack[-1] = (kind, depth - 1)
                can_start_regex = True
            i += 1
            continue

        if text.startswith("++", i) or text.startswith("--", i):
            can_start_regex = False
            i += 2
        elif text.startswith("=>", i):
            can_start_regex = True
            i += 2
        elif ch.isalpha() or ch in ("_", "$"):
            end = i + 1
            while end < n and (text[end].isalnum() or text[end] in ("_", "$")):
                end += 1
            can_start_regex = text[i:end] in REGEX_PREFIX_KEYWORDS
            i = end
        elif ch.isdigit():
            end = i + 1
            while end < n and (text[end].isalnum() or text[end] in (".", "_")):
                end += 1
            can_start_regex = False
            i = end
        else:
            if ch in REGEX_PREFIX_OPS:
                can_start_regex = True
            elif ch in (")", "]", "}"):
                can_start_regex = False
            i += 1

    return findings


def scan_text(text: str, kind: str) -> list[CommentFinding]:
    """Scan source text for comments using the language-appropriate scanner."""
    if kind == "py":
        return scan_python(text)
    if kind == "sh":
        return scan_shell(text)
    if kind == "js":
        return scan_js(text)
    raise ValueError(f"Unsupported scanner kind: {kind}")
