"""Regression tests for Antigravity rule includes and static command extraction."""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS_DIR = Path(os.environ.get("RETRO_SCRIPTS_DIR", Path(__file__).resolve().parent))
SCRIPT = SCRIPTS_DIR / "context_inventory.py"
sys.path.insert(0, str(SCRIPTS_DIR))

import collect_history
import context_inventory
import git_evidence
import retro_state
from test_context_inventory import commit_all, git, put

class ContextCommandsTests(unittest.TestCase):
    def build(self, files: dict[str, str]) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        repo = Path(tmp.name) / "repo"
        repo.mkdir(parents=True, exist_ok=True)
        git(repo, "init", "-q", "-b", "main")
        for rel, text in files.items():
            put(repo, rel, text)
        return repo

    def inventory(self, repo: Path, *extra: str) -> dict:
        proc = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--repo", str(repo), "--ref", "HEAD", *extra],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads(proc.stdout)

    def test_antigravity_skips_external_links_and_reports_skipped_includes(self) -> None:
        files = {f"docs/h{i}.md": f"@[n](h{i + 1}.md)\n" for i in range(1, 5)}
        files["docs/h5.md"] = "end\n"
        files["AGENTS.md"] = (
            "@[a](HTTPS://x.dev/a.md) @[b](mailto:a) @[c](/abs.md) @[d](~/x.md) @[e]() "
            "@[f](docs/gone.md) @[g](docs/h1.md) @docs/gone-too.md\n"
        )
        repo = self.build(files)
        commit_all(repo)
        item = self.inventory(repo)["antigravity_rules"]["files"][0]
        self.assertEqual((item["missing_includes"], item["includes_expanded"], item["external_includes"]), (1, 4, 5))
        self.assertEqual((item["skipped_depth"], item["skipped_budget"], item["incomplete_coverage"]), (1, 0, True))

    def test_antigravity_included_file_loses_frontmatter_and_is_scanned_for_hidden_unicode(self) -> None:
        repo = self.build({
            ".agents/rules/r.md": "---\ntrigger: always_on\n---\n@[a](../../docs/a.md)",
            "docs/a.md": "---\nx: 1\n---\nbody\u200b\n---\ntail\n",
        })
        commit_all(repo)
        data = self.inventory(repo)
        item = data["antigravity_rules"]["files"][0]
        kept = "---\ntrigger: always_on\n---\nbody\u200b\n---\ntail\n"
        self.assertEqual((item["bytes"], item["external_includes"], item["incomplete_coverage"]),
                         (len(kept.encode()), 0, False))
        self.assertEqual(data["hidden_unicode"], {"docs/a.md": 1})
        self.assertNotIn("included_files", data["antigravity_rules"])

    def test_antigravity_rule_files_need_a_valid_trigger(self) -> None:
        cases = {
            ".agents/rules/on.md": ("trigger: always_on", "always_on"),
            ".agents/rules/quoted.md": ('trigger: "model_decision" # why', "model_decision"),
            ".agents/rules/glob.md": ("trigger: 'glob'\r", "glob"),
            ".agent/rules/manual.md": ("trigger: manual", "manual"),
            ".agents/rules/case.md": ("trigger: Always_On", None),
            ".agents/rules/bad.md": ("trigger: sometimes", None),
            ".agents/rules/empty.md": ("trigger: # manual", None),
            ".agents/rules/nospace.md": ("trigger:always_on", None),
            ".agents/rules/nested.md": ("meta:\n  trigger: manual", None),
        }
        files = {path: f"---\n{head}\n---\nbody\n" for path, (head, _) in cases.items()}
        files[".agents/rules/body.md"] = "trigger: manual\n"
        files["AGENTS.md"] = "root\n"
        repo = self.build(files)
        commit_all(repo)
        data = self.inventory(repo)["antigravity_rules"]
        got = {f["path"]: (f["trigger"], f["discarded_missing_trigger"]) for f in data["files"]}
        want = {path: (value, value is None) for path, (_, value) in cases.items()}
        want |= {".agents/rules/body.md": (None, True), "AGENTS.md": (None, False)}
        self.assertEqual(got, want)
        self.assertEqual(sorted(data["discarded_missing_trigger"]), sorted(p for p, v in want.items() if v[1]))
        self.assertFalse(data["has_rules_json"])
        self.assertNotIn("rules.json", data["note"])

    def test_antigravity_detects_rules_json(self) -> None:
        for path in (".agents/rules.json", ".agent/rules.json"):
            repo = self.build({path: "{}\n"})
            commit_all(repo)
            data = self.inventory(repo)["antigravity_rules"]
            self.assertTrue(data["has_rules_json"], path)
            self.assertIn("rules.json is present", data["note"])

    def test_cd_prefix_absolute_links_and_clipped_targets(self) -> None:
        long_path = "docs/" + "x" * 200 + ".md"
        repo = self.build({
            "AGENTS.md": "Run `cd web && pnpm run dev`, `cd /abs && make nope` and `cd web && pnpm run ghost`.\n"
                         f"See [a](/etc/passwd) and [b]({long_path}).\n",
            "web/package.json": '{"scripts": {"dev": "x"}}',
            ".gitignore": long_path + "\n",
        })
        commit_all(repo)
        data = self.inventory(repo)
        self.assertEqual([(i["tool"], i["target"]) for i in data["missing_commands"]["items"]], [("pnpm", "ghost")])
        items = data["missing_paths"]["items"]
        self.assertEqual([(i["target"].endswith("[clipped]"), i["gitignored"]) for i in items], [(True, True)])

    def test_antigravity_cap_applies_after_include_expansion(self) -> None:
        repo = self.build({})
        put(repo, "AGENTS.md", "See [a](docs/a.md) and @[gone](docs/gone.md).\n")
        put(repo, "docs/a.md", "a" * 23_990)
        put(repo, ".agents/rules/r.md", "short rule @[a](../../docs/a.md)\n")
        put(repo, ".agents/rules/rootrel.md", "workspace path @[a](docs/a.md)\n")
        put(repo, ".agent/rules/legacy.md", "legacy @[a](../../docs/a.md)\n")
        put(repo, ".agents/rules/bare.md", "bare reference @docs/a.md\n")
        put(repo, ".agents/rules/plain.md", "plain\n")
        commit_all(repo)
        put(repo, "docs/b.md", "b")
        put(repo, "AGENTS.md", "@[a](docs/a.md) @[gone](docs/gone.md)\n")
        commit_all(repo)
        data = self.inventory(repo)
        files = {f["path"]: f for f in data["antigravity_rules"]["files"]}
        self.assertEqual(files[".agents/rules/plain.md"]["over_byte_cap"], False)
        bare = files[".agents/rules/bare.md"]
        self.assertEqual((bare["over_byte_cap"], bare["includes_expanded"]), (False, 0))
        self.assertTrue(files["AGENTS.md"]["over_byte_cap"])
        self.assertEqual(files["AGENTS.md"]["missing_includes"], 1)
        self.assertEqual(files["AGENTS.md"]["includes_expanded"], 1)
        self.assertTrue(files[".agents/rules/r.md"]["over_byte_cap"])
        rootrel = files[".agents/rules/rootrel.md"]
        self.assertEqual((rootrel["missing_includes"], rootrel["includes_expanded"], rootrel["over_byte_cap"]),
                         (1, 0, False))
        self.assertEqual(files[".agent/rules/legacy.md"]["includes_expanded"], 1)
        self.assertEqual(data["antigravity_rules"]["over_byte_cap"], ["AGENTS.md", ".agents/rules/r.md"])
        self.assertIn("20,000-token", data["limits"]["unmeasured"])

    def test_missing_commands_reads_makefile_and_package_json_statically(self) -> None:
        repo = self.build({})
        put(repo, "AGENTS.md",
            "Run `make test` or `make nope`, and `make -C sub other`.\n"
            "```sh\n$ make lint check\nnpm run build && pnpm run ghost -- --watch\nyarn run -s fmt\n```\n"
            "Ignore `npm run <script>` and `npm test`.\n")
        put(repo, "Makefile", ".PHONY: test lint\ntest:\n\techo ok\nlint check: test\n\techo lint\n")
        put(repo, "package.json", json.dumps({"scripts": {"build": "x", "fmt": "y"}}))
        marker = repo / "executed.txt"
        put(repo, "sub/AGENTS.md", f"Run `npm run build`.\n```sh\ntouch {marker}\n```\n")
        commit_all(repo)
        result = self.inventory(repo)["missing_commands"]
        found = {(i["source"], i["tool"], i["target"]) for i in result["items"]}
        self.assertEqual(found, {("AGENTS.md", "make", "nope"), ("AGENTS.md", "pnpm", "ghost")})
        self.assertFalse(marker.exists())
        self.assertIn("read-only static check", result["note"])

    def test_missing_commands_skips_includes_and_reports_absent_manifests(self) -> None:
        repo = self.build({})
        put(repo, "AGENTS.md", "Run `make anything` and `npm run lint`.\n")
        put(repo, "Makefile", "include rules.mk\n")
        commit_all(repo)
        items = self.inventory(repo)["missing_commands"]["items"]
        self.assertEqual([(i["tool"], i["target"]) for i in items], [("npm", "lint")])

    def test_oversized_blobs_are_skipped_before_cat_file_and_reported(self) -> None:
        cap = context_inventory.MAX_BLOB_BYTES
        repo = self.build({"AGENTS.md": "a" * (cap + 1), "big.md": "a" * (cap + 1), "one.md": "b" * 6, "two.md": "c" * 6})
        commit_all(repo)
        tree = context_inventory.Tree(repo, "HEAD")
        with mock.patch.object(context_inventory, "MAX_TOTAL_BLOB_BYTES", 10), \
                mock.patch.object(context_inventory, "blobs", wraps=context_inventory.blobs) as read:
            tree.load(["big.md", "one.md", "two.md", "big.md"])
            self.assertEqual((tree.text("big.md"), tree.text("one.md"), tree.text("two.md")), ("", "b" * 6, ""))
        requested = [oid for call in read.call_args_list for oid in call.args[1]]
        self.assertEqual(requested, [tree.entries["one.md"][1]])
        self.assertEqual(tree.skipped_oversized, [
            {"path": "big.md", "bytes": cap + 1, "reason": "exceeds_blob_cap"},
            {"path": "two.md", "bytes": 6, "reason": "exceeds_total_cap"},
        ])
        inv = self.inventory(repo)
        self.assertEqual(
            inv["skipped_oversized_files"],
            [{"path": "AGENTS.md", "bytes": cap + 1, "reason": "exceeds_blob_cap"}, tree.skipped_oversized[0]],
        )
        chain = inv["codex_chains"][0]
        self.assertTrue(chain.get("incomplete"))
        self.assertGreaterEqual(chain["bytes"], cap + 1)
        self.assertEqual(chain["status"], "over")
        with self.assertRaises(SystemExit):
            context_inventory.blobs(repo, [tree.entries["big.md"][1]])

    def test_symlinked_skill_directory_resolves_and_never_reaches_check_ignore_unresolved(self) -> None:
        skill = ("---\nname: a\ndescription: d\n---\n\nSee [ok](ref.md), `.claude/skills/a/ref.md`, "
                 "`.claude/skills/a/gone.md`, `.claude/skills/a/ignored.md` and `.claude/out/x.md`.\n")
        repo = self.build({".agents/skills/a/SKILL.md": skill, ".agents/skills/a/ref.md": "ref\n",
                           "AGENTS.md": "Read `.claude/skills/a/SKILL.md` and `.claude/skills/a/gone.md`.\n",
                           "CLAUDE.md": "@.claude/skills/a/ref.md @.claude/skills/a\n",
                           ".gitignore": ".agents/skills/a/ignored.md\n"})
        os.symlink("../.agents/skills", self.mkparent(repo, ".claude/skills"))
        os.symlink("../../outside", repo / ".claude/out")
        commit_all(repo)
        put(repo, "second.txt", "2\n")
        commit_all(repo)
        tree = context_inventory.Tree(repo, "HEAD")
        self.assertEqual(tree.resolve(".claude/skills/a/SKILL.md"), ".agents/skills/a/SKILL.md")
        self.assertEqual(tree.resolve_missing(".claude/skills/a/gone.md"), (".agents/skills/a/gone.md", False))
        self.assertEqual(tree.resolve_missing(".claude/out/x.md"), (None, False))
        data = self.inventory(repo)
        items = {i["target"]: i["gitignored"] for i in data["missing_paths"]["items"]}
        self.assertEqual(items, {".claude/skills/a/gone.md": False, ".claude/skills/a/ignored.md": True,
                                 ".claude/out/x.md": None})
        chain = data["claude_chains"][0]
        self.assertEqual([m["target"] for m in chain["missing_imports"]], [".claude/skills/a"])
        older = self.inventory(repo, "--ref", "HEAD~1")["missing_paths"]["items"]
        self.assertEqual({i["target"]: i["gitignored"] for i in older}, dict.fromkeys(items))

    def test_symlink_blobs_are_exempt_from_total_cap_and_oversized_links_mark_chains_incomplete(self) -> None:
        repo = self.build({"AGENTS.md": "a" * 20})
        os.symlink("AGENTS.md", repo / "CLAUDE.md")
        commit_all(repo)
        tree = context_inventory.Tree(repo, "HEAD")
        with mock.patch.object(context_inventory, "MAX_TOTAL_BLOB_BYTES", 20):
            tree.load(["AGENTS.md", "CLAUDE.md"])
            self.assertEqual(tree.text("CLAUDE.md"), "a" * 20)
        self.assertEqual(tree.skipped_oversized, [])
        os.symlink("AGENTS.md", repo / "two.md")
        commit_all(repo)
        tree, out = context_inventory.Tree(repo, "HEAD"), io.StringIO()
        with mock.patch.object(context_inventory, "MAX_TOTAL_LINK_BYTES", 9):
            tree.load(["CLAUDE.md", "two.md", "AGENTS.md"])
            with mock.patch.object(sys, "argv", ["x", "--repo", str(repo), "--ref", "HEAD"]), \
                    contextlib.redirect_stdout(out):
                context_inventory.main()
        self.assertEqual(tree.skipped_oversized, [{"path": "two.md", "bytes": 9, "reason": "exceeds_total_cap"}])
        self.assertEqual(json.loads(out.getvalue())["skipped_oversized_files"], [])

        repo = self.build({"AGENTS.md": "fallback\n", "sub/keep.txt": "k\n"})
        os.symlink("target-longer-than-cap.md", repo / "AGENTS.override.md")
        os.symlink("target-longer-than-cap.md", repo / "sub/CLAUDE.md")
        commit_all(repo)
        with mock.patch.object(context_inventory, "MAX_BLOB_BYTES", 10):
            tree = context_inventory.Tree(repo, "HEAD")
            codex = context_inventory.codex_chains(tree, ["AGENTS.override.md", "AGENTS.md"], 100, 0.9)
            claude = {c["dir"]: c for c in context_inventory.claude_chains(tree)}
        self.assertEqual([(c["files"], c.get("incomplete")) for c in codex], [(["AGENTS.override.md"], True)])
        self.assertTrue(claude["sub"].get("incomplete"))
        self.assertIn("sub/CLAUDE.md", [f["path"] for f in claude["sub"]["files"]])
        self.assertEqual({s["reason"] for s in tree.skipped_oversized}, {"exceeds_blob_cap"})

    def test_link_targets_keep_whitespace_and_resolve_left_to_right(self) -> None:
        repo = self.build({"real /f": "spaced", "real/f": "wrong", "deep/er/k": "k", "deep/f": "right", "f": "wrong"})
        links = {"spaced": "real ", "hop": "deep/er", "up": "hop/../f", "slash": "f/", "dot": "f/.",
                 "thru": "f/../real", "gone": "no/../f", "dirslash": "deep/", "loop": "loop/x"}
        for name, target in links.items():
            os.symlink(target, repo / name)
        commit_all(repo)
        tree = context_inventory.Tree(repo, "HEAD")
        self.assertEqual((tree.text("spaced/f"), tree.text("up")), ("spaced", "right"))
        self.assertEqual(tree.resolve("dirslash/f"), "deep/f")
        for name in ("slash", "dot", "thru", "gone", "loop"):
            self.assertIsNone(tree.resolve(name), name)

    def test_checkout_symlink_parent_omits_gitignore_status(self) -> None:
        repo = self.build({"AGENTS.md": "[a](docs/gone.md) [b](other.md)\n", "docs/keep.md": "k\n"})
        commit_all(repo)
        (repo / "docs").rename(repo.parent / "moved")
        os.symlink(repo.parent / "moved", repo / "docs")
        result = self.inventory(repo)["missing_paths"]
        self.assertEqual({i["target"]: i["gitignored"] for i in result["items"]},
                         {"docs/gone.md": None, "other.md": False})
        self.assertIn("under a checkout symlink", result["note"])

    def mkparent(self, repo: Path, rel: str) -> Path:
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        return repo / rel

    def test_collect_history_selects_commits_at_the_resolved_head(self) -> None:
        repo = self.build({"a.txt": "a\n"})
        commit_all(repo)
        argv = ["collect_history.py", "--repo", str(repo), "--ref", "main", "--no-gh"]
        with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(io.StringIO()), \
                mock.patch.object(collect_history, "select_commits",
                                  wraps=collect_history.select_commits) as select:
            self.assertEqual(collect_history.main(), 0)
        self.assertEqual(select.call_args.args[1], git(repo, "rev-parse", "main"))

    def test_repo_key_resolves_local_remotes_and_keeps_network_keys(self) -> None:
        first, second = self.build({"a.txt": "a\n"}), self.build({})
        for repo in (first, second):
            git(repo, "remote", "add", "origin", "../upstream.git")
        key = retro_state.repo_key(first)
        self.assertNotEqual(key, retro_state.repo_key(second))
        commit_all(first)
        linked = second.parent / "nested" / "linked"
        git(first, "worktree", "add", "-q", "--detach", str(linked))
        self.assertEqual(retro_state.repo_key(linked), key)
        (first / "sub").mkdir()
        self.assertEqual(retro_state.repo_key(first / "sub"), key)
        upstream = (first.parent / "upstream.git").resolve().as_posix()
        for url in (upstream, f"file://{upstream}", f"file://localhost{upstream}"):
            git(second, "remote", "set-url", "origin", url)
            self.assertEqual(retro_state.repo_key(second), key, url)
        network = hashlib.sha256(b"github.com/o/r").hexdigest()[:16]
        login = "git" + chr(64) + "github.com"
        for url in (f"{login}:o/r.git", f"ssh://{login}/o/r.git", "https://github.com/o/r"):
            git(second, "remote", "set-url", "origin", url)
            self.assertEqual(retro_state.repo_key(second), network, url)
        base = second.parent / "nested"
        work, split, store = base / "work", base / "split", base / "meta" / "store"
        store.parent.mkdir(parents=True)
        git(second, "init", "-q", f"--separate-git-dir={store}", str(work))
        git(work, "remote", "add", "origin", "../upstream.git")
        put(work, "w", "w")
        commit_all(work)
        git(work, "worktree", "add", "-q", "--detach", str(split))
        own = hashlib.sha256(store.resolve().as_posix().encode()).hexdigest()[:16]
        self.assertEqual([retro_state.repo_key(t) for t in (work, split)], [own] * 2)

        bare, tied = base / "bare" / ".git", base / "tied"
        git(first, "clone", "-q", "--bare", str(first), str(bare))
        git(bare, "remote", "set-url", "origin", "../upstream.git")
        git(bare, "worktree", "add", "-q", "--detach", str(tied), "main")
        near = f"local:{(bare.parent / 'upstream.git').resolve().as_posix()}".encode()
        self.assertEqual([retro_state.repo_key(t) for t in (bare, tied)],
                         [hashlib.sha256(near).hexdigest()[:16]] * 2)

    def test_git_evidence_log_calls_disable_signature_output(self) -> None:
        commands: list[list[str]] = []

        def fake_run(command: list[str], timeout: int = 60) -> tuple[int, str, str]:
            commands.append(command)
            return 0, "", ""

        sha = "a" * 40
        with mock.patch.object(git_evidence, "run", side_effect=fake_run):
            git_evidence.side_commits(Path("."), ["b" * 40, "c" * 40], sha)
            git_evidence.read_commits(Path("."), [sha])
        logs = [command for command in commands if command[3] == "log"]
        self.assertEqual(len(logs), 2)
        for command in logs:
            self.assertIn("--no-show-signature", command)


if __name__ == "__main__":
    unittest.main()
