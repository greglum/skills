#!/usr/bin/env python3
"""Report the signed-in contributor's PR history and available upstream slots."""

import argparse
import json
import re
import subprocess
import sys

HISTORY = """
query($owner:String!, $name:String!, $endCursor:String) {
  viewer { login }
  repository(owner:$owner, name:$name) {
    id nameWithOwner
    pullRequests(first:100, after:$endCursor) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes { id number url createdAt state viewerDidAuthor }
    }
  }
}
"""

DETAIL = """
query($id:ID!) {
  viewer { login }
  node(id:$id) {
    ... on PullRequest {
      state viewerDidAuthor headRefOid baseRefOid isDraft mergeable reviewDecision
      labels(first:100) { totalCount nodes { name } }
      commits(last:1) { nodes { commit { oid statusCheckRollup { state } } } }
    }
  }
}
"""


def query(document, **variables):
    args = ["gh", "api", "graphql", "-f", f"query={document}"]
    for key, value in variables.items():
        args.extend(["-f", f"{key}={value}"])
    result = subprocess.run(args, capture_output=True, timeout=60)
    if result.returncode:
        raise ValueError("gh api failed. Check authentication, access and rate limits.")
    response = json.loads(result.stdout)
    if response.get("errors"):
        raise ValueError("GitHub returned partial data or GraphQL errors")
    return response["data"]


def open_details(node_id, login):
    data = query(DETAIL, id=node_id)
    pr = data["node"]
    if data["viewer"]["login"] != login or not pr["viewerDidAuthor"] or pr["state"] != "OPEN":
        raise ValueError("Viewer or PR changed during inventory. Refresh before proceeding.")
    labels = pr["labels"]
    if len(labels["nodes"]) != labels["totalCount"]:
        raise ValueError("Incomplete label list")
    commit = pr["commits"]["nodes"][0]["commit"]
    if commit["oid"] != pr["headRefOid"]:
        raise ValueError("CI commit differs from PR head")
    rollup = commit["statusCheckRollup"]
    return {
        "head": pr["headRefOid"], "base": pr["baseRefOid"], "draft": pr["isDraft"],
        "ci": rollup["state"] if rollup else None, "review": pr["reviewDecision"],
        "mergeable": pr["mergeable"], "labels": [item["name"] for item in labels["nodes"]],
    }


def inventory(repo, budget, repo_cap):
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo, re.ASCII):
        raise ValueError("Expected OWNER/REPO")
    limits = [budget] if repo_cap is None else [budget, repo_cap]
    if min(limits) < 0:
        raise ValueError("Limits must be nonnegative")
    owner, name = repo.split("/")
    variables = {"owner": owner, "name": name}
    groups = {"open": [], "closed": [], "merged": []}
    seen = set()
    identity = None
    while True:
        data = query(HISTORY, **variables)
        upstream = data["repository"]
        login = data["viewer"]["login"]
        history = upstream["pullRequests"]
        current = (login, upstream["id"], history["totalCount"])
        if not login or upstream["nameWithOwner"].casefold() != repo.casefold():
            raise ValueError("Verify signed-in account and canonical upstream")
        if identity is not None:
            if current[:2] != identity[:2]:
                raise ValueError("Account or repository changed during pagination. Rebind before retrying.")
            if current[2] != identity[2]:
                raise ValueError(
                    "PR count changed during pagination. Discard partial results. "
                    f"Search repo:{repo} is:pr author:{login} across all states."
                )
        identity = current
        for pr in history["nodes"]:
            if pr["id"] in seen:
                raise ValueError("Duplicate PR in paginated history")
            seen.add(pr["id"])
            if pr["viewerDidAuthor"] is False:
                continue
            if pr["viewerDidAuthor"] is not True:
                raise ValueError("Unknown PR author")
            row = {key: pr[key] for key in ("number", "url", "createdAt")}
            if pr["state"] == "OPEN":
                row.update(open_details(pr["id"], login))
            groups[pr["state"].lower()].append(row)
        page = history["pageInfo"]
        if page["hasNextPage"] is False:
            break
        if not page["endCursor"] or not history["nodes"]:
            raise ValueError("Missing next page of PR history")
        variables["endCursor"] = page["endCursor"]
    if len(seen) != history["totalCount"]:
        raise ValueError("Incomplete PR history")
    if not groups["merged"]:
        limits.append(1)
    cap = min(limits)
    return {
        "viewer": login, "repository": upstream["nameWithOwner"], **groups,
        "budget": {"requested": budget, "repo_cap": repo_cap, "cap": cap,
                   "remaining": max(0, cap - len(groups["open"]))},
    }


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError(message)


def main():
    parser = Parser(description=__doc__)
    parser.add_argument("repo")
    parser.add_argument("--budget", type=int, default=3)
    parser.add_argument("--repo-cap", type=int)
    try:
        print(json.dumps(inventory(**vars(parser.parse_args()))))
    except Exception as error:
        print(json.dumps({"error": str(error) or type(error).__name__}))
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
