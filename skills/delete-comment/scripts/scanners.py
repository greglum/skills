"""Multi-language source comment scanners and directive exemptions."""

from __future__ import annotations

import ast
import io
import tokenize
import warnings
from dataclasses import dataclass
from pathlib import Path

PYTHON_SUFFIXES = {".py", ".pyi"}
SHELL_SUFFIXES = {".sh", ".bash", ".zsh", ".ksh"}
JS_TS_SUFFIXES = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".mts", ".cts"}
GO_SUFFIXES = {".go"}
RUST_SUFFIXES = {".rs"}
C_JAVA_SUFFIXES = {".c", ".h", ".cc", ".cpp", ".cxx", ".hpp", ".hh", ".java"}
YAML_SUFFIXES = {".yaml", ".yml"}
TOML_SUFFIXES = {".toml"}
SQL_SUFFIXES = {".sql"}
HCL_SUFFIXES = {".tf", ".tfvars", ".hcl"}
DIRECTIVE_PREFIXES = (
    "noqa", "type: ignore", "pragma: no cover", "pragma: no branch", "ruff:", "pylint:",
    "mypy:", "pyright:", "fmt: off", "fmt: on", "fmt: skip", "isort:", "bandit:", "nosec",
    "coverage:", "shellcheck", "-*-", "coding:", "coding=", "eslint-disable", "eslint-enable",
    "eslint ", "global ", "exported ", "@ts-ignore", "@ts-expect-error", "@ts-nocheck",
    "@ts-check", "prettier-ignore", "biome-ignore", "oxlint-ignore", "istanbul ignore",
    "c8 ignore", "v8 ignore", "webpackchunkname", "vite-ignore", "@__pure__", "#__pure__",
    "go:generate", "go:embed", "go:build", "go:noinline", "go:linkname", "+build ", "nolint",
    "clippy::", "rustfmt::skip", "clang-format off", "clang-format on", "noinspection",
    "yamllint", "checkov:", "tfsec:", "trivy:", "tflint-ignore:", "sqlfluff:",
)
EXACT_TOKEN_DIRECTIVES = (
    "actionlint:ignore", "actionlint:ignore-next-line",
    "actionlint-ignore", "actionlint-ignore-next-line",
)


@dataclass
class CommentHit:
    file: str
    line: int
    end_line: int
    col: int
    kind: str
    inline: bool
    standalone_lines: int
    text: str
    exempted: bool


class ScanError(Exception):
    """Raised when a source file cannot be read or parsed."""


def split_lf_lines(text: str) -> list[str]:
    """Split on LF only, so line indexes match the scanners' newline counting."""
    if not text:
        return []
    if text.endswith("\n"):
        text = text[:-1]
    return [line[:-1] if line.endswith("\r") else line for line in text.split("\n")]


def is_directive(body: str) -> bool:
    """Return True when stripped comment body starts with a recognized tool directive."""
    lowered = body.lstrip().lower()
    for token in EXACT_TOKEN_DIRECTIVES:
        if lowered == token or (lowered.startswith(token) and lowered[len(token)] in (" ", "\t")):
            return True
    for prefix in DIRECTIVE_PREFIXES:
        if prefix.endswith((":", "-", " ", "=")):
            if lowered.startswith(prefix):
                return True
        elif lowered == prefix:
            return True
        elif lowered.startswith(prefix):
            next_char = lowered[len(prefix)]
            if not (next_char.isalnum() or next_char == "_"):
                return True
    return False


