"""Exercise install rollback across EXDEV copies, pinned dir_fd locks, races, signals, and errors."""

import errno
import io
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import install_links
from install import REPO, link_agents, link_mirror, main


class InstallRecoveryChecks(unittest.TestCase):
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

    def test_failed_link_restores_identical_installed_copy(self):
        dest = self.home / ".agents/skills/find-docs"
        shutil.copytree(REPO / "skills/find-docs", dest)
        original = (dest / "SKILL.md").read_bytes()
        archive = self.home / "archive"
        with patch("install.os.symlink", side_effect=OSError("link denied")):
            with self.assertRaises(OSError):
                link_agents("find-docs", self.home, archive, dry=False)
        self.assertFalse(dest.is_symlink())
        self.assertEqual((dest / "SKILL.md").read_bytes(), original)
        self.assertFalse((archive / "find-docs").exists())

    def test_failed_link_does_not_move_archive_into_existing_catalog_symlink(self):
        dest = self.home / ".agents/skills/find-docs"
        catalog_skill = self.home / "catalog_skill"
        catalog_skill.mkdir(parents=True)
        shutil.copytree(REPO / "skills/find-docs", dest)
        archive = self.home / "archive"
        real_symlink = os.symlink

        def race_existing(src, dst, *args, **kwargs):
            if Path(dst).name == "find-docs":
                real_symlink(catalog_skill, dst, **kwargs)
                raise FileExistsError("won")
            return real_symlink(src, dst, *args, **kwargs)

        with patch("install.os.symlink", side_effect=race_existing):
            with self.assertRaises(FileExistsError):
                link_agents("find-docs", self.home, archive, dry=False)
        self.assertTrue(dest.is_symlink())
        self.assertFalse((catalog_skill / "find-docs").exists())
        self.assertTrue((archive / "find-docs/SKILL.md").is_file())
        self.assertEqual([p.name for p in dest.parent.glob(".archive-*")], [])

    def test_failed_link_restores_across_exdev_and_respects_existing_dest(self):
        dest = self.home / ".agents/skills/find-docs"
        shutil.copytree(REPO / "skills/find-docs", dest)
        original = (dest / "SKILL.md").read_bytes()
        archive = self.home / "archive"
        archived_resolved = archive.resolve() / "find-docs"
        real_rename, real_symlink = os.rename, os.symlink

        def exdev_on_archive_restore(src, dst, *args, **kwargs):
            if Path(src).resolve() == archived_resolved and Path(dst).name == "find-docs":
                raise OSError(errno.EXDEV, "Invalid cross-device link")
            return real_rename(src, dst, *args, **kwargs)

        with patch("install.os.symlink", side_effect=OSError("link denied")), \
             patch("install.os.rename", side_effect=exdev_on_archive_restore):
            with self.assertRaises(OSError):
                link_agents("find-docs", self.home, archive, dry=False)
        self.assertFalse(dest.is_symlink())
        self.assertEqual((dest / "SKILL.md").read_bytes(), original)
        self.assertFalse((archive / "find-docs").exists())
        self.assertEqual([p.name for p in dest.parent.glob(".restore-*")], [])

        if dest.is_symlink():
            dest.unlink()
        if not dest.exists():
            shutil.copytree(REPO / "skills/find-docs", dest)
        catalog_skill = self.home / "catalog_skill"
        catalog_skill.mkdir(parents=True)

        def race_existing(src, dst, *args, **kwargs):
            if Path(dst).name == "find-docs":
                real_symlink(catalog_skill, dst, **kwargs)
                raise FileExistsError("won")
            return real_symlink(src, dst, *args, **kwargs)

        with patch("install.os.symlink", side_effect=race_existing), \
             patch("install.os.rename", side_effect=exdev_on_archive_restore):
            with self.assertRaises(FileExistsError):
                link_agents("find-docs", self.home, archive, dry=False)
        self.assertTrue(dest.is_symlink())
        self.assertTrue((archive / "find-docs/SKILL.md").is_file())
        self.assertEqual([p.name for p in dest.parent.glob(".restore-*")], [])

    def test_exdev_stage_copytree_failure_and_keyboard_interrupt_restore_atomically(self):
        dest = self.home / ".agents/skills/find-docs"
        shutil.copytree(REPO / "skills/find-docs", dest)
        original = (dest / "SKILL.md").read_bytes()
        archive = self.home / "archive"
        archived_resolved = archive.resolve() / "find-docs"
        real_rename, real_copytree = os.rename, shutil.copytree

        def exdev_archive_stage(src, dst, *args, **kwargs):
            if Path(dst).resolve() == archived_resolved and Path(src).name.startswith(".archive-"):
                raise OSError(errno.EXDEV, "Invalid cross-device link")
            return real_rename(src, dst, *args, **kwargs)

        def fail_mid_copy(src_fd, dst_fd):
            fd = os.open("SKILL.md", os.O_WRONLY | os.O_CREAT, 0o600, dir_fd=dst_fd)
            os.write(fd, b"partial\n")
            os.close(fd)
            raise shutil.Error("disk full mid-copy")

        with patch("install.os.rename", side_effect=exdev_archive_stage), \
             patch.object(install_links, "_copytree_fds", side_effect=fail_mid_copy):
            with self.assertRaises(shutil.Error):
                link_agents("find-docs", self.home, archive, dry=False)
        self.assertFalse(dest.is_symlink())
        self.assertEqual((dest / "SKILL.md").read_bytes(), original)
        self.assertFalse((archive / "find-docs").exists())
        self.assertEqual([p.name for p in dest.parent.glob(".archive-*")], [])
        self.assertEqual([p.name for p in archive.glob(".copy-*")], [])

        with patch("install.os.rename", side_effect=exdev_archive_stage), \
             patch("install.os.symlink", side_effect=KeyboardInterrupt("after exdev copy")):
            with self.assertRaises(KeyboardInterrupt):
                link_agents("find-docs", self.home, archive, dry=False)
        self.assertFalse(dest.is_symlink())
        self.assertEqual((dest / "SKILL.md").read_bytes(), original)
        self.assertFalse((archive / "find-docs").exists())
        self.assertEqual([p.name for p in dest.parent.glob(".archive-*")], [])

        def interrupt_on_archive_rename(src, dst, *args, **kwargs):
            res = real_rename(src, dst, *args, **kwargs)
            if Path(dst).resolve() == archived_resolved:
                raise KeyboardInterrupt("after archive rename")
            return res

        with patch("install.os.rename", side_effect=interrupt_on_archive_rename):
            with self.assertRaises(KeyboardInterrupt):
                link_agents("find-docs", self.home, archive, dry=False)
        self.assertFalse(dest.is_symlink())
        self.assertEqual((dest / "SKILL.md").read_bytes(), original)
        self.assertFalse((archive / "find-docs").exists())

    def test_exdev_stage_copy_and_mirror_pin_resolved_parent_when_retargeted(self):
        real_one = self.home / "real_one"
        real_two = self.home / "real_two"
        real_one.mkdir()
        real_two.mkdir()
        (self.home / ".agents").mkdir()
        agents_link = self.home / ".agents/skills"
        agents_link.symlink_to(real_one)
        shutil.copytree(REPO / "skills/find-docs", real_one / "find-docs")
        original = (real_one / "find-docs/SKILL.md").read_bytes()
        archive = self.home / "archive"
        archived_resolved = archive.resolve() / "find-docs"
        real_rename, real_copy = os.rename, install_links._copytree_from_fd

        def retarget_during_exdev(src, dst, *args, **kwargs):
            if Path(dst).resolve() == archived_resolved and Path(src).name.startswith(".archive-"):
                raise OSError(errno.EXDEV, "Invalid cross-device link")
            return real_rename(src, dst, *args, **kwargs)

        def copy_and_retarget(src_fd, src_path, src_name, dst_dir):
            agents_link.unlink()
            agents_link.symlink_to(real_two)
            return real_copy(src_fd, src_path, src_name, dst_dir)

        with patch("install.os.rename", side_effect=retarget_during_exdev), \
             patch.object(install_links, "_copytree_from_fd", side_effect=copy_and_retarget), \
             patch("install.os.symlink", side_effect=OSError("boom")):
            with self.assertRaises(OSError):
                link_agents("find-docs", self.home, archive, dry=False)
        self.assertEqual((real_one / "find-docs/SKILL.md").read_bytes(), original)
        self.assertFalse((real_two / "find-docs").exists())

        claude_one = self.home / "claude_one"
        claude_two = self.home / "claude_two"
        claude_one.mkdir()
        claude_two.mkdir()
        (self.home / ".claude").mkdir()
        claude_link = self.home / ".claude/skills"
        claude_link.symlink_to(claude_one)
        real_symlink = os.symlink

        def retarget_claude_link(src, dst, *args, **kwargs):
            if Path(dst).name == "find-docs":
                claude_link.unlink()
                claude_link.symlink_to(claude_two)
            return real_symlink(src, dst, *args, **kwargs)

        with patch("install.os.symlink", side_effect=retarget_claude_link):
            self.assertEqual(link_mirror("find-docs", self.home, ".claude/skills", dry=False, shared=True), "linked")
        self.assertTrue((claude_one / "find-docs").is_symlink())
        self.assertFalse((claude_two / "find-docs").exists())

    def test_retargeted_agents_root_symlink_keeps_mutation_inside_locked_dir(self):
        real_one = self.home / "real_one"
        real_two = self.home / "real_two"
        real_one.mkdir()
        real_two.mkdir()
        (self.home / ".agents").mkdir()
        agents_link = self.home / ".agents/skills"
        agents_link.symlink_to(real_one)
        shutil.copytree(REPO / "skills/find-docs", real_one / "find-docs")
        archive = self.home / "archive"
        real_symlink = os.symlink

        def retarget_then_link(src, dst, *args, **kwargs):
            if Path(dst).name == "find-docs":
                agents_link.unlink()
                agents_link.symlink_to(real_two)
            return real_symlink(src, dst, *args, **kwargs)

        with patch("install.os.symlink", side_effect=retarget_then_link):
            result = link_agents("find-docs", self.home, archive, dry=False)
        self.assertIn("linked (archived", result)
        self.assertTrue((real_one / "find-docs").is_symlink())
        self.assertFalse((real_two / "find-docs").exists())
        self.assertTrue((archive / "find-docs/SKILL.md").is_file())

    def test_shutil_error_prints_stopped_without_none(self):
        args = ["install.py", "--home", str(self.home), "--only", "find-docs"]
        with patch("install.run", side_effect=shutil.Error("boom")), \
             patch.object(sys, "argv", args), patch("sys.stderr", io.StringIO()) as stderr:
            self.assertEqual(main(), 2)
        err = stderr.getvalue()
        self.assertIn("Stopped: boom.", err)
        self.assertNotIn(": None", err)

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
                old = p.with_name(f".old-{p.name}")
                p.rename(old)
                p.mkdir()
                (p / "foreign.txt").write_text(text, encoding="utf-8")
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
