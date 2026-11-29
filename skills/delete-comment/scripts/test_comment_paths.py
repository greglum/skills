#!/usr/bin/env python3
"""Tests for empty source files and explicit symlinked targets in comment auditing."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comment_audit  # noqa: E402
import scanners  # noqa: E402


class CommentPathTests(unittest.TestCase):
    def _run_cli(self, argv: list[str]) -> tuple[int, str, str]:
        script = Path(__file__).resolve().with_name("comment_audit.py")
        proc = subprocess.run(
            [sys.executable, "-B", str(script), *argv],
            capture_output=True,
            text=True,
            check=False,
        )
        return proc.returncode, proc.stdout, proc.stderr

    def test_empty_source_file_scans_and_inventories_cleanly(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td).resolve() / "repo"
            repo.mkdir()
            env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
            subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True, env=env)
            empty = repo / "__init__.py"
            empty.write_text("", encoding="utf-8")
            self.assertEqual(scanners.scan_file(empty, "__init__.py"), [])
            code, out, err = self._run_cli(["inventory", str(repo), "--format", "json"])
            self.assertEqual(code, 0, err)
            self.assertEqual(json.loads(out), [])

    def test_explicit_symlink_targets_cannot_escape_scan_root(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td).resolve()
            repo = root / "repo"
            outside = root / "outside"
            repo.mkdir()
            outside.mkdir()
            env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
            subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True, env=env)
            subprocess.run(["git", "-C", str(outside), "init", "-q"], check=True, env=env)

            secret = outside / "secret.py"
            secret.write_text("# external secret comment\nx = 1\n", encoding="utf-8")
            (repo / "link.py").symlink_to(secret)
            (repo / "linked").symlink_to(outside, target_is_directory=True)

            for target in (repo / "link.py", repo / "linked", repo / "linked/secret.py"):
                for cmd in (["inventory", str(target), "--format", "json"], ["estimate", str(target), "--json"]):
                    with self.subTest(target=target.name, cmd=cmd[0]):
                        code, out, err = self._run_cli(cmd)
                        self.assertEqual(code, 1)
                        self.assertIn("symlink", err.lower())
                        self.assertNotIn("external secret", out + err)

            root_res = comment_audit.resolve_root([str(repo / "linked/secret.py")])
            self.assertEqual(root_res, repo)

    def test_symlinked_ancestor_target_and_unterminated_block_comment_layout(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td).resolve()
            repo = root / "repo"
            holder = root / "holder"
            repo.mkdir()
            holder.mkdir()
            env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
            subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True, env=env)
            ok = repo / "ok.py"
            ok.write_text("# comment\nx = 1\n", encoding="utf-8")
            alias = holder / "alias"
            alias.symlink_to(repo, target_is_directory=True)
            code, _, err = self._run_cli(["inventory", str(ok), str(alias / "ok.py"), "--format", "json"])
            self.assertEqual(code, 1)
            self.assertIn("symlink", err.lower())

            env_symlink = {**os.environ, "TMPDIR": str(alias)}
            proc = subprocess.run(
                [sys.executable, "-B", str(Path(__file__).resolve().with_name("comment_audit.py")),
                 "inventory", str(alias / "ok.py"), "--format", "json"],
                capture_output=True, text=True, check=False, env=env_symlink,
            )
            self.assertEqual(proc.returncode, 1)
            self.assertIn("symlink", proc.stderr.lower())
            proc_rat = subprocess.run(
                [sys.executable, "-B", str(Path(__file__).resolve().with_name("comment_audit.py")),
                 "update-ratchet", str(ok), "--ratchet", str(alias / "rat.json")],
                capture_output=True, text=True, check=False, env=env_symlink,
            )
            self.assertEqual(proc_rat.returncode, 1)
            self.assertIn("symlink", proc_rat.stderr.lower())

            sub = repo / "sub"
            sub.mkdir()
            env_sub_symlink = {**os.environ, "TMPDIR": str(alias / "sub")}
            proc_sub = subprocess.run(
                [sys.executable, "-B", str(Path(__file__).resolve().with_name("comment_audit.py")),
                 "update-ratchet", str(ok), "--ratchet", str(alias / "sub" / "rat.json")],
                capture_output=True, text=True, check=False, env=env_sub_symlink,
            )
            self.assertEqual(proc_sub.returncode, 1)
            self.assertIn("symlink", proc_sub.stderr.lower())

            real_tmp = root / "custom-tmp"
            real_tmp.mkdir()
            env_real_tmp = {**os.environ, "TMPDIR": str(real_tmp)}
            proc_good = subprocess.run(
                [sys.executable, "-B", str(Path(__file__).resolve().with_name("comment_audit.py")),
                 "update-ratchet", str(ok), "--ratchet", str(real_tmp / "sub" / "rat.json")],
                capture_output=True, text=True, check=False, env=env_real_tmp,
            )
            self.assertEqual(proc_good.returncode, 0, proc_good.stderr)
            proc_bad_alias = subprocess.run(
                [sys.executable, "-B", str(Path(__file__).resolve().with_name("comment_audit.py")),
                 "update-ratchet", str(ok), "--ratchet", str(alias / "rat.json")],
                capture_output=True, text=True, check=False, env=env_real_tmp,
            )
            self.assertEqual(proc_bad_alias.returncode, 1)
            self.assertIn("symlink", proc_bad_alias.stderr.lower())

            unclosed = repo / "unclosed.c"
            unclosed.write_text("/* a\nb\n", encoding="utf-8")
            hits = scanners.scan_file(unclosed, "unclosed.c")
            self.assertEqual(len(hits), 1)
            self.assertEqual(hits[0].standalone_lines, 2)

    def test_fsmonitor_disabled_on_discovery_and_locked_ratchet_rejects_stale_raise(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td).resolve()
            repo = root / "repo"
            repo.mkdir()
            env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
            subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True, env=env)
            target = repo / "app.py"
            target.write_text("# comment one\nx = 1\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "app.py"], check=True, env=env)
            marker = root / "fsmon_ran"
            subprocess.run(["git", "-C", str(repo), "config", "core.fsmonitor", f"touch {marker} && false"], check=True, env=env)
            rels = [rel for _, rel in comment_audit.discover_files(repo, [], [])]
            self.assertEqual(rels, ["app.py"])
            self.assertFalse(marker.exists())

            ratchet = repo / "ratchet.json"
            ratchet.write_text('{"files": {"app.py": 1}}\n', encoding="utf-8")
            orig_run_scan = comment_audit.run_scan

            def race_tighter(scan_root, paths, exclude):
                res = orig_run_scan(scan_root, paths, exclude)
                ratchet.write_text('{"files": {}}\n', encoding="utf-8")
                return res

            old_argv = sys.argv
            sys.argv = ["comment_audit.py", "update-ratchet", str(repo), "--ratchet", str(ratchet)]
            try:
                orig_cwd = os.getcwd()
                os.chdir(repo)
                try:
                    with unittest.mock.patch.object(comment_audit, "run_scan", side_effect=race_tighter):
                        self.assertEqual(comment_audit.main(), 1)
                finally:
                    os.chdir(orig_cwd)
            finally:
                sys.argv = old_argv
            self.assertEqual(json.loads(ratchet.read_text(encoding="utf-8")), {"files": {}})

    def test_trailing_space_repo_root_and_non_utf8_text_reporting(self) -> None:
        import contextlib
        import io
        from types import SimpleNamespace
        with tempfile.TemporaryDirectory() as td:
            root = Path(td).resolve()
            repo = root / "repo space "
            repo.mkdir()
            env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
            subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True, env=env)
            app = repo / "app.py"
            app.write_text("# comment\nx = 1\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "app.py"], check=True, env=env)
            orig_cwd = os.getcwd()
            os.chdir(repo)
            try:
                self.assertEqual(comment_audit.resolve_root([]), repo)
                rat = repo / "ratchet.json"
                rat.write_text('{"files": {"app.py": 1}}\n', encoding="utf-8")
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    self.assertEqual(comment_audit.cmd_update_ratchet(SimpleNamespace(paths=[], exclude=[], ratchet=str(rat), init=False)), 0)
                    self.assertEqual(json.loads(rat.read_text(encoding="utf-8")), {"files": {"app.py": 1}})
                    rat.write_text('{"files": {}}\n', encoding="utf-8")
                    self.assertEqual(comment_audit.cmd_check(SimpleNamespace(paths=[], exclude=[], ratchet=str(rat))), 1)
            finally:
                os.chdir(orig_cwd)

            bad_name = os.fsdecode(b"bad\xff.py")
            fake_hit = comment_audit.CommentHit(file=bad_name, line=1, end_line=1, col=1, kind="line", inline=False, exempted=False, standalone_lines=1, text="# hi\xff")
            for mode, call in (
                ("estimate", lambda: comment_audit.cmd_estimate(SimpleNamespace(paths=[str(repo)], exclude=[], json=False))),
                ("inventory", lambda: comment_audit.cmd_inventory(SimpleNamespace(paths=[str(repo)], exclude=[], format="text", context=0, include_exempted=False))),
                ("check", lambda: comment_audit.cmd_check(SimpleNamespace(paths=[str(repo)], exclude=[], ratchet=str(repo / "ratchet.json")))),
            ):
                buf = io.TextIOWrapper(io.BytesIO(), encoding="utf-8", errors="strict")
                with unittest.mock.patch.object(comment_audit, "run_scan", return_value=([bad_name], [fake_hit])), \
                     unittest.mock.patch.object(sys, "stdout", buf):
                    rc = call()
                buf.flush()
                self.assertEqual(rc, 1 if mode == "check" else 0, mode)
                self.assertIn("bad\\xff.py", buf.buffer.getvalue().decode("utf-8"), mode)

            cr_sibling = root / "crrepo"
            cr_repo = root / "crrepo\r"
            cr_sibling.mkdir()
            cr_repo.mkdir()
            subprocess.run(["git", "-C", str(cr_repo), "init", "-q"], check=True, env=env)
            subprocess.run(["git", "-C", str(cr_sibling), "init", "-q"], check=True, env=env)
            (cr_sibling / "decoy.py").write_text("# wrong repo\n", encoding="utf-8")
            (cr_repo / "own.py").write_text("# own\x1b[31m\r\nx = 1\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(cr_repo), "add", "own.py"], check=True, env=env)
            os.chdir(cr_repo)
            try:
                self.assertEqual(comment_audit.resolve_root([]), cr_repo)
                inv_buf = io.StringIO()
                with contextlib.redirect_stdout(inv_buf):
                    self.assertEqual(
                        comment_audit.cmd_inventory(SimpleNamespace(paths=[], exclude=[], format="text", context=1, include_exempted=False)),
                        0,
                    )
                inv_txt = inv_buf.getvalue()
                self.assertNotIn("\x1b", inv_txt)
                self.assertNotIn("decoy.py", inv_txt)
                self.assertIn("\\x1b[31m", inv_txt)
                rat2 = cr_repo / "rat.json"
                rat2.write_text('{"files": {}}\n', encoding="utf-8")
                chk_buf = io.StringIO()
                with contextlib.redirect_stdout(chk_buf):
                    self.assertEqual(comment_audit.cmd_check(SimpleNamespace(paths=[], exclude=[], ratchet=str(rat2))), 1)
                self.assertNotIn("\x1b", chk_buf.getvalue())
                self.assertIn("\\x1b[31m", chk_buf.getvalue())
            finally:
                os.chdir(orig_cwd)


if __name__ == "__main__":
    unittest.main()
