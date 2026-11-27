"""Contract and planted-defect regression tests for context_inventory.py."""

from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

SCRIPTS_DIR = Path(os.environ.get("RETRO_SCRIPTS_DIR", Path(__file__).resolve().parent))
SCRIPT = SCRIPTS_DIR / "context_inventory.py"
sys.path.insert(0, str(SCRIPTS_DIR))

import context_inventory  # noqa: E402
import repo_controls  # noqa: E402


GIT_ENV = {
    **os.environ,
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@localhost",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@localhost",
}


def git(repo: Path, *args: str) -> str:
    proc = subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True, env=GIT_ENV)
    return proc.stdout.strip()


def put(repo: Path, rel: str, text: str) -> None:
    (repo / rel).parent.mkdir(parents=True, exist_ok=True)
    (repo / rel).write_text(text, encoding="utf-8")


def commit_all(repo: Path) -> None:
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "init")


def init_repo(repo: Path) -> None:
    repo.mkdir(parents=True, exist_ok=True)
    git(repo, "init", "-q", "-b", "main")


class ContextInventoryTests(unittest.TestCase):
    def run_inventory(self, repo: Path, *extra: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--repo", str(repo), "--ref", "HEAD", *extra],
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )

    def test_chain_reads_the_ref_and_one_file_per_directory(self) -> None:
        repo = self.build({})
        put(repo, "AGENTS.md", "r" * 100)
        put(repo, "sub/AGENTS.override.md", "o" * 40)
        put(repo, "sub/AGENTS.md", "a" * 900)
        commit_all(repo)
        put(repo, "AGENTS.md", "r" * 50_000)
        proc = self.run_inventory(repo, "--codex-max-bytes", "150")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        chains = {c["dir"]: c for c in json.loads(proc.stdout)["codex_chains"]}
        self.assertEqual(chains["sub"]["files"], ["AGENTS.md", "sub/AGENTS.override.md"])
        self.assertEqual(chains["sub"]["bytes"], 100 + 2 + 40)
        self.assertEqual(chains["sub"]["status"], "near")
        self.assertEqual(chains["."]["status"], "ok")

    def test_negative_codex_max_bytes_is_rejected_and_zero_disables(self) -> None:
        """Planted-defect regression: a negative value must fail, and 0 must disable instead of falling back."""
        repo = self.build({})
        put(repo, "AGENTS.md", "hello\n")
        commit_all(repo)
        self.assertNotEqual(self.run_inventory(repo, "--codex-max-bytes", "-10").returncode, 0)
        data = self.inventory(repo, "--codex-max-bytes", "0")
        self.assertEqual((data["limits"]["codex_project_doc_max_bytes"], data["limits"]["codex_limit_source"]),
                         (0, "disabled by argument"))
        self.assertEqual([(c["status"], c["percent_of_limit"]) for c in data["codex_chains"]], [("disabled", None)])

    def test_codex_limit_reads_only_whole_toml_integers(self) -> None:
        good = {"32_768": 32768, "+10 # note": 10, "0x8_000": 32768, "0o10": 8, "0b101": 5}
        bad = ("10abc", "10 20", "1__0", "_10", "010", "-5", "0X10", "1.5", '"10"', "")
        for text, want in [*good.items(), *((t, None) for t in bad)]:
            tree = SimpleNamespace(text=lambda _, t=text: f"project_doc_max_bytes = {t}\nother = 1\n")
            cfg = context_inventory.codex_config(tree, None, [])
            self.assertEqual(cfg["limit"], 32 * 1024 if want is None else want, text)
            self.assertEqual("not a non-negative TOML integer" in cfg["limit_source"], want is None, text)

    def test_git_check_ignore_error_is_not_swallowed(self) -> None:
        """Planted-defect regression: git check-ignore exit > 1 must fail rather than report gitignored=False."""
        repo = self.build({})
        root = repo.parent
        put(repo, "AGENTS.md", "See [missing](docs/nope.md).\n")
        commit_all(repo)
        put(repo, "second.txt", "2\n")
        commit_all(repo)

        fake_bin = root / "bin"
        fake_bin.mkdir()
        real_git = subprocess.run(["which", "git"], capture_output=True, text=True, check=True).stdout.strip()
        wrapper = fake_bin / "git"
        wrapper.write_text(f"#!/bin/sh\ncase \" $* \" in *\" check-ignore \"*) echo fatal >&2; exit 128;; esac\n"
                           f"exec {real_git} \"$@\"\n", encoding="utf-8")
        wrapper.chmod(wrapper.stat().st_mode | stat.S_IXUSR)
        env = {**os.environ, "PATH": f"{fake_bin}:{os.environ.get('PATH', '/usr/bin:/bin')}"}
        proc = self.run_inventory(repo, env=env)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("check-ignore failed", proc.stderr)
        other = self.run_inventory(repo, "--ref", "HEAD~1", env=env)
        self.assertEqual(other.returncode, 0, other.stderr)
        found = json.loads(other.stdout)["missing_paths"]
        self.assertEqual([i["gitignored"] for i in found["items"]], [None])
        self.assertIn("gitignore status omitted for non-HEAD ref", found["note"])

    def test_claude_chains_imports_hop_limit_missing_and_code_ignore(self) -> None:
        repo = self.build({})
        put(repo, "CLAUDE.md", "Load @docs/h1.md and @docs/missing.md.\nIgnore `@scope/pkg` and:\n"
                               "```\n@docs/not_imported.md\n```\n")
        for i in range(1, 5):
            put(repo, f"docs/h{i}.md", f"@h{i + 1}.md")
        put(repo, "docs/h5.md", "leaf")
        put(repo, "sub/CLAUDE.md", "x" * 40_005)
        commit_all(repo)

        proc = self.run_inventory(repo)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        chains = {c["dir"]: c for c in data["claude_chains"]}
        root_chain = chains["."]
        self.assertEqual(root_chain["reads"], "claude-md")
        self.assertEqual(
            root_chain["missing_imports"],
            [{"source": "CLAUDE.md", "target": "docs/missing.md"}],
        )
        self.assertEqual(
            root_chain["imports_past_hop_limit"],
            [{"source": "docs/h4.md", "target": "docs/h5.md"}],
        )
        sub_files = {f["path"]: f for f in chains["sub"]["files"]}
        self.assertTrue(sub_files["sub/CLAUDE.md"]["on_demand_over_char_cut"])

    def test_missing_paths_escaping_symlinks_skill_mirrors_and_ancestor_index(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp).resolve()
            (parent / ".codegraph").mkdir()
            git(parent, "init", "-q", "-b", "main")
            (parent / "seed.txt").write_text("1\n", encoding="utf-8")
            git(parent, "add", "seed.txt")
            git(parent, "commit", "-qm", "parent")

            repo = parent / "child_repo"
            init_repo(repo)
            put(repo, ".gitignore", "src/ignored.py\n")
            put(repo, "src/real.py", "x = 1\n")
            put(repo, "AGENTS.md",
                "See [broken](missing.md), [link](escape_link.md), and `src/ignored.py` and `src/gone.py`.\n")
            os.symlink("../../outside.md", repo / "escape_link.md")
            os.symlink("/etc/passwd", repo / "abs_link.md")
            skill_body = "---\nname: demo\ndescription: Demo skill\n---\n\nBody text here.\n"
            put(repo, ".agents/skills/demo/SKILL.md", skill_body)
            put(repo, ".claude/skills/demo/SKILL.md", skill_body)
            commit_all(repo)

            proc = self.run_inventory(repo)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            data = json.loads(proc.stdout)

            missing = {(m["target"], m["kind"]): m["gitignored"] for m in data["missing_paths"]["items"]}
            self.assertEqual(missing[("missing.md", "link")], False)
            self.assertIsNone(missing[("escape_link.md", "link")])
            self.assertEqual(missing[("src/ignored.py", "code_span")], True)
            self.assertEqual(missing[("src/gone.py", "code_span")], False)

            self.assertEqual(data["skills"]["count"], 1)
            self.assertEqual(len(data["skills"]["mirrors"]), 1)
            index, above = data["code_index"], data["code_index"]["nearest_ancestor_index"]
            self.assertEqual(index["in_this_checkout"], [])
            self.assertEqual((above["levels_up"], above["indexes"]), (1, [".codegraph"]))

    def inventory(self, repo: Path, *extra: str) -> dict:
        proc = self.run_inventory(repo, *extra)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads(proc.stdout)

    def build(self, files: dict[str, str]) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        repo = Path(tmp.name) / "repo"
        init_repo(repo)
        for rel, text in files.items():
            put(repo, rel, text)
        return repo

    def test_unborn_head_with_explicit_ref_still_reports(self) -> None:
        """Planted-defect regression: an orphan branch has no HEAD commit, which must not abort a --ref run."""
        repo = self.build({"AGENTS.md": "See [gone](docs/gone.md).\n"})
        commit_all(repo)
        git(repo, "checkout", "-q", "--orphan", "unborn")
        data = self.inventory(repo, "--ref", "main")
        self.assertEqual((data["ref"], data["code_index"]["this_checkout"]), ("main", {"head": None}))
        self.assertIsNone(data["missing_paths"]["items"][0]["gitignored"])

    def test_dotdot_after_symlinks_and_spaced_targets(self) -> None:
        named = "[a](link/../secret.md) [b](docs/secret.md) [c](docs/no.md) [d](out/x.md) [e](odd/y)\n"
        repo = self.build({"AGENTS.md": named, "CLAUDE.md": "@link/../secret.md @link/../k `link/../secret.md`\n", "secret.md": "s",
                           "deep/er/x": "x", "deep/k": "k", "my docs/x": "x", ".gitignore": "my docs/secret.md\n"})
        for name, target in (("link", "deep/er"), ("docs", "my docs"), ("out", "../out"), ("odd", ":!x")):
            os.symlink(target, repo / name)
        commit_all(repo)
        data = self.inventory(repo)
        found = {(i["target"], i["kind"]): i["gitignored"] for i in data["missing_paths"]["items"]}
        self.assertEqual(found, {("link/../secret.md", "link"): False, ("link/../secret.md", "code_span"): False,
                                 ("docs/secret.md", "link"): True, ("docs/no.md", "link"): False,
                                 ("out/x.md", "link"): None, ("odd/y", "link"): False})
        self.assertIn("cannot be followed", data["missing_paths"]["note"])
        chain = data["claude_chains"][0]
        self.assertEqual([m["target"] for m in chain["missing_imports"]], ["deep/secret.md"])
        self.assertEqual([f["path"] for f in chain["files"]], ["CLAUDE.md", "deep/k"])

    def test_codex_limit_zero_disables_chains_without_dividing(self) -> None:
        repo = self.build({".codex/config.toml": "project_doc_max_bytes = 0\n", "AGENTS.md": "x\n"})
        commit_all(repo)
        data = self.inventory(repo)
        self.assertEqual(data["limits"]["codex_project_doc_max_bytes"], 0)
        self.assertEqual(data["limits"]["codex_limit_source"], "disabled by .codex/config.toml")
        self.assertEqual([(c["status"], c["percent_of_limit"]) for c in data["codex_chains"]], [("disabled", None)])

    def test_claude_agents_md_hidden_unicode_and_symlinked_skill(self) -> None:
        skill = "---\nname: d\ndescription: d\n---\n\nBody.\n"
        repo = self.build({".claude/AGENTS.md": "a\u200bb\U000e0041\n", ".agents/skills/d/SKILL.md": skill})
        (repo / ".claude/skills/d").mkdir(parents=True)
        os.symlink("../../../.agents/skills/d/SKILL.md", repo / ".claude/skills/d/SKILL.md")
        commit_all(repo)
        data = self.inventory(repo)
        chain = data["claude_chains"][0]
        self.assertEqual([c["dir"] for c in data["claude_chains"]], ["."])
        self.assertEqual(chain["reads"], "agents-md")
        self.assertEqual((chain["files"][0]["launch_loaded"], chain["files"][0]["hidden_unicode"]), (True, 2))
        self.assertEqual(data["hidden_unicode"], {".claude/AGENTS.md": 2})
        self.assertEqual(data["skills"]["count"], 1)
        self.assertEqual(data["skills"]["mirrors"],
                         [{"path": ".claude/skills/d/SKILL.md", "mirror_of": ".agents/skills/d/SKILL.md"}])

    def test_claude_agents_fallback_is_chosen_at_the_root_then_per_directory(self) -> None:
        def chains(*paths: str) -> dict:
            repo = self.build({p: "x\n" for p in paths})
            commit_all(repo)
            found = self.inventory(repo)["claude_chains"]
            return {c["dir"]: (c["reads"], [f["path"] for f in c["files"]]) for c in found}

        mixed = chains("AGENTS.md", "sub/CLAUDE.md", "a/CLAUDE.md", "a/b/AGENTS.md")
        self.assertEqual(mixed["sub"], ("mixed", ["AGENTS.md", "sub/CLAUDE.md"]))
        self.assertEqual(mixed["a/b"], ("mixed", ["AGENTS.md", "a/CLAUDE.md", "a/b/AGENTS.md"]))
        self.assertEqual(chains("AGENTS.md", "s/AGENTS.md")["s"], ("agents-md", ["AGENTS.md", "s/AGENTS.md"]))
        self.assertEqual(chains("CLAUDE.md", "s/AGENTS.md")["s"], ("claude-md", ["CLAUDE.md"]))

    def test_import_cap_does_not_stop_traversal_and_long_fences_hide_imports(self) -> None:
        gone = "".join(f"@gone{i}.md\n" for i in range(160))
        repo = self.build({"CLAUDE.md": "````md\n```\n@fenced_gone.md\n```\n````\n" + gone + "@real.md\n",
                           "real.md": "@deep_gone.md\n"})
        commit_all(repo)
        chain = self.inventory(repo)["claude_chains"][0]
        self.assertIn("real.md", [f["path"] for f in chain["files"]])
        self.assertEqual(len(chain["missing_imports"]), 150)
        self.assertNotIn("fenced_gone.md", [m["target"] for m in chain["missing_imports"]])

    def test_imports_inherit_launch_or_on_demand_from_their_root(self) -> None:
        repo = self.build({})
        put(repo, "CLAUDE.md", "@docs/big.md and @docs/shared.md\n")
        put(repo, "docs/big.md", "x" * 50_000)
        put(repo, "docs/shared.md", "y" * 50_000)
        put(repo, "sub/CLAUDE.md", "@../docs/sub_big.md and @../docs/shared.md\n")
        put(repo, "docs/sub_big.md", "z" * 50_000)
        commit_all(repo)
        data = self.inventory(repo)
        chains = {c["dir"]: c for c in data["claude_chains"]}
        root = {f["path"]: f for f in chains["."]["files"]}
        sub = {f["path"]: f for f in chains["sub"]["files"]}
        for name in ("docs/big.md", "docs/shared.md"):
            self.assertTrue(root[name]["launch_loaded"], name)
            self.assertFalse(root[name]["on_demand_over_char_cut"], name)
        self.assertTrue(sub["docs/shared.md"]["launch_loaded"])
        self.assertFalse(sub["docs/shared.md"]["on_demand_over_char_cut"])
        self.assertFalse(sub["docs/sub_big.md"]["launch_loaded"])
        self.assertTrue(sub["docs/sub_big.md"]["on_demand_over_char_cut"])
        self.assertIn("200K", data["limits"]["claude_assumptions"])
        self.assertIn("repository root", data["limits"]["claude_assumptions"])

    def test_four_mib_cap_and_rule_char_cuts(self) -> None:
        repo = self.build({})
        put(repo, "CLAUDE.md", "c" * (4 * 1024 * 1024 + 1))
        put(repo, ".claude/rules/huge.md", "h" * (4 * 1024 * 1024 + 1))
        put(repo, ".claude/rules/small.md", "small\n")
        put(repo, ".claude/rules/scoped.md", "---\npaths: src/**\n---\n" + "s" * 40_001)
        put(repo, ".claude/rules/launch_big.md", "l" * 40_001)
        put(repo, "sub/.claude/rules/nested.md", "n" * 40_001)
        commit_all(repo)
        data = self.inventory(repo)
        root_file = data["claude_chains"][0]["files"][0]
        self.assertTrue(root_file["over_max_bytes"])
        self.assertFalse(root_file["on_demand_over_char_cut"])
        rules = data["claude_rules"]
        self.assertEqual(rules["over_max_bytes"], [".claude/rules/huge.md"])
        self.assertEqual(rules["path_scoped_over_char_cut"],
                         [".claude/rules/scoped.md", "sub/.claude/rules/nested.md"])
        self.assertEqual(rules["loaded_at_launch"], 3)
        items = {i["path"]: i for i in rules["items"]}
        self.assertEqual(items[".claude/rules/small.md"]["chars"], 6)
        self.assertFalse(items[".claude/rules/launch_big.md"]["over_char_cut"])

    def test_codex_fallback_names_come_from_top_level_config(self) -> None:
        repo = self.build({})
        put(repo, ".codex/config.toml",
            'project_doc_fallback_filenames = [\n  "TEAM.md", # primary\n  \'DOCS.md\', "../evil.md"\n]\n'
            "[profiles.x]\nproject_doc_max_bytes = 5\n")
        put(repo, "TEAM.md", "team rules\n")
        commit_all(repo)
        data = self.inventory(repo)
        limits = data["limits"]
        self.assertEqual(limits["codex_fallback_filenames"], ["TEAM.md", "DOCS.md"])
        self.assertIn("trusted project", limits["codex_fallback_source"])
        self.assertEqual(limits["codex_project_doc_max_bytes"], 32 * 1024)
        self.assertEqual(data["codex_chains"][0]["files"], ["TEAM.md"])
        given = self.inventory(repo, "--fallback", "OTHER.md")["limits"]
        self.assertEqual((given["codex_fallback_filenames"], given["codex_fallback_source"]),
                         (["OTHER.md"], "argument"))

    def test_repo_controls_lists_overrides_rules_nested_skill_roots_and_serena(self) -> None:
        repo = self.build({})
        for rel in ("AGENTS.override.md", "CLAUDE.local.md", ".claude/rules/a.md", ".agents/rules/b.md",
                    "pkg/.claude/rules/c.md", ".github/skills/s/SKILL.md", "pkg/.agent/skills/t/SKILL.md",
                    ".gemini/skills/u/SKILL.md", "docs/not-rules/x.md", ".gemini/settings.json",
                    "pkg/.vscode/tasks.json", "docs/tasks.json", "alias/.Gemini/Settings.json",
                    "alias/.Claude/Agents/sub/r.md", "alias/.Agent/Rules/d.md", "alias/Claude.MD",
                    "src/CheckoutX.ts", "alias/.Claude/Skills/v/SKILL.md", ".agents/hooks.json",
                    "alias/.Agents/MCP_Config.json", ".agents/rules.json"):
            put(repo, rel, "x\n")
        commit_all(repo)
        (repo / ".serena").mkdir()
        controls = repo_controls.repo_controls(repo, "HEAD")
        self.assertEqual(sorted(f["path"] for f in controls["instruction_files"]),
                         [".agents/rules/b.md", ".claude/rules/a.md", "AGENTS.override.md", "CLAUDE.local.md",
                          "alias/.Agent/Rules/d.md", "alias/Claude.MD", "pkg/.claude/rules/c.md"])
        self.assertNotIn("src/CheckoutX.ts", controls["control_files"])
        self.assertEqual(controls["control_files"],
                         [".agents/hooks.json", ".agents/rules.json", ".gemini/settings.json",
                          "alias/.Agents/MCP_Config.json", "alias/.Claude/Agents/sub/r.md",
                          "alias/.Gemini/Settings.json", "pkg/.vscode/tasks.json"])
        self.assertEqual(controls["skill_roots"],
                         [".gemini/skills", ".github/skills", "alias/.Claude/Skills", "pkg/.agent/skills"])
        self.assertTrue(controls["checkout_has_code_index"])

    def test_skill_roots_cover_agent_gemini_and_github_directories(self) -> None:
        repo = self.build({})
        for root, name in ((".gemini/skills", "g"), ("pkg/.agent/skills", "h"), (".github/skills", "i")):
            put(repo, f"{root}/{name}/SKILL.md", f"---\nname: {name}\ndescription: d\n---\n\nBody {name}.\n")
        commit_all(repo)
        self.assertEqual(self.inventory(repo)["skills"]["count"], 3)


if __name__ == "__main__":
    unittest.main()
