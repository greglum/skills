"""Planted-defect tests for scripts/check_catalog_rules.py."""

from __future__ import annotations

import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS_DIR))

import check  # noqa: E402
import check_catalog_rules as rules  # noqa: E402


class CheckCatalogRulesTests(unittest.TestCase):
    """Prove every newly encoded catalog rule catches its planted defect and passes valid form."""

    def test_bundle_file_limit_catches_201_files_and_passes_200(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp) / "demo"
            skill.mkdir()
            for i in range(200):
                (skill / f"f{i}.txt").write_text("x", encoding="utf-8")
            self.assertEqual(rules.check_bundle_file_limit(skill), [])
            (skill / "f200.txt").write_text("x", encoding="utf-8")
            errs = rules.check_bundle_file_limit(skill)
            self.assertEqual(len(errs), 1)
            self.assertIn("201 files", errs[0])

    def test_skill_script_tests_catches_untested_script_and_passes_with_test(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp) / "demo"
            sd = skill / "scripts"
            (sd / "cli").mkdir(parents=True)
            (sd / "cli/tool.py").write_text("print('hi')\n", encoding="utf-8")
            (sd / "testament.py").write_text("print('not a test')\n", encoding="utf-8")
            errs = rules.check_skill_script_tests(skill)
            self.assertEqual(len(errs), 1)
            self.assertIn("cli/tool.py", errs[0])

            (sd / "cli/test_nested.py").write_text("import unittest\n", encoding="utf-8")
            self.assertEqual(len(rules.check_skill_script_tests(skill)), 1)

            (sd / "test_tool.py").write_text("import unittest\n", encoding="utf-8")
            self.assertEqual(rules.check_skill_script_tests(skill), [])

    def test_when_to_use_rejected_in_check_skill(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp) / "demo"
            skill.mkdir()
            (skill / "SKILL.md").write_text(
                "---\nname: demo\ndescription: Short valid demo skill.\nwhen_to_use: Always.\n---\n# Demo\n",
                encoding="utf-8",
            )
            errs = check.check_skill(skill)
            self.assertTrue(any("when_to_use" in e for e in errs), errs)

    def test_catalog_modes_catches_runs_column_drift(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            (root / "docs/catalog.md").write_text(
                "| Skill | What it does | Runs |\n"
                "| --- | --- | --- |\n"
                "| [`alpha`](../skills/alpha/SKILL.md) | Alpha skill. | Automatic |\n"
                "| [`beta`](../skills/beta/SKILL.md) | Beta skill. | By name |\n",
                encoding="utf-8",
            )
            errs = rules.check_catalog_modes(root, explicit_skills={"alpha", "beta"}, codex_only={"beta"})
            self.assertEqual(len(errs), 2)
            self.assertIn("expected 'By name'", errs[0])
            self.assertIn("expected 'By name, Codex only'", errs[1])

            (root / "docs/catalog.md").write_text(
                "| Skill | What it does | Runs |\n"
                "| --- | --- | --- |\n"
                "| [`alpha`](../skills/alpha/SKILL.md) | Alpha \\| pipe. | By name |\n"
                "| [`beta`](../skills/beta/SKILL.md) | Beta skill. | By name, Codex only |\n",
                encoding="utf-8",
            )
            self.assertEqual(rules.check_catalog_modes(root, explicit_skills={"alpha", "beta"}, codex_only={"beta"}), [])

            (root / "docs/catalog.md").write_text(
                "| Skill | What it does |\n"
                "| --- | --- |\n"
                "| [`alpha`](../skills/alpha/SKILL.md) | Alpha. |\n",
                encoding="utf-8",
            )
            missing_runs = rules.check_catalog_modes(root, explicit_skills={"alpha"}, codex_only=set())
            self.assertEqual(len(missing_runs), 1)
            self.assertIn("Runs", missing_runs[0])

    def test_workflows_placement_enforces_explicit_vs_automatic_tables(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            (root / "docs/workflows.md").write_text(
                "| Outcome | Start here | Continue when needed | Completion evidence |\n"
                "| --- | --- | --- | --- |\n"
                "| Do explicit thing | [exp](../skills/exp/SKILL.md) | none | done |\n\n"
                "| Explicit request | Skill |\n"
                "| --- | --- |\n"
                "| Do auto thing | [auto](../skills/auto/SKILL.md) |\n",
                encoding="utf-8",
            )
            errs = rules.check_workflows_placement(root, {"auto", "exp"}, {"exp"})
            self.assertEqual(len(errs), 3, errs)
            self.assertTrue(any("not 'Outcome | Start here'" in e for e in errs))
            self.assertTrue(any("missing from the 'Explicit request' table" in e for e in errs))
            self.assertTrue(any("automatic skill 'auto'" in e for e in errs))

            (root / "docs/workflows.md").write_text(
                "| Outcome | Start here | Continue when needed | Completion evidence |\n"
                "| --- | --- | --- | --- |\n"
                "| Do explicit thing | [exp](../skills/exp/SKILL.md#steps) | none | done |\n\n"
                "````markdown\n"
                "```\n"
                "| Explicit request | Skill |\n"
                "| --- | --- |\n"
                "| Nested fenced | [exp](../skills/exp/SKILL.md) |\n"
                "````\n\n"
                "<!--\n"
                "| Explicit request | Skill |\n"
                "| --- | --- |\n"
                "| Commented | [exp](../skills/exp/SKILL.md) |\n"
                "-->\n\n"
                "| Explicit request | Skill |\n"
                "| --- |\n"
                "| Wrong delimiter cols | [exp](../skills/exp/SKILL.md) |\n",
                encoding="utf-8",
            )
            fenced_errs = rules.check_workflows_placement(
                root,
                {"auto", "exp"},
                {"exp"},
                check._h["skill_frontmatter"].markdown_transition,
            )
            self.assertTrue(any("not 'Outcome | Start here'" in e for e in fenced_errs), fenced_errs)
            self.assertTrue(any("missing visible 'Explicit request | Skill'" in e for e in fenced_errs), fenced_errs)

            (root / "docs/workflows.md").write_text(
                "| Outcome | Start here | Continue when needed | Completion evidence |\n"
                "| --- | --- | --- | --- |\n"
                "| Do auto thing | [auto](../skills/auto/SKILL.md) | [exp](../skills/exp/SKILL.md) | done |\n\n"
                "| Explicit request | Skill |\n"
                "| --- | --- |\n"
                "| Do explicit thing | [exp](../skills/exp/SKILL.md) |\n",
                encoding="utf-8",
            )
            self.assertEqual(rules.check_workflows_placement(root, {"auto", "exp"}, {"exp"}), [])

    def test_claude_marketplace_catches_missing_fifo_dup_keys_extra_plugin_and_array_packs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            missing = rules.check_claude_marketplace(root, {"alpha"}, set())
            self.assertEqual(len(missing), 1)
            self.assertIn("missing Claude Code marketplace manifest", missing[0])

            (root / ".claude-plugin").mkdir()
            fifo_path = root / ".claude-plugin/marketplace.json"
            os.mkfifo(fifo_path)
            fifo_errs = rules.check_claude_marketplace(root, {"alpha"}, set())
            self.assertEqual(len(fifo_errs), 1)
            self.assertIn("regular file", fifo_errs[0])
            fifo_path.unlink()

            (root / "packs.json").write_text('{"packs": {"core": ["alpha", "codex-tool"]}}\n', encoding="utf-8")
            (root / ".claude-plugin/marketplace.json").write_text(
                '{"name": "demo", "name": "dup", "owner": {"name": "Owner"}, "plugins": []}\n',
                encoding="utf-8",
            )
            dup_errs = rules.check_claude_marketplace(root, {"alpha", "codex-tool"}, {"codex-tool"})
            self.assertTrue(any("duplicate" in e.lower() for e in dup_errs), dup_errs)

            (root / ".claude-plugin/marketplace.json").write_text(
                '{"name": "demo", "owner": {"name": "Owner"}, "plugins": ['
                '{"name": "core", "description": "Core.", "source": "./", "strict": false, '
                '"skills": ["./skills/alpha", "./skills/codex-tool"]}, '
                '{"name": "rogue", "description": "Extra.", "source": "./", "strict": false, '
                '"skills": ["./skills/alpha"]}]}\n',
                encoding="utf-8",
            )
            errs = rules.check_claude_marketplace(root, {"alpha", "codex-tool"}, {"codex-tool"})
            self.assertTrue(any("Codex-only skill 'codex-tool'" in e for e in errs), errs)
            self.assertTrue(any("unexpected plugin 'rogue'" in e for e in errs), errs)

            (root / ".claude-plugin/marketplace.json").write_text(
                '{"name": "demo", "owner": {"name": "Owner"}, "plugins": ['
                '{"name": "core", "description": "Core.", "source": "./", "strict": false, '
                '"skills": ["./skills/alpha"]}]}\n',
                encoding="utf-8",
            )
            self.assertEqual(
                rules.check_claude_marketplace(root, {"alpha", "codex-tool"}, {"codex-tool"}),
                [],
            )

            (root / "packs.json").write_text("[]\n", encoding="utf-8")
            self.assertEqual(
                rules.check_claude_marketplace(root, {"alpha", "codex-tool"}, {"codex-tool"}),
                [],
            )

    def test_reader_doc_prose_catches_em_dash_outside_code_fences(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            md = Path(tmp) / "guide.md"
            md.write_text(
                "```text\ninside \u2014 fence\n```\n"
                "Outside \u2014 prose.\n"
                "> <!--\n"
                "- Visible --> \u2014 after container comment.\n",
                encoding="utf-8",
            )
            errs = rules.check_reader_doc_prose(
                [md],
                check._h["bundle_hygiene"].markdown_lines,
                check._h["skill_frontmatter"].markdown_transition,
            )
            self.assertEqual(len(errs), 2, errs)
            self.assertIn(":4:", errs[0])
            self.assertIn(":6:", errs[1])

    def test_symlink_skill_md_and_non_string_codex_only_fail_safely(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            secret = root / "outside.md"
            secret.write_text(
                "---\nname: demo\ndescription: Leak.\ndisable-model-invocation: true\n---\n",
                encoding="utf-8",
            )
            skill = root / "skills/demo"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").symlink_to(secret)
            explicit: set[str] = set()
            errs = check.check_skill(skill, explicit)
            self.assertTrue(errs)
            self.assertEqual(explicit, set())

            ok_skill = root / "skills/badutf"
            ok_skill.mkdir(parents=True)
            (ok_skill / "SKILL.md").write_text("---\nname: badutf\ndescription: Valid skill.\n---\n# Badutf\n", encoding="utf-8")
            (ok_skill / "notes.md").write_bytes(b"\xff\xfe\n")
            self.assertIsInstance(check.check_skill(ok_skill), list)

            (root / "docs").mkdir()
            (root / "docs/catalog.md").write_text(
                "| Skill | Runs |\n| --- | --- |\n| [`demo`](../skills/demo/SKILL.md) | Automatic |\n",
                encoding="utf-8",
            )
            (root / "docs/workflows.md").write_text("[demo](../skills/demo/SKILL.md)\n", encoding="utf-8")
            (root / "packs.json").write_text('{"packs": {"core": ["demo"]}}\n', encoding="utf-8")
            (root / "harnesses.json").write_text('{"codex_only": [{}]}\n', encoding="utf-8")
            old_repo = check.REPO
            try:
                check.REPO = root
                with redirect_stdout(io.StringIO()):
                    self.assertEqual(check.main(), 1)
            finally:
                check.REPO = old_repo


if __name__ == "__main__":
    unittest.main()
