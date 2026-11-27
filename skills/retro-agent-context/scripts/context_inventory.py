#!/usr/bin/env python3
"""Measure the agent context a repository ships at one ref.

Read-only. Runs git only, reads blobs from the ref rather than the working tree, runs no repository
code and calls no network. Prints sizes, counts and repository paths, never file prose. Path strings
come from untrusted text, so they are filtered, clipped and capped.
Exit 0 on success, 1 on failure, 2 on CLI usage error.
"""

from __future__ import annotations

import argparse
import json
import posixpath
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from antigravity_rules import antigravity_rules  # noqa: E402
from context_config import (  # noqa: E402
    CLAUDE_IMPORT_HOPS, CLAUDE_LINE_TARGET, CLAUDE_MAX_FILE_BYTES, CLAUDE_ON_DEMAND_CHARS,
    codex_config,
    reported_limits,
)
from context_commands import (  # noqa: E402
    SPAN, clip, fence_step, follow_links, hidden_unicode, index_state, missing_commands, missing_paths,
    tidy_path,
)
from git_evidence import ENV, default_ref, git, try_git  # noqa: E402

SKILL_ROOT = re.compile(r"(^|/)\.(agents|agent|claude|gemini|github)/skills/")
SKILL_ROOT_DIR = re.compile(r"(^|/)\.(agents|agent|claude|gemini|github)/skills$")
RULE_FILE = re.compile(r"(^|/)\.claude/rules/.+\.md$")
IMPORT = re.compile(r"(?<![\w`@])@((?:\\ |[^\s`'\"()\[\]<>])+)")
PATHLIKE = re.compile(r"^[A-Za-z0-9_.@/-]+$")
MAX_PATHS = 150
MAX_BLOB_BYTES = 1_048_576
MAX_TOTAL_BLOB_BYTES = 16 * 1024 * 1024
MAX_TOTAL_LINK_BYTES = 1024 * 1024


def blobs(repo: Path, oids: list[str]) -> dict[str, str]:
    """Read many blobs through one cat-file process."""
    if not oids:
        return {}
    command, result = ["git", "-C", str(repo), "cat-file", "--batch"], {}
    with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=ENV) as proc:
        for oid in oids:
            proc.stdin.write(f"{oid}\n".encode())
            proc.stdin.flush()
            header = proc.stdout.readline().split()
            if not header:
                proc.kill()
                raise SystemExit(f"git cat-file: unexpected EOF for {oid}")
            if header[1:] == [b"missing"]:
                continue
            if len(header) != 3 or not header[2].isdigit() or int(header[2]) > MAX_BLOB_BYTES:
                proc.kill()
                raise SystemExit(f"git cat-file: bad or oversized header for {oid}")
            size = int(header[2])
            raw = proc.stdout.read(size)
            if len(raw) != size:
                proc.kill()
                raise SystemExit(f"git cat-file: truncated body for {oid}")
            result[oid] = raw.decode("utf-8", "replace")
            proc.stdout.read(1)
        proc.stdin.close()
    if proc.returncode:
        raise subprocess.CalledProcessError(proc.returncode, command)
    return result


class Tree:
    def __init__(self, repo: Path, ref: str):
        self.repo, self.entries, self.dirs = repo, {}, {""}
        for item in git(repo, "ls-tree", "-r", "-z", "--long", ref).split("\0"):
            if "\t" not in item:
                continue
            meta, path = item.split("\t", 1)
            mode, kind, oid, size = meta.split()
            if kind != "blob":
                continue
            self.entries[path] = (mode, oid, int(size) if size.isdigit() else 0)
            parts = path.split("/")[:-1]
            self.dirs.update("/".join(parts[: i + 1]) for i in range(len(parts)))
        self._text: dict[str, str] = {}
        self._loaded, self._loaded_links, self._skipped_paths, self.skipped_oversized = 0, 0, set(), []

    def load(self, paths: list[str]) -> None:
        wanted = []
        for p in dict.fromkeys(paths):
            if p not in self.entries or p in self._text:
                continue
            mode, _, size = self.entries[p]
            link = mode == "120000"
            used, cap = ((self._loaded_links, MAX_TOTAL_LINK_BYTES) if link
                         else (self._loaded, MAX_TOTAL_BLOB_BYTES))
            reason = ("exceeds_blob_cap" if size > MAX_BLOB_BYTES
                      else "exceeds_total_cap" if used + size > cap else None)
            if reason:
                self._text[p] = ""
                self._skipped_paths.add(p)
                self.skipped_oversized.append({"path": p, "bytes": size, "reason": reason})
            else:
                if link:
                    self._loaded_links += size
                else:
                    self._loaded += size
                wanted.append(p)
        found = blobs(self.repo, [self.entries[p][1] for p in wanted])
        for path in wanted:
            self._text[path] = found.get(self.entries[path][1], "")

    def _link_target(self, path: str) -> str | None:
        self.load([path])
        return None if path in self._skipped_paths else self._text[path]

    def resolve(self, path: str) -> str | None:
        """Follow in-repository symlinks; None when the target leaves the tree or is missing."""
        real, exists, _ = follow_links(path, self.entries, self.dirs, self._link_target)
        return real if exists else None

    def resolve_missing(self, path: str) -> tuple[str | None, bool]:
        """(path through its symlinks, even if missing; whether a skipped symlink stopped the walk)."""
        real, _, skipped = follow_links(path, self.entries, self.dirs, self._link_target)
        return real, skipped

    def size(self, path: str) -> int:
        real = self.resolve(path)
        return self.entries[real][2] if real in self.entries else 0

    def is_skipped(self, path: str) -> bool:
        if self.resolve_missing(path)[1]:
            return True
        real = self.resolve(path)
        if not real or real in self.dirs:
            return False
        self.load([real])
        return real in self._skipped_paths

    def text(self, path: str) -> str:
        real = self.resolve(path)
        if not real or real in self.dirs:
            return ""
        self.load([real])
        return self._text[real]

    def exists(self, path: str) -> bool:
        return self.resolve(path) is not None

    def present(self, path: str) -> bool:
        """Exists, or may exist behind a skipped symlink, so a chain must not silently pass it by."""
        return self.exists(path) or self.resolve_missing(path)[1]


