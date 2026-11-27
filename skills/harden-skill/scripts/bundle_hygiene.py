#!/usr/bin/env python3
"""Static hygiene checks for Agent Skill bundles without third-party dependencies."""

from __future__ import annotations

import re
from pathlib import Path

from markdown_comments import _scan_markdown_comments
from markdown_comments import _strip_inline_code, strip_markdown_inline_code  # noqa: F401
from skill_frontmatter import Finding, add, markdown_transition

LINE_END_RE = re.compile(r"\r\n|\r|\n")
HYGIENE_SUFFIXES = {".md", ".py", ".sh", ".mjs", ".js", ".ts", ".yaml", ".yml", ".json", ".toml", ".txt"}
HIDDEN_CHAR_RE = re.compile(
    r"[\u061c\u180e\u200b-\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\ufeff"
    r"\U000e0000-\U000e007f\U000e0100-\U000e01ef]"
)
CONFLICT_START_RE = re.compile(r"^<{7}(?: |$)")
CONFLICT_MID_RE = re.compile(r"^={7}$")
CONFLICT_END_RE = re.compile(r"^>{7}(?: |$)")
REMOTE_PIPE_RE = re.compile(
    r"\b(?:curl|wget)\b[^|\n]*\|\s*(?:sudo\s+)?(?:env\s+)?(?:(?:ba|z|da|k)?sh|python3?|node|perl|ruby)\b"
    r"|<\(\s*(?:curl|wget)\b"
)
CAUTIONARY_PREFIX_RE = re.compile(
    r"\b(?:never|do\s+not|don't|avoid)\s+"
    r"(?:run|running|pipe|piping|execute|executing|use|using|download|downloading)\b",
    re.IGNORECASE,
)
CLAUSE_BREAK_RE = re.compile(
    r";|&&|\|\||[,:]|[.!?](?=\s|$)|\b(?:but|instead|however|otherwise|then|except|or)\b",
    re.IGNORECASE,
)
SCRIPT_PATH_RE = r"scripts/(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]+\.(?:py|sh|mjs|js)"
PREFIX_RE = r"(?:<[^>]+>|\$\{?SKILL[_A-Z]*\}?)/"
PREFIXED_SCRIPT_RE = re.compile(
    rf"\b(?:python3?|bash|sh|node)\s+(?:-[A-Za-z0-9-]+\s+)*(?P<q>[\"']?)"
    rf"(?P<prefix>{PREFIX_RE})(?P<path>{SCRIPT_PATH_RE})(?P=q)"
)
ANY_SCRIPT_RE = re.compile(
    rf"\b(?:python3?|bash|sh|node)\s+(?:-[A-Za-z0-9-]+\s+)*(?P<q>[\"']?)"
    rf"(?P<prefix>{PREFIX_RE})?(?P<path>{SCRIPT_PATH_RE})(?P=q)"
)
REPO_HELPER_SCRIPTS = {
    "scripts/verify.sh",
    "scripts/install.py",
    "scripts/check.py",
    "scripts/local-ci.py",
}
EMOJI_SINGLETONS = {
    0x00A9, 0x00AE, 0x203C, 0x2049, 0x2122, 0x2139, 0x21A9, 0x21AA, 0x24C2, 0x25AA,
    0x25AB, 0x25B6, 0x25C0, 0x2934, 0x2935, 0x3030, 0x303D, 0x3297, 0x3299,
}


def markdown_lines(text: str) -> list[str]:
    """Split on CommonMark line endings only; ``str.splitlines`` also splits on U+2028, VT, FF and more."""
    lines = LINE_END_RE.split(text) if text else []
    return lines[:-1] if lines and not lines[-1] else lines


def _is_emoji_cp(char: str) -> bool:
    code = ord(char)
    return (
        0x1F000 <= code <= 0x1FAFF
        or 0x2600 <= code <= 0x27BF
        or 0x2300 <= code <= 0x23FF
        or 0x2B00 <= code <= 0x2BFF
        or 0x2194 <= code <= 0x2199
        or 0x25FB <= code <= 0x25FE
        or code in EMOJI_SINGLETONS
    )


