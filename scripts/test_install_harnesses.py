"""Exercise harness mirrors, Antigravity paths, stale-link containment, and symlink loops."""

import argparse
import fcntl
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import install
import install_links
from install import CLAUDE, DIR_FD_SUPPORTED, REPO, link_mirror, load_packs, main, prune_stale_link, stale_links


class InstallHarnessChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)

    def run_install(self, *args):
        return subprocess.run(
            [sys.executable, "-B", str(REPO / "scripts/install.py"), "--home", str(self.home), *args],
            capture_output=True, text=True, check=False,
        )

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

    def test_unsafe_sources_leave_destinations_untouched(self):
        repo = self.home / "repo"
        skills = repo / "skills"
        good = skills / "good"
        good.mkdir(parents=True)
        (good / "SKILL.md").touch()
        (repo / "harnesses.json").write_text('{"codex_only": []}')
        bad = skills / "unsafe"
        bad.symlink_to(good)
        args = ["install.py", "--home", str(self.home), "--only", "good,unsafe"]
        with patch.multiple("install", REPO=repo, SKILLS=skills, PACKS=repo / "packs.json"), patch.object(
            sys, "argv", args
        ), patch("sys.stderr", io.StringIO()) as stderr:
            self.assertEqual(main(), 2)
            self.assertIn("unknown skills: unsafe", stderr.getvalue())
            bad.unlink()
            bad.mkdir()
            (bad / "SKILL.md").touch()
            (bad / "asset").symlink_to(good)
            self.assertEqual(main(), 2)
            self.assertIn("symlink or special file", stderr.getvalue())
        self.assertEqual(list(self.home.iterdir()), [repo])

    def test_mirror_uses_physical_parent_and_refuses_codex_only_alias(self):
        mirror = self.home / ".claude/skills"
        mirror.parent.mkdir()
        mirror.symlink_to(self.home / ".agents/skills")
        refused = self.run_install("--harness", "codex", "--only", "acp")
        self.assertEqual(refused.returncode, 2, refused.stderr)
        self.assertIn("exposes Codex-only skills", refused.stderr)
        self.assertFalse((self.home / ".agents").exists())
        mirror.unlink()
        physical = self.home / "deep/nested/skills"
        physical.mkdir(parents=True)
        mirror.symlink_to(physical)
        result = self.run_install("--only", "find-docs")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((physical / "find-docs").resolve(), REPO / "skills/find-docs")

    def test_symlink_loop_roots_stop_cleanly(self):
        (self.home / ".agents").mkdir()
        loop = self.home / ".agents/skills"
        loop.symlink_to(loop)
        for args in (("--only", "find-docs"), ("--prune-only",)):
            with self.subTest(args=args):
                result = self.run_install(*args)
                self.assertEqual(result.returncode, 2)
                self.assertIn("Stopped: symlink loop at", result.stderr)
                self.assertNotIn("Traceback", result.stderr)
        loop.unlink()
        loop.mkdir()
        with patch.object(Path, "resolve", side_effect=RuntimeError("Symlink loop from test")):
            with self.assertRaisesRegex(ValueError, "symlink loop at"):
                link_mirror("find-docs", self.home, CLAUDE, dry=True, shared=True)

    def test_prune_stale_link_preserves_replaced_regular_file_and_new_symlink(self):
        agents = self.home / ".agents/skills"
        agents.mkdir(parents=True)
        stale_path = agents / "removed-skill"
        stale_path.symlink_to(REPO / "skills/removed-skill")
        entries = stale_links(self.home, set())
        self.assertEqual(len(entries), 1)
        stale_path.unlink()
        stale_path.write_text("keep regular file\n")
        self.assertFalse(prune_stale_link(entries[0]))
        self.assertTrue(stale_path.is_file())
        self.assertEqual(stale_path.read_text(), "keep regular file\n")

        stale_path.unlink()
        stale_path.symlink_to(REPO / "skills/removed-skill")
        entries = stale_links(self.home, set())
        stale_path.unlink()
        other = self.home / "other"
        other.write_text("foreign\n")
        stale_path.symlink_to(other)
        self.assertFalse(prune_stale_link(entries[0]))
        self.assertEqual(stale_path.readlink(), other)

        stale_path.unlink()
        stale_path.symlink_to(REPO / "skills/removed-skill")

        def swap_after_scan(home, codex_only):
            found = stale_links(home, codex_only)
            stale_path.unlink()
            stale_path.write_text("replaced concurrently\n")
            return found

        args = ["install.py", "--home", str(self.home), "--prune-only"]
        with patch("install.stale_links", side_effect=swap_after_scan), patch.object(
            sys, "argv", args
        ), patch("sys.stdout", io.StringIO()) as stdout:
            self.assertEqual(main(), 0)
            self.assertIn("skipped", stdout.getvalue())
        self.assertTrue(stale_path.is_file())
        self.assertEqual(stale_path.read_text(), "replaced concurrently\n")

    def test_prune_stale_link_holds_exclusive_directory_lock_until_close(self):
        agents = self.home / ".agents/skills"
        agents.mkdir(parents=True)
        (agents / "removed-skill").symlink_to(REPO / "skills/removed-skill")
        entries = stale_links(self.home, set())
        probe = os.open(agents, os.O_RDONLY)
        self.addCleanup(os.close, probe)
        held = []
        real_readlink = os.readlink

        def readlink_while_probing(*args, **kwargs):
            try:
                fcntl.flock(probe, fcntl.LOCK_EX | fcntl.LOCK_NB)
                fcntl.flock(probe, fcntl.LOCK_UN)
                held.append(False)
            except BlockingIOError:
                held.append(True)
            return real_readlink(*args, **kwargs)

        with patch.object(os, "readlink", readlink_while_probing):
            self.assertTrue(prune_stale_link(entries[0]))
        self.assertEqual(held, [True])
        self.assertFalse(os.path.lexists(agents / "removed-skill"))
        fcntl.flock(probe, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def test_prune_stale_link_skips_when_target_or_codex_only_changes_before_lock(self):
        skills = self.home / "catalog/skills"
        agents = self.home / ".agents/skills"
        claude = self.home / ".claude/skills"
        skills.mkdir(parents=True)
        agents.mkdir(parents=True)
        claude.mkdir(parents=True)

        restored_target = skills / "restored-skill"
        restored_link = agents / "restored-skill"
        restored_link.symlink_to(restored_target)

        promoted_target = skills / "promoted-skill"
        promoted_target.mkdir()
        (promoted_target / "SKILL.md").write_text("promoted\n")
        promoted_link = claude / "promoted-skill"
        promoted_link.symlink_to(promoted_target)

        with patch.multiple("install", SKILLS=skills):
            restored_entries = stale_links(self.home, set())
            self.assertEqual([entry.name for entry in restored_entries], ["restored-skill"])
            restored_target.mkdir()
            (restored_target / "SKILL.md").write_text("restored\n")
            self.assertFalse(prune_stale_link(restored_entries[0]))
            self.assertTrue(restored_link.is_symlink())

            codex_entries = stale_links(self.home, {"promoted-skill"})
            self.assertEqual([entry.name for entry in codex_entries], ["promoted-skill"])
            self.assertFalse(prune_stale_link(codex_entries[0], codex_only=set()))
            self.assertTrue(promoted_link.is_symlink())
            self.assertTrue(prune_stale_link(codex_entries[0], codex_only={"promoted-skill"}))
            self.assertFalse(promoted_link.is_symlink())

    def test_prune_stale_link_keeps_mirror_when_harnesses_drops_codex_only_before_lock(self):
        repo = self.home / "repo"
        skills = repo / "skills"
        promoted = skills / "promoted-skill"
        promoted.mkdir(parents=True)
        (promoted / "SKILL.md").write_text("---\nname: promoted-skill\ndescription: Promoted.\n---\n")
        harnesses = repo / "harnesses.json"
        harnesses.write_text('{"codex_only": ["promoted-skill"]}')
        claude = self.home / ".claude/skills"
        claude.mkdir(parents=True)
        mirror = claude / "promoted-skill"
        mirror.symlink_to(promoted)

        with patch.multiple("install", REPO=repo, SKILLS=skills, PACKS=repo / "packs.json"):
            entries = stale_links(self.home, {"promoted-skill"})
            self.assertEqual([entry.name for entry in entries], ["promoted-skill"])
            harnesses.write_text('{"codex_only": []}')
            self.assertFalse(
                prune_stale_link(entries[0], codex_only={"promoted-skill"}, codex_only_loader=install._load_codex_only)
            )
            self.assertTrue(mirror.is_symlink())

            harnesses.write_text('{"codex_only": ["promoted-skill"]}')
            real_flock = fcntl.flock

            def drop_before_lock(fd, operation):
                if operation == fcntl.LOCK_EX:
                    harnesses.write_text('{"codex_only": []}')
                return real_flock(fd, operation)

            ns = argparse.Namespace(
                dry_run=False, only=None, pack=None, list_packs=False,
                harness="both", prune_stale=False, prune_only=True, home=str(self.home),
            )
            with patch.object(install_links.fcntl, "flock", side_effect=drop_before_lock), patch(
                "sys.stdout", io.StringIO()
            ) as stdout:
                self.assertEqual(install.run(ns), 0)
            self.assertIn("skipped (changed before removal)", stdout.getvalue())
            self.assertTrue(mirror.is_symlink())

    def test_prune_only_with_list_packs_lists_packs(self):
        packs = load_packs()["packs"]
        listed = self.run_install("--prune-only", "--list-packs")
        self.assertEqual(listed.returncode, 0, listed.stderr)
        for name, skills in packs.items():
            line = next(l for l in listed.stdout.splitlines() if l.startswith(name))
            self.assertIn(f"{len(skills):>3} skills", line)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_pruning_fails_closed_when_dir_fd_is_unsupported(self):
        self.assertTrue(DIR_FD_SUPPORTED)
        agents = self.home / ".agents/skills"
        agents.mkdir(parents=True)
        stale_path = agents / "removed-skill"
        stale_path.symlink_to(REPO / "skills/removed-skill")
        entries = stale_links(self.home, set())
        self.assertEqual(len(entries), 1)
        for target_attr in ("install.DIR_FD_SUPPORTED", "install_links.DIR_FD_SUPPORTED"):
            with self.subTest(target_attr=target_attr), patch(target_attr, False):
                with self.assertRaisesRegex(ValueError, "safe directory-descriptor link pruning is unavailable"):
                    prune_stale_link(entries[0])
                self.assertTrue(stale_path.is_symlink())
                for cli_args in (
                    ["install.py", "--home", str(self.home), "--prune-only"],
                    ["install.py", "--home", str(self.home), "--only", "find-docs", "--prune-stale"],
                ):
                    with patch.object(sys, "argv", cli_args), patch("sys.stderr", io.StringIO()) as stderr:
                        self.assertEqual(main(), 2)
                        self.assertIn("safe directory-descriptor link pruning is unavailable", stderr.getvalue())
                    self.assertTrue(stale_path.is_symlink())
                    self.assertFalse((agents / "find-docs").exists())

    def test_prune_keeps_regular_file_created_during_reload(self):
        skills = self.home / "c/skills"
        target = skills / "p"
        target.mkdir(parents=True)
        (target / "SKILL.md").write_text("p\n")
        claude = self.home / ".claude/skills"
        claude.mkdir(parents=True)
        mirror = claude / "p"
        mirror.symlink_to(target)
        with patch.multiple("install", SKILLS=skills):
            entries = stale_links(self.home, {"p"})
            def swap():
                mirror.unlink()
                mirror.write_text("keep\n")
                return {"p"}
            self.assertFalse(prune_stale_link(entries[0], codex_only_loader=swap))
        self.assertFalse(mirror.is_symlink())
        self.assertEqual(mirror.read_text(), "keep\n")


if __name__ == "__main__":
    unittest.main()