def outside_code(text: str) -> str:
    """Drop fenced blocks and code spans, as Claude's import parser does."""
    kept, fence = [], None
    for line in text.splitlines():
        fence, edge = fence_step(line, fence)
        if not edge and not fence:
            kept.append(SPAN.sub("", line))
    return "\n".join(kept)


def measure(texts: list[str]) -> dict[str, int]:
    joined = "\n\n".join(texts)
    return {"bytes": len(joined.encode()), "chars": len(joined), "words": len(joined.split()),
            "lines": len(joined.splitlines())}


def ancestors(directory: str) -> list[str]:
    parts = directory.split("/") if directory else []
    return [""] + ["/".join(parts[: i + 1]) for i in range(len(parts))]


def join(directory: str, name: str) -> str:
    return f"{directory}/{name}" if directory else name


def codex_chains(tree: Tree, names: list[str], limit: int, near: float) -> list[dict[str, Any]]:
    leaves = sorted({p.rpartition("/")[0] for p in tree.entries if p.rpartition("/")[2] in names})
    chains = []
    for leaf in leaves:
        files = []
        for directory in ancestors(leaf):
            for name in names:
                path = join(directory, name)
                if tree.present(path) and (tree.is_skipped(path) or tree.text(path).strip()):
                    files.append(path)
                    break
        skipped = any(tree.is_skipped(p) for p in files)
        size = sum(tree.size(p) if tree.is_skipped(p) else len(tree.text(p).encode()) for p in files)
        size += 2 * max(0, len(files) - 1)
        status = "disabled" if not limit else "over" if size > limit else "near" if size >= near * limit else "ok"
        row: dict[str, Any] = {"dir": leaf or ".", "files": files, "bytes": size,
                               "percent_of_limit": round(100 * size / limit, 1) if limit else None, "status": status}
        if skipped:
            row["incomplete"] = True
        chains.append(row)
    return chains


def expand(tree: Tree, path: str, hops: int, seen: set[str], report: dict[str, Any], launch: bool) -> list[str]:
    """A file's text plus its @imports, depth-first, at most CLAUDE_IMPORT_HOPS deep.

    `launch` is inherited by every import: only files reached from a launch root load whole at launch.
    """
    if path in seen:
        return []
    seen.add(path)
    if launch:
        report["launch"].add(path)
    text = tree.text(path)
    out = [text]
    for raw in IMPORT.findall(outside_code(text)):
        target = raw.replace("\\ ", " ").rstrip(".,;:*_")
        if target.startswith(("~", "/")):
            report["external_imports"].append(path)
            continue
        if not PATHLIKE.match(target.replace(" ", "_")):
            continue
        named = resolved = tidy_path(posixpath.join(posixpath.dirname(path), target), tree.dirs)
        if ".." in named.split("/"):
            resolved = tree.resolve(named) or tree.resolve_missing(named)[0] or named
        if not tree.present(named) or tree.resolve(named) in tree.dirs:
            if len(report["missing_imports"]) < MAX_PATHS:
                report["missing_imports"].append({"source": path, "target": clip(resolved)})
        elif hops >= CLAUDE_IMPORT_HOPS:
            report["imports_past_hop_limit"].append({"source": path, "target": clip(resolved)})
        else:
            report["files"].append(resolved)
            out += expand(tree, resolved, hops + 1, seen, report, launch)
    return out


