"""Git commit, unpushed branch, marker diff, and working-tree diff hash helpers."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re

from gather_gh import sanitize_line
from gather_git import filter_disable_args, git_text

MARKER_RE = re.compile(r"\b(TODO|FIXME|HACK|XXX)\b")
HUNK_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")
IGNORED_MARKER_NAMES = frozenset(
    {
        "package-lock.json",
        "yarn.lock",
        "pnpm-lock.yaml",
        "Cargo.lock",
        "uv.lock",
        "poetry.lock",
        ".env",
        ".npmrc",
        ".netrc",
        "id_rsa",
        "id_ed25519",
    }
)
IGNORED_MARKER_SUFFIXES = (
    ".lock",
    ".min.js",
    ".min.css",
    ".map",
    ".svg",
    ".pem",
    ".key",
    ".p12",
    ".pfx",
)


def _collect_author_commits(
    root: Path,
    since_norm: str,
    email_key: str,
    name_key: str,
) -> tuple[list[dict], list[str]]:
    author_q = email_key or name_key
    rc, out = git_text(
        root,
        [
            "log",
            "HEAD",
            "--branches",
            f"--since={since_norm}",
            f"--author={author_q}",
            "--fixed-strings",
            "-i",
            "--format=%h%x1f%ad%x1f%an%x1f%ae%x1f%s",
            "--date=short",
            "-n",
            "50",
        ],
    )
    if rc != 0 or not out.strip():
        return [], []
    commits: list[dict] = []
    shas: list[str] = []
    seen: set[str] = set()
    for line in out.split("\n"):
        if not line:
            continue
        parts = line.split("\x1f", 4)
        if len(parts) != 5:
            continue
        sha, cdate, aname, aemail, subject = parts
        mine = (
            aemail.strip().lower() == email_key
            if email_key
            else aname.strip().lower() == name_key
        )
        if not mine:
            continue
        sha_clean = sanitize_line(sha, 16)
        if not sha_clean or sha_clean in seen:
            continue
        seen.add(sha_clean)
        shas.append(sha_clean)
        commits.append(
            {
                "sha": sha_clean,
                "date": sanitize_line(cdate, 16),
                "subject": sanitize_line(subject, 120),
            }
        )
        if len(commits) >= 20:
            break
    return commits, shas


def collect_commits(root: Path, since: str, has_head: bool) -> dict:
    """Collect current user's commits and summarize other authors in window."""
    _, my_email = git_text(root, ["config", "user.email"])
    _, my_name = git_text(root, ["config", "user.name"])
    email_key, name_key = my_email.strip().lower(), my_name.strip().lower()
    identity_configured = bool(email_key or name_key)

    if not has_head:
        return {
            "identity_configured": identity_configured,
            "my_commits": [],
            "other_authors": [],
            "my_shas": [],
        }

    since_norm = since.strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", since_norm):
        since_norm = f"{since_norm} 00:00:00"

    rc, out = git_text(
        root,
        [
            "log",
            f"--since={since_norm}",
            "--format=%h%x1f%ad%x1f%an%x1f%ae%x1f%s",
            "--date=short",
            "-n",
            "100",
        ],
    )
    my_commits: list[dict] = []
    my_shas: list[str] = []
    seen_shas: set[str] = set()
    if identity_configured:
        my_commits, my_shas = _collect_author_commits(root, since_norm, email_key, name_key)
        seen_shas.update(my_shas)

    if rc != 0 or not out.strip():
        return {
            "identity_configured": identity_configured,
            "my_commits": my_commits,
            "other_authors": [],
            "my_shas": my_shas[:20],
        }

    others: dict[str, dict] = {}
    for line in out.split("\n"):
        if not line:
            continue
        parts = line.split("\x1f", 4)
        if len(parts) != 5:
            continue
        sha, cdate, aname, aemail, subject = parts
        if email_key:
            mine = aemail.strip().lower() == email_key
        elif name_key:
            mine = aname.strip().lower() == name_key
        else:
            mine = False

        if mine:
            sha_clean = sanitize_line(sha, 16)
            if sha_clean and sha_clean not in seen_shas and len(my_commits) < 20:
                seen_shas.add(sha_clean)
                my_shas.append(sha_clean)
                my_commits.append(
                    {
                        "sha": sha_clean,
                        "date": sanitize_line(cdate, 16),
                        "subject": sanitize_line(subject, 120),
                    }
                )
        else:
            key = sanitize_line(aname.strip() or "unknown", 60)
            entry = others.get(key)
            if entry is None:
                others[key] = {
                    "author": key,
                    "count": 1,
                    "latest_date": sanitize_line(cdate, 16),
                    "latest_subject": sanitize_line(subject, 100),
                }
            else:
                entry["count"] += 1

    other_list = sorted(others.values(), key=lambda x: (-x["count"], x["author"]))[:10]
    return {
        "identity_configured": identity_configured,
        "my_commits": my_commits,
        "other_authors": other_list,
        "my_shas": my_shas[:20],
    }


