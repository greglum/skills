"""Unit tests for comment_audit.py."""

from __future__ import annotations

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comment_audit
import scanners


class CliAndRatchetTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def _run_cli(self, argv: list[str]) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = comment_audit.main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_estimate_and_inventory_json(self) -> None:
        (self.root / "a.py").write_text(
            "#!/usr/bin/env python3\n# line one\n# line two\nx = 1  # inline\n# noqa\n",
            encoding="utf-8",
        )
        code, out, _ = self._run_cli(["estimate", str(self.root), "--json"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["files_scanned"], 1)
        self.assertEqual(data["comments"], 3)
        self.assertEqual(data["comment_blocks"], 2)
        self.assertEqual(data["standalone_lines_shed"], 2)
        self.assertEqual(data["inline_comments"], 1)
        self.assertEqual(data["exempted_directives"], 2)

        code, inv_out, _ = self._run_cli(
            ["inventory", str(self.root), "--format", "json", "--context", "1"]
        )
        self.assertEqual(code, 0)
        items = json.loads(inv_out)
        self.assertEqual(len(items), 3)
        self.assertEqual(items[0]["text"], "# line one")
        self.assertIn("after", items[0]["context"])

    def test_ratchet_check_fail_pass_and_tighten(self) -> None:
        target = self.root / "mod.py"
        ratchet = self.root / "ratchet.json"
        target.write_text("# first\nx = 1\n", encoding="utf-8")

        code, _, _ = self._run_cli(
            ["update-ratchet", "--ratchet", str(ratchet), str(self.root)]
        )
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(ratchet.read_text())["files"], {"mod.py": 1})

        code, out, _ = self._run_cli(["check", "--ratchet", str(ratchet), str(self.root)])
        self.assertEqual(code, 0)
        self.assertIn("Ratchet check passed.", out)

        target.write_text("# first\n# second\nx = 1\n", encoding="utf-8")
        code, out, _ = self._run_cli(["check", "--ratchet", str(ratchet), str(self.root)])
        self.assertEqual(code, 1)
        self.assertIn("ceiling 1", out)

        code, _, err = self._run_cli(
            ["update-ratchet", "--ratchet", str(ratchet), str(self.root)]
        )
        self.assertEqual(code, 1)
        self.assertIn("exceeds existing ceiling", err)

        target.write_text("x = 1\n", encoding="utf-8")
        code, out, _ = self._run_cli(["check", "--ratchet", str(ratchet), str(self.root)])
        self.assertEqual(code, 0)
        self.assertIn("below ceiling", out)

        code, _, _ = self._run_cli(
            ["update-ratchet", "--ratchet", str(ratchet), str(self.root)]
        )
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(ratchet.read_text())["files"], {})

        target.write_text("# sneaks past empty ratchet\nx = 1\n", encoding="utf-8")
        code, _, err = self._run_cli(
            ["update-ratchet", "--ratchet", str(ratchet), str(self.root)]
        )
        self.assertEqual(code, 1)
        self.assertIn("exceeds existing ceiling 0", err)

    def test_python_syntax_token_and_indentation_errors_fail_nonzero(self) -> None:
        bad_cases = {
            "token_err.py": "x = (\n# comment before eof\n",
            "indent_err.py": "def f():\n    x = 1\n  y = 2\n",
            "syntax_err.py": "def :\n# comment\n",
        }
        for name, content in bad_cases.items():
            case_dir = self.root / name.replace(".py", "")
            case_dir.mkdir()
            bad_file = case_dir / name
            bad_file.write_text(content, encoding="utf-8")
            with self.subTest(case=name):
                with self.assertRaises(scanners.ScanError):
                    scanners.scan_python(name, content)
                for cmd in (
                    ["estimate", str(bad_file)],
                    ["inventory", str(bad_file)],
                    ["update-ratchet", "--ratchet", str(case_dir / "ratchet.json"), "--init", str(bad_file)],
                ):
                    code, _, err = self._run_cli(cmd)
                    self.assertEqual(code, 1)
                    self.assertTrue(err.strip())

    def test_unreadable_file_oserror_fails_nonzero(self) -> None:
        target = self.root / "secret.py"
        target.write_text("x = 1\n", encoding="utf-8")
        ratchet = self.root / "ratchet.json"
        ratchet.write_text('{"files": {}}\n', encoding="utf-8")

        real_open = os.open

        def failing_open(path, *args, **kwargs):
            if Path(path).name == target.name:
                raise PermissionError("permission denied")
            return real_open(path, *args, **kwargs)

        with mock.patch.object(comment_audit.os, "open", side_effect=failing_open):
            for cmd in (
                ["estimate", str(self.root)],
                ["check", "--ratchet", str(ratchet), str(self.root)],
            ):
                code, out, err = self._run_cli(cmd)
                self.assertEqual(code, 1)
                self.assertIn("permission denied", err)
                self.assertNotIn("Ratchet check passed", out)

        with mock.patch.object(Path, "read_bytes", autospec=True, side_effect=PermissionError("read denied")):
            with self.assertRaises(scanners.ScanError):
                scanners.scan_file(target, "secret.py")

    def test_nonexistent_target_path_fails_nonzero(self) -> None:
        ratchet = self.root / "ratchet.json"
        ratchet.write_text('{"files": {}}\n', encoding="utf-8")
        missing = str(self.root / "does_not_exist.py")
        for cmd in (
            ["estimate", missing],
            ["inventory", missing],
            ["check", "--ratchet", str(ratchet), missing],
            ["update-ratchet", "--ratchet", str(ratchet), missing],
        ):
            with self.subTest(cmd=cmd[0]):
                code, out, err = self._run_cli(cmd)
                self.assertEqual(code, 1)
                self.assertIn("not found", err.lower())
                self.assertNotIn("Ratchet check passed", out)

    def test_corrupt_ratchet_json_and_bad_schema_fail_cleanly(self) -> None:
        target = self.root / "mod.py"
        target.write_text("x = 1\n", encoding="utf-8")
        ratchet = self.root / "ratchet.json"
        bad_payloads = [
            "{not valid json",
            "[]",
            "{}",
            '{"files": []}',
            '{"files": {"mod.py": -1}}',
            '{"files": {"mod.py": true}}',
            '{"files": {"mod.py": "2"}}',
            '{"files": {"mod.py": 1.5}}',
        ]
        for payload in bad_payloads:
            ratchet.write_text(payload, encoding="utf-8")
            with self.subTest(payload=payload):
                for cmd in (
                    ["check", "--ratchet", str(ratchet), str(self.root)],
                    ["update-ratchet", "--ratchet", str(ratchet), str(self.root)],
                ):
                    code, _, err = self._run_cli(cmd)
                    self.assertEqual(code, 1)
                    self.assertTrue(err.strip())

    def test_inventory_include_exempted_surfaces_directives(self) -> None:
        target = self.root / "dir.py"
        target.write_text(
            "#!/usr/bin/env python3\n"
            "import os  # noqa: F401  # trailing excuse\n"
            "x = 1  # ordinary\n",
            encoding="utf-8",
        )
        code, default_out, _ = self._run_cli(
            ["inventory", str(self.root), "--format", "json", "--context", "0"]
        )
        self.assertEqual(code, 0)
        default_items = json.loads(default_out)
        self.assertEqual([item["text"] for item in default_items], ["# ordinary"])

        code, all_out, _ = self._run_cli(
            ["inventory", str(self.root), "--format", "json", "--context", "0", "--include-exempted"]
        )
        self.assertEqual(code, 0)
        all_items = json.loads(all_out)
        self.assertEqual(len(all_items), 3)
        self.assertTrue(all_items[0]["exempted"])
        self.assertTrue(all_items[1]["exempted"])
        self.assertIn("trailing excuse", all_items[1]["text"])
        self.assertFalse(all_items[2]["exempted"])

        code, text_out, _ = self._run_cli(
            ["inventory", str(self.root), "--format", "text", "--context", "0", "--include-exempted"]
        )
        self.assertEqual(code, 0)
        self.assertIn("trailing excuse", text_out)
        self.assertIn("exempted", text_out)

    def test_exclude_and_update_ratchet_init_vs_tighten(self) -> None:
        keep = self.root / "keep.py"
        vendor = self.root / "vendor"
        vendor.mkdir()
        skip = vendor / "skip.py"
        ratchet = self.root / "ratchet.json"

        keep.write_text("# c1\nx = 1\n", encoding="utf-8")
        skip.write_text("# v1\n# v2\ny = 2\n", encoding="utf-8")

        code, est_out, _ = self._run_cli(
            ["estimate", str(self.root), "--exclude", "vendor/*", "--json"]
        )
        self.assertEqual(code, 0)
        est = json.loads(est_out)
        self.assertEqual(est["files_scanned"], 1)
        self.assertEqual(est["comments"], 1)

        code, inv_out, _ = self._run_cli(
            ["inventory", str(self.root), "--exclude", "vendor/*", "--format", "json"]
        )
        self.assertEqual(code, 0)
        self.assertEqual([item["file"] for item in json.loads(inv_out)], ["keep.py"])

        code, _, _ = self._run_cli(
            ["update-ratchet", "--ratchet", str(ratchet), "--init", str(self.root)]
        )
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(ratchet.read_text())["files"], {"keep.py": 1, "vendor/skip.py": 2})

        keep.write_text("# c1\n# c2\nx = 1\n", encoding="utf-8")
        code, _, err = self._run_cli(
            ["update-ratchet", "--ratchet", str(ratchet), str(self.root)]
        )
        self.assertEqual(code, 1)
        self.assertIn("exceeds existing ceiling 1", err)

        code, out, _ = self._run_cli(
            ["check", "--ratchet", str(ratchet), "--exclude", "vendor/*", str(self.root)]
        )
        self.assertEqual(code, 1)
        self.assertIn("keep.py", out)

        code, out, _ = self._run_cli(
            ["check", "--ratchet", str(ratchet), "--exclude", "vendor/*", "--exclude", "keep.py", str(self.root)]
        )
        self.assertEqual(code, 0)
        self.assertIn("Ratchet check passed.", out)

        code, _, _ = self._run_cli(
            ["update-ratchet", "--ratchet", str(ratchet), "--init", str(self.root)]
        )
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(ratchet.read_text())["files"], {"keep.py": 2, "vendor/skip.py": 2})

        keep.write_text("x = 1\n", encoding="utf-8")
        code, _, _ = self._run_cli(
            ["update-ratchet", "--ratchet", str(ratchet), "--exclude", "vendor/*", str(self.root)]
        )
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(ratchet.read_text())["files"], {"vendor/skip.py": 2})

    def test_symlinked_ratchet_is_refused_without_touching_targets(self) -> None:
        repo, outside = self.root / "repo", self.root / "outside"
        repo.mkdir()
        outside.mkdir()
        (repo / "mod.py").write_text("x = 1\n", encoding="utf-8")
        victim = outside / "victim.json"
        original = '{"files": {}}\n'
        victim.write_text(original, encoding="utf-8")
        (repo / "live.json").symlink_to(victim)
        (repo / "dangling.json").symlink_to(outside / "missing.json")
        (repo / "linked").symlink_to(outside, target_is_directory=True)
        for name in ("live.json", "dangling.json", "linked/victim.json", "linked/new/r.json"):
            ratchet = ["--ratchet", str(repo / name)]
            for cmd in (["check"], ["update-ratchet"], ["update-ratchet", "--init"]):
                with self.subTest(name=name, cmd=cmd):
                    code, _, err = self._run_cli([*cmd, *ratchet, str(repo)])
                    self.assertEqual(code, 1)
                    if cmd[0] == "update-ratchet" or name != "linked/new/r.json":
                        self.assertIn("symlink", err)
        self.assertEqual(victim.read_text(encoding="utf-8"), original)
        self.assertEqual(sorted(p.name for p in outside.iterdir()), ["victim.json"])
        self.assertTrue((repo / "live.json").is_symlink() and (repo / "dangling.json").is_symlink())

        nested = repo / "new" / "dir" / "r.json"
        code, _, err = self._run_cli(["update-ratchet", "--ratchet", str(nested), str(repo)])
        self.assertEqual(code, 0, err)
        self.assertEqual([p.name for p in nested.parent.iterdir()], ["r.json"])

    def test_dotdot_ratchet_through_symlink_is_refused_without_writing(self) -> None:
        repo, outside = self.root / "repo", self.root / "outside"
        repo.mkdir()
        (outside / "deep").mkdir(parents=True)
        (repo / "mod.py").write_text("x = 1\n", encoding="utf-8")
        (repo / "link").symlink_to(outside / "deep", target_is_directory=True)
        ratchet = ["--ratchet", f"{repo}/link/../target.json"]
        targets = (repo / "target.json", outside / "target.json")
        for original in (None, '{"files": {}}\n'):
            if original:
                for target in targets:
                    target.write_text(original, encoding="utf-8")
            for cmd in (["check"], ["update-ratchet"], ["update-ratchet", "--init"]):
                with self.subTest(existing=bool(original), cmd=cmd):
                    code, _, err = self._run_cli([*cmd, *ratchet, str(repo)])
                    self.assertEqual(code, 1)
                    self.assertIn("symlink", err)
            found = [t.read_text(encoding="utf-8") if t.exists() else None for t in targets]
            self.assertEqual(found, [original, original])

    def test_external_ratchet_behind_symlinked_parent_is_refused(self) -> None:
        repo, outside, holder = (self.root / name for name in ("repo", "outside", "holder"))
        for directory in (repo, outside / "sub", holder):
            directory.mkdir(parents=True)
        (repo / "mod.py").write_text("x = 1\n", encoding="utf-8")
        (outside / "sub" / "victim.json").write_text('{"files": {}}\n', encoding="utf-8")
        (holder / "linked").symlink_to(outside, target_is_directory=True)

        def snapshot() -> dict[str, bytes | None]:
            return {str(p): p.read_bytes() if p.is_file() else None for p in outside.rglob("*")}

        before = snapshot()
        (holder / "alias").symlink_to(repo, target_is_directory=True)
        for cmd in (["check"], ["update-ratchet"]):
            code, _, err = self._run_cli([*cmd, "--ratchet", str(holder / "alias" / "r.json"), str(repo)])
            self.assertEqual(code, 1)
            self.assertIn("symlink", err)
        self.assertFalse((repo / "r.json").exists())
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(holder)
        for prefix in (f"{holder}/", ""):
            for name in ("linked/sub/victim.json", "linked/new/nested/r.json"):
                for cmd in (["check"], ["update-ratchet"], ["update-ratchet", "--init"]):
                    with self.subTest(ratchet=prefix + name, cmd=cmd):
                        code, _, err = self._run_cli([*cmd, "--ratchet", prefix + name, str(repo)])
                        self.assertEqual(code, 1)
                        self.assertIn("symlink", err)
        self.assertEqual(snapshot(), before)

        for plain in (str(self.root / "plain" / "r.json"), "relative/r.json"):
            code, _, err = self._run_cli(["update-ratchet", "--ratchet", plain, str(repo)])
            self.assertEqual(code, 0, err)
            self.assertEqual(self._run_cli(["check", "--ratchet", plain, str(repo)])[0], 0)

    def test_tracked_file_behind_symlinked_parent_is_skipped_and_refused(self) -> None:
        repo, outside = self.root / "repo", self.root / "outside"
        (repo / "pkg").mkdir(parents=True)
        outside.mkdir()
        (repo / "pkg" / "a.py").write_text("x = 1\n", encoding="utf-8")
        env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
        for args in (["init", "-q"], ["add", "."]):
            subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, env=env)
        (repo / "pkg" / "a.py").unlink()
        (repo / "pkg").rmdir()
        (outside / "a.py").write_text("# external secret\n", encoding="utf-8")
        (repo / "pkg").symlink_to(outside, target_is_directory=True)

        code, out, err = self._run_cli(["estimate", str(repo), "--json"])
        self.assertEqual(code, 0, err)
        data = json.loads(out)
        self.assertEqual((data["files_scanned"], data["comments"]), (0, 0))

        hit = scanners.CommentHit("pkg/a.py", 1, 1, 0, "line", False, 1, "# x", False)
        with mock.patch.object(comment_audit, "run_scan", return_value=(["pkg/a.py"], [hit])):
            code, out, err = self._run_cli(["inventory", str(repo), "--format", "json"])
        self.assertEqual(code, 1)
        self.assertIn("symlink", err)
        self.assertNotIn("external secret", out + err)

    def test_non_lf_separators_keep_line_indexes(self) -> None:
        for suffix, mark in (("py", "#"), ("c", "//"), ("sh", "#"), ("toml", "#"), ("sql", "--"), ("tf", "#")):
            for sep in ("\x0c", "\u2028"):
                with self.subTest(suffix=suffix, sep=sep):
                    path = self.root / f"a.{suffix}"
                    path.write_text(f"{mark} a{sep}\ny = 1;  {mark} c\n", encoding="utf-8")
                    self.assertTrue(scanners.scan_file(path, path.name)[-1].inline)
        path = self.root / "ctx.py"
        path.write_text("# a\u2028\nx = 1\ny = 2  # c\n", encoding="utf-8")
        out = self._run_cli(["inventory", str(path), "--format", "json", "--context", "1"])[1]
        self.assertEqual(json.loads(out)[-1]["context"], {"before": ["x = 1"], "after": []})

    def test_bracket_target_is_a_literal_pathspec(self) -> None:
        root = self.root.resolve()
        subprocess.run(["git", "init", "-q", str(root)], check=True, capture_output=True)
        for name in ("a[0].py", "a0.py"):
            (root / name).write_text("x = 1\n", encoding="utf-8")
        found = comment_audit.discover_files(root, [str(root / "a[0].py")], [])
        self.assertEqual([rel for _, rel in found], ["a[0].py"])

    def test_skill_scripts_have_zero_non_directive_comments(self) -> None:
        scripts_dir = Path(__file__).resolve().parent
        for py_file in sorted(scripts_dir.glob("*.py")):
            hits = scanners.scan_file(py_file, py_file.name)
            active = [h for h in hits if not h.exempted]
            self.assertEqual(
                active,
                [],
                f"{py_file.name} must have zero non-directive comments, found {active}",
            )


if __name__ == "__main__":
    unittest.main()