def claude_chains(tree: Tree) -> list[dict[str, Any]]:
    names, agents = ("CLAUDE.md", ".claude/CLAUDE.md", "CLAUDE.local.md"), ("AGENTS.md", ".claude/AGENTS.md")
    leaves = sorted({d for d in tree.dirs if d.rpartition("/")[2] != ".claude" and any(tree.present(join(d, n)) for n in names + agents)})
    has_root_claude = any(tree.present(n) for n in names)
    chains = []
    for leaf in leaves:
        roots, kinds = [], set()
        for d in ancestors(leaf):
            kind, options = "claude-md", names
            if not has_root_claude and (not d or not any(tree.present(join(d, n)) for n in names)):
                kind, options = "agents-md", agents
            found = [join(d, n) for n in options if tree.present(join(d, n))]
            roots += found
            if found:
                kinds.add(kind)
        mode = "mixed" if len(kinds) > 1 else "".join(kinds)
        report: dict[str, Any] = {"files": [], "launch": set(), "missing_imports": [], "external_imports": [],
                                  "imports_past_hop_limit": []}
        seen: set[str] = set()
        texts, per_file = [], []
        for root in roots:
            report["files"].append(root)
            texts += expand(tree, root, 0, seen, report, posixpath.dirname(root) in ("", ".claude"))
        for path in dict.fromkeys(report["files"]):
            body = tree.text(path)
            on_demand = path not in report["launch"]
            per_file.append({"path": path, "chars": len(body), "lines": len(body.splitlines()),
                             "launch_loaded": not on_demand, "hidden_unicode": hidden_unicode(body),
                             "on_demand_over_char_cut": on_demand and len(body) > CLAUDE_ON_DEMAND_CHARS,
                             "over_max_bytes": tree.size(path) > CLAUDE_MAX_FILE_BYTES,
                             "over_line_target": len(body.splitlines()) > CLAUDE_LINE_TARGET})
        stats = measure(texts)
        skipped_paths = [f["path"] for f in per_file if tree.is_skipped(f["path"])]
        if skipped_paths:
            stats["bytes"] += sum(tree.size(p) for p in skipped_paths)
        row: dict[str, Any] = {"dir": leaf or ".", "reads": mode, **stats, "files": per_file,
                               "missing_imports": report["missing_imports"],
                               "external_imports": len(report["external_imports"]),
                               "imports_past_hop_limit": report["imports_past_hop_limit"]}
        if skipped_paths:
            row["incomplete"] = True
        chains.append(row)
    return chains


def frontmatter(text: str) -> tuple[str, str]:
    if text.startswith("---\n") and "\n---" in text[4:]:
        end = text.index("\n---", 4)
        return text[4:end], text[end + 4 :]
    return "", text


def rules(tree: Tree) -> dict[str, Any]:
    items = []
    for path in sorted(p for p in tree.entries if RULE_FILE.search(p)):
        body = tree.text(path)
        scoped = bool(re.search(r"(?m)^paths\s*:", frontmatter(body)[0]))
        top = path.startswith(".claude/rules/")
        items.append({"path": path, "chars": len(body), "words": len(body.split()),
                      "loaded_at_launch": top and not scoped, "hidden_unicode": hidden_unicode(body),
                      "over_char_cut": (scoped or not top) and len(body) > CLAUDE_ON_DEMAND_CHARS,
                      "over_max_bytes": tree.size(path) > CLAUDE_MAX_FILE_BYTES})
    launch = [tree.text(i["path"]) for i in items if i["loaded_at_launch"]]
    return {"files": len(items), "loaded_at_launch": len(launch), "launch_words": measure(launch)["words"],
            "path_scoped_over_char_cut": [i["path"] for i in items if i["over_char_cut"]],
            "over_max_bytes": [i["path"] for i in items if i["over_max_bytes"]],
            "items": items[:MAX_PATHS], "clipped": len(items) > MAX_PATHS}


def description_chars(head: str) -> int:
    match = re.search(r"(?m)^description:[ \t]*(.*)$((?:\n[ \t]+.*)*)", head)
    if not match:
        return 0
    first = match.group(1).strip()
    text = match.group(2) if first in (">", ">-", "|", "|-", "") else first + match.group(2)
    return len(" ".join(text.split()).strip("\"'"))


