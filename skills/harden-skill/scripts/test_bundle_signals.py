"""Signal deferral during bundle rollback, SIG_IGN handling, and case/Unicode path guards."""

from __future__ import annotations

import os
import signal
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import bundle_apply
import bundle_rollback
from candidate_fixtures import APPLY, MANIFEST, CandidateTrees


@unittest.skipUnless(os.name == "posix", "POSIX signal handlers and filesystem paths")
class BundleSignalAndPathTests(CandidateTrees, unittest.TestCase):
    """Rollback defers SIGINT/SIGTERM/SIGHUP, preserves SIG_IGN, and guards case/NFD aliases."""

    def test_signal_deferral_during_rollback_and_ignored_sighup(self) -> None:
        """Signals raised inside undo defer until rollback finishes, and SIG_IGN stays ignored."""
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target = root / "target"
            candidate = root / "candidate"
            target.mkdir()
            candidate.mkdir()
            (target / "SKILL.md").write_text("base\n", encoding="utf-8")
            (target / "extra.md").write_text("delme\n", encoding="utf-8")
            (candidate / "SKILL.md").write_text("v3\n", encoding="utf-8")
            (candidate / "new_empty").mkdir()
            selected = ["SKILL.md", "extra.md", "new_empty"]
            bm = root / "bm.json"
            cm = root / "cm.json"
            APPLY.write_bundle_manifest(target, selected, bm)
            APPLY.write_bundle_manifest(candidate, selected, cm, deletion_paths=["extra.md"])
            plan = APPLY.build_bundle_plan(
                target, candidate, APPLY.read_bundle_manifest(bm, target), APPLY.read_bundle_manifest(cm, candidate)
            )
            orig_replace = MANIFEST.os.replace
            orig_unlink = bundle_apply.os.unlink
            orig_mkdir = bundle_rollback.os.mkdir
            orig_undo = bundle_rollback._undo_mutation

            def fail_unlink(target_name: str, msg: str):
                def _unlink(path, *args, **kwargs):
                    if path == target_name:
                        raise OSError(msg)
                    return orig_unlink(path, *args, **kwargs)

                return _unlink

            if hasattr(signal, "SIGTERM") and hasattr(signal, "SIGHUP"):
                prev_term, prev_hup = signal.getsignal(signal.SIGTERM), signal.getsignal(signal.SIGHUP)
                signal.signal(signal.SIGTERM, signal.SIG_DFL)
                signal.signal(signal.SIGHUP, signal.SIG_DFL)
                try:
                    term_hits = [0]
                    sighup_sent = [False]

                    def sigterm_on_replace(*args, **kwargs):
                        orig_replace(*args, **kwargs)
                        term_hits[0] += 1
                        if term_hits[0] == 1:
                            os.kill(os.getpid(), signal.SIGTERM)

                    def sighup_during_undo(*args, **kwargs):
                        if not sighup_sent[0]:
                            sighup_sent[0] = True
                            os.kill(os.getpid(), signal.SIGHUP)
                        return orig_undo(*args, **kwargs)

                    with mock.patch.object(bundle_rollback, "_undo_mutation", side_effect=sighup_during_undo), \
                         mock.patch.object(MANIFEST.os, "replace", side_effect=sigterm_on_replace):
                        with self.assertRaises(SystemExit) as ctx_hup:
                            APPLY.apply_bundle_plan(target, candidate, plan, root / "rb_hup")
                    self.assertEqual((ctx_hup.exception.code, sighup_sent[0]), (128 + signal.SIGTERM, True))
                    self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"), "base\n")
                    self.assertFalse((target / "new_empty").exists())

                    sigterm_sent = [False]

                    def sigterm_during_undo(*args, **kwargs):
                        if not sigterm_sent[0]:
                            sigterm_sent[0] = True
                            os.kill(os.getpid(), signal.SIGTERM)
                        return orig_undo(*args, **kwargs)

                    with mock.patch.object(bundle_rollback, "_undo_mutation", side_effect=sigterm_during_undo), \
                         mock.patch.object(bundle_apply.os, "unlink", side_effect=fail_unlink("extra.md", "fail-for-sigterm")):
                        with self.assertRaises(SystemExit) as ctx_term:
                            APPLY.apply_bundle_plan(target, candidate, plan, root / "rb_term")
                    self.assertEqual((ctx_term.exception.code, sigterm_sent[0]), (128 + signal.SIGTERM, True))
                    self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"), "base\n")
                    self.assertEqual((target / "extra.md").read_text(encoding="utf-8"), "delme\n")
                    self.assertFalse((target / "new_empty").exists())

                    mkdir_sent = [False]

                    def sigterm_after_mkdir(path, *args, **kwargs):
                        orig_mkdir(path, *args, **kwargs)
                        if path == "new_empty" and not mkdir_sent[0]:
                            mkdir_sent[0] = True
                            os.kill(os.getpid(), signal.SIGTERM)

                    with mock.patch.object(bundle_rollback.os, "mkdir", side_effect=sigterm_after_mkdir):
                        with self.assertRaises(SystemExit) as ctx_mkdir:
                            APPLY.apply_bundle_plan(target, candidate, plan, root / "rb_mkdir")
                    self.assertEqual((ctx_mkdir.exception.code, mkdir_sent[0]), (128 + signal.SIGTERM, True))
                    self.assertFalse((target / "new_empty").exists())
                    self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"), "base\n")
                    self.assertEqual((target / "extra.md").read_text(encoding="utf-8"), "delme\n")
                finally:
                    signal.signal(signal.SIGTERM, prev_term)
                    signal.signal(signal.SIGHUP, prev_hup)

            if hasattr(signal, "SIGINT") and hasattr(signal, "SIGHUP"):
                prev_int = signal.getsignal(signal.SIGINT)
                signal.signal(signal.SIGINT, signal.default_int_handler)
                try:
                    t, c, bm_b, cm_b, _ = self.make_bundle_trees(root / "sig")
                    plan_s = APPLY.build_bundle_plan(t, c, APPLY.read_bundle_manifest(bm_b, t), APPLY.read_bundle_manifest(cm_b, c))
                    int_sent = [False]

                    def sigint_in_undo(*args, **kwargs):
                        if not int_sent[0]:
                            int_sent[0] = True
                            os.kill(os.getpid(), signal.SIGINT)
                        return orig_undo(*args, **kwargs)

                    with mock.patch.object(bundle_rollback, "_undo_mutation", side_effect=sigint_in_undo), \
                         mock.patch.object(bundle_apply.os, "unlink", side_effect=fail_unlink("obsolete.txt", "fail-for-sigint")):
                        with self.assertRaises(KeyboardInterrupt):
                            APPLY.apply_bundle_plan(t, c, plan_s, root / "rb_sigint")
                    self.assertTrue(int_sent[0])
                    self.assertEqual((t / ".agents/skills/demo/SKILL.md").read_text(encoding="utf-8"), "baseline\n")
                    self.assertEqual((t / ".agents/skills/demo/obsolete.txt").read_text(encoding="utf-8"), "remove\n")
                    self.assertFalse((t / ".agents/skills/demo/added.txt").exists())
                finally:
                    signal.signal(signal.SIGINT, prev_int)

                t2, c2, bm_n, cm_n, _ = self.make_bundle_trees(root / "nohup")
                plan_n = APPLY.build_bundle_plan(t2, c2, APPLY.read_bundle_manifest(bm_n, t2), APPLY.read_bundle_manifest(cm_n, c2))
                prev_hup = signal.getsignal(signal.SIGHUP)
                signal.signal(signal.SIGHUP, signal.SIG_IGN)
                try:
                    hits = [0]

                    def hup_ignored_on_rep(*args, **kwargs):
                        orig_replace(*args, **kwargs)
                        hits[0] += 1
                        if hits[0] == 1:
                            os.kill(os.getpid(), signal.SIGHUP)

                    with mock.patch.object(MANIFEST.os, "replace", side_effect=hup_ignored_on_rep):
                        APPLY.apply_bundle_plan(t2, c2, plan_n, root / "rb_nohup")
                    self.assertEqual((t2 / ".agents/skills/demo/SKILL.md").read_text(encoding="utf-8"), "candidate\n")
                    self.assertEqual(signal.getsignal(signal.SIGHUP), signal.SIG_IGN)
                finally:
                    signal.signal(signal.SIGHUP, prev_hup)

    def test_guard_output_path_case_insensitive_and_nfd_aliases(self) -> None:
        """Case-insensitive and APFS NFD aliases of protected roots are rejected."""
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target = root / "target"
            target.mkdir()
            (target / "SKILL.md").write_text("x\n", encoding="utf-8")
            alias_parent = root / "TARGET"
            if alias_parent.exists() and os.path.samefile(alias_parent, target):
                with self.assertRaisesRegex(APPLY.ApplyError, "protected input"):
                    APPLY.guard_output_path(alias_parent / "sub/manifest.json", [target], [])
            if sys.platform == "darwin" or os.name == "nt":
                with self.assertRaisesRegex(APPLY.ApplyError, "protected input"):
                    APPLY.guard_output_path(root / "ABSENT/sub/manifest.json", [root / "absent"], [])
            if sys.platform == "darwin":
                with self.assertRaisesRegex(APPLY.ApplyError, "protected input"):
                    APPLY.guard_output_path(root / "Cafe\u0301/sub/manifest.json", [root / "Caf\u00e9"], [])
                with self.assertRaisesRegex(APPLY.ApplyError, "protected input"):
                    APPLY.guard_output_path(root / "CAFE\u0301/sub/manifest.json", [root / "Caf\u00e9"], [])
                with self.assertRaisesRegex(APPLY.ApplyError, "protected input"):
                    APPLY.guard_output_path(root / "\u03b1\u0345\u0300/sub/manifest.json", [root / "\u03b1\u0300\u0345"], [])


if __name__ == "__main__":
    unittest.main()
