#!/usr/bin/env python3
"""Inspect an Agent Skill without third-party dependencies."""

from __future__ import annotations

import argparse
import errno
import json
import os
import re
import stat
import sys
import unicodedata
from dataclasses import asdict
from pathlib import Path
from typing import Iterator
from urllib.parse import unquote

if __name__ == "__main__":
    _script_dir = str(Path(__file__).resolve().parent)
    if _script_dir not in sys.path:
        sys.path.insert(0, _script_dir)

from bundle_hygiene import _strip_inline_code  # noqa: F401
from bundle_hygiene import check_bundle_hygiene, markdown_lines, strip_markdown_inline_code
from codex_policy import check_invocation_extensions, openai_policy  # noqa: F401
from skill_frontmatter import (
    Field,
    Finding,
    add,
    markdown_transition,
    parse_frontmatter,
    split_frontmatter,
    validate_field_types,
)

NAME_RE = re.compile(r"^(?!-)(?!.*--)[a-z0-9-]{1,64}(?<!-)$")
LINK_RE = re.compile(r"!?\[[^\[\]\n]*\]\(([^)\n]+)\)")
SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
XML_TAG_RE = re.compile(r"<[^>]+>")

STANDARD_FIELDS = {
    "name",
    "description",
    "license",
    "compatibility",
    "metadata",
    "allowed-tools",
}
CLAUDE_FIELDS = {
    "disable-model-invocation",
    "user-invocable",
    "arguments",
    "argument-hint",
    "model",
    "context",
    "agent",
    "hooks",
    "when_to_use",
    "disallowed-tools",
    "effort",
    "paths",
    "shell",
    "background",
}
BOOLEAN_FIELDS = {"disable-model-invocation", "user-invocable", "background"}
CLAUDE_FIELD_NOTES = {
    "when_to_use": "Codex and the standard ignore it; keep trigger text in description",
    "effort": "it overrides the user's effort setting; omit it in a global skill",
    "model": "it overrides the user's model setting; omit it in a global skill",
}


def check_bundle_entries(directory: Path, findings: list[Finding]) -> bool:
    """Reject internal links and special files before reading bundle contents.

    An explicitly selected root may be a harness installation symlink.
    """
    valid = True

    def inventory_error(error: OSError) -> None:
        nonlocal valid
        add(
            findings, "error", "bundle-inventory",
            f"cannot inventory bundle entry: {error.strerror}",
            Path(error.filename) if error.filename else directory,
        )
        valid = False

    for root, directories, files in os.walk(directory, followlinks=False, onerror=inventory_error):
        for name in sorted(directories + files):
            path = Path(root) / name
            try:
                mode = path.lstat().st_mode
            except OSError as error:
                inventory_error(error)
                if name in directories:
                    directories.remove(name)
                continue
            if stat.S_ISLNK(mode):
                add(findings, "error", "bundle-symlink", "bundle contains a symbolic link", path)
                valid = False
                if name in directories:
                    directories.remove(name)
            elif not (stat.S_ISREG(mode) or stat.S_ISDIR(mode)):
                add(findings, "error", "bundle-special-file", "bundle contains a nonregular entry", path)
                valid = False
    return valid


def is_valid_unicode_name(value: str) -> bool:
    """Validate lowercase Unicode alphanumeric hyphen-case per Agent Skills spec."""
    if not (1 <= len(value) <= 64) or value.startswith("-") or value.endswith("-") or "--" in value:
        return False
    return all(
        ch == "-" or (ch.isalnum() and not ch.isupper() and not ch.istitle() and ch == ch.lower())
        for ch in value
    )


