"""Static checks of the paths and commands that instruction files name, read at one ref.

Also follows in-tree symlinks for the inventory's tree and reports which checkouts hold a code index.
Nothing here runs repository code: paths are looked up in the tree, and make targets and npm scripts
are looked up in the Makefile and package.json blobs. Names come from untrusted text, so they are
filtered, clipped and capped.
"""

from __future__ import annotations

import json
import os
import posixpath
import re
import subprocess
from pathlib import Path
from typing import Any, Callable, Iterator

from git_evidence import ENV, git, try_git

LINK = re.compile(r"\]\(([^)\s]+)\)")
SPAN = re.compile(r"`([^`\n]+)`")
PATHLIKE = re.compile(r"^[A-Za-z0-9_.@/-]+$")
NAME = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_.:-]*$")
SHELL_SPLIT = re.compile(r"&&|\|\||[;|]")
MAKE_RULE = re.compile(r"(?m)^([^\s#:=$][^:=#\n]*):(?!=)")
MAKE_INCLUDE = re.compile(r"(?m)^-?(include|sinclude)\s")
MAKEFILES = ("Makefile", "makefile", "GNUmakefile")
PREFIXES = {"$", ">", "sudo", "time", "env"}
MAKE_REDIRECTS = ("-C", "-f", "-I", "--directory", "--file", "--makefile", "--include-dir")
JS_REDIRECTS = ("--prefix", "--workspace", "-w", "--filter", "-F", "-C", "--dir", "--cwd")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
HIDDEN = re.compile("[\U000e0000-\U000e007f\U000e0100-\U000e01ef\u2060-\u2064\u061c\u180e"
                    "\u202a-\u202e\u2066-\u2069\u200b-\u200f\ufeff]")
MAX_PATHS = 150
MAX_LINK_HOPS = 8
INDEX_DIRS = (".codegraph", ".serena")


def clip(path: str) -> str:
    """Shorten a path for display only; never pass the result to a lookup."""
    return path if len(path) <= 160 else path[:160] + "[clipped]"


def fence_step(line: str, fence: str | None) -> tuple[str | None, bool]:
    """One CommonMark fence transition: the open fence marker (or None) and whether `line` is a fence line.

    A fence opens with three or more backticks or tildes and closes only on the same character, at least as
    long, with nothing after it; a backtick fence's info string cannot contain a backtick.
    """
    match = FENCE.match(line)
    if not match:
        return fence, False
    mark, rest = match.group(1), line[match.end():]
    if fence is None:
        return (None, False) if mark[0] == "`" and "`" in rest else (mark, True)
    if mark[0] == fence[0] and len(mark) >= len(fence) and not rest.strip():
        return None, True
    return fence, False


def tidy_path(path: str, dirs: set[str]) -> str:
    """Shorten a path without changing what it names: `..` collapses only after a real directory.

    After a symlink or a missing component `..` stays, so `follow_links` applies it as POSIX does.
    A leading `..` in the result leaves the tree.
    """
    if path.startswith("/"):
        return path
    parts: list[str] = []
    for part in path.split("/"):
        if part in ("", "."):
            continue
        if part == ".." and parts and parts[-1] != ".." and "/".join(parts) in dirs:
            parts.pop()
        else:
            parts.append(part)
    return "/".join(parts) or "."


def follow_links(path: str, entries: dict, dirs: set[str],
                 read: Callable[[str], str | None]) -> tuple[str | None, bool, bool]:
    """Follow symlinks in any path component: (resolved path, exists, hit an unreadable link).

    Components resolve left to right as POSIX does, so `..` applies to the directory a link led to.
    `read` returns a link's target, or None when its blob was skipped. A missing path comes back
    through its linked parents. The path is None when it leaves the tree or cannot be followed.
    """
    if path.startswith("/"):
        return None, False, False
    resolved: list[str] = []
    pending, hops = path.split("/")[::-1], 0
    while pending:
        part = pending.pop()
        if part in ("", "."):
            continue
        if part == "..":
            if not resolved or "/".join(resolved) not in dirs:
                return None, False, False
            resolved.pop()
            continue
        resolved.append(part)
        current = "/".join(resolved)
        entry = entries.get(current)
        if entry and entry[0] == "120000":
            target = read(current)
            if target is None:
                return None, False, True
            if not target or target.startswith("/") or hops == MAX_LINK_HOPS:
                return None, False, False
            hops += 1
            resolved.pop()
            pending += target.split("/")[::-1]
        elif entry and pending:
            below = any(step not in ("", ".") for step in pending)
            return None if below else current, False, False
    final = "/".join(resolved)
    return final, final in dirs or final in entries, False


def hidden_unicode(text: str) -> int:
    """Count invisible or direction-changing characters, ignoring one BOM at the start of line 1."""
    return len(HIDDEN.findall(text[1:] if text.startswith("\ufeff") else text))


