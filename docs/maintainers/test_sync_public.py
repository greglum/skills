import importlib.util
import io
import os
from pathlib import Path
import subprocess
import tarfile
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("sync_public", Path(__file__).with_name("sync_public.py"))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.STDOUT)


def commit(root):
    git(root, "add", ".")
    git(root, "-c", "user.name=Fixture", "-c", "user.email=fixture", "commit", "-qm", "Fixture")


class ExportedTreeTests(unittest.TestCase):
    def test_exported_head_passes_verify(self):
        with tempfile.TemporaryDirectory(prefix="skills-exported-") as directory:
            root = Path(directory)
            for name, (data, mode) in module.snapshot(module.SOURCE, "HEAD").items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
                path.chmod(mode)
            res = subprocess.run(["sh", str(root / "scripts/verify.sh")], capture_output=True, text=True, check=False)
            self.assertEqual(res.returncode, 0, (res.stdout + res.stderr)[-3000:])


class SnapshotSyncTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.source = Path(self.temp.name) / "source"
        self.target = Path(self.temp.name) / "target"
        for root in (self.source, self.target):
            root.mkdir()
            git(root, "init", "-q")
            git(root, "config", "core.hooksPath", str(Path(self.temp.name) / "no-hooks"))
        git(self.target, "remote", "add", "origin", "https://github.com/greglum/agent-toolkit.git")
        for name in ("README.md", "LICENSE", "scripts/verify.sh"):
            path = self.source / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("portable\n")
        (self.source / "scripts/verify.sh").chmod(0o755)
        (self.source / "docs/research").mkdir(parents=True)
        (self.source / "docs/research/private.md").write_text("private research\n")
        (self.source / ".gitattributes").write_text("docs/research export-ignore\n")
        (self.source / ".gitignore").write_text("local-only\n")
        commit(self.source)
        (self.target / "obsolete.md").write_text("old public content\n")
        (self.target / ".gitignore").write_text("local-only\n")
        commit(self.target)

    def sync(self, apply=True):
        return module.sync(self.source, "HEAD", self.target, apply=apply)

    def tmps(self):
        return list(self.target.rglob(".sync-public-*.tmp"))

    def test_public_check_workflow_survives_a_snapshot(self):
        workflow = self.target / ".github/workflows/check.yml"
        workflow.parent.mkdir(parents=True)
        workflow.write_text("name: Check\n")
        commit(self.target)
        result = self.sync()
        self.assertNotIn(".github/workflows/check.yml", result["removed"])
        self.assertEqual(workflow.read_text(), "name: Check\n")

    def test_snapshot_preserves_history_modes_and_local_files(self):
        (self.target / "local-only").write_text("preserve\n")
        head = git(self.target, "rev-parse", "HEAD")
        before = git(self.target, "status", "--porcelain")
        result = self.sync(apply=False)
        self.assertFalse(result["applied"])
        self.assertEqual(git(self.target, "status", "--porcelain"), before)
        self.sync()
        self.assertEqual(git(self.target, "rev-parse", "HEAD"), head)
        self.assertFalse((self.target / "obsolete.md").exists())
        self.assertFalse((self.target / "docs/research").exists())
        self.assertTrue((self.target / "scripts/verify.sh").stat().st_mode & 0o111)
        self.assertEqual((self.target / "local-only").read_text(), "preserve\n")
        commit(self.target)
        repeated = self.sync(apply=False)
        self.assertEqual((repeated["changed"], repeated["removed"]), ([], []))

    def test_sync_replaces_hard_link_without_changing_other_file(self):
        outside = Path(self.temp.name) / "outside"
        outside.write_text("keep outside content\n")
        outside.chmod(0o755)
        exported = self.target / "README.md"
        os.link(outside, exported)
        commit(self.target)
        result = self.sync()
        self.assertIn("README.md", result["changed"])
        self.assertEqual((exported.read_text(), exported.stat().st_mode & 0o777), ("portable\n", 0o644))
        self.assertEqual((outside.read_text(), outside.stat().st_mode & 0o777), ("keep outside content\n", 0o755))
        self.assertNotEqual(exported.stat().st_ino, outside.stat().st_ino)

    def test_only_committed_attributes_control_snapshot_contents(self):
        (self.source / "prototype.txt").write_text("unadopted prototype\n")
        (self.source / ".gitattributes").write_text(
            "docs/research export-ignore\nprototype.txt export-ignore\n")
        commit(self.source)
        revision = git(self.source, "rev-parse", "HEAD").decode().strip()
        (self.source / ".git/info/attributes").write_text("prototype.txt -export-ignore\n")
        attributes = Path(self.temp.name) / "local-attributes"
        attributes.write_text("README.md export-ignore\nprototype.txt -export-ignore\n")
        git(self.source, "config", "core.attributesFile", str(attributes))
        config = Path(self.temp.name) / "global-config"
        config.write_text("[core]\nattributesFile = " + str(attributes) + "\n")
        (self.source / ".gitattributes").write_text("")
        with patch.dict("os.environ", {"GIT_CONFIG_GLOBAL": str(config)}):
            files = module.snapshot(self.source, revision)
        self.assertIn("README.md", files)
        self.assertNotIn("prototype.txt", files)
        self.assertNotIn("docs/research/private.md", files)

    def test_rejects_wrong_target_dirty_state_and_private_export(self):
        def fails(msg):
            with self.assertRaisesRegex(ValueError, msg):
                self.sync()

        git(self.target, "remote", "set-url", "origin", "https://example.invalid/other")
        fails("origin")
        git(self.target, "remote", "set-url", "origin", "https://github.com/greglum/agent-toolkit.git")
        (self.target / "draft").write_text("preserve\n")
        fails("clean")
        (self.target / "draft").unlink()
        (self.target / "obsolete.md").write_text("dirty\n")
        for flag in ("assume-unchanged", "skip-worktree"):
            git(self.target, "update-index", f"--{flag}", "obsolete.md")
            fails(flag)
            git(self.target, "update-index", f"--no-{flag}", "obsolete.md")
        git(self.target, "checkout", "--", "obsolete.md")
        (self.target / "local-only").write_text("preserve\n")
        (self.source / "local-only").write_text("collision\n")
        git(self.source, "add", "-f", "local-only")
        commit(self.source)
        fails("unmanaged")
        self.assertTrue((self.target / "obsolete.md").exists())
        (self.source / ".gitattributes").write_text("")
        commit(self.source)
        fails("internal")

    def test_removal_validates_parent_chain_without_following_symlinks(self):
        outside_dir = Path(self.temp.name) / "outside_dir"
        outside_dir.mkdir()
        outside_file = outside_dir / "old.md"
        outside_file.write_text("must stay\n")

        link_parent = self.target / "nested"
        link_parent.symlink_to(outside_dir)
        with self.assertRaisesRegex(ValueError, "symlink"):
            module.remove_tracked_file(self.target, "nested/old.md")
        self.assertTrue(outside_file.is_file())
        link_parent.unlink()

        nested = self.target / "nested"
        nested.mkdir()
        (nested / "old.md").write_text("tracked old\n")
        commit(self.target)
        original_replace = module.replace_staged_file

        def swap_parent_before_removal(*args, **kwargs):
            original_replace(*args, **kwargs)
            if nested.is_dir() and not nested.is_symlink():
                (nested / "old.md").unlink()
                nested.rmdir()
                nested.symlink_to(outside_dir)

        with patch.object(module, "replace_staged_file", side_effect=swap_parent_before_removal):
            with self.assertRaisesRegex(ValueError, "symlink"):
                self.sync()
        self.assertTrue(outside_file.is_file())
        self.assertEqual(outside_file.read_text(), "must stay\n")

    def test_apply_stages_and_replaces_updates_before_removing_deleted_files(self):
        events, orig = [], (module.stage_file, module.replace_staged_file, module.remove_tracked_file)
        def wrap(kind, fn):
            def inner(*args, **kwargs):
                events.append((kind, args[1]))
                return fn(*args, **kwargs)
            return inner
        with patch.object(module, "stage_file", side_effect=wrap("stage", orig[0])), patch.object(
            module, "replace_staged_file", side_effect=wrap("replace", orig[1])
        ), patch.object(module, "remove_tracked_file", side_effect=wrap("remove", orig[2])):
            self.sync()
        stage_idx = [i for i, (k, _) in enumerate(events) if k == "stage"]
        replace_idx = [i for i, (k, _) in enumerate(events) if k == "replace"]
        remove_idx = [i for i, (k, _) in enumerate(events) if k == "remove"]
        self.assertTrue(stage_idx and replace_idx and remove_idx)
        self.assertLess(max(stage_idx), min(replace_idx))
        self.assertLess(max(replace_idx), min(remove_idx))
        (self.target / "obsolete2.md").write_text("still here on failure\n")
        commit(self.target)
        (self.source / "README.md").write_text("updated readme\n")
        (self.source / "LICENSE").write_text("updated license\n")
        commit(self.source)
        calls = 0
        def fail_second_stage(target, name, data, mode):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("simulated write failure")
            return orig[0](target, name, data, mode)
        with patch.object(module, "stage_file", side_effect=fail_second_stage), self.assertRaises(OSError):
            self.sync()
        self.assertTrue((self.target / "obsolete2.md").is_file())
        self.assertEqual((self.target / "README.md").read_text(), "portable\n")
        self.assertEqual(self.tmps(), [])

    def test_rejects_case_insensitive_destination_collisions_without_mutating(self):
        colliding = {
            "README.md": (b"upper\n", 0o644), "readme.md": (b"lower\n", 0o644),
            "LICENSE": (b"portable\n", 0o644), "scripts/verify.sh": (b"portable\n", 0o755),
        }
        with patch.object(module, "snapshot", return_value=colliding), self.assertRaisesRegex(
            ValueError, "Case-insensitive path collision"
        ):
            self.sync()
        self.assertTrue((self.target / "obsolete.md").is_file())
        self.assertFalse((self.target / "README.md").exists())
        self.assertEqual(self.tmps(), [])
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w") as bundle:
            for name in ("README.md", "LICENSE", "scripts/verify.sh", "docs/Guide.md", "docs/guide.md"):
                payload = b"data\n"
                info = tarfile.TarInfo(name=name)
                info.size, info.mode = len(payload), 0o755 if name.endswith(".sh") else 0o644
                bundle.addfile(info, io.BytesIO(payload))
        with patch.object(module.subprocess, "run"), patch.object(
            module.subprocess, "check_output", return_value=buf.getvalue()
        ), self.assertRaisesRegex(ValueError, "Case-insensitive path collision"):
            module.snapshot(self.source, "HEAD")

    def test_case_collisions_cover_file_versus_directory_and_prefixes(self):
        for paths in ({"Guide", "guide/index.md"}, {"Dir/a", "dir/b"}, {"a/B/c", "a/b"}, {"x/y", "X/Y"}):
            with self.subTest(paths=paths), self.assertRaisesRegex(ValueError, "Case-insensitive path collision"):
                module.check_case_collisions(paths)
        module.check_case_collisions({"docs/a.md", "docs/b.md", "Docs.md", "README.md"})

    def test_tree_archive_keeps_export_ignore_and_skips_export_subst(self):
        (self.source / "stamp.txt").write_text("$Format:%H %ae$\n")
        (self.source / ".gitattributes").write_text("docs/research export-ignore\nstamp.txt export-subst\n")
        commit(self.source)
        revision = git(self.source, "rev-parse", "HEAD").strip()
        files = module.snapshot(self.source, "HEAD")
        self.assertEqual(files["stamp.txt"][0], b"$Format:%H %ae$\n")
        self.assertNotIn("docs/research/private.md", files)
        self.assertFalse(any(revision in data for data, _ in files.values()))

    def test_replace_refuses_tampered_staged_entries(self):
        leaf = self.target / "obsolete.md"
        stage = lambda mode=0o644: module.stage_file(self.target, "obsolete.md", b"new\n", mode)
        replace = lambda s: module.replace_staged_file(self.target, "obsolete.md", s)
        for tamper in ("swap inode", "change bytes"):
            with self.subTest(tamper=tamper):
                staged = stage()
                tmp = self.target / staged.tmp_name
                self.assertEqual(tmp.stat().st_mode & 0o777, 0o600)
                if tamper == "swap inode":
                    tmp.unlink()
                    tmp.write_bytes(b"new\n")
                else:
                    with open(tmp, "ab") as handle:
                        handle.write(b"evil\n")
                with self.assertRaisesRegex(ValueError, "Staged file changed before replace"):
                    replace(staged)
                self.assertEqual(leaf.read_text(), "old public content\n")
                tmp.unlink()
        real_replace = os.replace
        for post_tamper in ("swap", "in-place"):
            with self.subTest(post_tamper=post_tamper):
                staged = stage()

                def replace_then_tamper(*args, mode=post_tamper, **kwargs):
                    real_replace(*args, **kwargs)
                    if mode == "swap":
                        leaf.unlink()
                    leaf.write_bytes(b"swapped\n")

                with patch.object(module.os, "replace", replace_then_tamper), self.assertRaisesRegex(ValueError, "Installed file changed after replace"):
                    replace(staged)
        staged = stage()
        replace(staged)
        self.assertEqual((leaf.read_bytes(), leaf.stat().st_mode & 0o777), (b"new\n", 0o644))

    def test_replace_rejects_post_replace_mode_mismatch(self):
        leaf, real_replace = self.target / "obsolete.md", os.replace
        staged = module.stage_file(self.target, "obsolete.md", b"new\n", 0o755)

        def replace_with_wrong_mode(*args, **kwargs):
            real_replace(*args, **kwargs)
            leaf.unlink()
            leaf.write_bytes(b"new\n")
            leaf.chmod(0o644)

        with patch.object(module.os, "replace", replace_with_wrong_mode), self.assertRaisesRegex(ValueError, "Installed file changed after replace"):
            module.replace_staged_file(self.target, "obsolete.md", staged)

    def test_replace_rejects_fifo_without_blocking(self):
        if not hasattr(os, "mkfifo"):
            self.skipTest("os.mkfifo is unavailable")
        leaf, real_replace = self.target / "obsolete.md", os.replace
        staged = module.stage_file(self.target, "obsolete.md", b"new\n", 0o644)

        def replace_with_fifo(*args, **kwargs):
            real_replace(*args, **kwargs)
            leaf.unlink()
            os.mkfifo(leaf)

        with patch.object(module.os, "replace", replace_with_fifo), self.assertRaisesRegex(ValueError, "Installed file changed after replace"):
            module.replace_staged_file(self.target, "obsolete.md", staged)

    def test_rejects_symlink_loops_cleanly(self):
        loop = Path(self.temp.name) / "loop"
        loop.symlink_to(loop)
        for fn in (lambda: module.sync(self.source, "HEAD", loop, apply=False),
                   lambda: module.sync(loop, "HEAD", self.target, apply=False),
                   lambda: module.open_dir_nofollow(loop, ())):
            with self.assertRaisesRegex(ValueError, "symlink loop at"):
                fn()
        with patch.object(Path, "resolve", side_effect=RuntimeError("Symlink loop from test")):
            for fn in (lambda: self.sync(apply=False),
                       lambda: module.open_dir_nofollow(self.target, ())):
                with self.assertRaisesRegex(ValueError, "symlink loop at"):
                    fn()

    def test_sync_rejects_fifo_target_without_blocking(self):
        if not hasattr(os, "mkfifo"):
            self.skipTest("os.mkfifo is unavailable")
        (self.target / "README.md").write_text("old\n")
        commit(self.target)
        real_snapshot = module.snapshot
        for name, msg in (("README.md", "unmanaged"), ("obsolete.md", "Unsupported")):
            with self.subTest(name=name):
                victim = self.target / name
                def swap_fifo(src, rev, target_leaf=victim):
                    target_leaf.unlink()
                    os.mkfifo(target_leaf)
                    return real_snapshot(src, rev)
                with patch.object(module, "snapshot", side_effect=swap_fifo), self.assertRaisesRegex(ValueError, msg):
                    self.sync(apply=False)
                victim.unlink()
                git(self.target, "checkout", "--", name)

    def test_apply_passes_pinned_root_fd_across_transaction(self):
        seen_roots = []
        orig = (module.stage_file, module.replace_staged_file, module.remove_tracked_file)

        def check_root(fn):
            def inner(root, *args, **kwargs):
                seen_roots.append(root)
                return fn(root, *args, **kwargs)
            return inner

        with patch.object(module, "stage_file", side_effect=check_root(orig[0])), patch.object(
            module, "replace_staged_file", side_effect=check_root(orig[1])
        ), patch.object(module, "remove_tracked_file", side_effect=check_root(orig[2])):
            self.sync()
        self.assertTrue(seen_roots and all(isinstance(root, int) for root in seen_roots))
        self.assertEqual(len(set(seen_roots)), 1)

    def test_apply_refuses_unmanaged_file_at_new_path(self):
        (self.source / "new.md").write_text("snap\n")
        commit(self.source)
        victim, orig = self.target / "new.md", module.stage_file

        def race(target, name, data, mode):
            if name == "new.md":
                victim.write_text("keep\n")
            return orig(target, name, data, mode)

        with patch.object(module, "stage_file", side_effect=race), self.assertRaisesRegex(ValueError, "unmanaged"):
            self.sync()
        self.assertEqual((victim.read_text(), self.tmps()), ("keep\n", []))

    def test_apply_rejects_concurrent_target_edit_before_replace(self):
        victim, orig = self.target / "README.md", module.replace_staged_file
        victim.write_text("old\n")
        commit(self.target)
        def race(target, name, staged, **kw):
            if name == "README.md":
                victim.write_text("concurrent\n")
            return orig(target, name, staged, **kw)
        with patch.object(module, "replace_staged_file", side_effect=race), self.assertRaisesRegex(ValueError, "changed before replace"):
            self.sync()
        self.assertEqual((victim.read_text(), self.tmps()), ("concurrent\n", []))


if __name__ == "__main__":
    unittest.main()
