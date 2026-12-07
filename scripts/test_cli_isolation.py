import ast
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
MAIN_GUARD = ast.dump(ast.parse('__name__ == "__main__"', mode="eval").body)


class CliIsolationTests(unittest.TestCase):
    def test_skill_cli_help_in_isolated_python(self):
        scripts = []
        globs = ("scripts/*.py", "docs/maintainers/*.py", "skills/*/scripts/**/*.py")
        for pattern in globs:
            for script in sorted(ROOT.glob(pattern)):
                if script.name.startswith("test_") or script.name.endswith("_test.py"):
                    continue
                tree = ast.parse(script.read_bytes(), filename=str(script))
                if any(isinstance(node, ast.If) and ast.dump(node.test) == MAIN_GUARD for node in tree.body):
                    scripts.append(script)

        self.assertTrue(scripts, "No skill CLI scripts discovered")
        with tempfile.TemporaryDirectory() as cwd:
            for script in scripts:
                with self.subTest(script=script.relative_to(ROOT)):
                    result = subprocess.run(
                        [sys.executable, "-B", "-I", str(script), "--help"],
                        cwd=cwd, capture_output=True, text=True, timeout=15,
                    )
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(list(Path(cwd).iterdir()), [], "CLI --help must not write files into cwd")
