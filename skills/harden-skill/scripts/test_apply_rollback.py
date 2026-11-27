"""Snapshot descriptor copies and full-mode drift checks for candidate apply and rollback."""

from __future__ import annotations

import os
import signal
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import bundle_apply
import bundle_rollback
from candidate_fixtures import APPLY, MANIFEST, CandidateTrees


def mode(path: Path) -> int:
    """Return the permission bits of path."""
    return stat.S_IMODE(path.stat().st_mode)


@unittest.skipUnless(os.name == "posix", "POSIX modes and descriptor containment")
class ApplyRollbackTests(CandidateTrees, unittest.TestCase):
    """Snapshots never follow links, and mode-only drift is caught before writes, deletes, and rollback."""

    def test_snapshot_copies_keep_modes_and_refuse_links_and_special_files_at_depth(self) -> None:
        """Both snapshot entry points copy modes and reject nested links or FIFOs without reading through them."""
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "secret.txt").write_text("secret\n", encoding="utf-8")
            deep = root / "src" / "a" / "b"
            deep.mkdir(parents=True)
            (deep / "f.txt").write_text("f\n", encoding="utf-8")
            (deep / "f.txt").chmod(0o640)
            bundle_rollback._copy_tree_private(root / "src", root / "ok")
            self.assertEqual(mode(root / "ok/a/b/f.txt"), 0o640)
            plants = [("link", lambda path: path.symlink_to(root / "secret.txt"))]
            if hasattr(os, "mkfifo"):
                plants.append(("fifo", os.mkfifo))
            for name, plant in plants:
                plant(deep / name)
                with self.assertRaisesRegex(APPLY.ApplyError, f"cannot be snapshotted: .*b/{name}"):
                    bundle_rollback._copy_tree_private(root / "src", root / f"tree-{name}")
                with self.assertRaisesRegex(APPLY.ApplyError, f"cannot be snapshotted: a/b/{name}"):
                    bundle_rollback.snapshot_bundle_paths(root / "src", ["a"], root / f"bundle-{name}")
                (deep / name).unlink()
            copied = [p for p in root.glob("*-*/**/*") if p.is_file() or p.is_symlink()]
            self.assertFalse([p for p in copied if p.is_symlink() or p.read_bytes() == b"secret\n"])

    def test_mode_only_drift_blocks_replace_delete_and_rollback(self) -> None:
        """A same-inode 0644 to 0600 chmod is drift while staging, before delete, and before rollback."""
        orig_write, orig_execute, orig_unlink = MANIFEST._write_all, bundle_apply._execute_writes_and_deletes, APPLY.os.unlink
        for case in ("staging", "delete", "rollback"):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                target, candidate, manifest = self.make_trees(root)
                for name in ("SKILL.md", "obsolete.txt"):
                    (target / name).chmod(0o644)
                APPLY.write_manifest(target, manifest)
                plan = APPLY.build_plan(target, candidate, APPLY.read_manifest(manifest, target))

                def chmod_while_staging(fd: int, data: bytes) -> None:
                    if case == "staging" and data == b"candidate\n":
                        (target / "SKILL.md").chmod(0o600)
                    orig_write(fd, data)

                def chmod_before_execute(*args: object, **kwargs: object) -> None:
                    if case == "delete":
                        (target / "obsolete.txt").chmod(0o600)
                    orig_execute(*args, **kwargs)

                def chmod_then_fail(path: object, *args: object, **kwargs: object) -> None:
                    if case == "rollback" and os.fspath(path) == "obsolete.txt":
                        (target / "SKILL.md").chmod(0o600)
                        raise OSError("boom")
                    orig_unlink(path, *args, **kwargs)

                message = {
                    "staging": "changed while the candidate was staged: SKILL.md",
                    "delete": "changed before delete: obsolete.txt",
                    "rollback": r"boom; rollback left 1 .*SKILL\.md: rollback target changed after apply",
                }[case]
                with (
                    mock.patch.object(MANIFEST, "_write_all", chmod_while_staging),
                    mock.patch.object(bundle_apply, "_execute_writes_and_deletes", chmod_before_execute),
                    mock.patch.object(APPLY.os, "unlink", chmod_then_fail),
                    self.assertRaisesRegex(APPLY.ApplyError, message),
                ):
                    APPLY.apply_plan(target, candidate, plan, root / "rb")
                body = "candidate\n" if case == "rollback" else "baseline\n"
                self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"), body)
                self.assertEqual(mode(target / ("obsolete.txt" if case == "delete" else "SKILL.md")), 0o600)
                self.assertTrue((target / "obsolete.txt").exists())
                self.assertFalse((target / "added.txt").exists())

    def test_rollback_restores_recorded_pre_apply_modes_not_snapshot_modes(self) -> None:
        """Restored files take the live mode verified before apply even if the snapshot copy is re-moded."""
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target, candidate, _ = self.make_trees(root)
            (target / "zz.txt").write_text("z\n", encoding="utf-8")
            for name in ("SKILL.md", "obsolete.txt"):
                (target / name).chmod(0o640)
            manifest = root / "m.json"
            APPLY.write_manifest(target, manifest)
            plan = APPLY.build_plan(target, candidate, APPLY.read_manifest(manifest, target))
            orig_execute, orig_unlink = bundle_apply._execute_writes_and_deletes, APPLY.os.unlink

            def remode_snapshot(*args: object, **kwargs: object) -> None:
                for name in ("SKILL.md", "obsolete.txt"):
                    (Path(args[7]) / name).chmod(0o600)
                orig_execute(*args, **kwargs)

            def fail_last(path: object, *args: object, **kwargs: object) -> None:
                if os.fspath(path) == "zz.txt":
                    raise OSError("boom")
                orig_unlink(path, *args, **kwargs)

            with (
                mock.patch.object(bundle_apply, "_execute_writes_and_deletes", remode_snapshot),
                mock.patch.object(APPLY.os, "unlink", fail_last),
                self.assertRaisesRegex(OSError, "^boom$"),
            ):
                APPLY.apply_plan(target, candidate, plan, root / "rb")
            for name, body in (("SKILL.md", "baseline\n"), ("obsolete.txt", "remove\n")):
                self.assertEqual(((target / name).read_text(encoding="utf-8"), mode(target / name)), (body, 0o640))
            self.assertFalse((target / "added.txt").exists())

    def test_empty_selected_directory_deletion_and_rollback(self) -> None:
        """Selected empty directories are deleted cleanly and restored if a later mutation fails."""
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target, candidate = root / "target", root / "candidate"
            (target / "empty_dir/nested").mkdir(parents=True)
            (target / "empty_dir/nested").chmod(0o750)
            (target / "SKILL.md").write_text("base\n", encoding="utf-8")
            candidate.mkdir(parents=True)
            (candidate / "SKILL.md").write_text("new\n", encoding="utf-8")
            manifest = root / "bm.json"
            APPLY.write_bundle_manifest(target, ["SKILL.md", "empty_dir"], manifest)
            cand_m = root / "cm.json"
            APPLY.write_bundle_manifest(candidate, ["SKILL.md", "empty_dir"], cand_m, deletion_paths=["empty_dir"])
            plan = APPLY.build_bundle_plan(
                target, candidate, APPLY.read_bundle_manifest(manifest, target), APPLY.read_bundle_manifest(cand_m, candidate)
            )
            self.assertEqual(APPLY.public_plan(plan)["delete_dirs"], ["empty_dir"])
            APPLY.apply_bundle_plan(target, candidate, plan, root / "rb1")
            self.assertFalse((target / "empty_dir").exists())

            (target / "empty_dir/keep.txt").parent.mkdir(parents=True)
            (target / "empty_dir/keep.txt").write_text("old\n", encoding="utf-8")
            (target / "SKILL.md").write_text("base\n", encoding="utf-8")
            (candidate / "empty_dir").mkdir()
            bm_keep = root / "bm_keep.json"
            cm_keep = root / "cm_keep.json"
            APPLY.write_bundle_manifest(target, ["SKILL.md", "empty_dir"], bm_keep)
            APPLY.write_bundle_manifest(candidate, ["SKILL.md", "empty_dir"], cm_keep)
            plan_keep = APPLY.build_bundle_plan(
                target, candidate, APPLY.read_bundle_manifest(bm_keep, target), APPLY.read_bundle_manifest(cm_keep, candidate)
            )
            self.assertEqual(APPLY.public_plan(plan_keep)["delete_dirs"], [])
            APPLY.apply_bundle_plan(target, candidate, plan_keep, root / "rb_keep")
            self.assertTrue((target / "empty_dir").is_dir())
            self.assertFalse((target / "empty_dir/keep.txt").exists())
            (candidate / "empty_dir").rmdir()

            (target / "empty_dir/nested").mkdir(parents=True)
            (target / "SKILL.md").write_text("base\n", encoding="utf-8")
            manifest2 = root / "bm2.json"
            APPLY.write_bundle_manifest(target, ["SKILL.md", "empty_dir"], manifest2)
            plan2 = APPLY.build_bundle_plan(
                target, candidate, APPLY.read_bundle_manifest(manifest2, target), APPLY.read_bundle_manifest(cand_m, candidate)
            )
            orig_rmdir = bundle_apply.os.rmdir

            def boom_rmdir(path: object, *args: object, **kwargs: object) -> None:
                if os.fspath(path) == "empty_dir":
                    raise OSError("rmdir-boom")
                orig_rmdir(path, *args, **kwargs)

            with mock.patch.object(bundle_apply.os, "rmdir", boom_rmdir), self.assertRaisesRegex(OSError, "^rmdir-boom$"):
                APPLY.apply_bundle_plan(target, candidate, plan2, root / "rb2")
            self.assertTrue((target / "empty_dir/nested").is_dir())
            self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"), "base\n")

            (candidate / "new_empty").mkdir()
            bm_add = root / "bm_add.json"
            cm_add = root / "cm_add.json"
            APPLY.write_bundle_manifest(target, ["SKILL.md", "new_empty"], bm_add)
            APPLY.write_bundle_manifest(candidate, ["SKILL.md", "new_empty"], cm_add)
            plan_add = APPLY.build_bundle_plan(
                target, candidate, APPLY.read_bundle_manifest(bm_add, target), APPLY.read_bundle_manifest(cm_add, candidate)
            )
            self.assertEqual(APPLY.public_plan(plan_add)["create_dirs"], ["new_empty"])
            APPLY.apply_bundle_plan(target, candidate, plan_add, root / "rb_add")
            self.assertTrue((target / "new_empty").is_dir())
            (target / "new_empty").rmdir()
            (target / "SKILL.md").write_text("base\n", encoding="utf-8")
            APPLY.write_bundle_manifest(target, ["SKILL.md", "new_empty"], bm_add)
            plan_intr = APPLY.build_bundle_plan(
                target, candidate, APPLY.read_bundle_manifest(bm_add, target), APPLY.read_bundle_manifest(cm_add, candidate)
            )
            with mock.patch.object(bundle_apply, "copy_candidate_file", side_effect=KeyboardInterrupt("sigint")):
                with self.assertRaises(KeyboardInterrupt):
                    APPLY.apply_bundle_plan(target, candidate, plan_intr, root / "rb_intr")
            self.assertFalse((target / "new_empty").exists())
            self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"), "base\n")

            (candidate / "SKILL.md").write_text("v2\n", encoding="utf-8")
            (candidate / "extra.md").unlink(missing_ok=True)
            (target / "extra.md").write_text("delme\n", encoding="utf-8")
            selected_j = ["SKILL.md", "extra.md", "new_empty"]
            APPLY.write_bundle_manifest(target, selected_j, bm_add)
            APPLY.write_bundle_manifest(candidate, selected_j, cm_add, deletion_paths=["extra.md"])
            plan_j = APPLY.build_bundle_plan(
                target, candidate, APPLY.read_bundle_manifest(bm_add, target), APPLY.read_bundle_manifest(cm_add, candidate)
            )
            orig_open = bundle_rollback.os.open
            orig_replace = MANIFEST.os.replace
            orig_unlink = bundle_apply.os.unlink

            def intr_after_mkdir(path, flags, *args, **kwargs):
                res = orig_open(path, flags, *args, **kwargs)
                if path == "new_empty" and (flags & os.O_DIRECTORY):
                    os.close(res)
                    raise KeyboardInterrupt("mkdir-win")
                return res

            with mock.patch.object(bundle_rollback.os, "open", side_effect=intr_after_mkdir):
                with self.assertRaises(KeyboardInterrupt):
                    APPLY.apply_bundle_plan(target, candidate, plan_j, root / "rb_j1")
            self.assertFalse((target / "new_empty").exists())

            replace_hits = [0]
            unlink_hits = [0]

            def intr_after_replace(*args, **kwargs):
                orig_replace(*args, **kwargs)
                replace_hits[0] += 1
                if replace_hits[0] == 1:
                    raise KeyboardInterrupt("replace-win")

            def intr_after_unlink(path, *args, **kwargs):
                orig_unlink(path, *args, **kwargs)
                if path == "extra.md":
                    unlink_hits[0] += 1
                    if unlink_hits[0] == 1:
                        raise KeyboardInterrupt("unlink-win")

            with mock.patch.object(MANIFEST.os, "replace", side_effect=intr_after_replace):
                with self.assertRaises(KeyboardInterrupt):
                    APPLY.apply_bundle_plan(target, candidate, plan_j, root / "rb_j2")
            self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"), "base\n")
            self.assertFalse((target / "new_empty").exists())

            with mock.patch.object(bundle_apply.os, "unlink", side_effect=intr_after_unlink):
                with self.assertRaises(KeyboardInterrupt):
                    APPLY.apply_bundle_plan(target, candidate, plan_j, root / "rb_j3")
            self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"), "base\n")
            self.assertEqual((target / "extra.md").read_text(encoding="utf-8"), "delme\n")

            if hasattr(signal, "SIGTERM"):
                term_hits = [0]

                def sigterm_on_replace(*args, **kwargs):
                    orig_replace(*args, **kwargs)
                    term_hits[0] += 1
                    if term_hits[0] == 1:
                        os.kill(os.getpid(), signal.SIGTERM)

                with mock.patch.object(MANIFEST.os, "replace", side_effect=sigterm_on_replace):
                    with self.assertRaises(SystemExit) as ctx:
                        APPLY.apply_bundle_plan(target, candidate, plan_j, root / "rb_term")
                self.assertEqual(ctx.exception.code, 128 + signal.SIGTERM)
                self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"), "base\n")
                self.assertFalse((target / "new_empty").exists())


if __name__ == "__main__":
    unittest.main()