def validate_fields(
    fields: dict[str, Field],
    directory: Path,
    skill_path: Path,
    profile: str,
    findings: list[Finding],
) -> None:
    """Validate specification fields and identify portable harness extensions."""
    validate_field_types(fields, skill_path, findings, profile=profile)

    for required in ("name", "description"):
        if required not in fields:
            add(findings, "error", "field-missing", f"missing required field {required!r}", skill_path)

    for key, field in fields.items():
        if key in CLAUDE_FIELDS:
            note = CLAUDE_FIELD_NOTES.get(key, "it is not portable Agent Skills metadata")
            add(findings, "warning", "harness-extension", f"{key!r} is a Claude Code extension; {note}", skill_path, field.line)
        elif key not in STANDARD_FIELDS:
            add(findings, "error", "field-unknown", f"unknown frontmatter field {key!r} for profile {profile}", skill_path, field.line)

    name = fields.get("name")
    if name and name.style != "mapping":
        if profile == "catalog":
            valid_name = bool(NAME_RE.fullmatch(name.value))
            same_dir = name.value == directory.name
        else:
            norm_name = unicodedata.normalize("NFKC", name.value)
            valid_name = is_valid_unicode_name(norm_name)
            same_dir = norm_name == unicodedata.normalize("NFKC", directory.name)
        if not valid_name:
            add(findings, "error", "name-invalid", "name must be 1-64 lowercase letters, digits, or hyphens with no edge or consecutive hyphens", skill_path, name.line)
        if not same_dir:
            add(findings, "error", "directory-parity", f"name {name.value!r} does not match directory {directory.name!r}", skill_path, name.line)

    description = fields.get("description")
    if description and description.style != "mapping":
        if len(description.value) > 1024:
            add(findings, "error", "description-long", f"description is {len(description.value)} characters; maximum is 1024", skill_path, description.line)
        if XML_TAG_RE.search(description.value):
            add(findings, "error", "description-tag", "description must not contain XML/HTML tags", skill_path, description.line)

    check_booleans(fields, skill_path, findings)


def check_booleans(fields: dict[str, Field], skill_path: Path, findings: list[Finding]) -> None:
    """Require bare true/false; harnesses disagree on yes, on, 1, and quoted values."""
    for key in sorted(BOOLEAN_FIELDS & fields.keys()):
        field = fields[key]
        if field.style != "plain" or field.value not in {"true", "false"}:
            add(findings, "error", "extension-boolean", f"{key!r} must be a bare true or false; write true or false unquoted", skill_path, field.line)


def link_target(raw_target: str) -> str:
    """Extract the destination from a Markdown inline-link target."""
    target = raw_target.strip()
    if target.startswith("<") and ">" in target:
        return target[1 : target.index(">")]
    if " " in target:
        target = target.split(" ", 1)[0]
    return target


def _build_paren_matches(line: str) -> dict[int, int]:
    stack: list[int] = []
    matches: dict[int, int] = {}
    i = 0
    length = len(line)
    while i < length:
        char = line[i]
        if char == "\\" and i + 1 < length:
            i += 2
            continue
        if char == "(":
            stack.append(i)
        elif char == ")" and stack:
            matches[stack.pop()] = i
        i += 1
    return matches


def _scan_line_links(line: str) -> Iterator[str]:
    """Extract inline Markdown link destinations in linear time without regex backtracking."""
    if "](" not in line:
        return
    length = len(line)
    match_paren: dict[int, int] | None = None
    cached_gt = -2
    cached_rparen = -2
    index = 0
    bracket_start: int | None = None
    while index < length:
        char = line[index]
        if char == "\\" and index + 1 < length:
            index += 2
            continue
        if char == "[":
            bracket_start = index
            index += 1
            continue
        if char == "]" and bracket_start is not None:
            if index + 1 < length and line[index + 1] == "(":
                cursor = index + 2
                while cursor < length and line[cursor].isspace():
                    cursor += 1
                if cursor < length and line[cursor] == "<":
                    if cached_gt != -1 and cursor + 1 > cached_gt:
                        cached_gt = line.find(">", cursor + 1)
                    if cached_gt != -1:
                        if cached_rparen != -1 and cached_gt + 1 > cached_rparen:
                            cached_rparen = line.find(")", cached_gt + 1)
                        if cached_rparen != -1:
                            yield link_target(line[index + 2 : cached_rparen])
                            bracket_start = None
                            index = cached_rparen + 1
                            continue
                if match_paren is None:
                    match_paren = _build_paren_matches(line)
                close = match_paren.get(index + 1)
                if close is not None and close > index + 2:
                    yield link_target(line[index + 2 : close])
                    bracket_start = None
                    index = close + 1
                    continue
            bracket_start = None
        index += 1


