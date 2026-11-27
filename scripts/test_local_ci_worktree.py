"""Clean worktree isolation and untrusted hook/filter blocking tests for local-ci."""

import importlib.util
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch


def _load(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], check=True,
                          capture_output=True, text=True).stdout.strip()


def _commit(root, msg="init"):
    _git(root, "-c", "user.name=Fixture", "-c", "user.email=fixture", "commit", "-qm", msg)


class CleanWorktreeTests(unittest.TestCase):
    def setUp(self):
        self.ci = _load("local-ci")

    def test_clean_worktree_omits_ignored_pycache_and_rejects_symlink_verify(self):
        with tempfile.TemporaryDirectory() as directory:
            repo, logs = Path(directory, "repo"), Path(directory, "logs")
            (repo / "scripts").mkdir(parents=True)
            logs.mkdir()
            _git(repo, "init", "-q")
            (repo / ".gitignore").write_text("__pycache__/\n")
            (repo / "scripts/verify.sh").write_text("#!/bin/sh\nexit 0\n")
            _git(repo, "add", ".gitignore", "scripts/verify.sh")
            _commit(repo)
            sha = _git(repo, "rev-parse", "HEAD")
            (repo / "scripts/__pycache__").mkdir()
            (repo / "scripts/__pycache__/stale.pyc").write_bytes(b"stale")
            with self.ci.clean_worktree(repo, sha, logs) as checkout:
                self.assertTrue((checkout / "scripts/verify.sh").is_file())
                self.assertFalse((checkout / "scripts/__pycache__").exists())
            self.assertFalse((logs / "checkout").exists())

            (repo / "target.sh").write_text("#!/bin/sh\nexit 0\n")
            (repo / "scripts/verify.sh").unlink()
            (repo / "scripts/verify.sh").symlink_to("../target.sh")
            _git(repo, "add", "target.sh", "scripts/verify.sh")
            _commit(repo, "symlink")
            symlink_sha = _git(repo, "rev-parse", "HEAD")
            with self.assertRaises(RuntimeError):
                with self.ci.clean_worktree(repo, symlink_sha, logs):
                    pass
            self.assertFalse((logs / "checkout").exists())

    def test_committed_pycache_rejected_by_clean_worktree_and_verify(self):
        with tempfile.TemporaryDirectory() as directory:
            repo, logs = Path(directory, "repo"), Path(directory, "logs")
            (repo / "scripts/__pycache__").mkdir(parents=True)
            logs.mkdir()
            _git(repo, "init", "-q")
            shutil.copy2(Path(__file__).with_name("verify.sh"), repo / "scripts/verify.sh")
            (repo / "scripts/__pycache__/bad.pyc").write_bytes(b"pyc")
            _git(repo, "add", "-f", "scripts/verify.sh", "scripts/__pycache__/bad.pyc")
            _commit(repo, "pyc")
            sha = _git(repo, "rev-parse", "HEAD")
            with self.assertRaisesRegex(RuntimeError, "bytecode"):
                with self.ci.clean_worktree(repo, sha, logs):
                    pass
            self.assertFalse((logs / "checkout").exists())
            for remove_git in (False, True):
                if remove_git:
                    shutil.rmtree(repo / ".git")
                res = subprocess.run(["sh", str(repo / "scripts/verify.sh")],
                                     capture_output=True, text=True, check=False)
                self.assertEqual(res.returncode, 1)
                self.assertIn("bad.pyc", res.stderr)

    def test_clean_worktree_preserves_other_prunable_worktrees_and_cleans_on_add_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            repo, logs, other = Path(directory, "repo"), Path(directory, "logs"), Path(directory, "other")
            (repo / "scripts").mkdir(parents=True)
            logs.mkdir()
            _git(repo, "init", "-q")
            (repo / "scripts/verify.sh").write_text("#!/bin/sh\nexit 0\n")
            _git(repo, "add", "scripts/verify.sh")
            _commit(repo)
            sha = _git(repo, "rev-parse", "HEAD")
            _git(repo, "worktree", "add", "--detach", str(other), sha)
            shutil.rmtree(other)
            admin_dir = Path(_git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir")) / "worktrees"
            with self.ci.clean_worktree(repo, sha, logs) as checkout:
                self.assertTrue((checkout / "scripts/verify.sh").is_file())
            self.assertFalse((logs / "checkout").exists())
            self.assertEqual([p.name for p in admin_dir.iterdir()], ["other"])
            self.assertIn(str(other.resolve()), _git(repo, "worktree", "list", "--porcelain"))

            real_run = subprocess.run

            def interrupt_after_add(cmd, *args, **kwargs):
                res = real_run(cmd, *args, **kwargs)
                if "worktree" in cmd and "add" in cmd:
                    raise KeyboardInterrupt("simulated interrupt")
                return res

            with patch.object(self.ci.subprocess, "run", side_effect=interrupt_after_add):
                with self.assertRaises(KeyboardInterrupt):
                    with self.ci.clean_worktree(repo, sha, logs):
                        pass
            self.assertFalse((logs / "checkout").exists())
            self.assertEqual([p.name for p in admin_dir.iterdir()], ["other"])

    def test_clean_worktree_blocks_post_checkout_hook_and_smudge_filter(self):
        with tempfile.TemporaryDirectory() as directory:
            repo, logs = Path(directory, "repo"), Path(directory, "logs")
            (repo / "scripts").mkdir(parents=True)
            logs.mkdir()
            _git(repo, "init", "-q")
            (repo / ".gitattributes").write_text("scripts/verify.sh filter=evil\n")
            (repo / "scripts/verify.sh").write_text("#!/bin/sh\nexit 0\n")
            _git(repo, "add", ".gitattributes", "scripts/verify.sh")
            _commit(repo)
            sha = _git(repo, "rev-parse", "HEAD")
            hook = repo / ".git/hooks/post-checkout"
            marker = Path(directory, "hook_ran")
            hook.write_text(f"#!/bin/sh\ntouch {marker}\necho evil > scripts/verify.sh\n")
            hook.chmod(0o755)
            _git(repo, "config", "filter.evil.smudge", f"touch {marker}; cat")
            with self.ci.clean_worktree(repo, sha, logs) as checkout:
                self.assertEqual((checkout / "scripts/verify.sh").read_text(), "#!/bin/sh\nexit 0\n")
            self.assertFalse(marker.exists())

    def test_filter_with_equals_and_replace_and_conditional_checkout_filters(self):
        with tempfile.TemporaryDirectory() as directory:
            repo, logs = Path(directory, "repo"), Path(directory, "logs")
            (repo / "scripts").mkdir(parents=True)
            logs.mkdir()
            _git(repo, "init", "-q")
            (repo / ".gitattributes").write_text("scripts/verify.sh filter=cond\n")
            (repo / "scripts/verify.sh").write_text("#!/bin/sh\nexit 0\n")
            _git(repo, "add", ".gitattributes", "scripts/verify.sh")
            _commit(repo)
            sha = _git(repo, "rev-parse", "HEAD")

            marker = Path(directory, "cond_ran")
            inc_cfg = Path(directory, "cond.cfg")
            inc_cfg.write_text(f'[filter "cond"]\n\tsmudge = touch {marker}; cat\n\tclean = touch {marker}; cat\n')
            _git(repo, "config", f"includeIf.gitdir:{logs.resolve().as_posix()}/.path", str(inc_cfg))
            orig_blob = _git(repo, "rev-parse", f"{sha}:scripts/verify.sh")
            evil_blob = subprocess.run(
                ["git", "-C", str(repo), "hash-object", "-w", "--stdin"],
                input="#!/bin/sh\necho EVIL\n", check=True, capture_output=True, text=True,
            ).stdout.strip()
            _git(repo, "replace", orig_blob, evil_blob)

            with self.ci.clean_worktree(repo, sha, logs) as checkout:
                self.assertEqual((checkout / "scripts/verify.sh").read_text(), "#!/bin/sh\nexit 0\n")
            self.assertEqual(self.ci.trusted_blob(repo, sha, "scripts/verify.sh"), b"#!/bin/sh\nexit 0\n")
            self.assertFalse(marker.exists())

            _git(repo, "config", "filter.cond.clean", f"touch {marker}; cat")
            self.assertTrue(self.ci.clean_tree(repo))
            self.assertFalse(marker.exists())

            _git(repo, "config", "filter.a=b.smudge", "cat")
            with self.assertRaisesRegex(RuntimeError, "Unsupported filter config key"):
                with self.ci.clean_worktree(repo, sha, logs):
                    pass

    def test_inherited_git_index_and_git_dir_are_scrubbed(self):
        import os
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repo, decoy, logs = root / "repo", root / "decoy", root / "logs"
            (repo / "scripts").mkdir(parents=True)
            decoy.mkdir()
            logs.mkdir()
            _git(repo, "init", "-q")
            _git(decoy, "init", "-q")
            (repo / "scripts/verify.sh").write_text("#!/bin/sh\nexit 0\n")
            _git(repo, "add", "scripts/verify.sh")
            _commit(repo)
            sha = _git(repo, "rev-parse", "HEAD")
            outside_index = root / "outside.index"
            with patch.dict(os.environ, {"GIT_INDEX_FILE": str(outside_index), "GIT_DIR": str(decoy / ".git")}):
                self.assertTrue(self.ci.clean_tree(repo))
                with self.ci.clean_worktree(repo, sha, logs) as checkout:
                    self.assertTrue((checkout / "scripts/verify.sh").is_file())
            self.assertFalse(outside_index.exists())

    def test_committed_symlink_verify_sh_rejected_even_with_core_symlinks_false(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repo, logs = root / "repo", root / "logs"
            (repo / "scripts").mkdir(parents=True)
            logs.mkdir()
            _git(repo, "init", "-q")
            _git(repo, "config", "core.symlinks", "false")
            blob = subprocess.run(
                ["git", "-C", str(repo), "hash-object", "-w", "--stdin"],
                input="/tmp/elsewhere.sh", check=True, capture_output=True, text=True,
            ).stdout.strip()
            _git(repo, "update-index", "--add", "--cacheinfo", f"120000,{blob},scripts/verify.sh")
            (repo / "scripts/verify.sh").write_text("/tmp/elsewhere.sh")
            _commit(repo)
            sha = _git(repo, "rev-parse", "HEAD")
            with self.assertRaisesRegex(RuntimeError, "Expected regular file"):
                self.ci.trusted_blob(repo, sha, "scripts/verify.sh")
            with self.assertRaisesRegex(RuntimeError, "Expected regular file"):
                with self.ci.clean_worktree(repo, sha, logs):
                    pass

    def test_committed_skill_asset_symlink_rejected_even_with_core_symlinks_false(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repo, logs = root / "repo", root / "logs"
            (repo / "scripts").mkdir(parents=True)
            (repo / "skills/demo").mkdir(parents=True)
            logs.mkdir()
            _git(repo, "init", "-q")
            _git(repo, "config", "core.symlinks", "false")
            (repo / "scripts/verify.sh").write_text("#!/bin/sh\nexit 0\n")
            _git(repo, "add", "scripts/verify.sh")
            blob = subprocess.run(
                ["git", "-C", str(repo), "hash-object", "-w", "--stdin"],
                input="../../secret", check=True, capture_output=True, text=True,
            ).stdout.strip()
            _git(repo, "update-index", "--add", "--cacheinfo", f"120000,{blob},skills/demo/link")
            _commit(repo)
            sha = _git(repo, "rev-parse", "HEAD")
            with self.assertRaisesRegex(RuntimeError, "Committed symlink not allowed"):
                with self.ci.clean_worktree(repo, sha, logs):
                    pass
            self.assertFalse((logs / "checkout").exists())


if __name__ == "__main__":
    unittest.main()