def collect_unpushed_branches(root: Path, has_head: bool) -> dict:
    """List local branches with no upstream, ahead commits, or gone remotes."""
    if not has_head:
        return {"total": 0, "items": []}
    rc, out = git_text(
        root,
        [
            "for-each-ref",
            "--sort=-committerdate",
            "--format=%(refname:short)%09%(upstream:short)%09%(upstream:track)",
            "refs/heads",
        ],
    )
    if rc != 0 or not out.strip():
        return {"total": 0, "items": []}
    items: list[dict] = []
    for line in out.split("\n"):
        if not line:
            continue
        parts = line.split("\t", 2)
        if len(parts) != 3:
            continue
        branch, upstream, track = (p.strip() for p in parts)
        if not upstream or "ahead" in track or "gone" in track:
            items.append(
                {
                    "branch": sanitize_line(branch, 100),
                    "upstream": sanitize_line(upstream, 100) if upstream else None,
                    "track": sanitize_line(track, 60) if track else "no-upstream",
                }
            )
    return {"total": len(items), "items": items[:20]}


def _is_ignored_marker_file(rel_path: str) -> bool:
    name = os.path.basename(rel_path)
    if name in IGNORED_MARKER_NAMES or name.startswith(".env."):
        return True
    return rel_path.lower().endswith(IGNORED_MARKER_SUFFIXES)


def _unquote_git_path(raw: str) -> str:
    if not (raw.startswith('"') and raw.endswith('"')):
        return raw
    inner = raw[1:-1]
    out = bytearray()
    i = 0
    escapes = {
        "a": 7,
        "b": 8,
        "f": 12,
        "n": 10,
        "r": 13,
        "t": 9,
        "v": 11,
        "\\": 92,
        '"': 34,
    }
    while i < len(inner):
        ch = inner[i]
        if ch != "\\" or i + 1 >= len(inner):
            out.extend(ch.encode("utf-8", "replace"))
            i += 1
            continue
        nxt = inner[i + 1]
        if nxt in escapes:
            out.append(escapes[nxt])
            i += 2
        elif i + 3 < len(inner) and all(c in "01234567" for c in inner[i + 1 : i + 4]):
            out.append(int(inner[i + 1 : i + 4], 8))
            i += 4
        else:
            out.extend(nxt.encode("utf-8", "replace"))
            i += 2
    return out.decode("utf-8", "replace")


def _scan_diff_markers(diff_text: str, default_source: str, out: list[dict], limit: int = 20) -> None:
    current_file, source = "", default_source
    in_hunk, line_no = False, 0
    for raw in diff_text.split("\n"):
        if len(out) >= limit:
            break
        if raw.startswith("COMMIT:"):
            source = sanitize_line(raw[len("COMMIT:") :], 16)
            current_file, in_hunk = "", False
        elif raw.startswith("diff --git "):
            current_file, in_hunk = "", False
        elif not in_hunk and raw.startswith("+++ "):
            target = _unquote_git_path(raw[4:].strip())
            current_file = "" if target == "/dev/null" else target.removeprefix("b/")
        elif raw.startswith("@@ "):
            match_hunk = HUNK_RE.match(raw)
            if match_hunk:
                in_hunk = True
                line_no = int(match_hunk.group(1))
            else:
                in_hunk = False
        elif in_hunk:
            if raw.startswith("\\"):
                continue
            if raw.startswith("+"):
                if current_file and not _is_ignored_marker_file(current_file):
                    match = MARKER_RE.search(raw[1:])
                    if match:
                        out.append(
                            {
                                "source": source,
                                "file": sanitize_line(current_file, 120),
                                "line_no": line_no,
                                "kind": match.group(1),
                            }
                        )
                line_no += 1
            elif raw.startswith(" "):
                line_no += 1