def _iter_markdown_links(body: str) -> Iterator[tuple[int, str]]:
    fence: tuple[str, int] | None = None
    html_block = False
    rows: list[tuple[int, str, bool]] = []
    for line_number, line in enumerate(markdown_lines(body), 1):
        fence, html_block, inside = markdown_transition(line, fence, html_block)
        rows.append((line_number, line, inside))
    for line_number, text in strip_markdown_inline_code(rows):
        for target in _scan_line_links(text):
            yield line_number, target


def extract_markdown_links(body: str) -> list[str]:
    """Return inline Markdown link targets outside CommonMark fenced code blocks."""
    return [target for _, target in _iter_markdown_links(body)]


def _resolve_link_path(path: Path) -> Path:
    try:
        return path.resolve(strict=True)
    except FileNotFoundError:
        return path.resolve()


def check_links(directory: Path, findings: list[Finding]) -> None:
    """Report broken, escaping, or absolute Markdown links throughout the skill."""
    try:
        bundle_root = _resolve_link_path(directory)
    except RuntimeError:
        add(findings, "error", "link-loop", f"symlink loop resolving skill directory: {directory}", directory)
        return
    except OSError as exc:
        if exc.errno == errno.ELOOP:
            add(findings, "error", "link-loop", f"symlink loop resolving skill directory: {directory}", directory)
            return
        raise
    for source in sorted(directory.rglob("*")):
        if not source.is_file() or source.suffix.lower() != ".md":
            continue
        try:
            text = source.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            add(findings, "error", "encoding", "Markdown file is not valid UTF-8", source)
            continue
        for line_number, raw_target in _iter_markdown_links(text):
            target = unquote(raw_target)
            path_part = target.split("#", 1)[0]
            if not path_part or path_part.startswith(("~", "$")) or SCHEME_RE.match(path_part):
                continue
            if path_part.startswith("/"):
                add(findings, "error", "link-absolute", f"absolute filesystem link target is not portable: {target}", source, line_number)
                continue
            try:
                resolved = _resolve_link_path(source.parent / path_part)
            except RuntimeError:
                add(findings, "error", "link-loop", f"symlink loop in link target: {target}", source, line_number)
                continue
            except OSError as exc:
                if exc.errno == errno.ELOOP:
                    add(findings, "error", "link-loop", f"symlink loop in link target: {target}", source, line_number)
                    continue
                raise
            if not resolved.is_relative_to(bundle_root):
                add(findings, "error", "link-escape", f"relative link target leaves skill bundle: {target}", source, line_number)
            elif not resolved.exists():
                add(findings, "error", "link-broken", f"relative link target does not exist: {target}", source, line_number)


