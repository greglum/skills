"""Regression tests for scripts/check_comments.py."""

from contextlib import redirect_stderr, redirect_stdout
import importlib.util
import io
import json
import os
from pathlib import Path
import py_compile
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import check_comments

comment_scanners = check_comments.comment_scanners


SHELL_VECTORS = (
    ("nested dq default", 'x="${y:-"a # b"}" # c\n', ["# c"]),
    ("nested dq alternate", 'x="${y:+" # z"}" # c\n', ["# c"]),
    ("nested dq command", 'x="$(echo "a # b")" # c\n', ["# c"]),
    ("apostrophe in dq param", "x=\"${1:?can't be empty}\" # c\n# d\n", ["# c", "# d"]),
    ("apostrophe in nested dq param", "x=\"${a:-${b:-can't}}\" # c\n# d\n", ["# c", "# d"]),
    ("hash after param", "u=${base}#anchor # c\n", ["# c"]),
    ("hash after command", "y=$(date)#tag # c\n", ["# c"]),
    ("hash after arithmetic", "z=$((1 + 2))#n # c\n", ["# c"]),
    ("hash after brace", "echo {#d # c\n", ["# c"]),
    ("hash after subshell", "(echo a)# c\n", ["# c"]),
    ("nested subshell comment", "((echo ok # real comment\n))\n# d\n", ["# real comment", "# d"]),
    ("arithmetic shift", "(( w <<= 1 )) # c\n", ["# c"]),
    ("multi-line arithmetic shift", "(( x = 1 <<\n 2 )) # c\n", ["# c"]),
    ("bare subshell pipe", "((echo a) | cat) # c\n", ["# c"]),
    ("command subshell pipe", "x=$((echo a) | cat) # c\n# d\n", ["# c", "# d"]),
    ("brace in pattern", "v=${var%%{*} # c\n# d\n", ["# c", "# d"]),
    ("heredoc in dq command", 'x="$(cat <<EOF\n# body\nEOF\n)" # c\n', ["# c"]),
    ("brace before shift", "val=${x:-{<<FAKE}}\n# c\n", ["# c"]),
    ("escaped dq heredoc delimiter", 'cat <<"E\\"F"\n# body it\'s\nE"F\n# c\n', ["# c"]),
    ("case pattern in command", "y=$(case $x in a) echo hi;; esac)#tag # c\n", ["# c"]),
    ("case pattern in dq command", 'x="$(case $y in a) echo \'"\';; esac)"\n# real\n', ["# real"]),
    ("case as argument", 'x="$(echo case)" # c\n# d\n', ["# c", "# d"]),
    ("case as continued argument", 'x="$(echo \\\ncase)" # c\n# d\n', ["# c", "# d"]),
    ("escaped space before hash", "echo a\\ #no\n", []),
    ("continuation before hash", "echo a\\\n#no\n", []),
)


def run_cli(argv: list[str]) -> tuple[int, str, str]:
    stdout = io.StringIO()
    stderr = io.StringIO()
    with redirect_stdout(stdout), redirect_stderr(stderr):
        code = check_comments.main(argv)
    return code, stdout.getvalue(), stderr.getvalue()