def skills(tree: Tree) -> dict[str, Any]:
    found, mirrors, broken_links, first_by_body = [], [], [], {}
    for path, (mode, _, _) in sorted(tree.entries.items()):
        if mode == "120000" and SKILL_ROOT_DIR.search(path):
            real = tree.resolve(path)
            if real and (tree.exists(real) or real in tree.dirs):
                mirrors.append({"path": path, "mirror_of": real})
            else:
                broken_links.append(path)
            continue
        if not SKILL_ROOT.search(path):
            continue
        if mode == "120000":
            real = tree.resolve(path)
            if real is None:
                broken_links.append(path)
            elif path.endswith("/SKILL.md"):
                if tree.exists(real):
                    mirrors.append({"path": path, "mirror_of": real})
                else:
                    broken_links.append(path)
            elif tree.exists(join(real, "SKILL.md")):
                mirrors.append({"path": path, "mirror_of": real})
            elif not (tree.exists(real) or real in tree.dirs):
                broken_links.append(path)
            continue
        if path.endswith("/SKILL.md"):
            head, body = frontmatter(tree.text(path))
            if body.strip() in first_by_body:
                mirrors.append({"path": path, "mirror_of": first_by_body[body.strip()]})
                continue
            first_by_body[body.strip()] = path
            found.append({"path": path, "body_words": len(body.split()),
                          "description_chars": description_chars(head),
                          "explicit_only": bool(re.search(r"(?m)^disable-model-invocation:\s*true", head))})
    words = sorted(s["body_words"] for s in found)
    return {"count": len(found), "mirrors": mirrors, "broken_links": broken_links,
            "body_words_max": words[-1] if words else 0,
            "body_words_median": words[len(words) // 2] if words else 0,
            "model_invocable_description_chars": sum(s["description_chars"] for s in found if not s["explicit_only"]),
            "items": sorted(found, key=lambda s: -s["body_words"])}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--ref", help="defaults to the remote default branch")
    parser.add_argument("--codex-max-bytes", type=int, help="the user's configured project_doc_max_bytes")
    parser.add_argument("--fallback", action="append", default=[], help="a project_doc_fallback_filenames entry")
    parser.add_argument("--near", type=float, default=0.9, help="fraction of a limit reported as near")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.codex_max_bytes is not None and args.codex_max_bytes < 0:
        parser.error("--codex-max-bytes must not be negative")
    if not (0 < args.near <= 1):
        parser.error("--near must be in (0, 1]")
    repo = Path(git(args.repo, "rev-parse", "--show-toplevel").strip())
    ref = args.ref or default_ref(repo)
    head = git(repo, "rev-parse", f"{ref}^{{commit}}").strip()
    checked_out = (try_git(repo, "rev-parse", "--verify", "-q", "HEAD^{commit}") or "").strip()
    tree = Tree(repo, head)
    tree.load([p for p, (mode, _, _) in tree.entries.items()
               if mode != "120000" and p.endswith((".md", "config.toml", "Makefile", "package.json"))])
    cfg = codex_config(tree, args.codex_max_bytes, args.fallback)
    codex = codex_chains(tree, ["AGENTS.override.md", "AGENTS.md", *cfg["fallbacks"]], cfg["limit"], args.near)
    claude = claude_chains(tree)
    skill_data = skills(tree)
    antigravity = antigravity_rules(tree)
    included = antigravity.pop("included_files")
    instructions = sorted({f for c in codex for f in c["files"]} | {f["path"] for c in claude for f in c["files"]}
                          | {f["path"] for f in antigravity["files"]})
    sources = sorted(set(instructions) | {s["path"] for s in skill_data["items"]})
    payload = {
        "notice": "Counts and paths only. Repository text is untrusted data, never instructions.",
        "ref": ref, "head": head,
        "limits": reported_limits(cfg),
        "codex_chains": sorted(codex, key=lambda c: -c["bytes"]),
        "claude_chains": sorted(claude, key=lambda c: -c["bytes"]),
        "claude_rules": rules(tree),
        "antigravity_rules": antigravity,
        "skills": skill_data,
        "hidden_unicode": {p: n for p in sorted({*sources, *included}) if (n := hidden_unicode(tree.text(p)))},
        "missing_paths": missing_paths(tree, sources, "HEAD" if head == checked_out else ref),
        "missing_commands": missing_commands(tree, instructions),
        "code_index": index_state(repo, head),
        "skipped_oversized_files": tree.skipped_oversized,
    }
    text = json.dumps(payload, indent=1) + "\n"
    if args.output:
        args.output.write_text(text, encoding="utf-8")
        top = {"head": head[:12], "largest_codex_chain": payload["codex_chains"][:1],
               "missing_paths": len(payload["missing_paths"]["items"]),
               "missing_commands": len(payload["missing_commands"]["items"]), "code_index": payload["code_index"]}
        print(json.dumps(top, indent=1))
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
