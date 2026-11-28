"""Exercise installation without writing the user's harness configuration."""

import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import install
import install_links
from install import REPO, load_packs, main, same_tree


class InstallChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)

    def run_install(self, *args):
        return subprocess.run(
            [sys.executable, "-B", str(REPO / "scripts/install.py"), "--home", str(self.home), *args],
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

    def test_broken_and_conflicted_companions_warn(self):
        path = self.home / ".agents/skills/retro-verification"
        path.parent.mkdir(parents=True)
        path.symlink_to(self.home / "missing")
        args = ("--harness", "codex", "--only")
        warning = "warning: retro works with .*retro-verification"
        self.assertRegex(self.run_install(*args, "retro").stdout, warning)
        path.unlink()
        path.mkdir()
        (path / "SKILL.md").write_text("Local edits")
        conflict = self.run_install(*args, "retro,retro-verification")
        self.assertEqual(conflict.returncode, 1, conflict.stderr)
        self.assertRegex(conflict.stdout, warning)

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
        descriptor = copy / "SKILL.md"
        mode = descriptor.stat().st_mode
        descriptor.chmod(0o644 if mode & 0o111 else 0o755)
        self.assertFalse(same_tree(source, copy))
        descriptor.chmod(mode)
        directory = next(p for p in source.iterdir() if p.is_dir() and p.name != "__pycache__")
        shutil.rmtree(copy / directory.name)
        (copy / directory.name).write_text("a file where the catalog has a folder\n")
        self.assertFalse(same_tree(source, copy))
        if hasattr(os, "mkfifo"):
            a, b = self.home / "fifo_a", self.home / "fifo_b"
            a.mkdir()
            b.mkdir()
            (a / "f.txt").write_text("ok\n", encoding="utf-8")
            (b / "f.txt").write_text("ok\n", encoding="utf-8")
            self.assertTrue(same_tree(a, b))
            fifo = b / "f.txt"
            fifo.unlink()
            os.mkfifo(fifo)
            self.assertFalse(same_tree(a, b))
            fifo.unlink()
            fifo.write_text("ok\n", encoding="utf-8")
            real_open = os.open

            def swap_to_fifo(path, flags, *args, **kwargs):
                if Path(path) == fifo:
                    fifo.unlink()
                    os.mkfifo(fifo)
                return real_open(path, flags, *args, **kwargs)

            with patch("install.os.open", side_effect=swap_to_fifo):
                self.assertFalse(same_tree(a, b))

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

    def _seed_repo(self):
        repo = self.home / "repo"
        skills = repo / "skills"
        good = skills / "good"
        good.mkdir(parents=True)
        (good / "SKILL.md").write_text("---\nname: good\ndescription: Good.\n---\n")
        return repo, skills

    def _run_repo(self, repo, skills, *cli_args, packs=None):
        args = ["install.py", "--home", str(self.home), *cli_args]
        with patch.multiple("install", REPO=repo, SKILLS=skills, PACKS=packs or (repo / "packs.json")), patch.object(
            sys, "argv", args
        ), patch("sys.stderr", io.StringIO()) as stderr:
            return main(), stderr.getvalue()

    def test_duplicate_manifest_json_keys_fail_cleanly(self):
        repo, skills = self._seed_repo()
        (repo / "harnesses.json").write_text('{"codex_only": [], "codex_only": ["good"]}')
        code, err = self._run_repo(repo, skills, "--only", "good")
        self.assertEqual(code, 2)
        self.assertIn("Stopped:", err)
        self.assertIn("duplicate JSON key 'codex_only'", err)
        (repo / "harnesses.json").write_text('{"codex_only": []}')
        (repo / "packs.json").write_text('{"packs": {"core": ["good"], "core": ["good"]}}')
        code, err = self._run_repo(repo, skills, "--only", "good")
        self.assertEqual(code, 2)
        self.assertIn("Stopped:", err)
        self.assertIn("duplicate JSON key 'core'", err)
        self.assertEqual(list(self.home.iterdir()), [repo])

    def test_symlink_manifests_fail_cleanly(self):
        repo, skills = self._seed_repo()
        live_h = self.home / "live-harnesses.json"
        live_h.write_text('{"codex_only": []}')
        live_p = self.home / "live-packs.json"
        live_p.write_text('{"packs": {"core": ["good"]}}')
        broken = self.home / "broken.json"
        for target in (live_h, broken):
            with self.subTest(manifest="harnesses.json", target=target.name):
                hp = repo / "harnesses.json"
                if hp.is_symlink() or hp.exists():
                    hp.unlink()
                hp.symlink_to(target)
                code, err = self._run_repo(repo, skills, "--only", "good")
                self.assertEqual(code, 2)
                self.assertIn("Stopped:", err)
                self.assertIn("symbolic link", err)
        (repo / "harnesses.json").unlink()
        (repo / "harnesses.json").write_text('{"codex_only": []}')
        for target in (live_p, broken):
            with self.subTest(manifest="packs.json", target=target.name):
                pp = repo / "packs.json"
                if pp.is_symlink() or pp.exists():
                    pp.unlink()
                pp.symlink_to(target)
                code, err = self._run_repo(repo, skills, "--only", "good", packs=pp)
                self.assertEqual(code, 2)
                self.assertIn("Stopped:", err)
                self.assertIn("symbolic link", err)
        self.assertFalse((self.home / ".agents").exists())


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

    def test_symlinked_antigravity_root_keeps_codex_only_in_agents(self):
        agents = self.home / ".agents/skills"
        agents.mkdir(parents=True)
        acp = agents / "acp"
        acp.symlink_to(REPO / "skills/acp")
        removed = agents / "removed-skill"
        removed.symlink_to(REPO / "skills/removed-skill")
        gemini = self.home / ".gemini/config/skills"
        gemini.parent.mkdir(parents=True)
        gemini.symlink_to(agents)
        for fd_ok in (True, False):
            for roots in ((install.ANTIGRAVITY, install.AGENTS), (install.ANTIGRAVITY,)):
                with self.subTest(fd_ok=fd_ok, roots=roots):
                    found = install_links.stale_links(self.home, {"acp"}, roots=roots, dir_fd_supported=fd_ok)
                    self.assertEqual([(e.name, e.root) for e in found], [("removed-skill", install.AGENTS)])
        pruned = self.run_install("--prune-only")
        self.assertEqual(pruned.returncode, 0, pruned.stderr)
        self.assertEqual(pruned.stdout.count("stale: "), 1)
        self.assertTrue(acp.is_symlink() and acp.resolve() == REPO / "skills/acp")
        self.assertFalse(removed.is_symlink())
        with tempfile.TemporaryDirectory() as other:
            oh = Path(other)
            og = oh / ".gemini/config/skills"
            og.mkdir(parents=True)
            (og / "acp").symlink_to(REPO / "skills/acp")
            self.assertEqual(
                [(e.name, e.root) for e in install_links.stale_links(oh, {"acp"}, roots=(install.ANTIGRAVITY,))],
                [("acp", install.ANTIGRAVITY)],
            )
            (oh / ".agents").mkdir()
            (oh / ".agents/skills").symlink_to(oh / "missing")
            self.assertEqual(
                [(e.name, e.root) for e in install_links.stale_links(oh, {"acp"}, roots=(install.ANTIGRAVITY,))],
                [("acp", install.ANTIGRAVITY)],
            )

    def test_malformed_manifest_json_fails_closed(self):
        repo, skills = self._seed_repo()
        for target, payload in (("harnesses.json", '{"codex_only": ['), ("harnesses.json", "[]"),
                                ("packs.json", '{"packs": {'), ("packs.json", "[]")):
            with self.subTest(target=target, payload=payload):
                (repo / "harnesses.json").write_text('{"codex_only": []}')
                (repo / "packs.json").write_text('{"packs": {"core": ["good"]}}')
                (repo / target).write_text(payload)
                code, err = self._run_repo(repo, skills, "--only", "good")
                self.assertEqual(code, 2)
                self.assertIn("Stopped:", err)
                self.assertFalse((self.home / ".agents").exists())
        agents = self.home / ".agents/skills"
        agents.mkdir(parents=True)
        stale = agents / "removed-skill"
        stale.symlink_to(skills / "removed-skill")
        (repo / "harnesses.json").write_text("{broken")
        code, err = self._run_repo(repo, skills, "--prune-only")
        self.assertEqual(code, 2)
        self.assertIn("Stopped:", err)
        self.assertTrue(stale.is_symlink())


if __name__ == "__main__":
    unittest.main()