def _is_emoji_zwj(line: str, index: int) -> bool:
    if index <= 0 or index + 1 >= len(line):
        return False
    prev = line[index - 1]
    prev_ok = (
        _is_emoji_cp(prev)
        or (0x1F3FB <= ord(prev) <= 0x1F3FF)
        or (prev == "\ufe0f" and index >= 2 and _is_emoji_cp(line[index - 2]))
        or (prev == "\u20e3" and index >= 2)
    )
    return prev_ok and _is_emoji_cp(line[index + 1])


def _has_cautionary_prefix(line: str, match_start: int) -> bool:
    prefix = line[:match_start]
    last_break = 0
    for sep in CLAUSE_BREAK_RE.finditer(prefix):
        last_break = sep.end()
    return bool(CAUTIONARY_PREFIX_RE.search(prefix[last_break:]))


def _scan_hidden_chars(line: str, path: Path, line_number: int, findings: list[Finding]) -> None:
    emitted_error = False
    emitted_zwj_warning = False
    for match in HIDDEN_CHAR_RE.finditer(line):
        char = match.group(0)
        if line_number == 1 and match.start() == 0 and char == "\ufeff":
            continue
        if char == "\u200d":
            if _is_emoji_zwj(line, match.start()):
                continue
            if not emitted_zwj_warning:
                add(
                    findings,
                    "warning",
                    "hidden-unicode",
                    "suspicious zero-width joiner character U+200D",
                    path,
                    line_number,
                )
                emitted_zwj_warning = True
            continue
        if not emitted_error:
            add(
                findings,
                "error",
                "hidden-unicode",
                f"hidden or bidirectional control character U+{ord(char):04X}",
                path,
                line_number,
            )
            emitted_error = True


def _iter_bundle_text_files(directory: Path) -> list[Path]:
    files: list[Path] = []
    for path in sorted(directory.rglob("*")):
        if not path.is_file() or "__pycache__" in path.parts:
            continue
        if path.suffix.lower() in HYGIENE_SUFFIXES:
            files.append(path)
    return files


def check_bundle_hygiene(directory: Path, findings: list[Finding]) -> None:
    """Check bundle files for hidden Unicode, conflict markers, remote pipes, HTML comments, and missing scripts."""
    has_scripts_dir = (directory / "scripts").is_dir()
    script_pattern = ANY_SCRIPT_RE if has_scripts_dir else PREFIXED_SCRIPT_RE

    for path in _iter_bundle_text_files(directory):
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        fence: tuple[str, int] | None = None
        html_block = False
        is_markdown = path.suffix.lower() == ".md"
        in_conflict = False
        md_lines: list[tuple[int, str, bool]] = []

        for line_number, line in enumerate(markdown_lines(text), 1):
            _scan_hidden_chars(line, path, line_number, findings)

            inside = False
            if is_markdown:
                fence, html_block, inside = markdown_transition(line, fence, html_block)

            if not is_markdown or not inside:
                if CONFLICT_START_RE.match(line):
                    in_conflict = True
                    add(findings, "error", "merge-conflict", "unresolved merge conflict marker", path, line_number)
                elif in_conflict and CONFLICT_MID_RE.match(line):
                    add(findings, "error", "merge-conflict", "unresolved merge conflict marker", path, line_number)
                elif in_conflict and CONFLICT_END_RE.match(line):
                    in_conflict = False
                    add(findings, "error", "merge-conflict", "unresolved merge conflict marker", path, line_number)

            for pipe_match in REMOTE_PIPE_RE.finditer(line):
                if (
                    is_markdown
                    and not inside
                    and _has_cautionary_prefix(line, pipe_match.start())
                ):
                    add(
                        findings,
                        "warning",
                        "unsafe-remote-pipe",
                        "cautionary mention of remote download piped to an interpreter",
                        path,
                        line_number,
                    )
                else:
                    add(
                        findings,
                        "error",
                        "unsafe-remote-pipe",
                        "remote download piped directly into a shell or script interpreter",
                        path,
                        line_number,
                    )

            if is_markdown:
                for match in script_pattern.finditer(line):
                    rel = match.group("path")
                    if not match.group("prefix") and rel in REPO_HELPER_SCRIPTS:
                        continue
                    if ".." in Path(rel).parts or not (directory / rel).is_file():
                        add(
                            findings,
                            "error",
                            "script-missing",
                            f"invoked bundled script does not exist: {rel}",
                            path,
                            line_number,
                        )
                md_lines.append((line_number, line, inside))
        if is_markdown:
            _scan_markdown_comments(md_lines, path, findings)
