#!/usr/bin/env python3
"""Isolated unit tests for check_harness_health, HomeBoundary containment, and TOML parsing."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_harness_health as chh
import toml_lite
from harness_fs import ContainmentError, HomeBoundary

try:
    import tomllib
except ModuleNotFoundError:
    tomllib = None


class HarnessHealthTests(unittest.TestCase):
    def _setup_healthy_home(self, home: Path) -> tuple[Path, Path]:
        hooks_dir = home / ".agents/git-hooks"
        hooks_dir.mkdir(parents=True)
        pre_commit = hooks_dir / "pre-commit"
        pre_commit.write_text("#!/bin/sh\n\"$(dirname \"$0\")/check-staged-size\" || exit 1\n", encoding="utf-8")
        os.chmod(pre_commit, 0o755)
        pre_push = hooks_dir / "pre-push"
        pre_push.write_text("#!/bin/sh\nexec \"$(dirname \"$0\")/_chain\" \"$@\"\n", encoding="utf-8")
        os.chmod(pre_push, 0o755)

        agents_dir = home / ".agents"
        (agents_dir / "AGENTS.md").write_text("# Global rules\nPlain English only.\n", encoding="utf-8")
        (home / ".codex").mkdir(parents=True)
        (home / ".codex/AGENTS.md").symlink_to(agents_dir / "AGENTS.md")
        (home / ".codex/config.toml").write_text(
            '[mcp_servers.codegraph]\ncommand = "codegraph"\nenabled = true\n'
            '[mcp_servers.qmd]\ncommand = "qmd"\n'
            '[mcp_servers.off]\ncommand = "off"\nenabled = false\n',
            encoding="utf-8",
        )

        (home / ".claude").mkdir(parents=True)
        (home / ".claude/settings.json").write_text(
            json.dumps({"enabledPlugins": {"pyright-lsp@official": True}}),
            encoding="utf-8",
        )
        (home / ".claude.json").write_text(
            json.dumps({"mcpServers": {"codegraph": {"command": "codegraph"}}}),
            encoding="utf-8",
        )

        skills_dir = home / ".agents/skills/demo"
        skills_dir.mkdir(parents=True)
        (skills_dir / "SKILL.md").write_text("---\nname: demo\ndescription: demo\n---\n", encoding="utf-8")

        bin_dir = home / "bin"
        bin_dir.mkdir()
        pyright_bin = bin_dir / "pyright-langserver"
        pyright_bin.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        os.chmod(pyright_bin, 0o755)
        return hooks_dir, bin_dir

    def _run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        script = Path(__file__).resolve().with_name("check_harness_health.py")
        return subprocess.run(
            [sys.executable, "-B", str(script), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_healthy_home_passes_all_checks(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            home = Path(td)
            hooks_dir, bin_dir = self._setup_healthy_home(home)
            results = chh.run_checks(home, hooks_path=str(hooks_dir), path_env=str(bin_dir))
            by_name = {r["check"]: r for r in results}
            self.assertEqual(by_name["global_hooks"]["status"], "pass")
            self.assertEqual(by_name["skill_symlinks"]["status"], "pass")
            self.assertEqual(by_name["rule_budgets"]["status"], "pass")
            self.assertEqual(by_name["mcp_counts"]["status"], "pass")
            self.assertEqual(by_name["mcp_counts"]["counts"], {"claude": 1, "codex": 2})
            self.assertEqual(by_name["lsp_binaries"]["status"], "pass")

    def test_lefthook_trailing_comment_and_dangling_explicit_pre_push(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            home = Path(td)
            hooks_dir, _ = self._setup_healthy_home(home)
            (hooks_dir / "pre-commit").write_text("#!/bin/sh\nLEFTHOOK_VERBOSE=0\necho lefthook\n", encoding="utf-8")
            self.assertEqual(chh.check_global_hooks(home, str(hooks_dir))["status"], "fail")

            (hooks_dir / "pre-commit").write_text("#!/bin/sh\nexit 0 # check-staged-size\n", encoding="utf-8")
            self.assertEqual(chh.check_global_hooks(home, str(hooks_dir))["status"], "warn")
            (hooks_dir / "pre-commit").write_text("#!/bin/sh\nexit 0;# check-staged-size\n", encoding="utf-8")
            self.assertEqual(chh.check_global_hooks(home, str(hooks_dir))["status"], "warn")

            (hooks_dir / "pre-commit").write_text("#!/bin/sh\n\"$(dirname \"$0\")/check-staged-size\" || exit 1\n", encoding="utf-8")
            (hooks_dir / "pre-push").unlink()
            (hooks_dir / "pre-push").symlink_to(home / "nonexistent-push")
            self.assertEqual(chh.check_global_hooks(home, str(hooks_dir))["status"], "fail")

            (home / "real-push").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            os.chmod(home / "real-push", 0o755)
            (hooks_dir / "pre-push").unlink()
            (hooks_dir / "pre-push").symlink_to("~/real-push")
            (home / ".gitconfig").write_text(f"[core]\n\thooksPath = {hooks_dir}\n", encoding="utf-8")
            self.assertEqual(chh.check_global_hooks(home, None)["status"], "fail")

    def test_git_include_xdg_relative_symlink_dir_and_external_include_guard(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            home = root / "home"
            outside = root / "outside"
            home.mkdir()
            outside.mkdir()
            self._setup_healthy_home(home)

            dotfiles = home / "dotfiles/hooks"
            dotfiles.mkdir(parents=True)
            (dotfiles / "pre-commit").write_text("#!/bin/sh\n\"$(dirname \"$0\")/check-staged-size\"\n", encoding="utf-8")
            os.chmod(dotfiles / "pre-commit", 0o755)
            (home / ".agents/git-hooks/pre-push").unlink()
            (home / ".agents/git-hooks/pre-commit").unlink()
            (home / ".agents/git-hooks").rmdir()
            (home / ".agents/git-hooks").symlink_to("../dotfiles/hooks")
            (home / "extra.inc").write_text("[core]\n\thooksPath = ~/.agents/git-hooks\n", encoding="utf-8")
            (home / ".gitconfig").write_text("[include]\n\tpath = extra.inc\n", encoding="utf-8")
            res = chh.check_global_hooks(home, None)
            self.assertEqual(res["status"], "pass")
            self.assertIn("pre-push absent", res["detail"])

            (outside / "ext.cfg").write_text("[core]\n\thooksPath = ~/.agents/other\n", encoding="utf-8")
            (home / ".gitconfig").write_text(
                f"[include]\n\tpath = {outside / 'ext.cfg'}\n[core]\n\thooksPath = ~/.agents/git-hooks\n",
                encoding="utf-8",
            )
            self.assertEqual(chh.check_global_hooks(home, None)["status"], "fail")

            (home / ".gitconfig").write_text(f"[include] path = {outside / 'ext.cfg'}\n", encoding="utf-8")
            self.assertEqual(chh.check_global_hooks(home, None)["status"], "fail")

            (home / ".gitconfig").write_text(f"[include]\npath = \\\n{outside / 'ext.cfg'}\n", encoding="utf-8")
            self.assertEqual(chh.check_global_hooks(home, None)["status"], "fail")

            (home / ".gitconfig").unlink()
            (home / "dotfiles/git").mkdir(parents=True)
            (home / "dotfiles/git/cfg").write_text("[include]\n\tpath = ../../extra.inc\n", encoding="utf-8")
            (home / ".config/git").mkdir(parents=True)
            (home / ".config/git/config").symlink_to("../../dotfiles/git/cfg")
            self.assertEqual(chh.check_global_hooks(home, None)["status"], "pass")

            (home / ".config/git/config").unlink()
            (home / ".config/git/config").write_text("[core]\n\thooksPath = ~/.agents/missing-hooks\n", encoding="utf-8")
            self.assertEqual(chh.check_global_hooks(home, None)["status"], "fail")

            (home / "sub_lnk").symlink_to(outside)
            (home / ".config/git/config").write_text("[include]\n\tpath = ../../sub_lnk/../ext.cfg\n", encoding="utf-8")
            self.assertEqual(chh.check_global_hooks(home, None)["status"], "fail")

            (home / ".config/git/config").write_text(f'[include]\n\tpath = "/out"{outside / "ext.cfg"}\n', encoding="utf-8")
            self.assertEqual(chh.check_global_hooks(home, None)["status"], "fail")

            (home / ".config/git/config").write_bytes(
                f'\ufeff[include]\n\tpath = {outside / "ext.cfg"}\n'.encode("utf-8")
            )
            self.assertEqual(chh.check_global_hooks(home, None)["status"], "fail")

            (home / 'inc"').write_text(f'[include]\n\tpath = {outside / "ext.cfg"}\n', encoding="utf-8")
            (home / ".config/git/config").write_text('[include]\n\tpath = ../../inc\\"#x\n', encoding="utf-8")
            self.assertEqual(chh.check_global_hooks(home, None)["status"], "fail")

            (home / ".config/git/config").write_text("[include]\n\tpath = %(prefix)/etc/gitconfig\n", encoding="utf-8")
            self.assertEqual(chh.check_global_hooks(home, None)["status"], "fail")

            (home / ".config/git/a\x0cb").symlink_to(outside / "ext.cfg")
            (home / ".config/git/config").write_text("[include]\n\tpath = a\x0cb\n", encoding="utf-8")
            self.assertEqual(chh.check_global_hooks(home, None)["status"], "fail")

            (home / ".config/git/config").write_text("[include]\n\tpath = config\n", encoding="utf-8")
            self.assertEqual(chh.check_global_hooks(home, None)["status"], "fail")

            (home / "sub_a").mkdir()
            (home / "sub_b").mkdir()
            (home / "shared.inc").write_text("[include]\n\tpath = target.cfg\n", encoding="utf-8")
            (home / "sub_a/shared.inc").symlink_to("../shared.inc")
            (home / "sub_b/shared.inc").symlink_to("../shared.inc")
            (home / "sub_a/target.cfg").write_text("[user]\n\tname = A\n", encoding="utf-8")
            (home / "sub_b/target.cfg").symlink_to(outside / "ext.cfg")
            (home / ".config/git/config").write_text(
                "[include]\n\tpath = ../../sub_a/shared.inc\n[include]\n\tpath = ../../sub_b/shared.inc\n",
                encoding="utf-8",
            )
            self.assertEqual(chh.check_global_hooks(home, None)["status"], "fail")

            (home / ".config/git/config").write_text("[core]\n\thooksPath = .githooks\n", encoding="utf-8")
            self.assertEqual(chh.check_global_hooks(home, None)["status"], "warn")

    def test_valid_and_broken_skill_dir_symlinks_across_five_folders(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            home = Path(td)
            self._setup_healthy_home(home)
            (home / ".claude/skills").symlink_to(home / ".agents/skills")
            (home / ".codex/skills").symlink_to("../.agents/skills")
            self.assertEqual(chh.check_skill_symlinks(home)["status"], "pass")

            gem_cfg = home / ".gemini/config/skills"
            gem_cfg.mkdir(parents=True)
            (gem_cfg / "dangling").symlink_to(home / "nonexistent")
            res = chh.check_skill_symlinks(home)
            self.assertEqual(res["status"], "fail")
            self.assertIn(".gemini/config/skills/dangling", res["broken"])

            (gem_cfg / "dangling").unlink()
            (home / ".claude/skills").unlink()
            (home / ".claude/skills").symlink_to(home / "missing_dir")
            self.assertEqual(chh.check_skill_symlinks(home)["status"], "fail")

    def test_rule_budgets_includes_double_slash_tilde_anchor_and_duplicates(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            home = root / "home"
            outside = root / "outside"
            home.mkdir()
            outside.mkdir()
            self._setup_healthy_home(home)

            with HomeBoundary(home) as hb:
                with self.assertRaises(ContainmentError):
                    hb.rel_from_home("~//etc/passwd")

            (home / ".agents/mid.md").write_text("---\ntrigger: always_on\n---\n" + ("m" * 12_500), encoding="utf-8")
            (home / ".agents/AGENTS.md").write_text(
                "See @mid.md.\n```\n@[f](mid.md)\n```\nInline `@[c](mid.md)`.\n@[a](mid.md#sec)\n@[b](~/.agents/mid.md)\n",
                encoding="utf-8",
            )
            res = chh.check_rule_budgets(home)
            self.assertEqual(res["status"], "fail")
            self.assertGreater(res["bytes"], chh.ANTIGRAVITY_BYTE_CAP)

            (home / ".agents/AGENTS.md").write_text("@[a](mid.md#sec)\n", encoding="utf-8")
            res2 = chh.check_rule_budgets(home)
            self.assertEqual(res2["status"], "pass")
            self.assertEqual(res2["bytes"], 12_501)

            (outside / "ext.md").write_text("secret\n", encoding="utf-8")
            (home / ".agents/rule_lnk").symlink_to(outside)
            (home / ".agents/AGENTS.md").write_text("@[esc](rule_lnk/../ext.md)\n", encoding="utf-8")
            self.assertEqual(chh.check_rule_budgets(home)["status"], "fail")

            (home / ".agents/AGENTS.md").write_text("@[esc](~//etc/passwd)\n", encoding="utf-8")
            self.assertEqual(chh.check_rule_budgets(home)["status"], "fail")

            (home / ".agents/AGENTS.md").unlink()
            (home / ".agents/AGENTS.md").symlink_to(outside / "ext.md")
            self.assertEqual(chh.check_rule_budgets(home)["status"], "fail")

            (home / ".agents/AGENTS.md").unlink()
            (home / ".agents/AGENTS.md").write_text("- item\n  - sub\n\n    ```md\n    @[x](mid.md)\n    ```\n", encoding="utf-8")
            self.assertEqual(chh.check_rule_budgets(home)["status"], "pass")

            (home / ".agents/AGENTS.md").unlink()
            (home / ".codex/AGENTS.md").unlink()
            os.mkfifo(home / ".codex/AGENTS.md", 0o600)
            self.assertEqual(chh.check_rule_budgets(home)["status"], "fail")
            (home / ".codex/AGENTS.md").unlink()
            (home / ".agents/AGENTS.md").write_text("# Global rules\n", encoding="utf-8")
            (home / ".codex/AGENTS.md").symlink_to(home / ".agents/AGENTS.md")

    def test_fifo_guards_and_unreadable_paths_fail_gracefully(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            home = root / "home"
            home.mkdir()
            self._setup_healthy_home(home)

            fifo_bin = home / "bin/pyright-langserver"
            fifo_bin.unlink()
            os.mkfifo(fifo_bin, 0o755)
            os.chmod(fifo_bin, 0o755)
            self.assertEqual(chh.check_lsp_binaries(home, str(home / "bin"))["status"], "fail")

            (home / ".claude.json").unlink()
            os.mkfifo(home / ".claude.json", 0o600)
            self.assertEqual(chh.check_mcp_counts(home)["status"], "fail")

            (home / ".codex/AGENTS.md").unlink()
            os.mkfifo(home / ".codex/AGENTS.md", 0o600)
            self.assertEqual(chh.check_rule_budgets(home)["status"], "fail")

            if os.geteuid() != 0:
                (home / ".claude.json").unlink()
                (home / ".claude.json").write_text("{}", encoding="utf-8")
                (home / ".codex/AGENTS.md").unlink()
                (home / ".agents/AGENTS.md").chmod(0o000)
                (home / ".claude").chmod(0o000)
                try:
                    proc = self._run_cli("--home", str(home), "--json")
                    self.assertEqual(proc.returncode, 1)
                    payload = json.loads(proc.stdout)
                    by_name = {c["check"]: c for c in payload["checks"]}
                    self.assertEqual(by_name["rule_budgets"]["status"], "fail")
                    self.assertEqual(by_name["lsp_binaries"]["status"], "fail")
                finally:
                    (home / ".agents/AGENTS.md").chmod(0o644)
                    (home / ".claude").chmod(0o755)

                blocked = root / "blocked_home"
                blocked.mkdir()
                blocked.chmod(0o000)
                try:
                    self.assertEqual(self._run_cli("--home", str(blocked)).returncode, 2)
                finally:
                    blocked.chmod(0o755)

    def test_malformed_json_nested_types_and_deep_recursion_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            home = Path(td)
            self._setup_healthy_home(home)
            for payload in ('{"mcpServers": {"bad": 123}}', '{"mcpServers": {"n": {"disabled": null}}}', "[" * 1500 + "]" * 1500):
                (home / ".claude.json").write_text(payload, encoding="utf-8")
                self.assertEqual(chh.check_mcp_counts(home)["status"], "fail", payload[:40])
            (home / ".claude/settings.json").write_text('{"enabledPlugins": {"pyright-lsp": "yes"}}', encoding="utf-8")
            self.assertEqual(chh.check_lsp_binaries(home, "")["status"], "fail")

    def test_toml_lite_strict_rules_and_error_parity(self) -> None:
        sample = (
            'mcp_servers.dotted.command = "x"\n'
            'ts = [1979-05-27 07:32:00Z, 1979-05-27T07:32:00.5Z, 1979-05-27T07:32:00.12Z, '
            '1979-05-27T07:32:00.1234Z, 1979-05-27T07:32:00.12345Z]\n'
            '[plugins."demo@market"]\n'
            'enabled = false\n'
            '[mcp_servers."a\\"b"]\n'
            'command = "demo"\n'
            'note = """\n[mcp_servers.fake]\nenabled = true\n"""\n'
            "literal = '''\n[unrelated]\n'''\n"
            'enabled = false\n'
            '[mcp_servers.inline]\n'
            'env = { K = "v" }\n'
            "'enabled' = false\n"
            '[[skills.config]]\n'
            'enabled = false\n'
            '[a.b.c]\n'
            'x = 1\n'
            '[a]\n'
            'b.d = 2\n'
            '[a.b.e]\n'
            'z = 3\n'
        )
        parsed = toml_lite.loads(sample)
        self.assertEqual(parsed["ts"][0], "1979-05-27 07:32:00Z")
        if tomllib is not None:
            got = json.loads(json.dumps(tomllib.loads(sample), default=str))
            self.assertEqual(parsed, {**got, "ts": parsed["ts"]})
        with mock.patch.object(chh, "_tomllib", None):
            with tempfile.TemporaryDirectory() as td:
                home = Path(td)
                self._setup_healthy_home(home)
                (home / ".codex/config.toml").write_text(sample, encoding="utf-8")
                res = chh.check_mcp_counts(home)
                self.assertEqual((res["status"], res["counts"]["codex"]), ("pass", 1))

                bad_cases = (
                    '[mcp_servers.a]\ncommand = \n[broken\n',
                    '[mcp_servers.a]\ncommand = "x"\n[mcp_servers.a]\nargs = []\n',
                    'a.b = 1\n[a]\n',
                    'a = { b = 1 }\na.c = 2\n',
                    'a = []\n[[a]]\n',
                    '[[a.b]]\n[a]\nb.c = 1\n',
                    '[a.b.c]\nx = 1\n[a]\nb.y = 2\n[a.b]\nz = 3\n',
                    's = "\\u1_23"\n',
                    'd = 1979-13-40\n',
                    't = 25:00:00\n',
                    'c = "x" # bad\x01\n',
                )
                for bad in bad_cases:
                    with self.assertRaises(ValueError, msg=bad):
                        toml_lite.loads(bad)
                    (home / ".codex/config.toml").write_text(bad, encoding="utf-8")
                    self.assertEqual(chh.check_mcp_counts(home)["status"], "fail", bad)


if __name__ == "__main__":
    unittest.main()