def detect_language(path: Path, first_line: str) -> str | None:
    """Map file extension or line-1 shebang to a supported scanner family."""
    suffix = path.suffix.lower()
    if suffix in PYTHON_SUFFIXES:
        return "python"
    if suffix in SHELL_SUFFIXES:
        return "shell"
    if suffix in JS_TS_SUFFIXES:
        return "js"
    if suffix in GO_SUFFIXES:
        return "go"
    if suffix in RUST_SUFFIXES:
        return "rust"
    if suffix in C_JAVA_SUFFIXES:
        return "c"
    if suffix in YAML_SUFFIXES:
        return "yaml"
    if suffix in TOML_SUFFIXES:
        return "toml"
    if suffix in SQL_SUFFIXES:
        return "sql"
    if suffix in HCL_SUFFIXES:
        return "hcl"
    if suffix == "" and first_line.startswith("#!"):
        head = first_line.lower()
        if "python" in head:
            return "python"
        if any(sh in head for sh in ("/sh", " sh", "bash", "zsh", "ksh")):
            return "shell"
        if any(rt in head for rt in ("node", "deno", "bun")):
            return "js"
    return None


def scan_python(rel_path: str, text: str) -> list[CommentHit]:
    """Extract Python comments with tokenize so docstrings and strings stay exempt."""
    hits: list[CommentHit] = []
    lines = split_lf_lines(text)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)
            ast.parse(text, filename=rel_path)
        tokens = tokenize.generate_tokens(io.StringIO(text).readline)
        for tok in tokens:
            if tok.type != tokenize.COMMENT:
                continue
            start_line, start_col = tok.start
            end_line, _ = tok.end
            raw = tok.string
            shebang = start_line == 1 and start_col == 0 and raw.startswith("#!")
            exempted = shebang or is_directive(raw[1:])
            before = lines[start_line - 1][:start_col] if start_line - 1 < len(lines) else ""
            inline = bool(before.strip())
            hits.append(
                CommentHit(
                    file=rel_path,
                    line=start_line,
                    end_line=end_line,
                    col=start_col,
                    kind="line",
                    inline=inline,
                    standalone_lines=0 if inline else 1,
                    text=raw,
                    exempted=exempted,
                )
            )
    except (tokenize.TokenError, IndentationError, SyntaxError) as exc:
        raise ScanError(f"{rel_path}: {exc}") from exc
    return hits


def _parse_heredoc_delimiter(text: str, pos: int) -> tuple[str, bool, int] | None:
    n = len(text)
    strip_tabs = False
    if pos < n and text[pos] == "-":
        strip_tabs = True
        pos += 1
    while pos < n and text[pos] in " \t":
        pos += 1
    if pos >= n or text[pos] in "\r\n;|&()#<>":
        return None
    parts: list[str] = []
    has_quote = False
    while pos < n:
        ch = text[pos]
        if ch in " \t\r\n;|&()<>":
            break
        if ch == "'":
            has_quote = True
            pos += 1
            while pos < n and text[pos] != "'":
                if text[pos] == "\n":
                    return None
                parts.append(text[pos])
                pos += 1
            if pos >= n:
                return None
            pos += 1
            continue
        if ch == '"':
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
            continue
        if ch == "\\" and pos + 1 < n:
            if text[pos + 1] != "\n":
                parts.append(text[pos + 1])
            pos += 2
            continue
        parts.append(ch)
        pos += 1
    if not parts and not has_quote:
        return None
    return "".join(parts), strip_tabs, pos


def _consume_heredocs(
    text: str, start: int, line: int, queue: list[tuple[str, bool]]
) -> tuple[int, int, int]:
    n, i, line_start = len(text), start, start
    for delim, strip_tabs in queue:
        while i < n:
            end_idx = text.find("\n", i)
            raw_line = text[i:] if end_idx == -1 else text[i:end_idx]
            candidate = raw_line.rstrip("\r")
            if strip_tabs:
                candidate = candidate.lstrip("\t")
            if end_idx == -1:
                i = n
                break
            i = end_idx + 1
            line += 1
            line_start = i
            if candidate == delim:
                break
        if i >= n:
            break
    return i, line, line_start


