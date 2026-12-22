"""Regression checks for leaks, private names, links, manifests, emails, and symlink handling."""

import errno
import io
import json
import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

import check_comments
from check import (check_links, check_packs, check_private_names, check_reader_links, check_skill,
                   leak_errors, main as check_main, text_files)
from manifests import load_json_object_unique, validate_harnesses_data


class HygieneChecks(unittest.TestCase):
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

    def test_links_cannot_depend_on_files_outside_bundle(self):
        outside = self.root / "outside.md"
        outside.write_text("Other package\n")
        for target in ("../outside.md", "%2e%2e/outside.md"):
            with self.subTest(target=target):
                self.write_skill(body=f"[Reference]({target})\n")
                self.assertTrue(any("leaves its skill bundle" in error for error in check_skill(self.skill)))
        (self.skill / "linked.md").symlink_to(outside)
        with patch.object(Path, "read_text", side_effect=AssertionError("read before bundle guard")):
            self.assertTrue(any("symbolic link" in error for error in check_skill(self.skill)))
        (self.skill / "linked.md").unlink()
        (self.skill / "local reference.md").write_text("Local\n")
        self.write_skill(body="[Reference](<local reference.md>)\n")
        self.assertEqual(check_skill(self.skill), [])

    def test_heading_anchors_follow_github_slugs(self):
        (self.skill / "ref.md").write_text(
            "# SQL \u2192 Java\n\n## Same\n\n## Same\n\n```\n# Hidden\n```\n\n## Snake_case, 2!\n"
        )
        (self.skill / "data.txt").write_text("not markdown\n")

        def anchor_errors(link):
            self.write_skill(body=f"# Top\n\n[x]({link})\n")
            return [e for e in check_skill(self.skill) if "heading anchor" in e]

        for link in ("#top", "ref.md", "ref.md#", "ref.md#sql--java", "ref.md#same", "ref.md#same-1",
                     "ref.md#snake_case-2", "data.txt#anything"):
            with self.subTest(valid=link):
                self.assertEqual(anchor_errors(link), [])
        for link in ("#missing", "ref.md#sql-java", "ref.md#same-2", "ref.md#hidden", "ref.md#renamed"):
            with self.subTest(broken=link):
                found = anchor_errors(link)
                self.assertEqual(len(found), 1)
                self.assertIn(f"broken heading anchor '{link}'", found[0])

    def test_private_names_skip_when_absent_and_never_echo_the_name(self):
        names = self.root / "private-names.txt"
        errors, notice = check_private_names(names, self.skill)
        self.assertEqual(errors, [])
        self.assertIn("skipped", notice)
        names.write_text("# comment\nAcme Health\n")
        self.write_skill(body="Built for ACME HEALTH.\nAcmeHealthy is a different word.\n")
        (self.skill / ".git").write_text("gitdir: /local/ACME HEALTH/metadata\n")
        errors, notice = check_private_names(names, self.skill)
        self.assertIsNone(notice)
        self.assertEqual(len(errors), 1)
        self.assertIn("SKILL.md:6: private name pattern 1", errors[0])
        self.assertNotIn("acme", errors[0].lower())

    def test_skill_text_rejects_email_and_temporary_paths(self):
        self.write_skill(body="Mail someone@example.org about /private/tmp/run.\n")
        errors = check_skill(self.skill)
        self.assertTrue(any("email address" in e for e in errors))
        self.assertTrue(any("temporary path" in e for e in errors))

    def test_python_tests_allow_rfc2606_and_example_ssh_only(self):
        self.write_skill()
        scripts_dir = self.skill / "scripts"
        scripts_dir.mkdir()
        (scripts_dir / "test_fixtures.py").write_text(
            "A = 'jane.doe@example.org'\n"
            "B = 'bob@corp.example'\n"
            "C = 'https://alice:pw@git.example.com/x'\n"
            "D = 'ssh://git@github.com/example/repo.git'\n"
        )
        self.assertEqual(check_skill(self.skill), [])

        for bad in ("BAD = 'alice@realcorp.io'\n", "BAD = 'ssh://git@github.com/myorg/repo.git'\n"):
            (scripts_dir / "test_fixtures.py").write_text(bad)
            self.assertTrue(any("email address" in e for e in check_skill(self.skill)))

        (scripts_dir / "test_fixtures.py").unlink()
        (scripts_dir / "helper.py").write_text("A = 'jane.doe@example.org'\n")
        self.assertTrue(any("email address" in e for e in check_skill(self.skill)))

    def test_reader_links_survive_a_release_without_internal_research(self):
        (self.root / "README.md").write_text("[Guide](docs/guide.md#start)\n")
        docs = self.root / "docs"
        docs.mkdir()
        guide = docs / "guide.md"
        guide.write_text("# Start\n\n[Skill](../example/SKILL.md)\n")
        self.write_skill()
        self.assertEqual(check_reader_links(self.root), [])
        for link, message in (("research/internal.md", "broken relative link"),
                              ("guide.md#retired", "broken heading anchor"),
                              ("../../private.md", "link leaves the repository")):
            with self.subTest(link=link):
                guide.write_text(f"# Start\n\n[Details]({link})\n")
                errors = check_reader_links(self.root)
                self.assertEqual(len(errors), 1)
                self.assertIn(message, errors[0])
        guide.write_text("# Start\n")
        maintainers = docs / "maintainers"
        maintainers.mkdir()
        (maintainers / "guide.md").write_text("[Gone](retired.md)\n")
        errors = check_reader_links(self.root)
        self.assertEqual(len(errors), 1)
        self.assertIn("broken relative link 'retired.md'", errors[0])

    def test_text_files_and_check_links_handle_hidden_ancestors_code_and_vars(self):
        hidden_parent = self.root / ".t3/work"
        hidden_parent.mkdir(parents=True)
        note = hidden_parent / "guide.md"
        note.write_text("Clean note\n")
        self.assertEqual(list(text_files(hidden_parent)), [note])
        names = self.root / "names.txt"
        names.write_text("SecretCo\n")
        note.write_text("Built for SecretCo.\n")
        errors, _ = check_private_names(names, hidden_parent)
        self.assertEqual(len(errors), 1)
        body = "```\n[x](missing.md)\n```\nInline `@[label](path)` and [ok]($SKILL/tool.py)\n"
        self.assertEqual(check_links(note, body, hidden_parent, "work"), [])

    def _fake_repo(self, name, docs_link=None):
        fake = self.root / name
        (fake / "skills/kept").mkdir(parents=True)
        (fake / "skills/kept/SKILL.md").write_text("---\nname: kept\ndescription: Kept.\n---\n\nBody.\n")
        if docs_link is not None:
            (fake / "docs").symlink_to(docs_link)
        else:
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

    def test_field_types_harnesses_and_symlink_roots(self):
        self.write_skill(description="\"   \"")
        self.assertTrue(any("empty" in e for e in check_skill(self.skill)))
        self.write_skill(extra="metadata: scalar\n")
        self.assertTrue(any("mapping of string keys" in e for e in check_skill(self.skill)))
        self.assertEqual(validate_harnesses_data(Path("h.json"), {"note": "ok", "codex_only": ["a"]}, {"a"}), [])
        self.assertTrue(validate_harnesses_data(Path("h.json"), {"codex_only": ["a", "a"]}, {"a"}))
        fake = self._fake_repo("repo")
        (fake / "skills/linked").symlink_to(self.skill)
        with patch("check.REPO", fake), patch("check.PRIVATE_NAMES", fake / "missing.txt"):
            self.assertEqual(check_main(), 1)

    def _run_main(self, fake):
        with patch("check.REPO", fake), patch("check.PRIVATE_NAMES", fake / "missing.txt"), patch("sys.stdout", io.StringIO()) as out:
            return check_main(), out.getvalue()

    def test_duplicate_manifest_json_keys_fail_check(self):
        sample = self.root / "s.json"
        for raw, msg in (('{"a":1,"a":2}', "duplicate JSON key 'a'"),
                         ('{"o":{"k":1,"k":2}}', "duplicate JSON key 'k'"),
                         ('[]', "top level must be an object")):
            sample.write_text(raw)
            with self.assertRaisesRegex(ValueError, msg):
                load_json_object_unique(sample)
        (self.root / "packs.json").write_text('{"packs":{"core":["kept"],"core":["kept"]}}')
        self.assertTrue(any("duplicate JSON key 'core'" in e for e in check_packs(self.root, {"kept"})))
        fake = self._fake_repo("dup")
        (fake / "harnesses.json").write_text('{"codex_only":[],"codex_only":["kept"]}')
        (fake / "vendor.json").write_text('{"skills":[],"skills":[]}')
        code, output = self._run_main(fake)
        self.assertEqual(code, 1)
        self.assertIn("duplicate JSON key 'codex_only'", output)
        self.assertIn("duplicate JSON key 'skills'", output)

    def test_leak_errors_linear_on_long_atless_and_adversarial_lines(self):
        p = Path("SKILL.md")
        started = time.process_time()
        for line in ("a" * 100_000, "a." * 50_000, "a" * 50_000 + "@" + "a." * 10_000 + "1"):
            self.assertEqual(leak_errors(p, line, 1), [])
        self.assertLess(time.process_time() - started, 1.0)
        self.assertTrue(leak_errors(p, "a" * 50_000 + " user@realcorp.io", 1))

    def test_symlink_loops_report_cleanly_instead_of_raising(self):
        note = self.root / "note.md"
        real_resolve = Path.resolve

        def looping_resolve(path, strict=False):
            if path.name == "loop.md":
                raise OSError(errno.ELOOP, "Too many levels of symbolic links")
            return real_resolve(path, strict)

        with patch.object(Path, "resolve", looping_resolve):
            errors = check_links(note, "[x](loop.md) [y](gone.md)\n", self.root, "the repository")
        self.assertEqual(len(errors), 2, errors)
        self.assertIn("cannot resolve link 'loop.md'", errors[0])
        self.assertIn("broken relative link 'gone.md'", errors[1])
        with patch.object(Path, "resolve", side_effect=RuntimeError("Symlink loop from test")):
            self.assertEqual(check_links(note, "[x](a.md)\n", self.root, "the repository"),
                             [f"{note}: cannot resolve the repository (symlink loop?)"])
            with patch("sys.stderr", io.StringIO()) as stderr, self.assertRaises(SystemExit) as stop:
                check_comments.main(["--root", str(self.root)])
        self.assertEqual(stop.exception.code, 2)
        self.assertIn("cannot resolve --root", stderr.getvalue())
        self.assertNotIn("Traceback", stderr.getvalue())

    def test_symlinked_docs_and_scan_roots_are_rejected(self):
        outside = self.root / "outside_docs"
        outside.mkdir()
        (outside / "leak.md").write_text("/Users/someone/secret\n")
        link_root = self.root / "link_root"
        link_root.symlink_to(outside)
        with self.assertRaisesRegex(ValueError, "symbolic link"):
            text_files(link_root)
        names = self.root / "names.txt"
        names.write_text("SecretCo\n")
        with self.assertRaisesRegex(ValueError, "symbolic link"):
            check_private_names(names, link_root)
        code, out = self._run_main(self._fake_repo("docs_repo", docs_link=outside))
        self.assertEqual(code, 1)
        self.assertIn("docs directory must not be a symbolic link", out)
        self.assertNotIn("/Users/someone/secret", out)

    def test_symlinked_catalog_and_workflows_fail_without_reading_target(self):
        cat, wf = self.root / "cat.md", self.root / "wf.md"
        cat.write_text("| Skill |\n| --- |\n| [`leaked-skill`](../skills/leaked-skill/SKILL.md) |\n")
        wf.write_text("[kept](../skills/kept/SKILL.md)\n")
        fake = self._fake_repo("guide_links")
        for g, src in (("catalog.md", cat), ("workflows.md", wf)):
            (d := fake / "docs" / g).unlink()
            d.symlink_to(src)
        code, output = self._run_main(fake)
        self.assertEqual(code, 1)
        self.assertIn("docs/catalog.md: catalog/workflow guide must not be a symbolic link", output)
        self.assertIn("docs/workflows.md: catalog/workflow guide must not be a symbolic link", output)
        self.assertNotIn("leaked-skill", output)


if __name__ == "__main__":
    unittest.main()
