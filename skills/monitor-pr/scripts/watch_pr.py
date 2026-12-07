#!/usr/bin/env python3
"""Bounded, read-only GitHub PR event notifications. Never a merge gate."""

import argparse
import fcntl
import hashlib
import html
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time


FIELDS = "url,state,headRefOid,baseRefOid,baseRefName,isDraft,mergeStateStatus,reviewDecision,autoMergeRequest"
ENDPOINTS = ("headRefOid", "baseRefOid", "baseRefName", "state")
CHECK_GROUPS = {"pending": "pending", "fail": "failing", "cancel": "failing",
                "pass": "passing", "skipping": "skipped"}
EVIDENCE_ONLY = "Evidence only. Assess merge readiness separately."
BODY_LIMIT = 1200
THREADS = """
query($owner:String!, $name:String!, $number:Int!, $endCursor:String) {
  repository(owner:$owner, name:$name) {
    pullRequest(number:$number) {
      reviewThreads(first:100, after:$endCursor) {
        pageInfo { hasNextPage endCursor }
        nodes { id isResolved isOutdated path line }
      }
    }
  }
}
"""
BRIEF = """
query($owner:String!, $name:String!, $number:Int!, $endCursor:String) {
  repository(owner:$owner, name:$name) {
    pullRequest(number:$number) {
      url state headRefOid baseRefOid baseRefName title body additions deletions changedFiles
      closingIssuesReferences(first:100, after:$endCursor) {
        pageInfo { hasNextPage endCursor }
        nodes { number title url }
      }
    }
  }
}
"""


def gh(args, allowed=(0,), empty_checks=False):
    result = subprocess.run(["gh", *args], text=True, capture_output=True, timeout=30)
    if result.returncode not in allowed:
        raise ValueError(f"GitHub command failed ({result.returncode}): gh {' '.join(args[:2])}")
    if (empty_checks and result.returncode == 1 and not result.stdout.strip()
            and re.fullmatch(r"no checks reported on the '[^\n]+' branch\s*", result.stderr)):
        return []
    data = json.loads(result.stdout)
    if isinstance(data, dict) and data.get("errors"):
        raise ValueError("GitHub returned GraphQL errors; snapshot incomplete")
    return data


def fingerprint(value):
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def metadata(repo, number):
    value = gh(["pr", "view", str(number), "--repo", repo, "--json", FIELDS])
    if not isinstance(value, dict) or any(key not in value for key in FIELDS.split(",")):
        raise ValueError("incomplete PR metadata")
    if not value["headRefOid"] or not value["baseRefOid"]:
        raise ValueError("PR endpoints unavailable")
    auto_merge = value["autoMergeRequest"]
    if auto_merge is not None:
        value["autoMergeRequest"] = {key: auto_merge[key] for key in ("enabledAt", "mergeMethod")}
    return value


def rest_records(repo, number, kind):
    endpoints = {"comments": f"repos/{repo}/issues/{number}/comments",
                 "reviews": f"repos/{repo}/pulls/{number}/reviews",
                 "inline_comments": f"repos/{repo}/pulls/{number}/comments"}
    endpoint = endpoints[kind]
    pages = gh(["api", endpoint + "?per_page=100", "--paginate", "--slurp"])
    records = []
    for page in pages:
        for row in page:
            records.append({"id": row["id"], "url": row["html_url"],
                            "updated": row.get("updated_at", row.get("submitted_at")),
                            "state": row.get("state"), "commit": row.get("commit_id"),
                            "body_hash": fingerprint(row["body"])})
    return sorted(records, key=lambda row: row["id"])


def threads(repo, number):
    owner, name = repo.split("/")
    pages = gh(["api", "graphql", "--paginate", "--slurp", "-f", f"query={THREADS}",
                "-f", f"owner={owner}", "-f", f"name={name}", "-F", f"number={number}"])
    result = []
    for page in pages:
        if page.get("errors"):
            raise ValueError("GitHub returned thread pagination errors")
        connection = page["data"]["repository"]["pullRequest"]["reviewThreads"]
        result.extend(connection["nodes"])
    if not pages or connection["pageInfo"]["hasNextPage"]:
        raise ValueError("incomplete thread pagination")
    return sorted(result, key=lambda row: row["id"])