SH_BOUNDARY_CHARS = " \t\r\n;|&()<>"
SH_LITERAL_HASH_SCOPES = ("param", "arith", "arith_p")
SH_EXPANSION_SCOPES = (*SH_LITERAL_HASH_SCOPES, "arith_d")
SH_CASE_SCOPES = ("cmd", "cmd_p", "case")
SH_KEYWORD_LEADS = ("then", "do", "else", "!", "{")


def _sh_keyword(text: str, i: int) -> str:
    """Return case or esac when that reserved word starts a command at i, else an empty string."""
    word = text[i : i + 4]
    if word not in ("case", "esac") or (i + 4 < len(text) and text[i + 4] not in SH_BOUNDARY_CHARS):
        return ""
    j = i
    while j > 0 and (text[j - 1] in " \t" or text[max(j - 2, 0) : j] == "\\\n"):
        j -= 2 if text[j - 1] == "\n" else 1
    if j == 0 or text[j - 1] in "(;|&\n":
        return word
    k = j
    while k > 0 and text[k - 1] not in SH_BOUNDARY_CHARS:
        k -= 1
    return word if text[k:j] in SH_KEYWORD_LEADS else ""


def scan_shell(rel_path: str, text: str) -> list[CommentHit]:
    """Scan shell scripts for # comments outside quotes, heredocs, and expansions.

    Double quotes live on the scope stack so ${...} and $(...) nest inside them.
    A bare (( stays arithmetic until a lone ) or a word-boundary # shows it was a
    nested subshell. A # right after the ) of $(...) or $((...)) stays in the word,
    as does a # after an escaped character or a continuation that joins a word.
    Inside $(...), case ... esac is a scope so pattern ) does not close the command.
    """
    hits: list[CommentHit] = []
    lines = split_lf_lines(text)
    n, i, line, line_start, state, closed_at = len(text), 0, 1, 0, "normal", -1
    heredoc_queue: list[tuple[str, bool]] = []
    scopes: list[str] = []

    while i < n:
        ch = text[i]
        top = scopes[-1] if scopes else ""
        if ch == "\n":
            line += 1
            line_start = i + 1
            i += 1
            if state == "normal" and top != "dq" and heredoc_queue:
                i, line, line_start = _consume_heredocs(text, i, line, heredoc_queue)
                heredoc_queue.clear()
            continue
        if state == "single":
            if ch == "'":
                state = "normal"
            i += 1
            continue
        if ch == "\\" and i + 1 < n:
            glued = text[i + 1] != "\n" or closed_at == i or (i > 0 and text[i - 1] not in SH_BOUNDARY_CHARS)
            if text[i + 1] == "\n":
                line += 1
                line_start = i + 2
            i += 2
            closed_at = i if glued else -1
            continue
        if state == "ansi":
            if ch == "'":
                state = "normal"
            i += 1
            continue
        if text[i : i + 3] == "$((" or (text[i : i + 2] == "((" and top != "dq" and not top.startswith("arith")):
            scopes.append("arith" if ch == "$" else "arith_d")
            i += 3 if ch == "$" else 2
            continue
        if text[i : i + 2] in ("$(", "${"):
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
            if text[i : i + 2] == "))":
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
        if text[i : i + 2] == "$'" or ch in ("'", '"'):
            if ch != '"' and top == "param" and [s for s in scopes if s != "param"][-1:] == ["dq"]:
                i += 1
            elif ch == '"':
                scopes.append("dq")
                i += 1
            else:
                state = "ansi" if ch == "$" else "single"
                i += 2 if ch == "$" else 1
            continue
        if text[i : i + 3] == "<<<":
            i += 3
            continue
        if text[i : i + 2] == "<<" and top not in SH_EXPANSION_SCOPES:
            parsed = _parse_heredoc_delimiter(text, i + 2)
            if parsed is not None:
                delim, strip_tabs, next_i = parsed
                heredoc_queue.append((delim, strip_tabs))
                joined = text.count("\n", i, next_i)
                if joined:
                    line += joined
                    line_start = text.rfind("\n", i, next_i) + 1
                i = next_i
                continue
            i += 2
            continue
        prev = text[i - 1] if i > 0 else "\n"
        if ch == "#" and top not in SH_LITERAL_HASH_SCOPES and prev in SH_BOUNDARY_CHARS and closed_at != i:
            if top == "arith_d":
                scopes.pop()
            col = i - line_start
            end_idx = text.find("\n", i)
            end_idx = n if end_idx == -1 else end_idx
            raw = text[i:end_idx]
            shebang = line == 1 and col == 0 and raw.startswith("#!")
            before = lines[line - 1][:col] if line - 1 < len(lines) else ""
            inline = bool(before.strip())
            hits.append(
                CommentHit(
                    file=rel_path,
                    line=line,
                    end_line=line,
                    col=col,
                    kind="line",
                    inline=inline,
                    standalone_lines=0 if inline else 1,
                    text=raw,
                    exempted=shebang or is_directive(raw[1:]),
                )
            )
            i = end_idx
            continue
        i += 1
    return hits


