#!/usr/bin/env python3
"""Focused unit tests for isolated git config evaluation in git_hook_health."""

from __future__ import annotations

import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_harness_health as chh


class GitHookHealthTests(unittest.TestCase):
    def _make_valid_hooks(self, hooks_dir: Path) -> None:
        hooks_dir.mkdir(parents=True, exist_ok=True)
        pre_commit = hooks_dir / "pre-commit"
        pre_commit.write_text("#!/bin/sh\n\"$(dirname \"$0\")/check-staged-size\" || exit 1\n", encoding="utf-8")
        os.chmod(pre_commit, 0o755)

    def test_dispatch_requires_pre_commit_branch_and_executable_gate(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            home = Path(td)
            hooks = home / "hooks"
            self._make_valid_hooks(hooks)
            (home / ".gitconfig").write_text("[core]\n hooksPath = ~/hooks\n")
            (hooks / "pre-commit").write_text('exec "$(dirname "$0")/_dispatch" "pre-commit" "$@"\n')
            dispatcher = hooks / "_dispatch"
            gate = hooks / "check-staged-size"
            gate.write_text("#!/bin/sh\nexit 1\n")
            for event, mode, expected in [
                ("pre-push", 0o755, "fail"), ("pre-commit", 0o644, "fail"), ("pre-commit", 0o755, "pass")
            ]:
                dispatcher.write_text(
                    f'if [ "$hook" = "{event}" ]; then\n  "$hooks_dir/check-staged-size" || exit $?\nfi\n'
                )
                dispatcher.chmod(0o755)
                gate.chmod(mode)
                for path in (None, str(hooks)):
                    with self.subTest(event=event, mode=mode, path=path):
                        self.assertEqual(chh.check_global_hooks(home, path)["status"], expected)

    def test_outside_fifo_and_malformed_include_never_opened_by_git_startup(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            home = root / "home"
            outside = root / "outside"
            home.mkdir()
            outside.mkdir()
            self._make_valid_hooks(home / ".agents/git-hooks")

            fifo = outside / "trap.pipe"
            os.mkfifo(fifo, 0o600)
            (home / ".gitconfig").write_text(
                f"[include]\n\tpath = {fifo}\n[core]\n\thooksPath = ~/.agents/git-hooks\n",
                encoding="utf-8",
            )
            start = time.monotonic()
            res = chh.check_global_hooks(home, None)
            elapsed = time.monotonic() - start
            self.assertEqual(res["status"], "fail")
            self.assertIn("outside", res["detail"])
            self.assertLess(elapsed, 2.0)

            bad = outside / "bad.cfg"
            bad.write_text("[broken\n", encoding="utf-8")
            (home / ".gitconfig").write_text(f"[include]\n\tpath = {bad}\n", encoding="utf-8")
            res_bad = chh.check_global_hooks(home, None)
            self.assertEqual(res_bad["status"], "fail")
            self.assertIn("outside", res_bad["detail"])
            self.assertNotIn("bad config line", res_bad["detail"])

    def test_whitespace_preservation_probe_cap_boolean_keys_and_prefix_hooks(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            home = Path(td)
            good = home / "good"
            self._make_valid_hooks(good)

            for suffix in ("\x0c", " "):
                with self.subTest(suffix=repr(suffix)):
                    (home / ".gitconfig").write_text(f'[core]\n\thooksPath = "~/good{suffix}"\n', encoding="utf-8")
                    res = chh.check_global_hooks(home, None)
                    self.assertEqual(res["status"], "fail")
                    self.assertIn("missing hooks dir", res["detail"])

            missing_includes = "".join(f"[include]\n\tpath = missing_{i}.cfg\n" for i in range(65))
            (home / ".gitconfig").write_text(missing_includes, encoding="utf-8")
            res_cap = chh.check_global_hooks(home, None)
            self.assertEqual(res_cap["status"], "fail")
            self.assertIn("include count exceeded", res_cap["detail"])

            for cfg in ("[include]\n\tpath\n", "[core]\n\thooksPath\n", "[core]\n\thooksPath = %(prefix)/hooks\n"):
                with self.subTest(cfg=cfg.strip()):
                    (home / ".gitconfig").write_text(cfg, encoding="utf-8")
                    self.assertEqual(chh.check_global_hooks(home, None)["status"], "fail")

            self._make_valid_hooks(home / "good\ufffd")
            (home / ".gitconfig").write_bytes(b"[core]\n\thooksPath = ~/good\xff\n")
            res_raw = chh.check_global_hooks(home, None)
            self.assertEqual(res_raw["status"], "fail")


if __name__ == "__main__":
    unittest.main()
