"""Exercise EXDEV signal rollback and raced foreign-directory isolation during install."""

import errno
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import install_links
from install import REPO, link_agents


class InstallExdevSignalChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)

    def _seed(self):
        dest = self.home / ".agents/skills/find-docs"
        if dest.is_symlink():
            dest.unlink()
        elif dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(REPO / "skills/find-docs", dest)
        return dest, self.home / "archive"

    @staticmethod
    def _exdev(archive: Path):
        real_rename, target = os.rename, archive.resolve() / "find-docs"

        def fn(src, dst, *args, **kwargs):
            if Path(dst).resolve() == target and Path(src).name.startswith(".archive-"):
                raise OSError(errno.EXDEV, "Invalid cross-device link")
            return real_rename(src, dst, *args, **kwargs)

        return real_rename, target, fn
    def test_exdev_readonly_subdir_preexisting_archive_fifo_and_sigterm_rollback(self):
        dest, archive = self._seed()
        sub = dest / "ro_sub"
        sub.mkdir()
        (sub / "g.txt").write_text("keep\n", encoding="utf-8")
        sub.chmod(0o555)
        self.addCleanup(lambda: sub.exists() and sub.chmod(0o755))
        real_rename, archived_resolved, exdev = self._exdev(archive)

        with patch("install.same_tree", return_value=True), \
             patch("install.os.rename", side_effect=exdev), \
             patch("install.os.symlink", side_effect=OSError(errno.EACCES, "denied")):
            with self.assertRaises(OSError):
                link_agents("find-docs", self.home, archive, dry=False)
        self.assertFalse(dest.is_symlink())
        self.assertTrue((dest / "SKILL.md").is_file())
        self.assertTrue((dest / "ro_sub/g.txt").is_file())
        sub.chmod(0o755)
        shutil.rmtree(sub)
        if (archive / "find-docs/ro_sub").exists():
            (archive / "find-docs/ro_sub").chmod(0o755)
        shutil.rmtree(archive / "find-docs", ignore_errors=True)

        (archive / "find-docs").mkdir(parents=True)
        with self.assertRaises(FileExistsError):
            link_agents("find-docs", self.home, archive, dry=False)
        self.assertFalse(dest.is_symlink())
        self.assertTrue((dest / "SKILL.md").is_file())
        shutil.rmtree(archive / "find-docs")

        if hasattr(os, "mkfifo"):
            os.mkfifo(dest / "fifo.tmp")
            with patch("install.same_tree", return_value=True), patch("install.os.rename", side_effect=exdev):
                with self.assertRaises(OSError):
                    link_agents("find-docs", self.home, archive, dry=False)
            self.assertFalse(dest.is_symlink())
            (dest / "fifo.tmp").unlink()

        import signal as _sig

        def sigterm_on_rename(src, dst, *args, **kwargs):
            res = real_rename(src, dst, *args, **kwargs)
            if Path(dst).resolve() == archived_resolved:
                os.kill(os.getpid(), _sig.SIGTERM)
            return res

        with patch("install.os.rename", side_effect=sigterm_on_rename):
            with self.assertRaises(SystemExit):
                link_agents("find-docs", self.home, archive, dry=False)
        self.assertFalse(dest.is_symlink())
        self.assertTrue((dest / "SKILL.md").is_file())
        self.assertFalse((archive / "find-docs").exists())

    def test_exdev_sigint_and_raced_dest_preserve_copy_and_foreign_archive(self):
        dest, archive = self._seed()
        real_rename, archived_resolved, exdev = self._exdev(archive)
        real_symlink = os.symlink

        def sigint_after_symlink(src, dst, *args, **kwargs):
            real_symlink(src, dst, *args, **kwargs)
            raise KeyboardInterrupt("after symlink")

        with patch("install.same_tree", return_value=True), \
             patch("install.os.rename", side_effect=exdev), \
             patch("install.os.symlink", side_effect=sigint_after_symlink):
            with self.assertRaises(KeyboardInterrupt):
                link_agents("find-docs", self.home, archive, dry=False)
        self.assertTrue(dest.is_symlink())
        self.assertTrue((archive / "find-docs/SKILL.md").is_file())
        self.assertEqual([p.name for p in dest.parent.glob(".archive-*")], [])

        shutil.rmtree(archive / "find-docs")
        self._seed()

        def race_dest(src, dst, *args, **kwargs):
            if Path(dst).resolve() == archived_resolved and Path(src).name.startswith(".archive-"):
                dest.mkdir()
                (dest / "racer.txt").write_text("racer\n", encoding="utf-8")
                raise OSError(errno.EACCES, "denied")
            return real_rename(src, dst, *args, **kwargs)

        with patch("install.same_tree", return_value=True), patch("install.os.rename", side_effect=race_dest):
            with self.assertRaises(OSError):
                link_agents("find-docs", self.home, archive, dry=False)
        staged = list(dest.parent.glob(".archive-*"))
        self.assertEqual(len(staged), 1)
        self.assertTrue((staged[0] / "SKILL.md").is_file())
        shutil.rmtree(staged[0])

        self._seed()
        real_copy = install_links._copytree_from_fd

        def race_foreign(src_fd, src_path, src_name, dst_dir):
            res = real_copy(src_fd, src_path, src_name, dst_dir)
            (archive / "find-docs").mkdir()
            (archive / "find-docs/foreign.txt").write_text("keep\n", encoding="utf-8")
            return res

        with patch("install.same_tree", return_value=True), \
             patch("install.os.rename", side_effect=exdev), \
             patch.object(install_links, "_copytree_from_fd", side_effect=race_foreign):
            with self.assertRaises(FileExistsError):
                link_agents("find-docs", self.home, archive, dry=False)
        self.assertTrue((dest / "SKILL.md").is_file())
        self.assertEqual((archive / "find-docs/foreign.txt").read_text(encoding="utf-8"), "keep\n")
        shutil.rmtree(archive / "find-docs")

        sub = dest / "ro_sub"
        sub.mkdir()
        (sub / "g.txt").write_text("keep\n", encoding="utf-8")
        sub.chmod(0o555)
        self.addCleanup(lambda: sub.exists() and sub.chmod(0o755))
        with patch("install.same_tree", return_value=True), patch("install.os.rename", side_effect=exdev):
            res = link_agents("find-docs", self.home, archive, dry=False)
        self.assertIn("linked (archived", res)
        self.assertTrue(dest.is_symlink())
        self.assertTrue((archive / "find-docs/ro_sub/g.txt").is_file())
        self.assertEqual([p.name for p in dest.parent.glob(".archive-*")], [])
        (archive / "find-docs/ro_sub").chmod(0o755)

    def test_foreign_staged_dir_not_moved_or_deleted_on_rollback_or_cleanup(self):
        dest, archive = self._seed()
        _, _, exdev = self._exdev(archive)
        real_symlink = os.symlink

        def swap_staged(text):
            for p in dest.parent.glob(".archive-*"):
                replacement = p.with_name(f".swap-{p.name}")
                old = p.with_name(f".old-{p.name}")
                replacement.mkdir()
                (replacement / "foreign.txt").write_text(text, encoding="utf-8")
                p.rename(old)
                replacement.rename(p)
                shutil.rmtree(old)

        def fail_after_swap(src_fd, src_path, src_name, dst_dir):
            swap_staged("foreign\n")
            raise OSError(errno.EIO, "copy failed")

        with patch("install.same_tree", return_value=True), \
             patch("install.os.rename", side_effect=exdev), \
             patch.object(install_links, "_copytree_from_fd", side_effect=fail_after_swap):
            with self.assertRaises(OSError):
                link_agents("find-docs", self.home, archive, dry=False)
        self.assertFalse(dest.exists() or dest.is_symlink())
        foreign = list(dest.parent.glob(".archive-*"))
        self.assertEqual([(foreign[0] / "foreign.txt").read_text(encoding="utf-8")], ["foreign\n"])
        shutil.rmtree(foreign[0])

        self._seed()
        shutil.rmtree(archive / "find-docs", ignore_errors=True)

        def swap_on_symlink(src, dst, *args, **kwargs):
            swap_staged("keep\n")
            return real_symlink(src, dst, *args, **kwargs)

        with patch("install.same_tree", return_value=True), \
             patch("install.os.rename", side_effect=exdev), \
             patch("install.os.symlink", side_effect=swap_on_symlink):
            link_agents("find-docs", self.home, archive, dry=False)
        self.assertTrue(dest.is_symlink())
        foreign_after = list(dest.parent.glob(".archive-*"))
        self.assertEqual([(foreign_after[0] / "foreign.txt").read_text(encoding="utf-8")], ["keep\n"])



if __name__ == "__main__":
    unittest.main()