class ScannerTests(unittest.TestCase):
    def test_python_docstrings_and_strings_exempted(self):
        source = (
            '#!/usr/bin/env python3\n'
            '"""Module docstring # not a comment."""\n'
            "\n"
            "class Example:\n"
            '    """Class docstring."""\n'
            "\n"
            "    def method(self):\n"
            '        """Method docstring."""\n'
            '        text = "# not a comment"\n'
            '        formatted = f"value {1} # also not a comment"\n'
            "        x = 1  # inline comment\n"
            "        # standalone comment\n"
            "        return text + formatted + str(x)\n"
        )
        findings = comment_scanners.scan_python(source)
        non_exempt = [f for f in findings if not f.exempt]
        exempt = [f for f in findings if f.exempt]
        self.assertEqual([(f.line, f.text, f.is_inline, f.standalone_lines) for f in non_exempt], [
            (11, "# inline comment", True, 0),
            (12, "# standalone comment", False, 1),
        ])
        self.assertEqual([(f.line, f.text) for f in exempt], [
            (1, "#!/usr/bin/env python3"),
        ])

    def test_shebangs_only_exempt_on_line_one(self):
        py_src = "#!/usr/bin/env python3\n#!/not/a/shebang\n"
        py_findings = comment_scanners.scan_python(py_src)
        self.assertEqual([f.exempt for f in py_findings], [True, False])

        sh_src = "#!/bin/sh\n#!/not/a/shebang\n"
        sh_findings = comment_scanners.scan_shell(sh_src)
        self.assertEqual([f.exempt for f in sh_findings], [True, False])

    def test_tool_directives_exempted(self):
        py_directives = [
            "# noqa", "# noqa: E501", "# type: ignore[arg-type]", "# pragma: no cover",
            "# ruff: noqa: F401", "# pylint: disable=missing-docstring", "# mypy: ignore-errors",
            "# pyright: reportMissingImports=false", "# fmt: off", "# isort: skip",
            "# -*- coding: utf-8 -*-", "# coding: utf-8",
        ]
        py_src = "\n".join(f"x = 1  {d}" for d in py_directives) + "\n# real comment\n"
        py_findings = comment_scanners.scan_python(py_src)
        self.assertEqual([f.text for f in py_findings if not f.exempt], ["# real comment"])
        self.assertEqual(len([f for f in py_findings if f.exempt]), len(py_directives))

        sh_src = "#!/bin/sh\n# shellcheck disable=SC2086\n# real shell comment\necho ok\n"
        sh_findings = comment_scanners.scan_shell(sh_src)
        self.assertEqual([f.text for f in sh_findings if not f.exempt], ["# real shell comment"])
        self.assertEqual([f.text for f in sh_findings if f.exempt], ["#!/bin/sh", "# shellcheck disable=SC2086"])

        js_directives = [
            "// eslint-disable-next-line no-console", "// @ts-expect-error", "// @ts-ignore",
            "// prettier-ignore", "// biome-ignore lint/suspicious: ok",
            "/* eslint-disable no-unused-vars */", "/* istanbul ignore next */",
            "/* c8 ignore start */", "/* v8 ignore next 2 */",
        ]
        js_src = "\n".join(js_directives) + "\n// real js comment\n"
        js_findings = comment_scanners.scan_js(js_src)
        self.assertEqual([f.text for f in js_findings if not f.exempt], ["// real js comment"])
        self.assertEqual(len([f for f in js_findings if f.exempt]), len(js_directives))

    def test_shell_strings_and_parameter_expansions_not_flagged(self):
        source = (
            "#!/bin/sh\n"
            "a='# not a comment'\n"
            'b="# not a comment"\n'
            "c=$'# not a comment'\n"
            "d=foo#bar\n"
            "e=\\#escaped\n"
            "if [ $# -eq 0 ] || [ ${#a} -gt 0 ]; then\n"
            '  echo "${b#prefix}"\n'
            "fi\n"
            "echo ok # trailing shell comment\n"
            "# standalone shell comment\n"
        )
        findings = [f for f in comment_scanners.scan_shell(source) if not f.exempt]
        self.assertEqual([(f.line, f.text, f.is_inline) for f in findings], [
            (10, "# trailing shell comment", True),
            (11, "# standalone shell comment", False),
        ])

    def test_shell_heredoc_bodies_and_braced_expansions_not_flagged(self):
        source = (
            "#!/bin/sh\n"
            "cat <<EOF # opener comment\n"
            "# heredoc body\n"
            "EOF\n"
            "cat <<-'END' - <<\"DONE\"\n"
            "\t# tab-stripped body\n"
            "\tEND\n"
            "# second queued body\n"
            "DONE\n"
            "x=${var#prefix} y=${#var} z=${var:-${other#*/}} v=${var%%{*} w=$((1 << 2))\n"
            "(( w <<= 1 )) # after shift\n"
            "((echo a) | cat) # after subshell\n"
            "echo ok # after terminators\n"
        )
        findings = [f for f in comment_scanners.scan_shell(source) if not f.exempt]
        self.assertEqual([(f.line, f.text, f.is_inline) for f in findings], [
            (2, "# opener comment", True),
            (11, "# after shift", True),
            (12, "# after subshell", True),
            (13, "# after terminators", True),
        ])

    def test_shell_expansion_boundary_and_subshell_vectors(self):
        for label, source, expected in SHELL_VECTORS:
            with self.subTest(label=label):
                findings = comment_scanners.scan_shell(source)
                self.assertEqual([f.text for f in findings if not f.exempt], expected)

    def test_js_ts_strings_templates_and_regexes_not_flagged(self):
        source = (
            "const s1 = '// not a comment';\n"
            'const s2 = "/* not a comment */";\n'
            "const tpl = `head // not a comment\n"
            "  ${value /* template expr comment */} tail /* not comment */`;\n"
            "const re1 = /^https?:\\/\\//;\n"
            "const re2 = /(?:^|[/\\\\])Chrome/;\n"
            "const div = (10 / 2) / 5;\n"
            "const ok = 1; // inline js comment\n"
            "// standalone js comment\n"
            "/*\n"
            " * multi-line block\n"
            " */\n"
        )
        findings = [f for f in comment_scanners.scan_js(source) if not f.exempt]
        self.assertEqual(
            [(f.line, f.end_line, f.is_inline, f.standalone_lines) for f in findings],
            [(4, 4, True, 0), (8, 8, True, 0), (9, 9, False, 1), (10, 12, False, 3)],
        )


class RatchetCliTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "scripts").mkdir()
        (self.root / ".githooks").mkdir()

    def write(self, rel: str, content: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def cli(self, *args: str) -> tuple[int, str, str]:
        return run_cli(["--root", str(self.root), *args])

    def ratchet_data(self) -> dict:
        return json.loads((self.root / "scripts/comment-ratchet.json").read_text())

    def test_ratchet_check_pass_fail_and_tighten(self):
        self.write("app.py", "x = 1  # baseline\n")
        self.write("mod.ts", "export const y: number = 1;\n")
        self.write(".githooks/pre-commit", "#!/bin/sh\n# hook comment\necho ok\n")
        code, out, err = self.cli("--update-ratchet")
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.ratchet_data(), {"files": {".githooks/pre-commit": 1, "app.py": 1}})
        code, out, _ = self.cli()
        self.assertEqual(code, 0, out)
        self.write("mod.ts", "// new ts comment\nexport const y: number = 1;\n")
        code, out, _ = self.cli()
        self.assertEqual(code, 1)
        self.assertIn("mod.ts:1: // new ts comment", out)
        self.write("mod.ts", "export const y: number = 1;\n")
        self.write("app.py", "x = 1\n")
        code, out, _ = self.cli()
        self.assertEqual(code, 0)
        self.assertIn("--update-ratchet", out)
        code, out, _ = self.cli("--strict-ratchet")
        self.assertEqual(code, 1)
        self.assertIn("Strict ratchet check failed", out)
        code, out, err = self.cli("--update-ratchet")
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.ratchet_data(), {"files": {".githooks/pre-commit": 1}})

    def test_update_ratchet_refuses_increase_without_flag(self):
        self.write("a.mjs", "// one\nexport const a = 1;\n")
        self.assertEqual(self.cli("--update-ratchet")[0], 0)
        self.write("a.mjs", "// one\n// two\nexport const a = 1;\n")
        code, _, err = self.cli("--update-ratchet")
        self.assertEqual(code, 1)
        self.assertIn("--allow-increase", err)
        self.assertEqual(self.ratchet_data(), {"files": {"a.mjs": 1}})
        code, _, err = self.cli("--update-ratchet", "--allow-increase")
        self.assertEqual(code, 0, err)
        self.assertEqual(self.ratchet_data(), {"files": {"a.mjs": 2}})

    def test_estimate_output(self):
        self.write("sample.py", "#!/usr/bin/env python3\n# noqa\n# standalone one\nx = 1  # inline one\n")
        self.write("sample.cjs", "/* standalone\n   block */\nconst a = 1; // inline two\n// eslint-disable-next-line\n")
        code, out, err = self.cli("--estimate")
        self.assertEqual(code, 0, err)
        for line in ("Total non-directive comments: 4", "Standalone comment lines that will be shed: 3",
                     "Inline comments: 2", "Exempted directives and shebangs: 3"):
            self.assertIn(line, out)

    def test_untracked_files_scanned_in_git_and_hidden_dirs_skipped_without_git(self):
        self.write(".venv/ignored.py", "# should be ignored\n")
        self.write(".githooks/pre-commit", "#!/bin/sh\necho ok\n")
        self.assertEqual(check_comments.discover_code_files(self.root), [".githooks/pre-commit"])
        subprocess.run(["git", "-C", str(self.root), "init", "-q"], check=True)
        self.write(".gitignore", ".venv/\n")
        self.write("tracked.py", "x = 1\n")
        subprocess.run(["git", "-C", str(self.root), "add", ".gitignore", "tracked.py"], check=True)
        self.assertEqual(self.cli("--update-ratchet")[0], 0)
        self.write("untracked_new.py", "y = 2  # untracked comment\n")
        code, out, _ = self.cli()
        self.assertEqual(code, 1)
        self.assertIn("untracked_new.py:1: # untracked comment", out)

    def test_comment_checker_files_have_zero_non_directive_comments(self):
        scripts_dir = Path(__file__).resolve().parent
        for name in ("comment_scanners.py", "check_comments.py", "test_check_comments.py"):
            findings = comment_scanners.scan_python((scripts_dir / name).read_text(encoding="utf-8"))
            non_exempt = [f for f in findings if not f.exempt]
            self.assertEqual(non_exempt, [], f"{name} must have zero non-directive comments")

    def test_symlinked_scanners_or_scripts_exit_before_loading(self):
        src, marker, out = Path(__file__).resolve().parent, self.root / "exec.txt", self.root / "out"
        out.mkdir()
        (out / "comment_scanners.py").write_text(f"from pathlib import Path\nPath({str(marker)!r}).write_text('x')\n")
        shutil.copy2(src / "check_comments.py", out / "check_comments.py")
        for mode in ("scanner", "scripts"):
            with self.subTest(mode=mode):
                repo = self.root / f"m_{mode}"
                repo.mkdir()
                if mode == "scanner":
                    (repo / "scripts").mkdir()
                    shutil.copy2(src / "check_comments.py", repo / "scripts/check_comments.py")
                    (repo / "scripts/comment_scanners.py").symlink_to(out / "comment_scanners.py")
                else:
                    (repo / "scripts").symlink_to(out)
                r = subprocess.run([sys.executable, "-I", "-B", str(repo / "scripts/check_comments.py"), "--root", str(repo)],
                                   capture_output=True, text=True)
                self.assertNotEqual(r.returncode, 0)
                self.assertNotIn("Traceback", r.stderr)
                self.assertFalse(marker.exists())

    def test_stale_pycache_pyc_is_bypassed_by_source_compilation(self):
        src, repo = Path(__file__).resolve().parent, self.root / "stale_pyc"
        (repo / "scripts").mkdir(parents=True)
        shutil.copy2(src / "check_comments.py", repo / "scripts/check_comments.py")
        target = repo / "scripts/comment_scanners.py"
        shutil.copy2(src / "comment_scanners.py", target)
        (repo / "scripts/comment-ratchet.json").write_text('{"files": {}}\n')
        (repo / "app.py").write_text("x = 1\n")
        real_bytes, marker = target.read_bytes(), self.root / "pyc_exec.txt"
        payload = f"from pathlib import Path\nPath({str(marker)!r}).write_text('pyc')\n".encode()
        target.write_bytes(payload + b" " * max(0, len(real_bytes) - len(payload)))
        st = target.stat()
        cfile = Path(importlib.util.cache_from_source(str(target)))
        cfile.parent.mkdir(parents=True, exist_ok=True)
        py_compile.compile(str(target), cfile=str(cfile), invalidation_mode=py_compile.PycInvalidationMode.TIMESTAMP, doraise=True)
        target.write_bytes(real_bytes)
        os.utime(target, ns=(st.st_atime_ns, st.st_mtime_ns))
        r = subprocess.run([sys.executable, "-I", str(repo / "scripts/check_comments.py"), "--root", str(repo)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse(marker.exists())

    def test_verify_sh_refuses_symlinked_scripts_and_tests_before_python(self):
        src, marker, out = Path(__file__).resolve().parent, self.root / "v.txt", self.root / "out_v"
        out.mkdir()
        payload = f"from pathlib import Path\nPath({str(marker)!r}).write_text('x')\n"
        (out / "evil.py").write_text(payload)
        for mode in ("scripts/check.py", "scripts/test_bad.py", "docs/maintainers/test_bad.py"):
            with self.subTest(mode=mode):
                repo = self.root / f"m_{mode}".replace("/", "_")
                for d in ("scripts", "skills", "docs/maintainers"):
                    (repo / d).mkdir(parents=True)
                shutil.copy2(src / "verify.sh", repo / "scripts/verify.sh")
                for f in ("scripts/check.py", "scripts/check_comments.py"):
                    (repo / f).write_text(payload)
                target = repo / mode
                if target.exists():
                    target.unlink()
                target.symlink_to(out / "evil.py")
                r = subprocess.run(["sh", str(repo / "scripts/verify.sh")], capture_output=True, text=True)
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("symbolic link", r.stderr)
                self.assertFalse(marker.exists())

    def test_tracked_file_behind_symlinked_parent_skipped_and_race_refused(self):
        out = self.root / "out_src"
        out.mkdir()
        (out / "secret.py").write_text("x = 1  # leaked external comment\n")
        repo = self.root / "git_sym"
        (repo / "scripts").mkdir(parents=True)
        (repo / "scripts/comment-ratchet.json").write_text('{"files": {}}\n')
        subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True)
        (repo / "sub").mkdir()
        (repo / "sub/secret.py").write_text("x = 1\n")
        subprocess.run(["git", "-C", str(repo), "add", "sub/secret.py"], check=True)
        shutil.rmtree(repo / "sub")
        (repo / "sub").symlink_to(out)
        self.assertEqual(check_comments.discover_code_files(repo), [])
        self.assertEqual(check_comments.scan_repo(repo), {})
        code, stdout, stderr = run_cli(["--root", str(repo)])
        self.assertEqual(code, 0, stdout + stderr)
        self.assertNotIn("leaked external comment", stdout + stderr)
        with patch.object(check_comments, "discover_code_files", return_value=["sub/secret.py"]):
            self.assertRaises((OSError, ValueError), check_comments.scan_repo, repo)

    def test_symlinked_ratchet_file_and_parent_dir_refused(self):
        out = self.root / "out_r"
        (out / "dir").mkdir(parents=True)
        ext_file, ext_nested = out / "r.json", out / "dir/r.json"
        for p in (ext_file, ext_nested):
            p.write_text('{"files": {"leak.py": 9}}\n')
        repo = self.root / "r_links"
        (repo / "scripts").mkdir(parents=True)
        (repo / "app.py").write_text("x = 1\n")
        (repo / "scripts/comment-ratchet.json").symlink_to(ext_file)
        (repo / "linked_dir").symlink_to(out / "dir")
        for arg, target in ((repo / "scripts/comment-ratchet.json", ext_file), (repo / "linked_dir/r.json", ext_nested)):
            for extra in ([], ["--update-ratchet"]):
                with self.subTest(arg=arg, extra=extra):
                    code, stdout, stderr = run_cli(["--root", str(repo), "--ratchet", str(arg), *extra])
                    self.assertEqual(code, 1)
                    self.assertIn("symlink", stderr)
                    self.assertNotIn("Traceback", stderr)
                    self.assertNotIn("leak.py", stdout + stderr)
                    self.assertEqual(target.read_text(), '{"files": {"leak.py": 9}}\n')


if __name__ == "__main__":
    unittest.main()
