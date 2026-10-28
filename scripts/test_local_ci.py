"""Consequential delivery boundaries with mocked external GitHub and check processes."""

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


def load(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class LocalDelivery(unittest.TestCase):
    def setUp(self):
        self.ci = load("local-ci")
        self.merge = load("merge-local-ci")
        self.head, self.base = "a" * 40, "b" * 40

    def run_ci(self, *, error=None, moved=None, failed_post=None):
        posts = []

        def post(sha, state, description):
            posts.append((sha, state))
            if state == failed_post:
                raise subprocess.CalledProcessError(1, ["gh"])

        heads = iter([self.head, moved or self.head])

        def output(*args):
            if args[1:3] == ("rev-parse", "HEAD"):
                return next(heads)
            if args[1:3] == ("rev-parse", "origin/main"):
                return self.base
            return ""

        with tempfile.TemporaryDirectory() as directory, \
             patch.dict(os.environ, {"XDG_STATE_HOME": directory}), \
             patch.object(self.ci.os, "chdir"), patch.object(self.ci.os, "umask"), \
             patch.object(self.ci.signal, "signal"), \
             patch.object(self.ci, "output", side_effect=output), \
             patch.object(self.ci, "post", side_effect=post), \
             patch.object(self.ci, "run_gate", side_effect=error):
            result = self.ci.main()
            receipts = list(Path(directory).glob("skills-ci/*/result.json"))
            self.assertEqual(len(receipts), 1)
            self.assertEqual(json.loads(receipts[0].read_text())["head"], self.head)
        return result, posts

    def test_failed_verification_replaces_old_success_with_failure(self):
        result, posts = self.run_ci(error=subprocess.CalledProcessError(1, ["sh"]))
        self.assertEqual(result, 1)
        self.assertEqual(posts, [(self.head, "pending"), (self.head, "failure")])

    def test_interrupted_run_cannot_leave_success_visible(self):
        result, posts = self.run_ci(error=InterruptedError("terminated"))
        self.assertEqual(result, 1)
        self.assertEqual(posts[-1], (self.head, "error"))

    def test_moved_head_and_failed_status_publication_block_delivery(self):
        for options in ({"moved": "c" * 40}, {"failed_post": "success"},
                        {"failed_post": "pending"}):
            with self.subTest(options=options):
                result, posts = self.run_ci(**options)
                self.assertEqual(result, 1)
                if "moved" in options:
                    self.assertNotIn((self.head, "success"), posts)

    def test_dirty_tree_never_runs_or_posts_success(self):
        with patch.object(self.ci.os, "chdir"), patch.object(self.ci.os, "umask"), \
             patch.object(self.ci.signal, "signal"), \
             patch.object(self.ci, "output", side_effect=[self.head, self.base, " M source"]), \
             patch.object(self.ci, "run_gate") as gate, patch.object(self.ci, "post") as post:
            self.assertEqual(self.ci.main(), 1)
            gate.assert_not_called()
            post.assert_not_called()

    def test_merge_rejects_changed_head_base_and_untrusted_status_writer(self):
        info = {"state": "OPEN", "headRefOid": self.head, "baseRefName": "main"}
        status = {"context": "local-ci", "state": "success", "creator": {"login": "greglum"}}
        cases = [
            [dict(info, headRefOid="c" * 40)],
            [info, [dict(status, state="failure")]],
            [info, [dict(status, creator={"login": "other"})]],
            [info, [status], {"object": {"sha": "c" * 40}}],
        ]
        for responses in cases:
            with self.subTest(responses=responses), \
                 patch.object(sys, "argv", ["merge", "1", self.head, self.base]), \
                 patch.object(self.merge, "gh", side_effect=[json.dumps(x) for x in responses]), \
                 patch.object(self.merge.subprocess, "run") as merge:
                with self.assertRaises(ValueError):
                    self.merge.main()
                merge.assert_not_called()

    def test_successful_merge_uses_exact_head_and_detects_base_race(self):
        replies = [
            {"state": "OPEN", "headRefOid": self.head, "baseRefName": "main"},
            [{"context": "local-ci", "state": "success", "creator": {"login": "greglum"}}],
            {"object": {"sha": self.base}},
            {"mergeCommit": {"oid": "d" * 40}},
            {"parents": [{"sha": "c" * 40}]},
        ]
        with patch.object(sys, "argv", ["merge", "1", self.head, self.base]), \
             patch.object(self.merge, "gh", side_effect=[json.dumps(x) for x in replies]), \
             patch.object(self.merge.subprocess, "run") as merge:
            with self.assertRaisesRegex(ValueError, "main raced"):
                self.merge.main()
            command = merge.call_args.args[0]
            self.assertEqual(command[-2:], ["--match-head-commit", self.head])
            self.assertNotIn("--admin", command)

    def test_status_retries_transport_failure_but_not_authorization_failure(self):
        for message, expected in (("TLS handshake timeout", 3), ("HTTP 403 Forbidden", 1)):
            with self.subTest(message=message), \
                 patch.object(self.ci.subprocess, "run", return_value=subprocess.CompletedProcess([], 1, "", message)) as run, \
                 patch.object(self.ci.time, "sleep"):
                with self.assertRaises(subprocess.CalledProcessError):
                    self.ci.post(self.head, "pending", "checking")
                self.assertEqual(run.call_count, expected)

    def test_custom_hosted_workflows_cannot_return_unnoticed(self):
        root = Path(__file__).resolve().parent.parent
        active = root / ".github/workflows"
        files = list(active.glob("*.yml")) + list(active.glob("*.yaml"))
        self.assertEqual(files, [], "No custom Actions while the repository has no budget")


if __name__ == "__main__":
    unittest.main()