def pr_checks(repo, number, *, include_state=False):
    fields = "name,workflow,bucket,link"
    if include_state:
        fields += ",state"
    checks = gh(["pr", "checks", str(number), "--repo", repo, "--json",
                 fields], allowed=(0, 1, 8), empty_checks=True)
    if not isinstance(checks, list) or any(row.get("bucket") not in CHECK_GROUPS for row in checks):
        raise ValueError("unknown check schema")
    return sorted(checks, key=lambda row: json.dumps(row, sort_keys=True))


def require_same_endpoints(before, after):
    if any(before[key] != after[key] for key in ENDPOINTS):
        raise ValueError("PR endpoints changed during collection; retry after inspection")


def snapshot(repo, number):
    before = metadata(repo, number)
    value = {"pr": before, "checks": pr_checks(repo, number),
             "comments": rest_records(repo, number, "comments"),
             "reviews": rest_records(repo, number, "reviews"),
             "inline_comments": rest_records(repo, number, "inline_comments"),
             "threads": threads(repo, number)}
    require_same_endpoints(before, metadata(repo, number))
    return value


def review_brief(repo, number):
    owner, name = repo.split("/")
    pages = gh(["api", "graphql", "--paginate", "--slurp", "-f", f"query={BRIEF}",
                "-f", f"owner={owner}", "-f", f"name={name}", "-F", f"number={number}"])
    pr = None
    issues = []
    for page in pages:
        if page.get("errors"):
            raise ValueError("GitHub returned issue pagination errors")
        row = page["data"]["repository"]["pullRequest"]
        if pr is None:
            pr = row
        require_same_endpoints(pr, row)
        connection = row["closingIssuesReferences"]
        issues.extend(connection["nodes"])
    if pr is None or connection["pageInfo"]["hasNextPage"]:
        raise ValueError("incomplete closing issue pagination")

    groups = {group: [] for group in ("pending", "failing", "passing", "skipped")}
    for check in pr_checks(repo, number, include_state=True):
        groups[CHECK_GROUPS[check["bucket"]]].append(check)
    require_same_endpoints(pr, metadata(repo, number))
    body = pr["body"]
    return {"notice": EVIDENCE_ONLY, "readiness": "not assessed", "url": pr["url"],
            "head": pr["headRefOid"], "base": pr["baseRefOid"], "title": pr["title"],
            "body_excerpt": body[:BODY_LIMIT], "body_truncated": len(body) > BODY_LIMIT,
            "closing_issues": sorted(issues, key=lambda row: row["url"]),
            "diff": {key: pr[key] for key in ("additions", "deletions", "changedFiles")},
            "checks": groups}


def untrusted(value):
    text = "".join(char if char.isprintable() or char == "\n" else ascii(char)[1:-1] for char in value)
    return f"<untrusted_pr_data>{html.escape(text, quote=False)}</untrusted_pr_data>"


def brief_text(brief):
    diff = brief["diff"]
    suffix = " (truncated)" if brief["body_truncated"] else ""
    lines = [brief["notice"], f"PR {brief['url']}", f"Head {brief['head']} / Base {brief['base']}",
             f"Title: {untrusted(brief['title'])}", f"Body{suffix}: {untrusted(brief['body_excerpt'])}",
             f"Diff: +{diff['additions']} -{diff['deletions']} across {diff['changedFiles']} files",
             f"Closing issues ({len(brief['closing_issues'])})"]
    for issue in brief["closing_issues"]:
        lines.append(f"  #{issue['number']} {untrusted(issue['title'])} {issue['url']}")
    for group, checks in brief["checks"].items():
        lines.append(f"{group.capitalize()} checks ({len(checks)})")
        for check in checks:
            label = " / ".join(part for part in (check["workflow"], check["name"]) if part)
            details = ", ".join(part for part in (check["bucket"], check.get("state")) if part)
            link = f" {untrusted(check['link'])}" if check["link"] else ""
            lines.append(f"  {untrusted(label)} ({details}){link}")
    return "\n".join(lines)


