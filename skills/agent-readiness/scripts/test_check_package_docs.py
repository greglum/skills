#!/usr/bin/env python3
"""Tests for check_package_docs.py."""

import importlib.util
import json
import sys
import tempfile
import unittest
from io import StringIO
from pathlib import Path
from unittest.mock import patch

SCRIPT_PATH = Path(__file__).resolve().parent / "check_package_docs.py"
SPEC = importlib.util.spec_from_file_location("check_package_docs", SCRIPT_PATH)
assert SPEC is not None and SPEC.loader is not None
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


class CheckPackageDocsTests(unittest.TestCase):
    """Behavior tests for package-shipped doc discovery and instruction routing."""

    def test_unrouted_then_routed_root_package(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            doc = root / "node_modules" / "@acme" / "ui" / "docs" / "llms.txt"
            doc.parent.mkdir(parents=True)
            doc.write_text("API docs", encoding="utf-8")

            stdout = StringIO()
            with patch.object(sys, "stdout", stdout):
                code = MOD.main([str(root), "--json"])
            self.assertEqual(code, 1)
            report = json.loads(stdout.getvalue())
            self.assertEqual(len(report["unrouted"]), 1)
            self.assertEqual(report["unrouted"][0]["package"], "@acme/ui")

            agents_md = root / "AGENTS.md"
            agents_md.write_text("Read `@acme/ui/docs/llms.txt` before changing UI.\n", encoding="utf-8")

            stdout2 = StringIO()
            with patch.object(sys, "stdout", stdout2):
                code2 = MOD.main([str(root), "--json"])
            self.assertEqual(code2, 0)
            report2 = json.loads(stdout2.getvalue())
            self.assertEqual(report2["unrouted"], [])

    def test_nested_workspace_node_modules_and_skill_routing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            skill = root / "app" / "client" / "node_modules" / "@ui-sdk" / "core" / "skills" / "ui-sdk" / "SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_text("---\nname: ui-sdk\n---\n", encoding="utf-8")

            out1 = StringIO()
            with patch.object(sys, "stdout", out1):
                code1 = MOD.main([str(root)])
            self.assertEqual(code1, 1)
            self.assertIn("UNROUTED: app/client/node_modules/@ui-sdk/core/skills/ui-sdk/SKILL.md", out1.getvalue())

            nested_agents = root / "app" / "client" / "AGENTS.md"
            nested_agents.write_text(
                "Inspect `./node_modules/@ui-sdk/core/skills/` when editing widgets.\n",
                encoding="utf-8",
            )
            out2 = StringIO()
            with patch.object(sys, "stdout", out2):
                code2 = MOD.main([str(root)])
            self.assertEqual(code2, 0)
            self.assertIn("0 unrouted.", out2.getvalue())

    def test_substring_collisions_and_cross_workspace_leakage_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            unscoped = root / "node_modules" / "ui" / "llms.txt"
            unscoped.parent.mkdir(parents=True)
            unscoped.write_text("UI docs", encoding="utf-8")

            admin_skill = root / "app" / "admin" / "node_modules" / "@ui-sdk" / "core" / "skills" / "ui-sdk" / "SKILL.md"
            admin_skill.parent.mkdir(parents=True)
            admin_skill.write_text("---\nname: ui-sdk\n---\n", encoding="utf-8")

            root_agents = root / "AGENTS.md"
            root_agents.write_text(
                "Ignore my-ui/llms.txt, @acme/ui/llms.txt, https://example.com/ui/llms.txt, and @ui-sdk/core/skills-archive.\n",
                encoding="utf-8",
            )
            web_agents = root / "app" / "web" / "AGENTS.md"
            web_agents.parent.mkdir(parents=True)
            web_agents.write_text("See `@ui-sdk/core/skills/` for web.\n", encoding="utf-8")

            out = StringIO()
            with patch.object(sys, "stdout", out):
                code = MOD.main([str(root), "--json"])
            self.assertEqual(code, 1)
            report = json.loads(out.getvalue())
            unrouted_pkgs = {item["package"] for item in report["unrouted"]}
            self.assertEqual(unrouted_pkgs, {"ui", "@ui-sdk/core"})

    def test_max_depth_and_symlink_safety(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as outside:
            root = Path(tmp).resolve()
            deep = root / "packages" / "apps" / "web" / "node_modules" / "deep-pkg" / "llms.txt"
            deep.parent.mkdir(parents=True)
            deep.write_text("Deep docs", encoding="utf-8")

            outside_pkg = Path(outside).resolve() / "evil-pkg"
            (outside_pkg / "docs").mkdir(parents=True)
            (outside_pkg / "docs" / "llms.txt").write_text("outside", encoding="utf-8")
            nm = root / "node_modules"
            nm.mkdir()
            (nm / "evil-pkg").symlink_to(outside_pkg, target_is_directory=True)
            (nm / "loop-a").symlink_to(nm / "loop-b", target_is_directory=True)
            (nm / "loop-b").symlink_to(nm / "loop-a", target_is_directory=True)

            out_default = StringIO()
            with patch.object(sys, "stdout", out_default):
                code_default = MOD.main([str(root), "--json"])
            self.assertEqual(code_default, 0)
            self.assertEqual(json.loads(out_default.getvalue())["discovered"], [])

            out_deep = StringIO()
            with patch.object(sys, "stdout", out_deep):
                code_deep = MOD.main([str(root), "--max-depth", "3", "--json"])
            self.assertEqual(code_deep, 1)
            self.assertEqual(json.loads(out_deep.getvalue())["unrouted"][0]["package"], "deep-pkg")

    def test_missing_repo_root_returns_exit_two(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "does-not-exist"
            stderr = StringIO()
            with patch.object(sys, "stderr", stderr):
                code = MOD.main([str(missing)])
            self.assertEqual(code, 2)

    def test_unreadable_node_modules_returns_exit_two(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            nm = root / "node_modules"
            nm.mkdir()
            orig_iterdir = Path.iterdir

            def fake_iterdir(self_path: Path):
                if self_path.resolve() == nm:
                    raise PermissionError("permission denied")
                return orig_iterdir(self_path)

            stderr = StringIO()
            with patch.object(Path, "iterdir", fake_iterdir), patch.object(sys, "stderr", stderr):
                code = MOD.main([str(root)])
            self.assertEqual(code, 2)
            self.assertIn("failed to read", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
