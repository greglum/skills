import importlib.util
from pathlib import Path
import subprocess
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


class SnapshotRemovalRaceTests(unittest.TestCase):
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
        commit(self.source)
        (self.target / "obsolete.md").write_text("old public content\n")
        (self.target / "obsolete.md").chmod(0o644)
        commit(self.target)

    def test_apply_rejects_concurrent_content_edit_before_removal(self):
        victim = self.target / "obsolete.md"
        orig = module.replace_staged_file

        def race(target, name, staged, **kw):
            orig(target, name, staged, **kw)
            if victim.exists():
                victim.write_text("concurrent edit\n")

        with patch.object(module, "replace_staged_file", side_effect=race):
            with self.assertRaisesRegex(ValueError, "changed before removal"):
                module.sync(self.source, "HEAD", self.target, apply=True)
        self.assertTrue(victim.is_file())
        self.assertEqual(victim.read_text(), "concurrent edit\n")

    def test_apply_rejects_concurrent_mode_edit_before_removal(self):
        victim = self.target / "obsolete.md"
        orig = module.replace_staged_file

        def race(target, name, staged, **kw):
            orig(target, name, staged, **kw)
            if victim.exists():
                victim.chmod(0o600)

        with patch.object(module, "replace_staged_file", side_effect=race):
            with self.assertRaisesRegex(ValueError, "changed before removal"):
                module.sync(self.source, "HEAD", self.target, apply=True)
        self.assertTrue(victim.is_file())
        self.assertEqual(victim.read_text(), "old public content\n")
        self.assertEqual(victim.stat().st_mode & 0o777, 0o600)

    def test_remove_tracked_file_validates_expected_existing_and_types(self):
        victim = self.target / "obsolete.md"
        wrong_expected = ("0" * 64, 0o644)
        with self.assertRaisesRegex(ValueError, "changed before removal"):
            module.remove_tracked_file(self.target, "obsolete.md", expected_existing=wrong_expected)
        self.assertTrue(victim.is_file())

        outside = Path(self.temp.name) / "outside.md"
        outside.write_text("keep\n")
        link = self.target / "link.md"
        link.symlink_to(outside)
        with self.assertRaisesRegex(ValueError, "symlink"):
            module.remove_tracked_file(self.target, "link.md", expected_existing=wrong_expected)
        self.assertTrue(outside.is_file())

        with self.assertRaisesRegex(ValueError, "Unsupported tracked removal"):
            module.remove_tracked_file(self.target, "missing.md", expected_existing=wrong_expected)

    def test_preview_does_not_run_target_fsmonitor_hook(self):
        marker = Path(self.temp.name) / "fsmonitor_ran"
        git(self.target, "config", "core.fsmonitor", f"touch {marker} && false")
        module.sync(self.source, "HEAD", self.target, apply=False)
        self.assertFalse(marker.exists())

    def test_preview_does_not_run_target_clean_filter(self):
        marker = Path(self.temp.name) / "clean_filter_ran"
        attrs = self.target / ".gitattributes"
        attrs.write_text("README.md filter=evil\n", encoding="utf-8")
        git(self.target, "add", ".gitattributes")
        git(self.target, "commit", "-qm", "track filter attribute")
        git(self.target, "config", "filter.evil.clean", f"touch {marker}; cat")
        git(self.target, "config", "filter.evil.required", "true")
        (self.target / "README.md").write_text("local edit\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Target must be clean"):
            module.sync(self.source, "HEAD", self.target, apply=False)
        self.assertFalse(marker.exists())

    def test_preview_disables_distinct_case_filter_drivers(self):
        marker = Path(self.temp.name) / "case_filter_ran"
        (self.target / ".gitattributes").write_text("README.md filter=lfs\n", encoding="utf-8")
        git(self.target, "add", ".gitattributes")
        git(self.target, "commit", "-qm", "track lfs attribute")
        git(self.target, "config", "filter.LFS.clean", "cat")
        git(self.target, "config", "filter.lfs.clean", f"touch {marker}; cat")
        module.sync(self.source, "HEAD", self.target, apply=False)
        self.assertFalse(marker.exists())

    def test_preview_rejects_submodule_and_skips_submodule_clean_filter(self):
        marker = Path(self.temp.name) / "submodule_clean_ran"
        sub = self.target / "sub"
        sub.mkdir()
        git(sub, "init", "-q")
        (sub / ".gitattributes").write_text("file.txt filter=subevil\n", encoding="utf-8")
        (sub / "file.txt").write_text("ok\n", encoding="utf-8")
        commit(sub)
        sub_sha = git(sub, "rev-parse", "HEAD").decode().strip()
        git(sub, "config", "filter.subevil.clean", f"touch {marker}; cat")
        (sub / "file.txt").write_text("dirty\n", encoding="utf-8")
        git(self.target, "update-index", "--add", "--cacheinfo", f"160000,{sub_sha},sub")
        git(self.target, "-c", "user.name=Fixture", "-c", "user.email=fixture", "commit", "-qm", "add sub")
        with self.assertRaisesRegex(ValueError, "submodule"):
            module.sync(self.source, "HEAD", self.target, apply=False)
        self.assertFalse(marker.exists())

    def test_sync_ignores_inherited_git_dir_and_index_file(self):
        decoy_index = Path(self.temp.name) / "clean.index"
        dirty = self.target / "dirty.txt"
        dirty.write_text("staged dirt\n", encoding="utf-8")
        git(self.target, "add", "dirty.txt")
        env = {**dict(__import__("os").environ), "GIT_DIR": str(self.source / ".git"), "GIT_INDEX_FILE": str(decoy_index)}
        with patch.dict(__import__("os").environ, env, clear=True):
            with self.assertRaisesRegex(ValueError, "Target must be clean"):
                module.sync(self.source, "HEAD", self.target, apply=False)
        self.assertFalse(decoy_index.exists())

    def test_unicode_canonical_collisions_rejected_for_files_and_prefixes(self):
        for paths in (
            ["Caf\u00e9.md", "Cafe\u0301.md"],
            ["Caf\u00e9/a.txt", "Cafe\u0301/b.txt"],
            ["\u03b1\u0345\u0300.md", "\u03b1\u0300\u0345.md"],
        ):
            with self.subTest(paths=paths), self.assertRaisesRegex(ValueError, "path collision"):
                module.check_case_collisions(paths)

    def test_snapshot_rejects_case_and_nfd_private_or_public_only_paths(self):
        for rel, msg in (
            ("Docs/Research/private.md", "internal files"),
            ("DOCS/maintainers/note.md", "internal files"),
            (".GITHUB/workflows/chec\u212a.yml", "public-only"),
        ):
            with self.subTest(rel=rel):
                src = Path(self.temp.name) / f"src-{abs(hash(rel))}"
                src.mkdir()
                git(src, "init", "-q")
                git(src, "config", "core.hooksPath", str(Path(self.temp.name) / "no-hooks"))
                (src / "README.md").write_text("portable\n")
                (src / "LICENSE").write_text("MIT\n")
                (src / "scripts").mkdir()
                (src / "scripts/verify.sh").write_text("#!/bin/sh\nexit 0\n")
                (src / "scripts/verify.sh").chmod(0o755)
                p = src / rel
                p.parent.mkdir(parents=True)
                p.write_text("leak\n")
                commit(src)
                with self.assertRaisesRegex(ValueError, msg):
                    module.snapshot(src, "HEAD")


if __name__ == "__main__":
    unittest.main()