def load_state(path, target):
    if not path.exists():
        return None
    state = json.loads(path.read_text())
    if state.get("schema") != 1 or state.get("target") != target:
        raise ValueError("incompatible watcher state; preserve it and select a new state directory")
    previous = state["snapshot"]
    if not isinstance(previous, dict) or set(previous) != {"pr", "checks", "comments", "reviews", "inline_comments", "threads"}:
        raise ValueError("invalid watcher snapshot")
    if state.get("snapshot_hash") != fingerprint(previous):
        raise ValueError("corrupt watcher snapshot; preserve it and select a new state directory")
    return previous


def save_state(path, target, value):
    if path.is_symlink():
        raise ValueError("refusing to overwrite symbolic link state file")
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent))
    pending = Path(tmp_name)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            fd = -1
            json.dump({"schema": 1, "target": target, "snapshot": value,
                       "snapshot_hash": fingerprint(value)}, handle, sort_keys=True)
            handle.flush()
            os.fsync(handle.fileno())
        pending.replace(path)
    except Exception:
        if fd >= 0:
            os.close(fd)
        pending.unlink(missing_ok=True)
        raise


def observe(previous, current):
    changed = [key for key in current if previous is None or current[key] != previous[key]]
    pr = current["pr"]
    unresolved = sum(not row["isResolved"] for row in current["threads"])
    failed = sum(row["bucket"] in ("fail", "cancel") for row in current["checks"])
    return {"event": "initial" if previous is None else "changed", "changed": changed,
            "url": pr["url"], "head": pr["headRefOid"], "base": pr["baseRefOid"],
            "state": pr["state"], "merge_state": pr["mergeStateStatus"],
            "review_decision": pr["reviewDecision"], "unresolved_threads": unresolved,
            "failed_checks": failed, "check_count": len(current["checks"]),
            "readiness": "not assessed"}


def watch(args, path, target):
    previous = load_state(path, target)
    deadline = time.monotonic() + args.timeout
    while True:
        current = snapshot(args.repo, args.number)
        event = observe(previous, current)
        terminal = current["pr"]["state"] in ("MERGED", "CLOSED")
        if event["changed"] or args.once or terminal:
            print(json.dumps(event, sort_keys=True), flush=True)
        save_state(path, target, current)
        if args.once or terminal or (previous is not None and event["changed"]):
            return 0
        previous = current
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return 3
        time.sleep(min(args.interval, remaining))
        if time.monotonic() >= deadline:
            return 3


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("number", type=int)
    parser.add_argument("--repo", required=True, help="GitHub.com owner/repository")
    parser.add_argument("--brief", action="store_true", help="print one read-only PR review brief")
    parser.add_argument("--json", action="store_true", help="print the brief as JSON")
    parser.add_argument("--once", action="store_true")
    parser.add_argument("--timeout", type=int, default=300, help="polling window in seconds")
    parser.add_argument("--interval", type=int, default=30)
    parser.add_argument("--state-dir", type=Path,
                        default=Path.home() / ".local/state/skills/monitor-pr")
    args = parser.parse_args()
    if args.json and not args.brief:
        parser.error("--json requires --brief; watcher events already use JSON")
    if args.number < 1 or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", args.repo):
        parser.error("positive PR number and owner/repository required")
    os.environ["GH_HOST"] = "github.com"
    if args.brief:
        brief = review_brief(args.repo, args.number)
        print(json.dumps(brief, sort_keys=True) if args.json else brief_text(brief))
        return 0
    if args.interval < 5 or args.timeout < 1:
        parser.error("positive timeout and interval >= 5 required")
    target = f"{args.repo.lower()}#{args.number}"
    args.state_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    path = args.state_dir / (hashlib.sha256(target.encode()).hexdigest() + ".json")
    with path.with_suffix(".lock").open("a") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("another watcher owns this target in this state directory", file=sys.stderr)
            return 2
        return watch(args, path, target)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as error:
        print(f"monitor-pr unavailable: {error}", file=sys.stderr)
        sys.exit(1)