def candidates(text: str, source: str, top: set[str], dirs: set[str]) -> list[tuple[str, str]]:
    found = [("link", t) for t in LINK.findall(text)]
    found += [("code_span", t) for t in SPAN.findall(text)]
    out = []
    for kind, target in found:
        target = re.split(r"[#?]", target, maxsplit=1)[0].rstrip(".,;:")
        target = re.sub(r":\d+(-\d+)?$", "", target)
        if not target or not PATHLIKE.match(target) or "/" not in target and kind == "code_span":
            continue
        if target.startswith(("~", "//")):
            continue
        if kind == "link":
            out.append((kind, tidy_path(posixpath.join(posixpath.dirname(source), target), dirs)))
        elif target.split("/")[0] in top:
            out.append((kind, tidy_path(target.lstrip("/"), dirs)))
    return out


def _has_checkout_symlink_parent(repo: Path, rel: str) -> bool:
    """True when the checkout has a symlink where `rel` has a parent, which `git check-ignore` rejects."""
    current = repo
    for part in rel.split("/")[:-1]:
        current /= part
        if os.path.islink(current):
            return True
    return False


def missing_paths(tree: Any, sources: list[str], ref: str) -> dict[str, Any]:
    """Paths the sources name that the tree lacks. Only a `HEAD` run asks the checkout's ignore rules.

    Each query is sent as `./path`, so a leading colon is never read as pathspec magic.
    """
    is_head = ref == "HEAD"
    top = {p.split("/")[0] for p in tree.entries} | {d.split("/")[0] for d in tree.dirs if d}
    found: dict[tuple[str, str], dict[str, Any]] = {}
    for source in sources:
        for kind, target in candidates(tree.text(source), source, top, tree.dirs):
            if target.split("/")[0] != ".." and not target.startswith("/") and not tree.exists(target):
                found[(source, target)] = {"source": source, "target": clip(target), "kind": kind}
    ignored, resolved, linked, checked = set(), {}, set(), set()
    if found and is_head:
        resolved = {t: tree.resolve_missing(t)[0] for _, t in found}
        queries = {r for r in resolved.values() if r and "\0" not in r and not r.startswith(("/", ".."))}
        linked = {r for r in queries if _has_checkout_symlink_parent(tree.repo, r)}
        checked = queries - linked
        proc = subprocess.run(["git", "-C", str(tree.repo), "check-ignore", "--no-index", "-z", "--stdin"],
                              input="".join(f"./{r}\0" for r in sorted(checked)).encode(), capture_output=True,
                              env=ENV)
        if proc.returncode > 1:
            err = proc.stderr.decode("utf-8", "replace").strip()
            raise SystemExit(f"git check-ignore failed: {err or f'exit {proc.returncode}'}")
        ignored = {r.removeprefix("./") for r in proc.stdout.decode("utf-8", "replace").split("\0")}
    for (_, target), item in found.items():
        real = resolved.get(target)
        item["gitignored"] = real in ignored if real in checked else None
    unique = list(found.values())
    note = "links are high confidence; code spans are candidates to verify at the ref"
    if not is_head:
        note += "; gitignore status omitted for non-HEAD ref"
    if linked:
        note += "; gitignore status omitted for paths under a checkout symlink"
    if any(real not in checked and real not in linked for real in resolved.values()):
        note += "; gitignore status omitted for paths that leave the tree or cannot be followed"
    return {"items": unique[:MAX_PATHS], "clipped": len(unique) > MAX_PATHS, "note": note}


def command_lines(text: str) -> Iterator[tuple[str, str]]:
    """Command text from fenced code blocks and code spans, tagged with where it came from."""
    fence = None
    for line in text.splitlines():
        fence, edge = fence_step(line, fence)
        if edge:
            continue
        if fence:
            yield "fenced", line
        else:
            for span in SPAN.findall(line):
                yield "code_span", span


def parse_command(line: str) -> list[tuple[str, str, str]]:
    """(tool, name, directory) for `make <target>` and `npm|pnpm|yarn run <script>` in one command line.

    The directory is where earlier `cd <dir>` segments of the same line moved to, relative to the file's
    own directory. A `cd` that cannot be followed (absolute, home, variable) drops the later segments.
    """
    found, cwd = [], ""
    for segment in SHELL_SPLIT.split(line):
        words = segment.split()
        while words and (words[0] in PREFIXES or re.match(r"^\w+=", words[0])):
            words = words[1:]
        if not words:
            continue
        tool, rest = words[0], words[1:]
        if tool == "cd":
            step = rest[0] if rest else ""
            follow = cwd is not None and PATHLIKE.match(step) and not step.startswith("/")
            cwd = posixpath.join(cwd, step) if follow else None
        elif cwd is None:
            continue
        elif tool == "make" and not any(w.startswith(MAKE_REDIRECTS) for w in rest):
            found += [("make", w, cwd) for w in rest if NAME.match(w) and not w.isdigit()]
        elif tool in ("npm", "pnpm", "yarn") and rest[:1] == ["run"]:
            args = rest[1:]
            args = args[: args.index("--")] if "--" in args else args
            if any(w.startswith(JS_REDIRECTS) for w in args):
                continue
            names = [w for w in args if not w.startswith("-")]
            if names and NAME.match(names[0]):
                found.append((tool, names[0], cwd))
    return found


