#!/usr/bin/env python3
"""Validate and check live GitHub drift for the upstream skills watchlist."""

from __future__ import annotations

import argparse
from datetime import date
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from urllib.parse import quote

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_WATCHLIST = REPO_ROOT / "docs" / "research" / "upstream-watchlist.json"
REPO_NAME_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
SHA_RE = re.compile(r"^[0-9a-f]{7,40}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
GITHUB_URL_RE = re.compile(r"https://github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)")
IDEAS_ONLY_LICENSES = frozenset({"CC-BY-SA-4.0", "CC-BY-4.0", "AGPL-3.0", "GPL-3.0", "NOASSERTION", "NONE"})
PLACEHOLDER_REPOS = frozenset({"greglum/skills", "greglum/agent-toolkit", "org/repo", "org/demo", "example/project", "o/r"})
SCAN_DOCS = ("docs/research/developers.md", "docs/research/sources.md", "THIRD_PARTY_NOTICES.md")


def load_watchlist(path: Path) -> dict:
    """Load and parse one watchlist JSON file."""
    return json.loads(path.read_text(encoding="utf-8"))


def _resolve_include(base_dir: Path, raw_rel: object) -> Path:
    if not isinstance(raw_rel, str) or not raw_rel.strip():
        raise ValueError(f"invalid include path: {raw_rel!r}")
    rel = Path(raw_rel)
    if rel.is_absolute() or ".." in rel.parts or len(rel.parts) != 1:
        raise ValueError(f"include must be a filename in {base_dir}: {raw_rel!r}")
    target = base_dir / rel.name
    if target.is_symlink():
        raise ValueError(f"include must not be a symlink: {target}")
    res = target.resolve(strict=True)
    if res.parent != base_dir.resolve(strict=True) or not res.is_file():
        raise ValueError(f"include escapes directory: {target}")
    return res


def load_watchlist_bundle(path: Path) -> tuple[dict, list[tuple[Path, dict]]]:
    """Load root watchlist and safe relative include files into a combined bundle."""
    if path.is_symlink():
        raise ValueError(f"watchlist must not be a symlink: {path}")
    root_res = path.resolve(strict=True)
    root_data = load_watchlist(root_res)
    files: list[tuple[Path, dict]] = [(root_res, root_data)]
    repos: list = list(root_data.get("repos") or []) if isinstance(root_data, dict) else []
    ignored_seen, ignored = set(), []
    if isinstance(root_data, dict):
        includes = root_data.get("include")
        if includes is not None:
            if not isinstance(includes, list):
                raise ValueError("include must be a list of filenames")
            seen = {root_res}
            for raw_rel in includes:
                inc_path = _resolve_include(root_res.parent, raw_rel)
                if inc_path in seen:
                    raise ValueError(f"duplicate include: {raw_rel}")
                seen.add(inc_path)
                inc_data = load_watchlist(inc_path)
                files.append((inc_path, inc_data))
                if isinstance(inc_data, dict) and isinstance(inc_data.get("repos"), list):
                    repos.extend(inc_data["repos"])
        for _, fdata in files:
            for item in (fdata.get("ignored_repos") or []) if isinstance(fdata, dict) else []:
                if isinstance(item, str) and item.lower() not in ignored_seen:
                    ignored_seen.add(item.lower())
                    ignored.append(item)
    hdr = root_data if isinstance(root_data, dict) else {}
    return {k: hdr.get(k) for k in ("schema_version", "updated_at", "description")} | {"ignored_repos": ignored, "repos": repos}, files


def _iter_strings(value: object, prefix: str = "") -> list[tuple[str, str]]:
    if isinstance(value, str):
        return [(prefix, value)]
    if isinstance(value, list):
        return [p for i, v in enumerate(value) for p in _iter_strings(v, f"{prefix}[{i}]")]
    if isinstance(value, dict):
        return [p for k, v in value.items() for p in _iter_strings(v, f"{prefix}.{k}" if prefix else str(k))]
    return []


def validate_watchlist(data: object, *, is_included: bool = False) -> list[str]:
    """Validate one watchlist JSON structure for schema, license modes, and path hygiene."""
    if not isinstance(data, dict):
        return ["watchlist root must be a JSON object"]
    errors: list[str] = []
    if data.get("schema_version") != 1:
        errors.append("schema_version must be 1")
    ignored = data.get("ignored_repos")
    if (ignored is None and not is_included) or (
        ignored is not None and (not isinstance(ignored, list) or not all(isinstance(r, str) and REPO_NAME_RE.match(r) for r in ignored))
    ):
        errors.append("ignored_repos must be a list of owner/repo strings")
    includes = data.get("include")
    if includes is not None:
        if is_included:
            errors.append("nested include is not allowed")
        elif not isinstance(includes, list) or not all(isinstance(x, str) and x.strip() for x in includes):
            errors.append("include must be a list of filenames")
    repos = data.get("repos")
    if not isinstance(repos, list) or not repos:
        return errors + ["repos must be a non-empty list"]
    seen: set[str] = set()
    for i, e in enumerate(repos):
        if not isinstance(e, dict):
            errors.append(f"repos[{i}] must be an object")
            continue
        repo = e.get("repo")
        if not isinstance(repo, str) or not REPO_NAME_RE.match(repo):
            errors.append(f"repos[{i}].repo is invalid: {repo!r}")
        elif repo.lower() in seen:
            errors.append(f"duplicate repo: {repo}")
        else:
            seen.add(repo.lower())
        tier = e.get("tier")
        if isinstance(tier, bool) or tier not in {1, 2, 3}:
            errors.append(f"repos[{i}].tier must be 1, 2, or 3")
        for key in ("category", "license"):
            if not isinstance(e.get(key), str) or not e[key].strip():
                errors.append(f"repos[{i}].{key} must be non-empty")
        lic, rmode = e.get("license"), e.get("rights_mode")
        if rmode not in {"original-synthesis", "ideas-only"}:
            errors.append(f"repos[{i}].rights_mode invalid: {rmode!r}")
        if isinstance(lic, str) and lic in IDEAS_ONLY_LICENSES and rmode != "ideas-only":
            errors.append(f"repos[{i}] ({repo}): {lic} requires rights_mode 'ideas-only'")
        sub = e.get("subpath")
        if sub is not None and (not isinstance(sub, str) or not sub.strip() or sub.startswith("/") or ".." in Path(sub).parts):
            errors.append(f"repos[{i}].subpath invalid: {sub!r}")
        for field, pat, desc in (
            ("last_reviewed_sha", SHA_RE, "7-40 hex chars"),
            ("last_observed_sha", SHA_RE, "7-40 hex chars"),
            ("last_reviewed_date", DATE_RE, "YYYY-MM-DD"),
            ("last_observed_date", DATE_RE, "YYYY-MM-DD"),
        ):
            val = e.get(field)
            if val is not None and (not isinstance(val, str) or not pat.match(val)):
                errors.append(f"repos[{i}].{field} must be null or {desc}")
    up, pt = "/" + "Users/", "/" + "private/tmp"
    errors.extend(f"{loc}: machine-specific path not allowed" for loc, txt in _iter_strings(data) if up in txt or pt in txt)
    return errors


def validate_bundle(files: list[tuple[Path, dict]]) -> list[str]:
    """Validate every file in a watchlist bundle plus cross-file duplicate repositories."""
    errors, seen = [], {}
    for idx, (fp, data) in enumerate(files):
        errors.extend(f"{fp.name}: {err}" for err in validate_watchlist(data, is_included=(idx > 0)))
        for e in (data.get("repos") or []) if isinstance(data, dict) else []:
            if isinstance(e, dict) and isinstance(e.get("repo"), str):
                low = e["repo"].lower()
                if low in seen and seen[low] != fp.name:
                    errors.append(f"{fp.name}: duplicate repo across files: {e['repo']} ({seen[low]})")
                else:
                    seen[low] = fp.name
    return errors


def discover_untracked(repo_root: Path, data: dict) -> list[dict]:
    """Scan research registries for GitHub repos absent from watchlist and ignore list."""
    known = {str(r.get("repo", "")).lower() for r in data.get("repos", []) if isinstance(r, dict)}
    ignored = {str(r.get("repo") if isinstance(r, dict) else r).lower() for r in data.get("ignored_repos", [])}
    excluded = known | ignored | PLACEHOLDER_REPOS
    found: dict[str, set[str]] = {}
    display: dict[str, str] = {}
    for rel in SCAN_DOCS:
        p = repo_root / rel
        if not p.is_file():
            continue
        for raw in GITHUB_URL_RE.findall(p.read_text(encoding="utf-8", errors="replace")):
            s = raw.rstrip(".,;:)")
            repo = s[:-4] if s.endswith(".git") else s
            if REPO_NAME_RE.match(repo) and repo.lower() not in excluded:
                low = repo.lower()
                found.setdefault(low, set()).add(rel)
                display.setdefault(low, repo)
    return [{"repo": display[low], "files": sorted(files)} for low, files in sorted(found.items())]


def sanitize_untrusted(text: str, max_len: int = 120) -> str:
    """Strip control chars and Markdown table pipes from remote commit text."""
    s = " ".join(re.sub(r"[\x00-\x1f\x7f-\x9f|]+", " ", text).split())
    return s[: max_len - 3].rstrip() + "..." if len(s) > max_len else s


def classify_repo(entry: dict, live: dict | None, error: str | None) -> dict:
    """Compare live commit and license state against the watchlist entry."""
    repo, rev_sha = entry["repo"], entry.get("last_reviewed_sha")
    row = {k: entry.get(k) for k in ("repo", "tier", "category", "license", "rights_mode", "subpath", "last_reviewed_sha", "last_reviewed_date")}
    row.update({"live_sha": None, "live_date": None, "live_license": None, "headline": "", "status": "error", "license_changed": False, "compare_url": None, "error": error or "missing live metadata"})
    if error is not None or live is None:
        return row
    live_sha, live_lic = str(live["sha"])[:12], live.get("license") or "NONE"
    if rev_sha is None:
        status, cmp_url = "unreviewed", f"https://github.com/{repo}"
    elif not live_sha.startswith(rev_sha) and not rev_sha.startswith(live_sha):
        status, cmp_url = "changed", f"https://github.com/{repo}/compare/{rev_sha}...{live_sha}"
    else:
        status, cmp_url = "unchanged", None
    row.update({
        "live_sha": live_sha, "live_date": str(live.get("date", ""))[:10] or None, "live_license": live_lic,
        "headline": sanitize_untrusted(str(live.get("headline", ""))), "status": status,
        "license_changed": bool(entry.get("license") and live_lic != entry["license"]), "compare_url": cmp_url, "error": None,
    })
    return row


def _gh_json(args: list[str], timeout: int) -> tuple[object | None, str | None]:
    try:
        proc = subprocess.run(args, capture_output=True, text=True, timeout=timeout, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, str(exc)
    if proc.returncode != 0:
        return None, sanitize_untrusted(proc.stderr or proc.stdout or f"gh exited {proc.returncode}", 200)
    try:
        return json.loads(proc.stdout), None
    except json.JSONDecodeError as exc:
        return None, f"invalid JSON: {exc}"


def fetch_live_batch(entries: list[dict], timeout: int = 30) -> tuple[dict[str, dict], dict[str, str]]:
    """Query GitHub GraphQL and subpath commits for watchlist entries via gh api."""
    live_map, errors = {}, {}
    for start in range(0, len(entries), 25):
        chunk = entries[start : start + 25]
        aliases = {f"r{i}": e["repo"] for i, e in enumerate(chunk)}
        body = "\n".join(
            f'  r{i}: repository(owner: "{o}", name: "{n}") {{ licenseInfo {{ spdxId }} '
            "defaultBranchRef { target { ... on Commit { oid committedDate messageHeadline } } } }"
            for i, e in enumerate(chunk) for o, n in [e["repo"].split("/", 1)]
        )
        payload, err = _gh_json(["gh", "api", "graphql", "-f", f"query={{\n{body}\n}}"], timeout)
        data = payload.get("data") if isinstance(payload, dict) else None
        if err is not None or not isinstance(data, dict):
            errors.update({r: (err or "missing GraphQL data") for r in aliases.values()})
            continue
        for alias, repo in aliases.items():
            node = data.get(alias)
            target = ((node.get("defaultBranchRef") or {}).get("target")) or {} if isinstance(node, dict) else {}
            oid = target.get("oid")
            if not isinstance(node, dict):
                errors[repo] = "repository not found"
            elif not isinstance(oid, str) or len(oid) < 7:
                errors[repo] = "missing commit oid"
            else:
                live_map[repo] = {
                    "sha": oid[:12], "date": target.get("committedDate") or "",
                    "license": (node.get("licenseInfo") or {}).get("spdxId") or "NONE",
                    "headline": target.get("messageHeadline") or "",
                }
    for entry in entries:
        subpath, repo = entry.get("subpath"), entry["repo"]
        if not subpath or repo not in live_map:
            continue
        commits, err = _gh_json(["gh", "api", f"repos/{repo}/commits?path={quote(subpath)}&per_page=1"], timeout)
        c = commits[0] if isinstance(commits, list) and commits else {}
        sha = c.get("sha") if isinstance(c, dict) else None
        if err is not None or not isinstance(sha, str) or len(sha) < 7:
            live_map.pop(repo, None)
            errors[repo] = err or f"no commits for subpath {subpath}"
            continue
        ci = c.get("commit") or {}
        live_map[repo].update({
            "sha": sha[:12],
            "date": (ci.get("committer") or {}).get("date") or live_map[repo]["date"],
            "headline": (ci.get("message") or "").splitlines()[0] if ci.get("message") else "",
        })
    return live_map, errors


def format_watchlist_json(data: dict) -> str:
    """Serialize one watchlist file compactly one repo per line."""
    lines = ["{"] + [f'  "{k}": {json.dumps(data[k])},' for k in ("schema_version", "updated_at", "description")]
    if data.get("include") is not None:
        lines.append(f'  "include": {json.dumps(data["include"])},')
    if data.get("ignored_repos") is not None:
        ign = data["ignored_repos"]
        lines.extend(['  "ignored_repos": [', ",\n".join("    " + ",".join(json.dumps(x) for x in ign[i : i + 6]) for i in range(0, len(ign), 6)), "  ],"])
    lines.extend(['  "repos": [', ",\n".join("    " + json.dumps(e, separators=(",", ":")) for e in data.get("repos", [])), "  ]", "}"])
    return "\n".join(lines) + "\n"


def write_observed_atomic(path: Path, data: dict, live_map: dict[str, dict], today: str) -> None:
    """Atomically update last_observed_sha and last_observed_date without touching last_reviewed_sha."""
    changed = False
    for e in data.get("repos", []):
        if live := live_map.get(e.get("repo", "")):
            e["last_observed_sha"], e["last_observed_date"], changed = str(live["sha"])[:12], today, True
    if not changed:
        return
    data["updated_at"] = today
    fd, tmp = tempfile.mkstemp(prefix=".watchlist-", suffix=".json", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as h:
            h.write(format_watchlist_json(data))
        os.replace(tmp, path)
    except Exception:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def format_markdown(results: list[dict]) -> str:
    """Format drift classification results as a plain-English Markdown summary."""
    c = {k: sum(1 for r in results if r["status"] == k) for k in ("changed", "unreviewed", "unchanged", "error")}
    lines = [
        f"Checked {len(results)} repositories: {c['changed']} changed, {c['unreviewed']} unreviewed, {c['unchanged']} unchanged, {c['error']} errors.",
        "", "| Tier | Repo | Status | Reviewed | Live | Rights | Headline |", "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in results:
        rev, live = r["last_reviewed_sha"] or "-", r["live_sha"] or "ERR"
        rights = r["rights_mode"] + (" (license drift)" if r["license_changed"] else "")
        lines.append(f"| {r['tier']} | {r['repo']} | {r['status']} | `{rev}` | `{live}` | {rights} | {r['error'] if r['status'] == 'error' else r['headline']} |")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """Run watchlist validation, discovery, or live GitHub drift checks."""
    p = argparse.ArgumentParser(description="Check upstream skills watchlist drift.")
    p.add_argument("--watchlist", type=Path, default=DEFAULT_WATCHLIST)
    p.add_argument("--validate", action="store_true")
    p.add_argument("--discover", action="store_true")
    p.add_argument("--tier", type=int, choices=[1, 2, 3], default=None)
    p.add_argument("--format", choices=["markdown", "json"], default="markdown")
    p.add_argument("--write-observed", action="store_true")
    p.add_argument("--timeout", type=int, default=30)
    args = p.parse_args(argv)
    try:
        data, files = load_watchlist_bundle(args.watchlist)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    if errors := validate_bundle(files):
        print("\n".join(f"ERROR: {e}" for e in errors), file=sys.stderr)
        return 1
    if args.validate:
        print(f"Valid watchlist: {len(data['repos'])} repos across {len(files)} files, {len(data['ignored_repos'])} ignored.")
        return 0
    if args.discover:
        u = discover_untracked(REPO_ROOT, data)
        print(json.dumps({"untracked": u}, indent=2) if args.format == "json" else
              f"Untracked GitHub repos cited in registries: {len(u)}" + "".join(f"\n- {x['repo']} ({', '.join(x['files'])})" for x in u))
        return 0
    entries = [r for r in data["repos"] if args.tier is None or r["tier"] == args.tier]
    live_map, fetch_errors = fetch_live_batch(entries, timeout=args.timeout)
    results = [classify_repo(e, live_map.get(e["repo"]), fetch_errors.get(e["repo"])) for e in entries]
    if args.write_observed and live_map:
        today = date.today().isoformat()
        for fp, fdata in files:
            write_observed_atomic(fp, fdata, live_map, today)
    print(json.dumps({"results": results}, indent=2) if args.format == "json" else format_markdown(results))
    return 1 if any(r["status"] == "error" for r in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
