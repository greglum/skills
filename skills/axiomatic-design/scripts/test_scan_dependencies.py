"""Tests for cross-file dependency scanner scan_dependencies.py."""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS_DIR = Path(__file__).resolve().parent
SCANNER = SCRIPTS_DIR / "scan_dependencies.py"
ANALYZER = SCRIPTS_DIR / "analyze_matrix.py"


class ScanDependenciesTests(unittest.TestCase):
    """Verify TS, Rust (#[cfg(test)] stripped), Python scanning, and matrix skeleton safety."""

    def _run_scan(self, root: Path, *args: str) -> dict[str, object]:
        proc = subprocess.run(
            [sys.executable, "-B", "-I", str(SCANNER), str(root), *args],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return json.loads(proc.stdout)

    def _run_error(self, *args: str) -> str:
        proc = subprocess.run(
            [sys.executable, "-B", "-I", str(SCANNER), *args],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
        return str(json.loads(proc.stdout)["error"])

    def test_ts_multiline_query_reexport_new_url_and_layers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "src"
            (root / "ui").mkdir(parents=True)
            (root / "showcase").mkdir(parents=True)
            (root / "assets").mkdir(parents=True)
            (root / "ui/index.ts").write_text(
                "import { x } from '../showcase/Card?raw';\nexport { a } from '../assets/meta#hash';\nexport const u = x;\n",
                encoding="utf-8",
            )
            (root / "assets/meta.ts").write_text("export const a = 1;\n", encoding="utf-8")
            (root / "assets/ignored.ts").write_text("import '../ui';\n", encoding="utf-8")
            (root / "showcase/Card.tsx").write_text(
                "import {\n  u,\n} from '../ui';\nconst w = new URL('../assets/meta', import.meta.url);\nexport const x = w;\nexport async function load(k: string) { return import(k); }\n",
                encoding="utf-8",
            )
            layers_file = Path(tmp) / "layers.json"
            layers_file.write_text(
                json.dumps({
                    "exclude": ["assets/ignored.ts"],
                    "layers": [
                        {
                            "id": "DP1",
                            "fr_id": "FR1",
                            "name": "UI",
                            "fr": "Render UI",
                            "source": ["ui/index.ts:1"],
                            "files": ["ui/index.ts"],
                        },
                        {
                            "id": "DP2",
                            "fr_id": "FR2",
                            "name": "Assets",
                            "fr": "Load assets",
                            "prefixes": ["assets/"],
                            "exclude_files": ["assets/ignored.ts"],
                        },
                        {"id": "DP3", "fr_id": "FR3", "name": "Showcase", "fr": "Render showcase", "prefixes": ["showcase/"]},
                    ],
                }),
                encoding="utf-8",
            )
            matrix_out = Path(tmp) / "matrix.json"
            res = self._run_scan(root, "--lang", "ts", "--layers", str(layers_file), "--emit-matrix", str(matrix_out))
            self.assertEqual(res["file_sccs"], [["showcase/Card.tsx", "ui/index.ts"]])
            self.assertEqual(res["layer_sccs"], [["DP1", "DP3"]])
            self.assertTrue(any(e["above_diagonal"] and e["source_layer"] == "DP1" for e in res["layer_edges"]))
            self.assertEqual(len(res["uncertain_hints"]), 1)
            self.assertIn("dynamic", res["uncertain_hints"][0]["reason"])
            skel = json.loads(matrix_out.read_text(encoding="utf-8"))
            self.assertEqual(skel["frs"][0]["source"], ["ui/index.ts:1"])
            ana = subprocess.run([sys.executable, "-B", "-I", str(ANALYZER), str(matrix_out)], capture_output=True, text=True, check=False)
            self.assertEqual(ana.returncode, 1)
            self.assertEqual(json.loads(ana.stdout)["status"], "incomplete")

    def test_rust_lifetimes_strings_cfg_test_and_nested_use(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.rs").write_text("pub mod b {}\n", encoding="utf-8")
            (root / "b.rs").write_text("pub struct B;\n", encoding="utf-8")
            (root / "d.rs").write_text("pub struct E;\n", encoding="utf-8")
            (root / "config.rs").write_text(
                "\n".join([
                    "pub struct View<'a>(pub &'a str);",
                    "pub fn parse<'a>(s: &'a str) -> &'a str { s }",
                    'const LIT: &str = "use crate::b::B; { }";',
                    'const RAW: &str = r#"crate::b::B { }"#;',
                    "const CH: char = '\"';",
                    "/* outer /* crate::b::B */ // line",
                    "   crate::b::B */",
                    "use crate::{",
                    "    a::{b, c},",
                    "    d::E as Renamed,",
                    "};",
                    "#[cfg(test)] mod single_tests { use crate::b::B; }",
                    "#[cfg(test)]",
                    "mod tests {",
                    "    use crate::b::B;",
                    "}",
                ]) + "\n",
                encoding="utf-8",
            )
            res = self._run_scan(root, "--lang", "rust")
            targets = {edge["target_layer"] for edge in res["layer_edges"] if edge["source_layer"] == "config"}
            self.assertEqual(targets, {"a", "d"})
            self.assertEqual(res["layer_sccs"], [])

            (root / "b.rs").write_text("use crate::config::parse;\n", encoding="utf-8")
            (root / "config.rs").write_text("pub fn f() { let _ = crate::b::B; }\n", encoding="utf-8")
            res_cyc = self._run_scan(root, "--lang", "rust")
            self.assertEqual(res_cyc["layer_sccs"], [["b", "config"]])

    def test_python_and_security_input_bounds(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "pkg"
            (root / "core").mkdir(parents=True)
            (root / "app").mkdir(parents=True)
            (root / "core/__init__.py").write_text("", encoding="utf-8")
            (root / "core/base.py").write_text("from ..app import view\n", encoding="utf-8")
            (root / "app/__init__.py").write_text("", encoding="utf-8")
            (root / "app/view.py").write_text("import importlib\nfrom ..core import base\ndef f(m): return importlib.import_module(m)\n", encoding="utf-8")
            res = self._run_scan(root, "--lang", "python")
            self.assertEqual(res["layer_sccs"], [["app", "core"]])
            self.assertEqual(len(res["uncertain_hints"]), 1)

            bad_layers = Path(tmp) / "bad_layers.json"
            bad_layers.write_text(json.dumps({"layers": [{"id": "DP1", "patterns": ["a.py"]}]}), encoding="utf-8")
            err = self._run_error(str(root), "--layers", str(bad_layers))
            self.assertIn("patterns", err)
            self.assertIn("prefixes", err)

            bad_dup = Path(tmp) / "dup_layers.json"
            bad_dup.write_text('{"layers": [], "layers": []}', encoding="utf-8")
            self.assertIn("duplicate", self._run_error(str(root), "--layers", str(bad_dup)))

            bad_exc = Path(tmp) / "bad_exc.json"
            bad_exc.write_text(json.dumps({"layers": [{"id": "DP1", "exclude_prefixes": ["x/"]}], "exclude": [1]}), encoding="utf-8")
            self.assertIn("exclude", self._run_error(str(root), "--layers", str(bad_exc)))

            (root / "app/huge.py").write_text("x = 1\n" * (900 * 1024), encoding="utf-8")
            self.assertIn("exceeds", self._run_error(str(root)))
            (root / "app/huge.py").unlink()

            (root / "app/bad_utf8.py").write_bytes(b"\xff\xfe\x00")
            self.assertIn("UTF-8", self._run_error(str(root)))
            (root / "app/bad_utf8.py").unlink()

            if hasattr(os, "mkfifo"):
                fifo = Path(tmp) / "out.pipe"
                os.mkfifo(fifo)
                fifo_err = self._run_error(str(root), "--emit-matrix", str(fifo))
                self.assertTrue("regular file" in fifo_err or "cannot write" in fifo_err, fifo_err)

            if hasattr(os, "symlink"):
                target = Path(tmp) / "real.json"
                link = Path(tmp) / "link.json"
                target.write_text("{}", encoding="utf-8")
                os.symlink(target, link)
                self.assertTrue(self._run_error(str(root), "--emit-matrix", str(link)))


if __name__ == "__main__":
    unittest.main()