def read_frontmatter(path: Path) -> str | None:
    """Read raw frontmatter for parity comparison without emitting duplicate findings."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None
    ignored: list[Finding] = []
    raw, _ = split_frontmatter(text, path, ignored)
    return None if ignored else raw


def harness_location(directory: Path) -> tuple[Path, str, str] | None:
    """Return repo root, harness tree, and skill name for known project locations."""
    parts = directory.absolute().parts
    for index in range(len(parts) - 2):
        if parts[index] in {".agents", ".claude"} and parts[index + 1] == "skills":
            root = Path(*parts[:index])
            return root, parts[index], parts[index + 2]
    return None


def check_wrapper_parity(directory: Path, raw_frontmatter: str, findings: list[Finding]) -> None:
    """Compare canonical and referral-wrapper frontmatter when both are present."""
    location = harness_location(directory)
    if not location:
        return
    root, tree, name = location
    other_tree = ".claude" if tree == ".agents" else ".agents"
    counterpart = root / other_tree / "skills" / name / "SKILL.md"
    if not counterpart.is_file():
        return
    other_frontmatter = read_frontmatter(counterpart)
    if other_frontmatter is not None and other_frontmatter != raw_frontmatter:
        add(
            findings,
            "error",
            "wrapper-drift",
            f"frontmatter differs from {counterpart}",
            directory / "SKILL.md",
        )


def inspect(directory: Path, profile: str = "auto") -> dict[str, object]:
    """Inspect one skill directory and return a serializable report."""
    findings: list[Finding] = []
    if not check_bundle_entries(directory, findings):
        return {
            "skill_directory": str(directory),
            "profile": profile,
            "summary": {"errors": len(findings), "warnings": 0},
            "findings": [asdict(item) for item in findings],
        }
    skill_path = directory / "SKILL.md"
    try:
        text = skill_path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        add(findings, "error", "encoding", "SKILL.md is not valid UTF-8", skill_path)
        text = ""
    raw_frontmatter, body = split_frontmatter(text, skill_path, findings)
    fields = parse_frontmatter(raw_frontmatter, skill_path, findings) if raw_frontmatter else {}
    validate_fields(fields, directory, skill_path, profile, findings)
    if not body.strip():
        add(findings, "error", "body-empty", "SKILL.md body must not be empty", skill_path)
    line_count = len(text.splitlines())
    if line_count > 500:
        add(findings, "warning", "skill-size", f"SKILL.md has {line_count} lines; move detail into linked references", skill_path)
    check_links(directory, findings)
    check_bundle_hygiene(directory, findings)
    check_wrapper_parity(directory, raw_frontmatter, findings)
    check_invocation_extensions(directory, fields, profile, findings)
    findings.sort(key=lambda item: (item.severity != "error", item.path, item.line or 0, item.code))
    errors = sum(item.severity == "error" for item in findings)
    warnings = sum(item.severity == "warning" for item in findings)
    return {
        "skill_directory": str(directory),
        "profile": profile,
        "summary": {"errors": errors, "warnings": warnings},
        "findings": [asdict(item) for item in findings],
    }


def text_report(report: dict[str, object]) -> str:
    """Render the report for humans."""
    summary = report["summary"]
    assert isinstance(summary, dict)
    lines = [
        f"Skill: {report['skill_directory']}",
        f"Profile: {report['profile']}",
        f"Errors: {summary['errors']}  Warnings: {summary['warnings']}",
    ]
    findings = report["findings"]
    assert isinstance(findings, list)
    if not findings:
        lines.append("OK: no structural findings.")
    for item in findings:
        assert isinstance(item, dict)
        location = str(item["path"])
        if item.get("line"):
            location += f":{item['line']}"
        lines.append(
            f"{str(item['severity']).upper()} [{item['code']}] {location}: {item['message']}"
        )
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line parser."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill_directory", help="skill directory or its SKILL.md")
    parser.add_argument(
        "--profile",
        choices=("auto", "agent-skills", "catalog", "codex", "claude"),
        default="auto",
    )
    parser.add_argument("--format", choices=("text", "json"), default="text")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the inspector. Argparse and invalid targets exit 2."""
    parser = build_parser()
    args = parser.parse_args(argv)
    supplied = Path(args.skill_directory).expanduser().absolute()
    if supplied.name == "SKILL.md":
        supplied = supplied.parent
    if not supplied.is_dir():
        parser.error(f"skill directory does not exist: {supplied}")
    if not (supplied / "SKILL.md").is_file():
        parser.error(f"no SKILL.md in skill directory: {supplied}")
    report = inspect(supplied, args.profile)
    if args.format == "json":
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(text_report(report))
    summary = report["summary"]
    assert isinstance(summary, dict)
    return 1 if summary["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
