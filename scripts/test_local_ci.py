"""Consequential delivery boundaries with mocked external GitHub and check processes."""

import contextlib
import hashlib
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


def _git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], check=True,
                          capture_output=True, text=True).stdout.strip()


def _commit(root, msg="init"):
    _git(root, "-c", "user.name=Fixture", "-c", "user.email=fixture", "commit", "-qm", msg)


class LocalDelivery(unittest.TestCase):
    def setUp(self):
        self.ci = load("local-ci")
        self.merge = load("merge-local-ci")
        self.head, self.base = "a" * 40, "b" * 40

    def run_ci(self, *, error=None, moved=None, failed_post=None, policy=None, failed_write=False, bytes_seq=None):
        posts, self.posted = [], []
        policy = policy or (lambda root, base, logs: (
            ["--ignore-gitleaks-allow", "--config", str(logs / "trusted.gitleaks.toml")],
            {".gitleaks.toml": {"mode": "base", "sha256": "c" * 64}}))

        def post(sha, state, description):
            posts.append((sha, state))
            on_disk = [json.loads(path.read_text())["state"]
                       for path in Path(self.state_dir).glob("skills-ci/*/result.json")]
            self.posted.append((state, description, on_disk))
            if state == failed_post:
                raise subprocess.CalledProcessError(1, ["gh"])

        heads = iter([self.head, moved or self.head])
        writes = (patch.object(self.ci.Path, "write_text", side_effect=OSError("disk full"))
                  if failed_write else contextlib.nullcontext())

        def output(*args):
            if args[1:3] == ("rev-parse", "HEAD"):
                return next(heads)
            if args[1:3] == ("rev-parse", "origin/main"):
                return self.base
            return ""

        @contextlib.contextmanager
        def fake_worktree(root, sha, logs):
            yield self.ci.Path(".")

        with tempfile.TemporaryDirectory() as directory, \
             patch.dict(os.environ, {"XDG_STATE_HOME": directory}), \
             patch.object(self.ci.os, "chdir"), patch.object(self.ci.os, "umask"), \
             patch.object(self.ci.signal, "signal"), \
             patch.object(self.ci, "output", side_effect=output), \
             patch.object(self.ci, "output_bytes", side_effect=bytes_seq or [b"H a\0", b"H a\0"]), \
             patch.object(self.ci, "post", side_effect=post), \
             patch.object(self.ci, "gitleaks_policy", side_effect=policy), \
             patch.object(self.ci, "clean_worktree", side_effect=fake_worktree), \
             patch.object(self.ci, "run_gate", side_effect=error), writes:
            self.state_dir = directory
            result = self.ci.main()
            receipts = list(Path(directory).glob("skills-ci/*/result.json"))
            self.assertEqual(len(receipts), 0 if failed_write else 1)
            if receipts:
                self.receipt = json.loads(receipts[0].read_text())
                self.assertEqual(self.receipt["head"], self.head)
        return result, posts

    def test_success_is_base_bound_and_receipt_persists_before_post(self):
        result, posts = self.run_ci()
        description = f"Catalog, bundled tests and secret scans passed locally (base {self.base})"
        self.assertEqual((result, posts[-1]), (0, (self.head, "success")))
        self.assertEqual(self.posted[-1], ("success", description, ["success"]))
        self.assertLessEqual(len(description), 140)
        self.assertEqual(self.receipt["description"], description)

    def test_receipt_write_failure_never_posts_success(self):
        result, posts = self.run_ci(failed_write=True)
        self.assertEqual((result, posts), (1, [(self.head, "pending"), (self.head, "error")]))

    def test_failed_verification_replaces_old_success_with_failure(self):
        result, posts = self.run_ci(error=subprocess.CalledProcessError(1, ["sh"]))
        self.assertEqual(result, 1)
        self.assertEqual(posts, [(self.head, "pending"), (self.head, "failure")])

    def test_gitleaks_findings_fail_but_unavailable_scans_error(self):
        commands = []
        self.run_ci(error=lambda command, log, cwd=None: commands.append(command))
        scans = [command for command in commands if command[0] == "gitleaks"]
        self.assertEqual([scan[scan.index("--exit-code") + 1] for scan in scans], ["2", "2"])
        for scan in scans:
            self.assertIn("--ignore-gitleaks-allow", scan)
            self.assertEqual(Path(scan[scan.index("--config") + 1]).name, "trusted.gitleaks.toml")
        git_scan = next(scan for scan in scans if scan[1] == "git")
        self.assertIn(f"--log-opts=--diff-merges=separate --text --no-textconv {self.base}..{self.head}", git_scan)
        self.assertEqual(self.receipt["gitleaks_policy"][".gitleaks.toml"]["sha256"], "c" * 64)
        for code, expected in ((2, "failure"), (1, "error")):
            with self.subTest(code=code):
                result, posts = self.run_ci(error=subprocess.CalledProcessError(code, scans[0]))
                self.assertEqual((result, posts[-1]), (1, (self.head, expected)))

    def test_candidate_policy_rejection_fails_before_any_scan(self):
        def reject(root, base, logs):
            raise self.ci.PolicyError("Candidate .gitleaksignore differs from trusted base")
        commands = []
        result, posts = self.run_ci(error=lambda command, log, cwd=None: commands.append(command),
                                    policy=reject)
        self.assertEqual((result, posts[-1], commands), (1, (self.head, "failure"), []))
        self.assertIn(".gitleaksignore", self.receipt["gitleaks_policy"]["rejected"])

    def test_policy_pins_base_blobs_and_rejects_candidate_overrides(self):
        trusted = b"[extend]\nuseDefault = true\n"
        with tempfile.TemporaryDirectory() as directory:
            root, logs = Path(directory, "repo"), Path(directory, "logs")
            root.mkdir()
            logs.mkdir()
            _git(root, "init", "-q")
            (root / ".gitleaks.toml").write_bytes(trusted)
            _git(root, "add", ".gitleaks.toml")
            base = _git(root, "write-tree")
            with patch.dict(os.environ, {"GITLEAKS_CONFIG": "/candidate.toml"}):
                flags, record = self.ci.gitleaks_policy(root, base, logs)
                self.assertNotIn("GITLEAKS_CONFIG", os.environ)
            config = Path(flags[flags.index("--config") + 1])
            ignore = Path(flags[flags.index("--gitleaks-ignore-path") + 1])
            self.assertEqual((flags[0], config.read_bytes(), ignore.read_bytes()),
                             ("--ignore-gitleaks-allow", trusted, b""))
            self.assertEqual(record[".gitleaks.toml"],
                             {"mode": "base", "sha256": hashlib.sha256(trusted).hexdigest()})
            self.assertEqual(record[".gitleaksignore"]["mode"], "empty")
            for name, content in ((".gitleaks.toml", b"[extend]\nuseDefault = false\n"),
                                  (".gitleaksignore", b"leaky.py:generic-api-key:1\n")):
                with self.subTest(name=name):
                    original = (root / name).read_bytes() if (root / name).exists() else None
                    (root / name).write_bytes(content)
                    with self.assertRaises(self.ci.PolicyError):
                        self.ci.gitleaks_policy(root, base, logs)
                    if original is None:
                        (root / name).unlink()
                    else:
                        (root / name).write_bytes(original)
            (root / ".gitleaks.toml").unlink()
            _git(root, "rm", "-q", "--cached", ".gitleaks.toml")
            flags, record = self.ci.gitleaks_policy(root, _git(root, "write-tree"), logs)
            self.assertNotIn("--config", flags)
            self.assertEqual(record[".gitleaks.toml"], {"mode": "builtin", "sha256": None})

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
                self.assertEqual(self.receipt["state"], "error")

    def test_dirty_tree_never_runs_or_posts_success(self):
        with patch.object(self.ci.os, "chdir"), patch.object(self.ci.os, "umask"), \
             patch.object(self.ci.signal, "signal"), \
             patch.object(self.ci, "output", side_effect=[self.head, self.base, " M source"]), \
             patch.object(self.ci, "run_gate") as gate, patch.object(self.ci, "post") as post:
            self.assertEqual(self.ci.main(), 1)
            gate.assert_not_called()
            post.assert_not_called()

    def test_assume_unchanged_and_skip_worktree_reject_pre_and_post_checks(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            _git(repo, "init", "-q")
            (repo / "tracked.py").write_text("x = 1\n")
            _git(repo, "add", "tracked.py")
            _commit(repo)
            cwd = os.getcwd()
            try:
                os.chdir(repo)
                self.assertTrue(self.ci.clean_tree())
                (repo / "tracked.py").write_text("x = 2\n")
                for flag in ("--assume-unchanged", "--skip-worktree"):
                    with self.subTest(git_flag=flag):
                        _git(repo, "update-index", flag, "tracked.py")
                        self.assertEqual(_git(repo, "status", "--porcelain", "--untracked-files=all"), "")
                        self.assertFalse(self.ci.clean_tree())
                        _git(repo, "update-index", "--no-" + flag[2:], "tracked.py")
            finally:
                os.chdir(cwd)

        for entry in (b"h tracked.py\0", b"S tracked.py\0"):
            with self.subTest(entry=entry):
                with patch.object(self.ci.os, "chdir"), patch.object(self.ci.os, "umask"), \
                     patch.object(self.ci.signal, "signal"), \
                     patch.object(self.ci, "output", side_effect=[self.head, self.base, ""]), \
                     patch.object(self.ci, "output_bytes", return_value=entry), \
                     patch.object(self.ci, "run_gate") as gate, patch.object(self.ci, "post") as post:
                    self.assertEqual(self.ci.main(), 1)
                    gate.assert_not_called()
                    post.assert_not_called()
                result, posts = self.run_ci(bytes_seq=[b"H a\0", entry])
                self.assertEqual(result, 1)
                self.assertNotIn((self.head, "success"), posts)
                self.assertEqual(self.receipt["state"], "error")

    def test_merge_rejects_changed_head_base_and_untrusted_status_writer(self):
        info = {"state": "OPEN", "headRefOid": self.head, "baseRefName": "main"}
        status = {"context": "local-ci", "state": "success", "creator": {"login": "greglum"},
                  "description": f"Checks passed locally (base {self.base})"}
        cases = [
            [dict(info, headRefOid="c" * 40)],
            [info, [dict(status, state="failure")]],
            [info, [dict(status, creator={"login": "other"})]],
            [info, [dict(status, description=f"Checks passed locally (base {'c' * 40})")]],
            [info, [dict(status, description=None)]],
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
            [{"context": "local-ci", "state": "success", "creator": {"login": "greglum"},
              "description": f"Checks passed locally (base {self.base})"}],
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
