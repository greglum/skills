#!/usr/bin/env python3
"""Statically check selected VHS tape directives without running the tape."""

import argparse
import json
import os
from pathlib import Path, PureWindowsPath
import re
import stat
import sys


TOKENS = re.compile(
    r"""(?P<comment>\#[^\n]*) | (?P<quoted>"[^"\n]*"|'[^'\n]*'|`[^`\n]*`)
      | \{[^}]*\} | /(?:\\.|[^/\\\n])*/
      | (?P<word>[^\s"'\x60\#={]+) | \S""",
    re.VERBOSE,
)
SECRET_KEY = re.compile(
    r"(?:^|_)(?:API_?KEY|KEY|TOKEN|SECRET|PASSWORD|PASSWD|AUTH|CREDENTIALS?|COOKIE)(?:_|$)",
    re.IGNORECASE,
)
SECRET_PREFIXES = ("ghp_", "gho_", "ghu_", "ghs_", "ghr_", "github_pat_", "glpat-", "xoxb-", "xoxp-", "sk-", "AKIA")
PLACEHOLDER = re.compile(
    r"example|placeholder|redacted|changeme|dummy|<(?:(?:YOUR|DEMO)_)?[A-Z_]+>",
    re.IGNORECASE,
)
VHS_COMMANDS = {
    "Output", "Require", "Set", "Type", "Sleep", "Hide", "Show", "Source", "Env",
    "Screenshot", "Copy", "Paste", "Enter", "Backspace", "Delete", "Space", "Tab",
    "Escape", "Up", "Down", "Left", "Right", "PageUp", "PageDown", "Wait",
}


def _starts_directive(token):
    _, word, value = token
    if word is None:
        return False
    return word in VHS_COMMANDS or word.startswith(("Wait", "Ctrl+", "Alt+")) or value == "="


def tape_tokens(source):
    line = 1
    offset = 0
    for token in TOKENS.finditer(source):
        line += source.count("\n", offset, token.start())
        offset = token.start()
        if token["comment"] is None:
            value = token[0][1:-1] if token["quoted"] is not None else token[0]
            yield line, token["word"], value


def output_target(value, cwd):
    if Path(value).is_absolute() or PureWindowsPath(value).anchor:
        return None
    try:
        target = (cwd / value).resolve()
    except (OSError, RuntimeError, ValueError):
        return None
    return target if target.is_relative_to(cwd) else None


def lint(source, path, cwd, strict):
    findings = []
    outputs = {}
    dimensions = {}
    saw_output = False
    sleep_line = None
    saw_wait = False
    tokens = list(tape_tokens(source))

    def add(code, line, message, *, warning=False):
        severity = "warning" if warning and not strict else "error"
        findings.append(dict(path=str(path), line=line, code=code, severity=severity, message=message))

    for index, (line, word, _) in enumerate(tokens):
        if word is None:
            continue
        if word in ("Output", "Screenshot"):
            if word == "Output":
                saw_output = True
            value = ""
            if index + 1 < len(tokens) and tokens[index + 1][0] == line:
                value = tokens[index + 1][2]
            if not value.strip():
                add("output-required", line, f"{word} requires a nonempty path.")
                continue
            target = output_target(value, cwd)
            if target is None:
                add("output-path", line, f"{word} must resolve to a relative path inside the working directory.")
            elif target in outputs:
                add("duplicate-output", line, f"{word} would overwrite the output on line {outputs[target]}.")
            else:
                outputs[target] = line
        elif word == "Source":
            add("source", line, "Source includes another tape. Review and inline its commands.")
        elif word == "Require":
            add("require", line, "Review the Require prerequisite before rendering.", warning=True)
        elif word == "Env":
            raw_tokens = tokens[index + 1:index + 4]
            values = []
            expect_value_after_eq = False
            for tok in raw_tokens:
                if tok[0] != line and not expect_value_after_eq and _starts_directive(tok):
                    break
                val = tok[2].strip()
                if len(values) == 1 and val == "=":
                    expect_value_after_eq = True
                    continue
                values.append(val)
                expect_value_after_eq = False
                if len(values) == 2:
                    break
            if len(values) >= 2:
                key, value = values[:2]
                if value.startswith(SECRET_PREFIXES) or (
                    SECRET_KEY.search(key) and value and not PLACEHOLDER.fullmatch(value)
                ):
                    add("secret-env", line, "Env appears to contain a credential. Use a demo placeholder.")
        elif word == "Sleep" and sleep_line is None:
            sleep_line = line
        elif re.fullmatch(r"Wait(?:[+@].*)?", word):
            saw_wait = True
        elif word == "Set" and index + 2 < len(tokens):
            setting, value = (token[2] for token in tokens[index + 1:index + 3])
            if setting in ("Width", "Height"):
                dimensions[setting] = bool(re.fullmatch(r"[0-9]+", value) and value.lstrip("0"))

    if not saw_output:
        add("output-required", None, "Declare at least one Output path.")
    if sleep_line is not None and not saw_wait:
        add("sleep-without-wait", sleep_line, "Prefer Wait for a visible result before continuing.", warning=True)
    for dimension in ("Width", "Height"):
        if not dimensions.get(dimension):
            add("unpinned-dimension", None, f"Set {dimension} to a positive integer.", warning=True)
    return findings


def _read_regular_utf8(path: Path) -> str:
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    fd = os.open(path, flags)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise OSError("not a regular file")
        with os.fdopen(fd, "rb") as handle:
            fd = -1
            return handle.read().decode("utf-8")
    finally:
        if fd >= 0:
            os.close(fd)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tapes", type=Path, nargs="+")
    parser.add_argument("--json", action="store_true", help="emit structured findings")
    parser.add_argument("--strict", action="store_true", help="treat warnings as errors")
    args = parser.parse_args()
    cwd = Path.cwd()
    findings = []
    read_error = False
    for path in args.tapes:
        try:
            source = _read_regular_utf8(path)
        except (OSError, UnicodeError):
            findings.append(dict(path=str(path), line=None, code="read-error", severity="error",
                                 message="Cannot read the tape as UTF-8."))
            read_error = True
        else:
            findings.extend(lint(source, path, cwd, args.strict))

    if args.json:
        print(json.dumps({"findings": findings}, sort_keys=True))
    elif not findings:
        print("No tape findings.")
    else:
        for finding in findings:
            location = finding["path"]
            if finding["line"] is not None:
                location += f":{finding['line']}"
            print(f"{location}: {finding['severity']} [{finding['code']}] {finding['message']}")
    if read_error:
        return 2
    return int(any(finding["severity"] == "error" for finding in findings))


if __name__ == "__main__":
    sys.exit(main())