def collect_added_markers(
    root: Path,
    has_head: bool,
    my_shas: list[str],
    filter_args: list[str] | None = None,
) -> list[dict]:
    """Scan diffs and recent commits for added TODO/FIXME markers without source text."""
    if not has_head:
        return []
    filters = filter_disable_args(root) if filter_args is None else filter_args
    extra = ["-c", "core.quotePath=false", *filters]
    found: list[dict] = []
    rc_diff, diff_out = git_text(
        root,
        [
            "diff-index",
            "-p",
            "--ignore-submodules=dirty",
            "--no-ext-diff",
            "--no-textconv",
            "--no-color",
            "--src-prefix=a/",
            "--dst-prefix=b/",
            "-U0",
            "HEAD",
            "--",
        ],
        extra_config=extra,
    )
    if rc_diff == 0 and diff_out:
        _scan_diff_markers(diff_out, "working-tree", found, limit=20)
    if len(found) < 20 and my_shas:
        rc_show, show_out = git_text(
            root,
            [
                "show",
                "--ignore-submodules=all",
                "--no-ext-diff",
                "--no-textconv",
                "--no-color",
                "--src-prefix=a/",
                "--dst-prefix=b/",
                "-U0",
                "--format=COMMIT:%h",
                *my_shas[:20],
            ],
            extra_config=extra,
        )
        if rc_show == 0 and show_out:
            _scan_diff_markers(show_out, "commit", found, limit=20)
    return found


def compute_state_fingerprint(
    repo: dict,
    diff_hash: str,
    worktrees: list[dict],
    unpushed: dict,
    github: dict,
) -> str:
    """Compute a wall-clock-independent fingerprint for quiet-day comparison."""
    gh_sig: object = {"status": github.get("status")}
    if github.get("status") == "ok":
        gh_sig = {
            "status": "ok",
            "my_prs": [
                (
                    p.get("number"),
                    p.get("title"),
                    p.get("branch"),
                    p.get("draft"),
                    p.get("review_decision"),
                    p.get("check_state"),
                    p.get("failing_checks"),
                    p.get("comment_count"),
                    p.get("updated_at"),
                )
                for p in github.get("my_prs", [])
            ],
            "review_requests": [
                (p.get("number"), p.get("title"), p.get("author"), p.get("updated_at"))
                for p in github.get("review_requests", [])
            ],
            "assigned_issues": [
                (i.get("number"), i.get("title"), i.get("labels"), i.get("updated_at"))
                for i in github.get("assigned_issues", [])
            ],
            "default_branch_runs": [
                (
                    r.get("id"),
                    r.get("workflow"),
                    r.get("status"),
                    r.get("conclusion"),
                    r.get("head_sha"),
                )
                for r in github.get("default_branch_runs", [])
            ],
        }
    payload = {
        "branch": repo["branch"],
        "head": repo["head"],
        "upstream": repo["upstream"],
        "ahead": repo["ahead"],
        "behind": repo["behind"],
        "active_op": repo["active_op"],
        "diff_hash": diff_hash,
        "status": repo["status"],
        "stashes": {
            "total": repo["stashes"]["total"],
            "subjects": [item["subject"] for item in repo["stashes"]["items"]],
        },
        "worktrees": [
            (
                w.get("path"),
                w.get("branch"),
                w.get("head"),
                w.get("upstream"),
                w.get("ahead"),
                w.get("behind"),
                w.get("status_ok"),
                w.get("active_op"),
                w.get("unmerged_count"),
                w.get("staged_count"),
                w.get("unstaged_count"),
                w.get("untracked_count"),
                w.get("dirty_count"),
                w.get("diff_hash"),
                w.get("status_hash"),
                w.get("no_upstream"),
                w.get("locked"),
                w.get("skipped"),
                w.get("skip_reason"),
            )
            for w in worktrees
        ],
        "unpushed": unpushed,
        "github": gh_sig,
    }
    raw = json.dumps(payload, sort_keys=True).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:16]
