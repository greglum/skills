#!/usr/bin/env python3
"""Merge authorized, independently reviewed work without changing protection."""

import json
import re
import subprocess
import sys

REPO = "greglum/skills"


def gh(*args: str) -> str:
    return subprocess.check_output(["gh", *args], text=True).strip()


def main() -> int:
    if len(sys.argv) != 4 or not sys.argv[1].isdigit() or not all(
        re.fullmatch(r"[0-9a-f]{40}", sha) for sha in sys.argv[2:]
    ):
        raise ValueError("Usage: merge-local-ci.py <pr> <reviewed head> <reviewed main>")
    pr, head, base = sys.argv[1:]
    info = json.loads(gh("pr", "view", pr, "--repo", REPO,
                         "--json", "state,headRefOid,baseRefName"))
    if (info["state"], info["headRefOid"], info["baseRefName"]) != ("OPEN", head, "main"):
        raise ValueError("PR state, head or target changed since review")
    statuses = json.loads(gh("api", f"repos/{REPO}/commits/{head}/statuses?per_page=100"))
    latest = next((item for item in statuses if item["context"] == "local-ci"), None)
    if not latest or latest["state"] != "success" or latest["creator"]["login"] != "greglum":
        raise ValueError("Expected latest local-ci success from greglum on reviewed head")
    if f"(base {base})" not in (latest.get("description") or ""):
        raise ValueError("Latest local-ci success was not run against the reviewed main")
    current = json.loads(gh("api", f"repos/{REPO}/git/ref/heads/main"))["object"]["sha"]
    if current != base:
        raise ValueError("Main changed since review")
    subprocess.run(["gh", "pr", "merge", pr, "--repo", REPO, "--squash",
                    "--match-head-commit", head], check=True)
    merged = json.loads(gh("pr", "view", pr, "--repo", REPO,
                           "--json", "mergeCommit"))["mergeCommit"]["oid"]
    parent = json.loads(gh("api", f"repos/{REPO}/git/commits/{merged}"))["parents"][0]["sha"]
    if parent != base:
        raise ValueError("Merged, but main raced. Review the base delta before dependent delivery")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)
