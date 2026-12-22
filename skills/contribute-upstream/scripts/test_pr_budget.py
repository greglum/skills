import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from subprocess import CompletedProcess
from unittest.mock import patch

import pr_budget


def row(number, state, mine=True):
    return dict(number=number, id=str(number), url=f"https://github.com/org/project/pull/{number}",
                state=state, viewerDidAuthor=mine, createdAt="2026-01-01T00:00:00Z")


def page(rows, total, cursor=None):
    history = dict(nodes=rows, totalCount=total, pageInfo=dict(hasNextPage=bool(cursor), endCursor=cursor))
    return dict(viewer=dict(login="dev"), repository=dict(
        id="R", nameWithOwner="org/project", pullRequests=history))


DETAIL = dict(viewer=dict(login="dev"), node=dict(
    state="OPEN", viewerDidAuthor=True, headRefOid="abc", baseRefOid="def", isDraft=True,
    mergeable="CONFLICTING", reviewDecision="CHANGES_REQUESTED",
    labels=dict(totalCount=1, nodes=[dict(name="bug")]),
    commits=dict(nodes=[dict(commit=dict(oid="abc", statusCheckRollup=dict(state="FAILURE")))])))


class BudgetTest(unittest.TestCase):
    def run_cli(self, replies, *args, status=0):
        def fixture(command, **kwargs):
            fields = dict(arg.split("=", 1) for arg in command if "=" in arg)
            key = fields.get("id") or fields.get("endCursor") or "first"
            return CompletedProcess(command, 0, json.dumps({"data": replies[key]}))

        output = io.StringIO()
        with patch.object(sys, "argv", ["pr_budget", "org/project", *args]), \
                patch("subprocess.run", fixture), redirect_stdout(output):
            result = pr_budget.main()
        self.assertEqual(result, status, output.getvalue())
        return json.loads(output.getvalue())

    def test_other_authors_and_closed_work_never_unlock_a_second_slot(self):
        data = self.run_cli({"first": page([row(1, "MERGED", False), row(2, "CLOSED")], 3, "more"),
                             "more": page([row(3, "OPEN")], 3), "3": DETAIL})
        self.assertEqual(data["merged"], [])
        self.assertEqual(data["closed"][0]["number"], 2)
        self.assertEqual(data["budget"]["cap"], 1)
        self.assertEqual(data["budget"]["remaining"], 0)
        pr, = data["open"]
        self.assertTrue(pr["draft"])
        self.assertEqual((pr["ci"], pr["mergeable"], pr["review"], pr["labels"]),
                         ("FAILURE", "CONFLICTING", "CHANGES_REQUESTED", ["bug"]))

    def test_merge_credit_and_lower_limits(self):
        replies = {"first": page([row(1, "MERGED"), row(2, "OPEN")], 2), "2": DETAIL}
        for args, remaining in [((), 4), (("--repo-cap", "2"), 1),
                                (("--budget", "1", "--repo-cap", "4"), 0), (("--repo-cap", "0"), 0)]:
            with self.subTest(args=args):
                self.assertEqual(self.run_cli(replies, *args)["budget"]["remaining"], remaining)

    def test_only_count_drift_offers_an_author_search(self):
        first = page([row(1, "MERGED")], 2, "more")
        more = page([row(2, "CLOSED")], 3)
        for login, expected in [("dev", True), ("other", False)]:
            with self.subTest(login=login):
                more["viewer"]["login"] = login
                data = self.run_cli({"first": first, "more": more}, status=2)
                self.assertEqual(set(data), {"error"})
                self.assertEqual("repo:org/project is:pr author:dev" in data["error"], expected)

    def test_partial_or_inconsistent_inventory_returns_only_an_error(self):
        for response in [page([], 1), page([row(1, "OPEN"), row(1, "OPEN")], 2),
                         page([row(2, "OPEN")], 1), {"repository": None}]:
            data = self.run_cli({"first": response, "1": DETAIL, "2": dict(
                DETAIL, node=dict(DETAIL["node"], state="CLOSED"))}, status=2)
            self.assertEqual(set(data), {"error"})
