"""Measure Antigravity workspace rule files against the documented per-file truncation cap.

Reads blobs through the Tree passed in; runs nothing. Each file is measured after its inline
`@[label](path)` includes are expanded, because the cap applies to the text the agent receives. A bare
`@filename` is only a workspace reference: it does not inline, so it adds no bytes.
"""

from __future__ import annotations

import posixpath
import re
from typing import Any

from context_commands import fence_step, tidy_path

ANTIGRAVITY_FILE_BYTES = 24_000
ANTIGRAVITY_GLOBAL_TOKENS = 20_000
FIXED_FILES = ("AGENTS.md", "GEMINI.md", ".agents/AGENTS.md", ".agents/GEMINI.md")
RULE_FILE = re.compile(r"^\.agents?/rules/[^/]+\.md$")
INCLUDE = re.compile(r"@\[[^\]\n]*\]\(([^)\s]*)\)")
FRONTMATTER = re.compile(r"\A\ufeff?---[ \t]*\r?\n(?:.*?\n)??---[ \t]*(?:\r?\n|\Z)", re.DOTALL)
TRIGGER = re.compile(r"(?m)^trigger[ \t]*:[ \t]+(.*)$")
TRIGGERS = frozenset({"always_on", "glob", "model_decision", "manual"})
RULES_JSON = (".agents/rules.json", ".agent/rules.json")
INCLUDE_HOPS = 4
INCLUDE_BUDGET_CHARS = 1_000_000
URI_SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")


def clean(target: str) -> str:
    return re.split(r"[#?]", target, maxsplit=1)[0].rstrip(".,;:")


def external(target: str) -> bool:
    """True for a target that is empty, absolute, in a home directory or a URI: not a repository file."""
    return not target or target.startswith(("/", "~")) or bool(URI_SCHEME.match(target))


def rule_trigger(text: str) -> str | None:
    """The valid `trigger` in a rule file's leading frontmatter, else None."""
    head = FRONTMATTER.match(text)
    found = TRIGGER.search(head.group(0)) if head else None
    if not found:
        return None
    value = re.split(r"\s#", found.group(1), maxsplit=1)[0].strip()
    if len(value) > 1 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1]
    return value if value in TRIGGERS else None


def locate(tree: Any, source: str, target: str) -> str | None:
    """A repository file a cleaned include target names, resolved only from the including file's directory."""
    path = tidy_path(posixpath.join(posixpath.dirname(source), target), tree.dirs)
    if path.split("/")[0] == "..":
        return None
    real = tree.resolve(path)
    return real if real and real not in tree.dirs else None


def _sub_inline_backticks(line: str, replacer) -> str:
    if "`" not in line:
        return INCLUDE.sub(replacer, line)
    out: list[str] = []
    pos = 0
    while pos < len(line):
        tick_pos = line.find("`", pos)
        if tick_pos == -1:
            out.append(INCLUDE.sub(replacer, line[pos:]))
            break
        out.append(INCLUDE.sub(replacer, line[pos:tick_pos]))
        run_end = tick_pos + 1
        while run_end < len(line) and line[run_end] == "`":
            run_end += 1
        ticks = line[tick_pos:run_end]
        close = run_end
        found_close = -1
        while close < len(line):
            idx = line.find(ticks, close)
            if idx == -1:
                break
            after = idx + len(ticks)
            if (idx == 0 or line[idx - 1] != "`") and (after == len(line) or line[after] != "`"):
                found_close = after
                break
            close = idx + 1
        if found_close != -1:
            out.append(line[tick_pos:found_close])
            pos = found_close
        else:
            out.append(ticks)
            pos = run_end
    return "".join(out)


def _sub_includes_outside_code(text: str, replacer) -> str:
    fence: str | None = None
    out: list[str] = []
    for line in text.splitlines(keepends=True):
        nxt_fence, toggled = fence_step(line.rstrip("\r\n"), fence)
        in_fence = fence is not None or nxt_fence is not None or toggled
        fence = nxt_fence
        out.append(line if in_fence else _sub_inline_backticks(line, replacer))
    return "".join(out)


def render(tree: Any, path: str, hops: int, stack: frozenset[str], state: dict[str, Any]) -> str:
    """A file's text with each resolvable `@[label](path)` include outside code replaced by that file.

    An included file loses its leading YAML frontmatter; the rule file itself is kept whole.
    """
    text = tree.text(path)
    state["budget"] -= len(text)
    if hops:
        text = FRONTMATTER.sub("", text, count=1)

    def include(match: re.Match[str]) -> str:
        raw = clean(match.group(1))
        if external(raw):
            state["external"] += 1
            return match.group(0)
        target = locate(tree, path, raw)
        if target is None:
            state["missing"] += 1
            return match.group(0)
        if target in stack:
            return match.group(0)
        if hops >= INCLUDE_HOPS:
            state["skipped_depth"] += 1
            return match.group(0)
        if state["budget"] <= 0 or tree.size(target) > state["budget"]:
            state["skipped_budget"] += 1
            return match.group(0)
        state["expanded"] += 1
        state["included"].add(target)
        return render(tree, target, hops + 1, stack | {target}, state)

    return _sub_includes_outside_code(text, include)


def antigravity_rules(tree: Any) -> dict[str, Any]:
    """Per-file size after include expansion for AGENTS.md, GEMINI.md, .agents/rules/*.md and legacy
    .agent/rules/*.md.

    A `.agents/rules/` or `.agent/rules/` file without a valid `trigger` is flagged as discarded but
    still measured. Fixed files need no trigger. `.agents/rules.json` is detected, not read.
    `included_files` holds unclipped repository paths for further scans; drop it before printing.
    """
    paths = [p for p in FIXED_FILES if tree.exists(p)]
    paths += sorted(p for p in tree.entries if RULE_FILE.match(p))
    files, included = [], set()
    for path in dict.fromkeys(paths):
        if not tree.text(path).strip():
            continue
        state = {"budget": INCLUDE_BUDGET_CHARS, "missing": 0, "external": 0, "expanded": 0,
                 "skipped_depth": 0, "skipped_budget": 0, "included": included}
        size = len(render(tree, path, 0, frozenset({path}), state).encode())
        is_rule = bool(RULE_FILE.match(path))
        trigger = rule_trigger(tree.text(path)) if is_rule else None
        files.append({"path": path, "bytes": size, "includes_expanded": state["expanded"],
                      "missing_includes": state["missing"], "external_includes": state["external"],
                      "skipped_depth": state["skipped_depth"], "skipped_budget": state["skipped_budget"],
                      "incomplete_coverage": any(state[k] for k in ("external", "skipped_depth", "skipped_budget")),
                      "over_byte_cap": size > ANTIGRAVITY_FILE_BYTES, "trigger": trigger,
                      "discarded_missing_trigger": is_rule and trigger is None})
    has_rules_json = any(tree.exists(p) for p in RULES_JSON)
    note = ("bytes are measured after inline @[label](path) include expansion (bare @filename does not "
            "inline), so a file with external or skipped includes is not fully measured; "
            "the global and always-on token budget is not measured")
    if has_rules_json:
        note += "; rules.json is present but not read, so rule coverage and discard flags may be incomplete"
    return {"limit_bytes_per_file": ANTIGRAVITY_FILE_BYTES, "files": files, "included_files": sorted(included),
            "over_byte_cap": [f["path"] for f in files if f["over_byte_cap"]],
            "incomplete_coverage": [f["path"] for f in files if f["incomplete_coverage"]],
            "discarded_missing_trigger": [f["path"] for f in files if f["discarded_missing_trigger"]],
            "has_rules_json": has_rules_json, "note": note}
