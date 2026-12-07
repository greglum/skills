"""Integrity, rollback boundary, and manifest decoding tests for candidate application."""

from __future__ import annotations

import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import bundle_apply
import bundle_rollback
from candidate_fixtures import APPLY, MANIFEST, CandidateTrees


class ApplyIntegrityTests(CandidateTrees, unittest.TestCase):
    """Verify atomic replacement, manifest JSON strictness, and 0700 transaction rollback."""

    def test_rollback_outputs_cannot_enter_live_or_candidate_inputs(self) -> None:
        for api in ("single", "bundle"):
            for role in ("target", "candidate"):
                for alias in ("nested", "symlink-parent", "default"):
                    with self.subTest(api=api, role=role, alias=alias), tempfile.TemporaryDirectory() as temp:
                        root = Path(temp)
                        if api == "single":
                            target, candidate, manifest = self.make_trees(root)
                            plan = APPLY.build_plan(target, candidate, APPLY.read_manifest(manifest, target))
                            protected = target if role == "target" else candidate
                        else:
                            target, candidate, baseline, staged, _paths = self.make_bundle_trees(root)
                            plan = APPLY.build_bundle_plan(
                                target,
                                candidate,
                                APPLY.read_bundle_manifest(baseline, target),
                                APPLY.read_bundle_manifest(staged, candidate),
                            )
                            protected = (target if role == "target" else candidate) / ".agents/skills/demo"
                        if alias == "symlink-parent":
                            linked = root / "linked"
                            linked.symlink_to(protected, target_is_directory=True)
                            protected = linked
                        rollback = protected / "uncreated-rollback"
                        before_target = APPLY.tree_files(target)
                        before_candidate = APPLY.tree_files(candidate)

                        with (
                            mock.patch.object(bundle_rollback, "_copy_file_fd") as copy,
                            mock.patch.object(APPLY.tempfile, "gettempdir", return_value=str(protected)),
                            mock.patch.object(
                                APPLY.tempfile, "mkdtemp",
                                side_effect=AssertionError("unsafe temporary directory creation"),
                            ) as temporary,
                        ):
                            with self.assertRaisesRegex(APPLY.ApplyError, "protected input"):
                                if api == "single":
                                    APPLY.apply_plan(target, candidate, plan, None if alias == "default" else rollback)
                                else:
                                    APPLY.apply_bundle_plan(target, candidate, plan, None if alias == "default" else rollback)
                            copy.assert_not_called()
                            temporary.assert_not_called()

                        self.assertFalse(rollback.exists())
                        self.assertEqual(APPLY.tree_files(target), before_target)
                        self.assertEqual(APPLY.tree_files(candidate), before_candidate)

    def test_copy_candidate_file_replaces_hardlink_atomically_and_cleans_temp_on_error(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target = root / "target"
            candidate = root / "candidate"
            target.mkdir()
            candidate.mkdir()
            target_file = target / "SKILL.md"
            target_file.write_text("baseline\n", encoding="utf-8")
            hardlink_peer = root / "hardlink-peer.md"
            os.link(target_file, hardlink_peer)
            (candidate / "SKILL.md").write_text("candidate\n", encoding="utf-8")
            manifest = root / "manifest.json"
            APPLY.write_manifest(target, manifest)
            plan = APPLY.build_plan(target, candidate, APPLY.read_manifest(manifest, target))

            APPLY.apply_plan(target, candidate, plan, root / "rollback")

            self.assertEqual(target_file.read_text(encoding="utf-8"), "candidate\n")
            self.assertEqual(hardlink_peer.read_text(encoding="utf-8"), "baseline\n")

            source = candidate / "SKILL.md"
            state = APPLY.file_state(source)
            with mock.patch.object(APPLY.os, "replace", side_effect=OSError("replace failed")):
                with self.assertRaisesRegex(OSError, "replace failed"):
                    APPLY.copy_candidate_file(source, target_file, state)
            leftovers = [p for p in target.iterdir() if p.name.startswith(".tmp-")]
            self.assertEqual(leftovers, [])

    def test_manifest_json_plan_bytes_0700_and_rollback(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            r = Path(temp)
            tgt, cand, man = self.make_trees(r)
            p, rt, rr = r / "j.json", str(tgt.resolve()), str(r.resolve())
            for txt, rx, fn in (
                (f'{{"target":"{rt}","files":{{"a":{{"sha256":"1","sha256":"2","executable":false}}}}}}', "duplicate", lambda: APPLY.read_manifest(p, tgt)),
                ("[]", "JSON object", lambda: APPLY.read_manifest(p, tgt)),
                (f'{{"root":"{rr}","root":"{rr}","paths":[],"entries":{{}}}}', "duplicate", lambda: APPLY.read_bundle_manifest(p, r)),
            ):
                p.write_text(txt)
                with self.assertRaisesRegex(APPLY.ApplyError, rx):
                    fn()
            plan = APPLY.build_plan(tgt, cand, APPLY.read_manifest(man, tgt))
            self.assertEqual(plan["_candidate_bytes"]["SKILL.md"], b"candidate\n")
            with mock.patch.object(APPLY.os, "replace") as rep, self.assertRaisesRegex(APPLY.ApplyError, "digest mismatch"):
                APPLY.copy_candidate_file(cand / "SKILL.md", tgt / "SKILL.md", {"sha256": "0" * 64, "executable": False})
            rep.assert_not_called()
            (r / "p2").mkdir()
            t2, c2, m2 = self.make_trees(r / "p2")
            (t2 / "keep.txt").write_text("keep\n")
            orig_unlink = APPLY.os.unlink
            with (
                mock.patch.object(
                    APPLY.os,
                    "unlink",
                    lambda p, *a, **kw: (_ for _ in ()).throw(OSError("boom"))
                    if os.fspath(p) == "obsolete.txt"
                    else orig_unlink(p, *a, **kw),
                ),
                self.assertRaisesRegex(OSError, "boom"),
            ):
                APPLY.apply_plan(t2, c2, APPLY.build_plan(t2, c2, APPLY.read_manifest(m2, t2)), r / "rb2")
            self.assertEqual(((t2 / "keep.txt").read_text(), (t2 / "SKILL.md").read_text(), (t2 / "added.txt").exists()), ("keep\n", "baseline\n", False))
            rb = r / "rb"
            snap = APPLY.apply_plan(tgt, cand, plan, rb)
            if os.name == "posix" and os.geteuid() != 0:
                self.assertEqual((stat.S_IMODE(rb.stat().st_mode), stat.S_IMODE(snap.stat().st_mode)), (0o700, 0o700))

    def test_precopy_0700_rollback_failed_write_mutations_and_symlink_loop(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target, candidate, manifest = self.make_trees(root)
            plan = APPLY.build_plan(target, candidate, APPLY.read_manifest(manifest, target))
            shared_rb = root / "shared-rb"
            shared_rb.mkdir(mode=0o755)
            shared_rb.chmod(0o755)

            seen_modes: list[tuple[int, int]] = []
            orig_copy = bundle_rollback._copy_file_fd

            def check_modes(src_fd: int, name: str, dst_fd: int, label: str) -> None:
                run_mode = stat.S_IMODE(next(shared_rb.iterdir()).stat().st_mode)
                seen_modes.append((run_mode, stat.S_IMODE(os.fstat(dst_fd).st_mode)))
                orig_copy(src_fd, name, dst_fd, label)

            with mock.patch.object(bundle_rollback, "_copy_file_fd", side_effect=check_modes):
                snap = APPLY.apply_plan(target, candidate, plan, shared_rb)
            self.assertTrue(seen_modes)
            if os.name == "posix" and os.geteuid() != 0:
                for run_mode, snap_mode in seen_modes:
                    self.assertEqual((run_mode, snap_mode), (0o700, 0o700))
                self.assertEqual(stat.S_IMODE(snap.parent.stat().st_mode), 0o700)

            (root / "p3").mkdir()
            t3, c3, m3 = self.make_trees(root / "p3")
            plan3 = APPLY.build_plan(t3, c3, APPLY.read_manifest(m3, t3))
            recorded_mutations: list[tuple[str, str]] = []
            orig_rollback = bundle_apply._rollback_mutations

            def capture_rollback(
                rb_root: Path, rb_snap: Path, mutations: list[bundle_apply.Mutation]
            ) -> list[str]:
                recorded_mutations.extend((item.kind, item.relative) for item in mutations)
                return orig_rollback(rb_root, rb_snap, mutations)

            with (
                mock.patch.object(bundle_apply, "_rollback_mutations", side_effect=capture_rollback),
                mock.patch.object(APPLY.os, "link", side_effect=OSError("disk full")),
                self.assertRaisesRegex(OSError, "disk full"),
            ):
                APPLY.apply_plan(t3, c3, plan3, root / "rb3")
            self.assertEqual(recorded_mutations, [("overwritten", "SKILL.md")])
            self.assertFalse((t3 / "added.txt").exists())
            self.assertEqual((t3 / "SKILL.md").read_text(encoding="utf-8"), "baseline\n")

            loop = root / "loop"
            loop.symlink_to(loop)
            with self.assertRaisesRegex(APPLY.ApplyError, "symlink loop"):
                APPLY.guard_output_path(loop / "manifest.json", [t3], [])

    def test_rollback_verifies_parent_identity_and_post_apply_state(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target = root / "target"
            candidate = root / "candidate"
            (target / "sub").mkdir(parents=True)
            (candidate / "sub").mkdir(parents=True)
            (target / "sub" / "SKILL.md").write_text("baseline\n", encoding="utf-8")
            (target / "obsolete.txt").write_text("remove\n", encoding="utf-8")
            (candidate / "sub" / "SKILL.md").write_text("candidate\n", encoding="utf-8")
            manifest = root / "manifest.json"
            APPLY.write_manifest(target, manifest)
            plan = APPLY.build_plan(target, candidate, APPLY.read_manifest(manifest, target))

            orig_unlink = APPLY.os.unlink

            def tamper_entry_and_fail(path: object, *args: object, **kwargs: object) -> None:
                if os.fspath(path) == "obsolete.txt":
                    (target / "sub" / "SKILL.md").write_text("external edit\n", encoding="utf-8")
                    raise OSError("abort delete")
                orig_unlink(path, *args, **kwargs)

            with (
                mock.patch.object(APPLY.os, "unlink", tamper_entry_and_fail),
                self.assertRaisesRegex(APPLY.ApplyError, "changed after apply"),
            ):
                APPLY.apply_plan(target, candidate, plan, root / "rb-entry")
            self.assertEqual((target / "sub" / "SKILL.md").read_text(encoding="utf-8"), "external edit\n")

            (root / "p2").mkdir()
            t2 = root / "p2" / "target"
            c2 = root / "p2" / "candidate"
            (t2 / "sub").mkdir(parents=True)
            (c2 / "sub").mkdir(parents=True)
            (t2 / "sub" / "SKILL.md").write_text("baseline\n", encoding="utf-8")
            (t2 / "obsolete.txt").write_text("remove\n", encoding="utf-8")
            (c2 / "sub" / "SKILL.md").write_text("candidate\n", encoding="utf-8")
            m2 = root / "p2" / "manifest.json"
            APPLY.write_manifest(t2, m2)
            p2 = APPLY.build_plan(t2, c2, APPLY.read_manifest(m2, t2))

            def replace_parent_and_fail(path: object, *args: object, **kwargs: object) -> None:
                if os.fspath(path) == "obsolete.txt":
                    fresh = t2 / "sub-fresh"
                    old = t2 / "sub-old"
                    fresh.mkdir()
                    (fresh / "SKILL.md").write_text("candidate\n", encoding="utf-8")
                    (t2 / "sub").rename(old)
                    fresh.rename(t2 / "sub")
                    (old / "SKILL.md").unlink()
                    old.rmdir()
                    raise OSError("abort delete")
                orig_unlink(path, *args, **kwargs)

            with (
                mock.patch.object(APPLY.os, "unlink", replace_parent_and_fail),
                self.assertRaisesRegex(APPLY.ApplyError, "parent directory identity changed"),
            ):
                APPLY.apply_plan(t2, c2, p2, root / "rb-parent")

    def test_single_file_bundle_delete_preserves_unselected_parent_directory(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target = root / "target"
            candidate = root / "candidate"
            (target / "docs").mkdir(parents=True)
            candidate.mkdir(parents=True)
            (target / "docs" / "a.md").write_text("doc\n", encoding="utf-8")
            paths = ["docs/a.md"]
            baseline_path = root / "baseline.json"
            candidate_path = root / "candidate.json"
            APPLY.write_bundle_manifest(target, paths, baseline_path)
            APPLY.write_bundle_manifest(candidate, paths, candidate_path, deletion_paths=["docs/a.md"])
            plan = APPLY.build_bundle_plan(
                target,
                candidate,
                APPLY.read_bundle_manifest(baseline_path, target),
                APPLY.read_bundle_manifest(candidate_path, candidate),
            )

            APPLY.apply_bundle_plan(target, candidate, plan, root / "rollback")

            self.assertFalse((target / "docs" / "a.md").exists())
            self.assertTrue((target / "docs").is_dir())

    def test_foreign_overwrite_is_not_journaled_and_rollback_continues(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target, candidate, manifest = self.make_trees(root)
            plan = APPLY.build_plan(target, candidate, APPLY.read_manifest(manifest, target))
            orig_link = APPLY.os.link

            def foreign_after_link(src: object, dst: object, *args: object, **kwargs: object) -> None:
                orig_link(src, dst, *args, **kwargs)
                if os.fspath(dst) == "added.txt":
                    (root / "foreign").write_text("foreign\n", encoding="utf-8")
                    os.replace(root / "foreign", target / "added.txt")

            with (
                mock.patch.object(APPLY.os, "link", foreign_after_link),
                self.assertRaisesRegex(
                    APPLY.ApplyError,
                    r"not preserved while writing: added\.txt; rollback left 1 path\(s\) unrestored "
                    r"\(added\.txt: rollback target changed after apply.*snapshot retained at ",
                ),
            ):
                APPLY.apply_plan(target, candidate, plan, root / "rb")
            self.assertEqual((target / "added.txt").read_text(encoding="utf-8"), "foreign\n")
            self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"), "baseline\n")
            self.assertTrue((target / "obsolete.txt").exists())

    def test_deleted_file_rollback_never_clobbers_a_concurrently_created_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target, candidate, _ = self.make_trees(root)
            (target / "zz.txt").write_text("z\n", encoding="utf-8")
            manifest = root / "m.json"
            APPLY.write_manifest(target, manifest)
            plan = APPLY.build_plan(target, candidate, APPLY.read_manifest(manifest, target))
            orig_unlink, orig_read = APPLY.os.unlink, MANIFEST.read_file_with_bytes

            def fail_last(path: object, *args: object, **kwargs: object) -> None:
                if os.fspath(path) == "zz.txt":
                    raise OSError("boom")
                orig_unlink(path, *args, **kwargs)

            def rival_before_restore(path: Path) -> object:
                if path.name == "obsolete.txt" and target not in path.parents:
                    (target / "obsolete.txt").write_text("rival\n", encoding="utf-8")
                return orig_read(path)

            with (
                mock.patch.object(APPLY.os, "unlink", fail_last),
                mock.patch.object(MANIFEST, "read_file_with_bytes", rival_before_restore),
                self.assertRaisesRegex(APPLY.ApplyError, r"boom; rollback left 1 .*obsolete\.txt: target file appeared"),
            ):
                APPLY.apply_plan(target, candidate, plan, root / "rb")
            self.assertEqual((target / "obsolete.txt").read_text(encoding="utf-8"), "rival\n")
            self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"), "baseline\n")
            self.assertFalse((target / "added.txt").exists())

    def test_rollback_restores_removed_dir_mode_and_fifo_open_does_not_block(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target, candidate, _ = self.make_trees(root)
            (target / "sub").mkdir()
            (target / "sub" / "a.md").write_text("a\n", encoding="utf-8")
            (target / "zz.txt").write_text("z\n", encoding="utf-8")
            (target / "sub").chmod(0o770)
            manifest = root / "m.json"
            APPLY.write_manifest(target, manifest)
            plan = APPLY.build_plan(target, candidate, APPLY.read_manifest(manifest, target))
            orig_unlink = APPLY.os.unlink

            def fail_last(path: object, *args: object, **kwargs: object) -> None:
                if os.fspath(path) == "zz.txt":
                    raise OSError("boom")
                orig_unlink(path, *args, **kwargs)

            with mock.patch.object(APPLY.os, "unlink", fail_last), self.assertRaisesRegex(OSError, "^boom$"):
                APPLY.apply_plan(target, candidate, plan, root / "rb")
            self.assertEqual(stat.S_IMODE((target / "sub").stat().st_mode), 0o770)
            self.assertEqual((target / "sub" / "a.md").read_text(encoding="utf-8"), "a\n")
            if not hasattr(os, "mkfifo"):
                return
            self.assertTrue(MANIFEST.FILE_OPEN_FLAGS & os.O_NONBLOCK)
            os.mkfifo(root / "pipe")
            dir_fd = os.open(root, bundle_apply.DIR_OPEN_FLAGS)
            try:
                with self.assertRaisesRegex(APPLY.ApplyError, "not a regular file"):
                    bundle_apply.fd_entry_state(dir_fd, "pipe")
            finally:
                os.close(dir_fd)
            with self.assertRaisesRegex(APPLY.ApplyError, "not a regular file"):
                APPLY.file_state(root / "pipe")
            with mock.patch.object(MANIFEST, "_validated_tree_paths", return_value=[root / "pipe"]):
                with self.assertRaisesRegex(APPLY.ApplyError, "not a regular file"):
                    APPLY.read_tree_with_bytes(root)


if __name__ == "__main__":
    unittest.main()
