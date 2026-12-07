"""Regression checks for skill frontmatter, invocation controls, catalog tables, packs, and workflows."""

import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from check import (check_catalog, check_packs, check_private_names, check_skill, check_workflows,
                   main as check_main, only_leftovers, text_files)


class BundleChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.skill = self.root / "example"
        self.skill.mkdir()

    def write_skill(self, description="Example", extra="", body="Body\n"):
        (self.skill / "SKILL.md").write_text(
            f"---\nname: example\ndescription: {description}\n{extra}---\n\n{body}"
        )

    def test_standard_folded_description_at_limit(self):
        self.write_skill(
            description=">-\n  " + "a" * 1024,
        )
        self.assertFalse(any("limit is 1024" in error for error in check_skill(self.skill)))
        self.write_skill(description=">-\n  " + "a" * 1025)
        self.assertTrue(any("limit is 1024" in error for error in check_skill(self.skill)))
        self.write_skill(extra="compatibility: " + "a" * 500 + "\n")
        self.assertEqual(check_skill(self.skill), [])
        self.write_skill(extra="compatibility: " + "a" * 501 + "\n")
        self.assertTrue(any("500-character limit" in error for error in check_skill(self.skill)))

    def test_skill_md_enforces_compaction_character_limit(self):
        prefix = "---\nname: example\ndescription: Example\n---\n\n"
        self.write_skill(body="a" * (20000 - len(prefix)))
        self.assertEqual(check_skill(self.skill), [])
        self.write_skill(body="a" * (20001 - len(prefix)))
        self.assertTrue(any("limit is 20000" in error for error in check_skill(self.skill)))

    def test_description_budget_depends_on_invocation(self):
        self.write_skill(description="a" * 360)
        self.assertEqual(check_skill(self.skill), [])
        self.write_skill(description="a" * 361)
        self.assertTrue(any("budget is 360" in error for error in check_skill(self.skill)))
        (self.skill / "agents").mkdir()
        (self.skill / "agents/openai.yaml").write_text("policy:\n  allow_implicit_invocation: false\n")
        self.write_skill(description="a" * 600, extra="disable-model-invocation: true\n")
        self.assertEqual(check_skill(self.skill), [])
        self.write_skill(description="a" * 601, extra="disable-model-invocation: true\n")
        self.assertTrue(any("budget is 600" in error for error in check_skill(self.skill)))

    def test_invocation_booleans_must_be_bare(self):
        for value in ("yes", "True", '"true"', "1"):
            with self.subTest(value=value):
                self.write_skill(extra=f"disable-model-invocation: {value}\n")
                self.assertTrue(any("must be a bare true or false" in error
                                    for error in check_skill(self.skill)))
        self.write_skill(extra="disable-model-invocation: false\n")
        self.assertEqual(check_skill(self.skill), [])

    def test_metadata_preserves_user_settings_and_rejects_unknown_fields(self):
        for field in ("model: alternate-model", "effort: low", "descripton: Typo"):
            with self.subTest(field=field):
                self.write_skill(extra=field + "\n")
                errors = check_skill(self.skill)
                self.assertEqual(len(errors), 1)
                self.assertIn(field.split(":")[0], errors[0])
        self.write_skill(extra="compatibility: Needs local read access.\nargument-hint: '[path]'\n")
        self.assertEqual(check_skill(self.skill), [])

    def test_em_dash_rejected_outside_fenced_code(self):
        self.write_skill(body="```\na \u2014 b\n```\n~~~\nc \u2014 d\n~~~\n")
        self.assertEqual(check_skill(self.skill), [])
        self.write_skill(body="Prose \u2014 here\n")
        self.assertTrue(any("em dash" in error for error in check_skill(self.skill)))
        self.write_skill(body="```\n~~~\n```\nProse \u2014 here\n")
        self.assertTrue(any("em dash" in error for error in check_skill(self.skill)))

    def test_explicit_only_metadata_matches_both_harnesses(self):
        self.write_skill(extra="disable-model-invocation: true\n")
        policy = self.skill / "agents/openai.yaml"
        policy.parent.mkdir()
        for value in (None, "true", "false"):
            with self.subTest(policy=value):
                if value is not None:
                    policy.write_text(f"policy:\n  allow_implicit_invocation: {value}\n")
                errors = check_skill(self.skill)
                self.assertEqual(bool(errors), value != "false")
        for extra in ("", "disable-model-invocation: false\n"):
            with self.subTest(claude_metadata=extra):
                self.write_skill(extra=extra)
                self.assertTrue(any("disable-model-invocation: true" in error
                                    for error in check_skill(self.skill)))

    def test_catalog_table_and_skills_folder_agree(self):
        (self.root / "docs").mkdir()
        head = "| Skill | Runs |\n| --- | --- |\n"
        row = "| [`{0}`](../skills/{0}/SKILL.md) | Automatic |\n"
        cases = {
            "good, indented and unbackticked rows": (head + row.format("kept") + "  | [real](../skills/real/SKILL.md) | x |\n", set()),
            "plain name": (head + row.format("kept") + "| ghost | x |\n", {"does not link"}),
            "backticked name with no link": (head + row.format("kept") + "| `ghost` | x |\n", {"does not link"}),
            "name and folder disagree": (head + "| [`kept`](../skills/real/SKILL.md) | x |\n", {"links to the 'real' folder", "no row for skill"}),
            "duplicate": (head + row.format("kept") * 2 + row.format("real"), {"more than one row"}),
            "blank first cell": (head + row.format("kept") + row.format("real") + "|  | x |\n", {"does not link"}),
            "commented and over-indented rows": (
                head + row.format("kept") + row.format("real") + "<!-- | ghost | -->\n    | ghost |\n", set(),
            ),
            "unknown": (head + row.format("kept") + row.format("real") + row.format("ghost"), {"not a catalog skill"}),
            "only row is fenced": ("```\n" + head + row.format("real") + "```\n" + head + row.format("kept"), {"no row for skill 'real'"}),
            "other tables and fences ignored": (
                head + row.format("kept") + row.format("real") + "\nText\n\n| Tool | Use |\n| --- | --- |\n| `ffmpeg` | x |\n```\n| `ghost` |\n```\n",
                set(),
            ),
        }
        for label, (text, expected) in cases.items():
            with self.subTest(label):
                (self.root / "docs/catalog.md").write_text(text)
                errors = check_catalog(self.root, {"kept", "real"})
                self.assertEqual(not errors, not expected, errors)
                for words in expected:
                    self.assertTrue(any(words in error for error in errors), errors)
        (self.root / "docs/catalog.md").write_text("No table\n")
        self.assertIn("no skill table", check_catalog(self.root, {"kept"})[0])

    def test_packs_name_catalog_skills_and_cover_them(self):
        good = {"packs": {"core": ["kept", "real"]}, "companions": {"kept": ["real"]}}
        cases = {
            "valid": (good, set()),
            "unknown key": ({**good, "profiles": {}}, {"unknown key 'profiles'"}),
            "wrong shape": ({"packs": {"core": "kept"}}, {"'packs' must map"}),
            "empty companions": ({**good, "companions": {"kept": []}}, {"'companions' must map"}),
            "bad pack name": ({"packs": {"Core": ["kept", "real"]}}, {"lowercase hyphen-case"}),
            "duplicate": ({"packs": {"core": ["kept", "kept", "real"]}}, {"more than once"}),
            "unknown skill": ({"packs": {"core": ["kept", "real", "ghost"]}}, {"'ghost', which is not"}),
            "uncovered skill": ({"packs": {"core": ["kept"]}}, {"'real' is in no pack"}),
            "no packs": ({"packs": {}}, {"'kept' is in no pack"}),
            "unknown companion": ({**good, "companions": {"ghost": ["real"]}}, {"companions name 'ghost'"}),
            "companion outside pack": ({"packs": {"a": ["kept"], "b": ["real"]}, "companions": {"kept": ["real"]}},
                                       {"not its companion 'real'"}),
        }
        for label, (data, expected) in cases.items():
            with self.subTest(label):
                (self.root / "packs.json").write_text(json.dumps(data))
                errors = check_packs(self.root, {"kept", "real"})
                self.assertEqual(not errors, not expected, errors)
                for words in expected:
                    self.assertTrue(any(words in error for error in errors), errors)
        (self.root / "packs.json").write_text("{")
        self.assertIn("invalid JSON", check_packs(self.root, {"kept"})[0])
        (self.root / "packs.json").unlink()
        self.assertEqual(check_packs(self.root, {"kept"}), [])

    def test_workflows_link_every_skill(self):
        (self.root / "docs").mkdir()
        (self.root / "docs/workflows.md").write_text("[`kept`](../skills/kept/SKILL.md) and `real`\n")
        self.assertEqual(check_workflows(self.root, {"kept"}), [])
        errors = check_workflows(self.root, {"kept", "real"})
        self.assertEqual(len(errors), 1)
        self.assertIn("no link to ../skills/real/SKILL.md", errors[0])

    def test_folder_with_only_python_caches_is_not_a_skill(self):
        (self.skill / "scripts/__pycache__").mkdir(parents=True)
        (self.skill / "scripts/__pycache__/tool.pyc").write_bytes(b"x")
        self.assertTrue(only_leftovers(self.skill))
        (self.skill / ".DS_Store").write_text("x")
        self.assertTrue(only_leftovers(self.skill))
        (self.skill / "scripts/tool.py").write_text("x")
        self.assertFalse(only_leftovers(self.skill))

    def test_frontmatter_indicator_and_bundle_hygiene_fail_check_skill(self):
        self.write_skill(description="[unquoted] indicator")
        self.assertTrue(check_skill(self.skill))
        self.write_skill(description='"[quoted] indicator"')
        self.assertEqual(check_skill(self.skill), [])
        self.write_skill(body="```sh\npython3 <skill>/scripts/missing.py\n```\n")
        self.assertTrue(any("does not exist: scripts/missing.py" in e for e in check_skill(self.skill)))

    def test_private_names_and_skill_leaks_scan_html_and_css(self):
        names = self.root / "names.txt"
        names.write_text("SecretProject\n")
        scan_root = self.root / "scan"
        scan_root.mkdir()
        (scan_root / "page.html").write_text("<p>SecretProject</p>\n")
        (scan_root / "style.css").write_text("/* SecretProject */\n")
        errors, notice = check_private_names(names, scan_root)
        self.assertIsNone(notice)
        self.assertEqual(len(errors), 2)
        self.assertTrue(any("page.html:1:" in error for error in errors))
        self.assertTrue(any("style.css:1:" in error for error in errors))

        self.write_skill()
        (self.skill / "view.html").write_text("<p>/Users/someone/secret</p>\n")
        (self.skill / "view.css").write_text("background: url('/Users/someone/bg.png');\n")
        skill_errors = check_skill(self.skill)
        self.assertTrue(any("view.html:1:" in error for error in skill_errors))
        self.assertTrue(any("view.css:1:" in error for error in skill_errors))

    def _fake_repo(self, name):
        fake = self.root / name
        (fake / "skills/kept").mkdir(parents=True)
        (fake / "skills/kept/SKILL.md").write_text("---\nname: kept\ndescription: Kept.\n---\n\nBody.\n")
        (fake / "docs").mkdir()
        (fake / "docs/catalog.md").write_text("| Skill | Runs |\n| --- | --- |\n| [`kept`](../skills/kept/SKILL.md) | Automatic |\n")
        (fake / "docs/workflows.md").write_text("[kept](../skills/kept/SKILL.md)\n")
        (fake / "packs.json").write_text(json.dumps({"packs": {"core": ["kept"]}}))
        (fake / ".claude-plugin").mkdir()
        (fake / ".claude-plugin/marketplace.json").write_text(json.dumps({
            "name": "test", "owner": {"name": "Test"},
            "plugins": [{"name": "core", "description": "Core.", "source": "./", "strict": False, "skills": ["./skills/kept"]}],
        }))
        (fake / "harnesses.json").write_text(json.dumps({"codex_only": []}))
        return fake

    def test_symlinked_manifests_fail_closed(self):
        target = self.root / "target.json"
        target.write_text(json.dumps({"packs": {"core": ["kept"]}, "codex_only": [], "skills": []}))
        missing = self.root / "missing.json"
        for link_target in (target, missing):
            with self.subTest(target=link_target.name):
                packs = self.root / "packs.json"
                if packs.is_symlink() or packs.exists():
                    packs.unlink()
                packs.symlink_to(link_target)
                errors = check_packs(self.root, {"kept"})
                self.assertEqual(len(errors), 1)
                self.assertIn("must not be a symbolic link", errors[0])

                for manifest in ("harnesses.json", "packs.json", "vendor.json"):
                    fake = self._fake_repo(f"repo-{link_target.stem}-{manifest}")
                    path = fake / manifest
                    if path.is_symlink() or path.exists():
                        path.unlink()
                    path.symlink_to(link_target)
                    with patch("check.REPO", fake), patch("check.PRIVATE_NAMES", fake / "no-names.txt"), \
                         patch("sys.stdout", io.StringIO()) as out:
                        code = check_main()
                    self.assertEqual(code, 1)
                    self.assertIn(f"{manifest}: manifest must not be a symbolic link", out.getvalue())

    def test_uppercase_suffixes_and_hidden_docs_subdir_leaks_are_caught(self):
        self.write_skill()
        leak_path = "/Users" + "/someone/secret"
        (self.skill / "PAGE.HTML").write_text(f"<p>{leak_path}</p>\n")
        (self.skill / "GUIDE.MD").write_text("Prose \u2014 here\n\n[Missing](missing.md)\n")
        skill_errors = check_skill(self.skill)
        self.assertTrue(any("PAGE.HTML:1:" in error for error in skill_errors), skill_errors)
        self.assertTrue(any("GUIDE.MD:1: em dash" in error for error in skill_errors), skill_errors)
        self.assertTrue(any("broken relative link 'missing.md'" in error for error in skill_errors), skill_errors)

        fake = self._fake_repo("hidden-docs")
        hidden_note = fake / "docs/.hidden/note.md"
        hidden_note.parent.mkdir()
        hidden_note.write_text(f"Leaked {leak_path} path\n")
        self.assertNotIn(hidden_note, list(text_files(fake / "docs")))
        self.assertIn(hidden_note, list(text_files(fake / "docs", include_hidden=True)))
        with patch("check.REPO", fake), patch("check.PRIVATE_NAMES", fake / "no-names.txt"), \
             patch("sys.stdout", io.StringIO()) as out:
            code = check_main()
        self.assertEqual(code, 1)
        self.assertIn("note.md:1: machine-specific home path", out.getvalue())

    def test_non_utf8_catalog_and_workflows_fail_cleanly(self):
        fake = self._fake_repo("bad-utf8")
        (fake / "docs/catalog.md").write_bytes(b"\xff\xfe")
        (fake / "docs/workflows.md").write_bytes(b"\xff\xfe")
        with patch("check.REPO", fake), patch("check.PRIVATE_NAMES", fake / "no-names.txt"), \
             patch("sys.stdout", io.StringIO()) as out:
            code = check_main()
        self.assertEqual(code, 1)
        self.assertIn("catalog.md: cannot read UTF-8", out.getvalue())
        self.assertIn("workflows.md: cannot read UTF-8", out.getvalue())


if __name__ == "__main__":
    unittest.main()
