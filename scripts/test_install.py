"""Exercise installation without writing the user's harness configuration."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from install import REPO, link_agents, load_packs, same_tree


class InstallChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)

    def run_install(self, *args):
        return subprocess.run(
            [sys.executable, str(REPO / "scripts/install.py"), "--home", str(self.home), *args],
            capture_output=True, text=True, check=False,
        )

    def test_harness_selection_and_idempotence(self):
        for harness, selected, absent in (
            ("codex", ".agents", ".claude"),
            ("claude", ".claude", ".agents"),
        ):
            with self.subTest(harness=harness), tempfile.TemporaryDirectory() as directory:
                self.home = Path(directory)
                args = ("--harness", harness, "--only", "find-docs")
                dry = self.run_install(*args, "--dry-run")
                self.assertEqual(dry.returncode, 0, dry.stderr)
                self.assertEqual(list(self.home.iterdir()), [])
                first = self.run_install(*args)
                self.assertEqual(first.returncode, 0, first.stderr)
                link = self.home / selected / "skills/find-docs"
                self.assertEqual(link.resolve(), REPO / "skills/find-docs")
                self.assertFalse((self.home / absent).exists())
                stamp = link.lstat().st_mtime_ns
                second = self.run_install(*args)
                self.assertEqual(second.returncode, 0, second.stderr)
                self.assertEqual(link.lstat().st_mtime_ns, stamp)

    def test_conflicting_install_is_preserved(self):
        dest = self.home / ".claude/skills/find-docs"
        dest.mkdir(parents=True)
        personal = dest / "SKILL.md"
        personal.write_text("Personal changes\n")
        result = self.run_install("--harness", "claude", "--only", "find-docs")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(personal.read_text(), "Personal changes\n")
        self.assertFalse(dest.is_symlink())
        self.assertFalse((self.home / ".agents").exists())

    def test_unknown_selection_changes_nothing(self):
        result = self.run_install("--only", "find-docs,does-not-exist")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_unknown_selection_still_reports_stale_links_and_prunes_nothing(self):
        agents = self.home / ".agents/skills"
        agents.mkdir(parents=True)
        removed = agents / "removed-skill"
        removed.symlink_to(REPO / "skills/removed-skill")
        result = self.run_install("--only", "find-docs,removed-skill", "--prune-stale")
        self.assertEqual(result.returncode, 2)
        self.assertIn("stale: ", result.stdout)
        self.assertIn("left the catalog", result.stderr)
        self.assertTrue(removed.is_symlink())
        self.assertFalse((agents / "find-docs").exists())

    def test_only_refuses_empty_names_and_trims_spaces(self):
        for value in ("", "find-docs,", ",", "find-docs,,to-spec"):
            with self.subTest(value=value):
                result = self.run_install("--only", value)
                self.assertEqual(result.returncode, 2)
                self.assertIn("none empty", result.stderr)
                self.assertEqual(list(self.home.iterdir()), [])
        result = self.run_install("--dry-run", "--only", "find-docs, to-spec")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("to-spec", result.stdout)

    def test_packs_expand_combine_and_list(self):
        packs = load_packs()["packs"]
        listed = self.run_install("--list-packs")
        self.assertEqual(listed.returncode, 0, listed.stderr)
        for name, skills in packs.items():
            self.assertIn(f"{len(skills):>3} skills", next(l for l in listed.stdout.splitlines() if l.startswith(name)))
        result = self.run_install("--dry-run", "--pack", "data", "--only", "find-docs")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"\n{len(packs['data']) + 1} skills,", result.stdout)
        for skill in [*packs["data"], "find-docs"]:
            self.assertIn(f"{skill} ", result.stdout)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_unknown_or_empty_pack_changes_nothing(self):
        for value, message in (("data,no-such-pack", "Valid packs: "), ("data,", "none empty")):
            with self.subTest(value=value):
                result = self.run_install("--pack", value)
                self.assertEqual(result.returncode, 2)
                self.assertIn(message, result.stderr)
                self.assertEqual(list(self.home.iterdir()), [])

    def test_missing_companions_warn_without_installing(self):
        result = self.run_install("--only", "retro,retro-guardrails")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("warning: retro works with retro-verification, retro-agent-context, retro-agent-friction", result.stdout)
        self.assertIn("--only retro-agent-context,retro-agent-friction,retro-verification", result.stdout)
        self.assertFalse((self.home / ".agents/skills/retro-verification").exists())
        later = self.run_install("--only", "retro-agent-context,retro-agent-friction,retro-verification")
        self.assertNotIn("warning:", later.stdout)
        again = self.run_install("--only", "retro")
        self.assertNotIn("warning:", again.stdout)

    def test_missing_companions_checks_every_selected_harness(self):
        codex_only_install = self.run_install(
            "--harness", "codex", "--only", "retro-agent-context,retro-agent-friction,retro-verification"
        )
        self.assertEqual(codex_only_install.returncode, 0, codex_only_install.stderr)
        for harness in ("both", "all"):
            with self.subTest(harness=harness):
                res = self.run_install("--harness", harness, "--only", "retro", "--dry-run")
                self.assertEqual(res.returncode, 0, res.stderr)
                self.assertIn("warning: retro works with", res.stdout)
                self.assertIn("retro-verification", res.stdout)

    def test_prune_only_installs_nothing(self):
        agents = self.home / ".agents/skills"
        agents.mkdir(parents=True)
        removed = agents / "removed-skill"
        removed.symlink_to(REPO / "skills/removed-skill")
        dry = self.run_install("--prune-only", "--dry-run")
        self.assertIn("would remove", dry.stdout)
        self.assertTrue(removed.is_symlink())
        self.assertEqual(self.run_install("--prune-only").returncode, 0)
        self.assertEqual(list(agents.iterdir()), [])
        self.assertEqual(self.run_install("--prune-only", "--only", "find-docs").returncode, 2)
        self.assertEqual(self.run_install("--prune-only", "--pack", "data").returncode, 2)

    def test_same_tree_needs_matching_kinds_but_ignores_caches(self):
        source = REPO / "skills/fit-surface"
        copy = self.home / "copy"
        shutil.copytree(source, copy, ignore=shutil.ignore_patterns("__pycache__"))
        (copy / "__pycache__").mkdir()
        self.assertTrue(same_tree(source, copy))
        directory = next(p for p in source.iterdir() if p.is_dir() and p.name != "__pycache__")
        shutil.rmtree(copy / directory.name)
        (copy / directory.name).write_text("a file where the catalog has a folder\n")
        self.assertFalse(same_tree(source, copy))

    def test_awkward_paths_give_plain_errors(self):
        self.home.joinpath(".agents").mkdir()
        self.home.joinpath(".agents/skills").write_text("a file\n")
        for args in (("--only", "find-docs"), ("--only", "find-docs", "--dry-run")):
            result = self.run_install(*args)
            self.assertEqual(result.returncode, 2)
            self.assertIn("Stopped:", result.stderr)
            self.assertNotIn("Traceback", result.stderr)
        self.home.joinpath(".agents/skills").unlink()
        self.home.joinpath(".agents/skills").symlink_to(self.home / "gone")
        for args in (("--only", "find-docs"), ("--only", "find-docs", "--dry-run")):
            self.assertEqual(self.run_install(*args).returncode, 2)
        self.home.joinpath(".agents/skills").unlink()
        self.home.joinpath(".agents/skills").mkdir()
        self.home.joinpath(".claude").mkdir()
        self.home.joinpath(".claude/skills").write_text("a file\n")
        self.assertEqual(self.run_install("--only", "review-pr").returncode, 0)
        self.home.joinpath(".claude/skills").unlink()
        self.home.joinpath(".agents/skills/review-pr").unlink()
        self.home.joinpath(".agents/skills").chmod(0o555)
        self.addCleanup(self.home.joinpath(".agents/skills").chmod, 0o755)
        result = self.run_install("--only", "find-docs")
        self.assertEqual(result.returncode, 2)
        self.assertIn(str(self.home / ".agents/skills/find-docs"), result.stderr)
        self.home.joinpath(".agents/skills").chmod(0o755)
        loop = self.home / ".agents/skills/find-docs"
        loop.symlink_to(loop)
        result = self.run_install("--only", "find-docs")
        self.assertEqual(result.returncode, 1)
        self.assertIn("conflict:", result.stdout)

    def test_shared_folder_stale_links_prune_once(self):
        agents = self.home / ".agents/skills"
        agents.mkdir(parents=True)
        (self.home / ".claude").mkdir()
        (self.home / ".claude/skills").symlink_to(agents)
        (agents / "removed-skill").symlink_to(REPO / "skills/removed-skill")
        result = self.run_install("--only", "find-docs", "--prune-stale")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.count("stale: "), 1)

    def test_stale_catalog_links_are_reported_and_pruned_only_on_request(self):
        agents, claude = self.home / ".agents/skills", self.home / ".claude/skills"
        agents.mkdir(parents=True)
        claude.mkdir(parents=True)
        removed = agents / "removed-skill"
        removed.symlink_to(REPO / "skills/removed-skill")
        removed_claude = claude / "removed-skill"
        removed_claude.symlink_to(Path("../../.agents/skills/removed-skill"))
        codex_only = claude / "acp"
        codex_only.symlink_to(REPO / "skills/acp")
        foreign = agents / "foreign"
        foreign.symlink_to(self.home / "elsewhere/foreign")
        (claude / "personal").mkdir()
        stale = (removed, removed_claude, codex_only)
        for args in (("--dry-run",), ("--dry-run", "--prune-stale"), ()):
            with self.subTest(args=args):
                result = self.run_install("--harness", "codex", "--only", "find-docs", *args)
                self.assertEqual(result.returncode, 0, result.stdout)
                self.assertEqual(result.stdout.count("stale: "), 3)
                self.assertTrue(all(link.is_symlink() for link in stale))
        result = self.run_install("--harness", "codex", "--only", "find-docs", "--prune-stale")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertFalse(any(link.is_symlink() for link in stale))
        self.assertTrue(foreign.is_symlink())
        self.assertTrue((claude / "personal").is_dir())

    def test_failed_link_restores_identical_installed_copy(self):
        dest = self.home / ".agents/skills/find-docs"
        shutil.copytree(REPO / "skills/find-docs", dest)
        original = (dest / "SKILL.md").read_bytes()
        archive = self.home / "archive"
        with patch.object(Path, "symlink_to", side_effect=OSError("link denied")):
            with self.assertRaises(OSError):
                link_agents("find-docs", self.home, archive, dry=False)
        self.assertFalse(dest.is_symlink())
        self.assertEqual((dest / "SKILL.md").read_bytes(), original)
        self.assertFalse((archive / "find-docs").exists())


    def test_antigravity_and_all_harnesses(self):
        dry = self.run_install("--harness", "antigravity", "--only", "find-docs,acp", "--dry-run")
        self.assertEqual(dry.returncode, 0, dry.stderr)
        self.assertEqual(list(self.home.iterdir()), [])

        first = self.run_install("--harness", "antigravity", "--only", "find-docs,acp")
        self.assertEqual(first.returncode, 0, first.stderr)
        link = self.home / ".gemini/config/skills/find-docs"
        self.assertEqual(link.readlink(), REPO / "skills/find-docs")
        self.assertEqual(link.resolve(), REPO / "skills/find-docs")
        self.assertFalse((self.home / ".gemini/config/skills/acp").exists())
        self.assertFalse((self.home / ".agents").exists())
        self.assertFalse((self.home / ".claude").exists())

        stamp = (self.home / ".gemini/config/skills/find-docs").lstat().st_mtime_ns
        second = self.run_install("--harness", "antigravity", "--only", "find-docs,acp")
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual((self.home / ".gemini/config/skills/find-docs").lstat().st_mtime_ns, stamp)

        with tempfile.TemporaryDirectory() as directory:
            self.home = Path(directory)
            result = self.run_install("--harness", "all", "--only", "find-docs,acp")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((self.home / ".agents/skills/find-docs").resolve(), REPO / "skills/find-docs")
            self.assertEqual((self.home / ".agents/skills/acp").resolve(), REPO / "skills/acp")
            self.assertEqual((self.home / ".claude/skills/find-docs").readlink(), Path("../../.agents/skills/find-docs"))
            self.assertFalse((self.home / ".claude/skills/acp").exists())
            self.assertEqual(
                (self.home / ".gemini/config/skills/find-docs").readlink(),
                Path("../../../.agents/skills/find-docs"),
            )
            self.assertFalse((self.home / ".gemini/config/skills/acp").exists())
            self.assertEqual((self.home / ".gemini/config/skills/find-docs").resolve(), REPO / "skills/find-docs")
        with tempfile.TemporaryDirectory() as directory:
            self.home = Path(directory)
            both = self.run_install("--harness", "both", "--only", "find-docs")
            self.assertEqual(both.returncode, 0, both.stderr)
            self.assertTrue((self.home / ".agents/skills/find-docs").is_symlink())
            self.assertTrue((self.home / ".claude/skills/find-docs").is_symlink())
            self.assertFalse((self.home / ".gemini").exists())

    def test_antigravity_stale_links_and_blocked_paths(self):
        agents = self.home / ".agents/skills"
        gemini = self.home / ".gemini/config/skills"
        agents.mkdir(parents=True)
        gemini.mkdir(parents=True)
        removed_agents = agents / "removed-skill"
        removed_agents.symlink_to(REPO / "skills/removed-skill")
        removed_gemini_rel = gemini / "removed-skill"
        removed_gemini_rel.symlink_to(Path("../../../.agents/skills/removed-skill"))
        removed_gemini_direct = gemini / "other-removed"
        removed_gemini_direct.symlink_to(REPO / "skills/other-removed")
        (gemini / "acp").symlink_to(REPO / "skills/acp")
        foreign = gemini / "foreign"
        foreign.symlink_to(self.home / "elsewhere/foreign")
        (gemini / "personal").mkdir()

        dry = self.run_install("--prune-only", "--dry-run")
        self.assertEqual(dry.returncode, 0, dry.stderr)
        self.assertEqual(dry.stdout.count("stale: "), 4)
        self.assertTrue(removed_gemini_rel.is_symlink())
        self.assertTrue(removed_gemini_direct.is_symlink())

        pruned = self.run_install("--prune-only")
        self.assertEqual(pruned.returncode, 0, pruned.stderr)
        self.assertFalse(removed_agents.is_symlink())
        self.assertFalse(removed_gemini_rel.is_symlink())
        self.assertFalse(removed_gemini_direct.is_symlink())
        self.assertTrue(foreign.is_symlink())
        self.assertTrue((gemini / "personal").is_dir())

        for blocker in (".gemini", ".gemini/config", ".gemini/config/skills"):
            with self.subTest(blocker=blocker), tempfile.TemporaryDirectory() as directory:
                self.home = Path(directory)
                target = self.home / blocker
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text("not a folder\n")
                for args in (
                    ("--harness", "antigravity", "--only", "find-docs", "--dry-run"),
                    ("--harness", "all", "--only", "find-docs"),
                ):
                    result = self.run_install(*args)
                    self.assertEqual(result.returncode, 2)
                    self.assertIn("Stopped:", result.stderr)
                    self.assertNotIn("Traceback", result.stderr)

    def test_symlinked_harness_skills_dir_creates_working_relative_link(self):
        for root, dotfiles_sub in (
            (".claude/skills", "dotfiles/deep/claude/skills"),
            (".gemini/config/skills", "dotfiles/deep/gemini/skills"),
        ):
            with self.subTest(root=root), tempfile.TemporaryDirectory() as directory:
                self.home = Path(directory)
                real_dir = self.home / dotfiles_sub
                real_dir.mkdir(parents=True)
                mirror_root = self.home / root
                mirror_root.parent.mkdir(parents=True, exist_ok=True)
                mirror_root.symlink_to(real_dir)
                first = self.run_install("--harness", "all", "--only", "find-docs")
                self.assertEqual(first.returncode, 0, first.stderr)
                link = mirror_root / "find-docs"
                self.assertTrue(link.is_symlink())
                self.assertFalse(link.readlink().is_absolute())
                self.assertEqual(link.resolve(), REPO / "skills/find-docs")
                second = self.run_install("--harness", "all", "--only", "find-docs")
                self.assertEqual(second.returncode, 0, second.stderr)
                self.assertEqual(link.resolve(), REPO / "skills/find-docs")


if __name__ == "__main__":
    unittest.main()
