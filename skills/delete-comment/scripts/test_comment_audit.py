"""Unit tests for scanners.py and comment_audit.py."""

from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comment_audit
import scanners


class ScannerTests(unittest.TestCase):
    def test_python_exempts_docstrings_shebang_directives_and_strings(self) -> None:
        source = (
            "#!/usr/bin/env python3\n"
            '"""Module docstring.\n\n# Not a comment.\n"""\n'
            "import os  # noqa: F401\n"
            'URL = "https://example.com/#frag"\n'
            "def add(a: int, b: int) -> int:\n"
            '    """Add two ints."""\n'
            "    # standalone note\n"
            "    return a + b  # inline note\n"
        )
        hits = scanners.scan_python("app.py", source)
        active = [h for h in hits if not h.exempted]
        exempted = [h for h in hits if h.exempted]
        self.assertEqual(len(exempted), 2)
        self.assertEqual(len(active), 2)
        self.assertFalse(active[0].inline)
        self.assertEqual(active[0].standalone_lines, 1)
        self.assertEqual(active[0].text, "# standalone note")
        self.assertTrue(active[1].inline)
        self.assertEqual(active[1].standalone_lines, 0)
        self.assertEqual(active[1].text, "# inline note")

    def test_js_ts_handles_strings_templates_regex_blocks_and_directives(self) -> None:
        source = (
            "// eslint-disable-next-line no-console\n"
            "/* c8 ignore next */\n"
            "// @ts-expect-error legacy\n"
            'const s = "// not a comment /* nope */";\n'
            "const re = /https?:\\/\\//g; // inline regex note\n"
            "const tpl = `hello ${x /* inside interp */} world // literal`;\n"
            "/*\n"
            " * multi-line block\n"
            " */\n"
            "const y = 1;\n"
        )
        hits = scanners.scan_c_like("app.ts", source, "js")
        active = [h for h in hits if not h.exempted]
        exempted = [h for h in hits if h.exempted]
        self.assertEqual(len(exempted), 3)
        self.assertEqual(len(active), 3)
        self.assertEqual(active[0].text, "// inline regex note")
        self.assertTrue(active[0].inline)
        self.assertEqual(active[1].text, "/* inside interp */")
        self.assertTrue(active[1].inline)
        self.assertEqual(active[2].kind, "block")
        self.assertFalse(active[2].inline)
        self.assertEqual(active[2].standalone_lines, 3)

    def test_js_postfix_inc_jsx_and_node_shebang(self) -> None:
        postfix = "let y = x++ / 2; // after postfix\nlet z = y-- / 3; /* block */\n"
        hits = [h for h in scanners.scan_c_like("calc.js", postfix, "js") if not h.exempted]
        self.assertEqual([h.text for h in hits], ["// after postfix", "/* block */"])

        jsx_apos = "const el = <div>It's fine</div> // jsx comment\n"
        hits = [h for h in scanners.scan_c_like("view.tsx", jsx_apos, "js") if not h.exempted]
        self.assertEqual([h.text for h in hits], ["// jsx comment"])

        jsx_frag = "const frag = <><span>a</span> /* c */ <span>b</span></>\n"
        hits = [h for h in scanners.scan_c_like("frag.jsx", jsx_frag, "js") if not h.exempted]
        self.assertEqual([h.text for h in hits], ["/* c */"])

        self.assertEqual(scanners.detect_language(Path("cli"), "#!/usr/bin/env node"), "js")

    def test_shell_exempts_quotes_and_parameter_expansions(self) -> None:
        source = (
            "#!/bin/sh\n"
            "# shellcheck disable=SC2086\n"
            "echo '# not a comment'\n"
            'echo "still # not a comment"\n'
            "count=${#items[@]}\n"
            "prefix=foo#bar\n"
            "# real shell comment\n"
            "echo ok # trailing\n"
        )
        hits = scanners.scan_shell("run.sh", source)
        active = [h for h in hits if not h.exempted]
        exempted = [h for h in hits if h.exempted]
        self.assertEqual(len(exempted), 2)
        self.assertEqual([h.text for h in active], ["# real shell comment", "# trailing"])
        self.assertEqual([h.inline for h in active], [False, True])

    def test_go_rust_and_cpp_digit_separators(self) -> None:
        go_src = (
            "//go:build linux\n"
            "package main\n"
            "const raw = `// not a comment\n/* also literal */`\n"
            "// real go comment\n"
        )
        go_hits = [h for h in scanners.scan_c_like("main.go", go_src, "go") if not h.exempted]
        self.assertEqual([h.text for h in go_hits], ["// real go comment"])

        rust_src = (
            "fn borrow<'a>(s: &'a str) -> &'a str {\n"
            "    let slash = '/';\n"
            '    let raw = r#"// not a comment"#;\n'
            "    /* outer /* nested */ end */\n"
            "    // real rust comment\n"
            "    s\n"
            "}\n"
        )
        rust_hits = [h for h in scanners.scan_c_like("lib.rs", rust_src, "rust") if not h.exempted]
        self.assertEqual(len(rust_hits), 2)
        self.assertEqual(rust_hits[0].text, "/* outer /* nested */ end */")
        self.assertEqual(rust_hits[1].text, "// real rust comment")

        cpp_src = "int n = 1'000'000; // cpp digit sep\nint h = 0xFF'FF; // hex sep\n"
        cpp_hits = [h for h in scanners.scan_c_like("main.cpp", cpp_src, "c") if not h.exempted]
        self.assertEqual([h.text for h in cpp_hits], ["// cpp digit sep", "// hex sep"])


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