def _block_metrics(lines: list[str], sl: int, sc: int, el: int, ec: int) -> tuple[bool, int]:
    if el > len(lines):
        el = len(lines)
        ec = len(lines[-1]) if lines else 0
    before = bool((lines[sl - 1][:sc] if sl - 1 < len(lines) else "").strip())
    after = bool((lines[el - 1][ec:] if el - 1 < len(lines) else "").strip())
    inline = before or after
    if sl == el:
        return inline, 0 if inline else 1
    return inline, (0 if before else 1) + max(0, el - sl - 1) + (0 if after else 1)


def scan_c_like(rel_path: str, text: str, lang: str) -> list[CommentHit]:
    """Forward C-like scanning to c_like_scanners without module import cycles."""
    from c_like_scanners import scan_c_like as _scan_c_like

    return _scan_c_like(rel_path, text, lang)


def scan_yaml(rel_path: str, text: str) -> list[CommentHit]:
    """Forward YAML scanning to structured_scanners without module import cycles."""
    from structured_scanners import scan_yaml as _scan_yaml

    return _scan_yaml(rel_path, text)


def scan_toml(rel_path: str, text: str) -> list[CommentHit]:
    """Forward TOML scanning to structured_scanners without module import cycles."""
    from structured_scanners import scan_toml as _scan_toml

    return _scan_toml(rel_path, text)


def scan_sql(rel_path: str, text: str) -> list[CommentHit]:
    """Forward SQL scanning to structured_scanners without module import cycles."""
    from structured_scanners import scan_sql as _scan_sql

    return _scan_sql(rel_path, text)


def scan_hcl(rel_path: str, text: str) -> list[CommentHit]:
    """Forward HCL/Terraform scanning to structured_scanners without module import cycles."""
    from structured_scanners import scan_hcl as _scan_hcl

    return _scan_hcl(rel_path, text)


def scan_file(path: Path, rel_path: str) -> list[CommentHit]:
    """Scan a supported source file and return all detected comment hits."""
    try:
        raw_bytes = path.read_bytes()
    except OSError as exc:
        raise ScanError(f"{rel_path}: {exc}") from exc
    if b"\x00" in raw_bytes[:8192]:
        return []
    text = raw_bytes.decode("utf-8", errors="replace")
    lines = split_lf_lines(text)
    first_line = lines[0] if lines else ""
    lang = detect_language(path, first_line)
    if lang is None:
        return []
    if lang == "python":
        return scan_python(rel_path, text)
    if lang == "shell":
        return scan_shell(rel_path, text)
    if lang == "yaml":
        return scan_yaml(rel_path, text)
    if lang == "toml":
        return scan_toml(rel_path, text)
    if lang == "sql":
        return scan_sql(rel_path, text)
    if lang == "hcl":
        return scan_hcl(rel_path, text)
    return scan_c_like(rel_path, text, lang)