def make_targets(text: str) -> set[str]:
    return {name for rule in MAKE_RULE.findall(text) for name in rule.split() if "%" not in name}


def script_names(text: str) -> set[str] | None:
    try:
        data = json.loads(text)
    except ValueError:
        return None
    scripts = data.get("scripts") if isinstance(data, dict) else None
    return set(scripts) if isinstance(scripts, dict) else set()


def known_names(tree: Any, directory: str, tool: str) -> set[str] | None:
    """Names defined by the nearest Makefile or package.json files at or above a directory.

    None means the answer cannot be trusted (an include, or a package.json that does not parse);
    an empty set means no such file exists.
    """
    names: set[str] = set()
    while True:
        files = [posixpath.join(directory, n) for n in (MAKEFILES if tool == "make" else ("package.json",))]
        for path in (p for p in files if tree.exists(p)):
            text = tree.text(path)
            if tool == "make":
                if MAKE_INCLUDE.search(text):
                    return None
                names |= make_targets(text)
                continue
            scripts = script_names(text)
            if scripts is None:
                return None
            names |= scripts
        if not directory:
            return names
        directory = posixpath.dirname(directory)


def missing_commands(tree: Any, sources: list[str]) -> dict[str, Any]:
    """Make targets and package scripts that instruction files name but the manifest at the ref lacks."""
    checked, missing, seen = 0, [], set()
    for source in sources:
        for kind, line in command_lines(tree.text(source)):
            for tool, name, cd in parse_command(line):
                raw = posixpath.join(posixpath.dirname(source), cd) if cd else posixpath.dirname(source)
                tidied = tidy_path(raw, tree.dirs)
                base = "" if tidied == "." else tree.resolve(tidied)
                if base is None or base not in tree.dirs or (source, tool, name, base) in seen:
                    continue
                seen.add((source, tool, name, base))
                checked += 1
                known = known_names(tree, base, "make" if tool == "make" else "js")
                if known is not None and name not in known:
                    missing.append({"source": source, "tool": tool, "target": clip(name), "kind": kind})
    return {"items": missing[:MAX_PATHS], "clipped": len(missing) > MAX_PATHS, "checked": checked,
            "note": "read-only static check against Makefile and package.json at ref; nothing is executed; "
                    "items are candidates to verify, and an include or unparsable file skips the check"}


def same_dir(first: Path, second: Path) -> bool:
    """Compare resolved paths; a symlink loop falls back to comparing the paths as written."""
    try:
        return first.resolve() == second.resolve()
    except (OSError, RuntimeError):
        return first == second


def index_state(repo: Path, ref: str) -> dict[str, Any]:
    top = Path(git(repo, "rev-parse", "--show-toplevel").strip())

    def head_vs_ref(path: Path) -> dict[str, Any]:
        head = (try_git(path, "rev-parse", "HEAD") or "").strip()
        if not head:
            return {"head": None}
        counts = (try_git(path, "rev-list", "--left-right", "--count", f"{head}...{ref}") or "").split()
        return {"head": head[:12], "commits_behind_ref": int(counts[1]) if len(counts) == 2 else None,
                "commits_ahead_of_ref": int(counts[0]) if len(counts) == 2 else None}

    here = [name for name in INDEX_DIRS if (top / name).is_dir()]
    ancestor = None
    for level, parent in enumerate([] if here else top.parents, 1):
        names = [name for name in INDEX_DIRS if (parent / name).is_dir()]
        if names:
            ancestor = {"levels_up": level, "indexes": names, **head_vs_ref(parent)}
            break
    others = []
    for block in (try_git(repo, "worktree", "list", "--porcelain") or "").split("\n\n"):
        line = block.split("\n", 1)[0]
        if not line.startswith("worktree "):
            continue
        path = Path(line[len("worktree "):])
        names = [name for name in INDEX_DIRS if (path / name).is_dir()]
        if names and not same_dir(path, top):
            others.append({"indexes": names, **head_vs_ref(path)})
    return {"in_this_checkout": here, "this_checkout": head_vs_ref(top),
            "nearest_ancestor_index": ancestor, "other_worktrees_with_index": others,
            "note": "presence and commit distance only; index freshness inside a checkout is not measured"}
