"""Unit tests for conflict_context.py across planted Git conflict scenarios."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parent / "conflict_context.py"


def _git_env() -> dict[str, str]:
    """Return an isolated environment immune to user/system Git config."""
    env = os.environ.copy()
    env["GIT_CONFIG_GLOBAL"] = os.devnull
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["GIT_AUTHOR_NAME"] = "Test User"
    env["GIT_AUTHOR_EMAIL"] = "test@example.com"
    env["GIT_COMMITTER_NAME"] = "Test User"
    env["GIT_COMMITTER_EMAIL"] = "test@example.com"
    return env


class ConflictContextTests(unittest.TestCase):
    """Test suite verifying conflict extraction, fallbacks, clean checks, and guards."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.env = _git_env()

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _git(self, repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
        p = subprocess.run(["git", "-C", str(repo), *args], env=self.env, capture_output=True, text=True, check=False)
        if check and p.returncode != 0:
            self.fail(f"git {' '.join(args)} failed ({p.returncode}): {p.stderr}")
        return p

    def _init_repo(self, name: str, style: str = "merge") -> Path:
        repo = self.root / name
        repo.mkdir(parents=True, exist_ok=True)
        for cmd in (
            ("init",),
            ("symbolic-ref", "HEAD", "refs/heads/main"),
            ("config", "user.name", "Test User"),
            ("config", "user.email", "test@example.com"),
            ("config", "merge.conflictStyle", style),
        ):
            self._git(repo, *cmd)
        return repo

    def _commit(self, repo: Path, rel: str, data: str | bytes, msg: str) -> None:
        target = repo / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(data, bytes):
            target.write_bytes(data)
        else:
            target.write_text(data, encoding="utf-8")
        self._git(repo, "add", "--", rel)
        self._git(repo, "commit", "-m", msg)

    def _setup_conflict(
        self, name: str, rel: str, base: str | bytes, ours: str | bytes, theirs: str | bytes | None, style: str = "merge"
    ) -> Path:
        repo = self._init_repo(name, style)
        self._commit(repo, rel, base, "base")
        self._git(repo, "checkout", "-b", "feature")
        if theirs is None:
            self._git(repo, "rm", "--", rel)
            self._git(repo, "commit", "-m", "delete")
        else:
            self._commit(repo, rel, theirs, "theirs")
        self._git(repo, "checkout", "main")
        self._commit(repo, rel, ours, "ours")
        m = self._git(repo, "merge", "feature", check=False)
        self.assertNotEqual(m.returncode, 0, "Expected merge conflict")
        return repo

    def _cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-B", "-I", str(SCRIPT), *args],
            env=self.env, capture_output=True, text=True, check=False,
        )

    def test_standard_two_way_conflict(self) -> None:
        """Summary, bounded hunk/diff extraction, and --check-clean on a 2-way conflict."""
        repo = self._setup_conflict(
            "two_way", "app.py",
            "h1\nh2\nh3\na = 1\nb = 2\nc = 3\nd = 4\ne = 5\nf1\nf2\nf3\n",
            "h1\nh2\nh3\na = 100\nb = 200\nc = 300\nd = 400\ne = 500\nf1\nf2\nf3\n",
            "h1\nh2\nh3\na = 10\nb = 20\nc = 30\nd = 40\ne = 50\nf1\nf2\nf3\n",
        )
        summary = self._cli("--repo", str(repo), "--json")
        self.assertEqual(summary.returncode, 0, summary.stderr)
        sdata = json.loads(summary.stdout)
        self.assertEqual(sdata["operation"], "merge")
        self.assertEqual(sdata["unmerged_count"], 1)
        fsum = sdata["files"][0]
        self.assertEqual((fsum["path"], fsum["stages"], fsum["kind"], fsum["marker_style"], fsum["binary"]),
                         ("app.py", [1, 2, 3], "both_modified", "2way", False))

        tsum = self._cli("--repo", str(repo))
        self.assertEqual(tsum.returncode, 0)
        self.assertIn("app.py", tsum.stdout)
        self.assertIn("1,2,3", tsum.stdout)

        detail = self._cli("--repo", str(repo), "--file", "app.py", "--max-lines", "4", "--json")
        self.assertEqual(detail.returncode, 0, detail.stderr)
        hunk = json.loads(detail.stdout)["files"][0]["hunks"][0]
        self.assertIsNone(hunk["base"])
        self.assertEqual(hunk["context_before"], ["h1", "h2", "h3"])
        self.assertEqual(hunk["context_after"], ["f1", "f2", "f3"])
        self.assertEqual((len(hunk["ours"]), len(hunk["theirs"]), len(hunk["unified_diff"])), (5, 5, 4))
        self.assertGreater(hunk["diff_truncated_lines"], 0)
        self.assertEqual(self._cli("--repo", str(repo), "--check-clean").returncode, 1)

    def test_diff3_conflict_parses_base(self) -> None:
        """diff3 style populates base section alongside ours and theirs via --all."""
        repo = self._setup_conflict("diff3", "cfg.txt", "top\nmode=base\nbot\n", "top\nmode=ours\nbot\n", "top\nmode=theirs\nbot\n", "diff3")
        res = self._cli("--repo", str(repo), "--all", "--json")
        self.assertEqual(res.returncode, 0, res.stderr)
        fobj = json.loads(res.stdout)["files"][0]
        self.assertEqual(fobj["marker_style"], "diff3")
        hunk = fobj["hunks"][0]
        self.assertEqual((hunk["base"], hunk["ours"], hunk["theirs"]), (["mode=base"], ["mode=ours"], ["mode=theirs"]))

        tall = self._cli("--repo", str(repo), "--all")
        self.assertEqual(tall.returncode, 0)
        self.assertIn("mode=base", tall.stdout)

    def test_modify_delete_index_fallback(self) -> None:
        """Index-only modify/delete conflict renders stage previews without crashing."""
        repo = self._setup_conflict("mod_del", "notes.txt", "line 1\nline 2\n", "line 1\nline 2 modified\n", None)
        summary = self._cli("--repo", str(repo), "--json")
        self.assertEqual(summary.returncode, 0, summary.stderr)
        fsum = json.loads(summary.stdout)["files"][0]
        self.assertEqual((fsum["path"], fsum["stages"], fsum["kind"], fsum["detail"], fsum["hunk_count"]),
                         ("notes.txt", [1, 2], "modify_delete", "deleted_by_them", 0))

        detail = self._cli("--repo", str(repo), "--file", "notes.txt", "--json")
        self.assertEqual(detail.returncode, 0, detail.stderr)
        fdet = json.loads(detail.stdout)["files"][0]
        self.assertEqual(fdet["hunks"], [])
        fb = fdet["index_fallback"]
        self.assertFalse(fb["binary"])
        self.assertEqual(fb["stages"]["1"]["lines"], ["line 1", "line 2"])
        self.assertEqual(fb["stages"]["2"]["lines"], ["line 1", "line 2 modified"])
        self.assertEqual(fb["diff_pair"], ["base", "ours"])
        self.assertTrue(any("+line 2 modified" in ln for ln in fb["unified_diff"]))

        tdet = self._cli("--repo", str(repo), "--file", "notes.txt")
        self.assertEqual(tdet.returncode, 0)
        self.assertIn("line 2 modified", tdet.stdout)

    def test_binary_conflict_safe(self) -> None:
        """Binary conflict is flagged safely without UnicodeDecodeError."""
        b_base, b_ours, b_theirs = b"\x00\x01\x02\xffbase\x00", b"\x00\x01\x02\x03\xffours\x00", b"\x00\x01\xff\xfe\xfdtheirs\x00"
        repo = self._setup_conflict("binary", "blob.bin", b_base, b_ours, b_theirs)

        summary = self._cli("--repo", str(repo), "--json")
        self.assertEqual(summary.returncode, 0, summary.stderr)
        fsum = json.loads(summary.stdout)["files"][0]
        self.assertEqual((fsum["path"], fsum["binary"], fsum["stages"]), ("blob.bin", True, [1, 2, 3]))

        detail = self._cli("--repo", str(repo), "--file", "blob.bin", "--json")
        self.assertEqual(detail.returncode, 0, detail.stderr)
        fdet = json.loads(detail.stdout)["files"][0]
        self.assertTrue(fdet["binary"])
        self.assertEqual(fdet["hunks"], [])
        fb = fdet["index_fallback"]
        self.assertTrue(fb["binary"])
        self.assertEqual((fb["stages"]["1"]["size"], fb["stages"]["2"]["size"], fb["stages"]["3"]["size"]),
                         (len(b_base), len(b_ours), len(b_theirs)))

        tdet = self._cli("--repo", str(repo), "--file", "blob.bin")
        self.assertEqual(tdet.returncode, 0)
        self.assertIn("binary", tdet.stdout)

    def test_check_clean_trap_after_git_add(self) -> None:
        """--check-clean catches a stray marker even after git add clears ls-files -u."""
        repo = self._setup_conflict("clean_trap", "trap.txt", "a\nb\nc\n", "a\nours\nc\n", "a\ntheirs\nc\n")
        stray = (">" * 7) + " branch"
        (repo / "trap.txt").write_text(f"a\nresolved\n{stray}\nc\n", encoding="utf-8")
        self._git(repo, "add", "--", "trap.txt")
        self.assertEqual(self._git(repo, "ls-files", "-u").stdout.strip(), "")

        dirty = self._cli("--repo", str(repo), "--check-clean", "--json")
        self.assertEqual(dirty.returncode, 1)
        ddata = json.loads(dirty.stdout)
        self.assertFalse(ddata["clean"])
        self.assertEqual(ddata["unmerged_paths"], [])
        self.assertEqual(len(ddata["marker_hits"]), 1)
        self.assertEqual((ddata["marker_hits"][0]["path"], ddata["marker_hits"][0]["marker"]), ("trap.txt", stray))

        (repo / "trap.txt").write_text("a\nresolved\nc\n", encoding="utf-8")
        (repo / "readme.md").write_text("Title\n" + ("=" * 7) + "\nBody\n", encoding="utf-8")
        self._git(repo, "add", "--", "trap.txt", "readme.md")
        clean = self._cli("--repo", str(repo), "--check-clean", "--json")
        self.assertEqual(clean.returncode, 0, clean.stderr)
        self.assertTrue(json.loads(clean.stdout)["clean"])

    def test_safety_guards_exit_2(self) -> None:
        """Path traversal, symlinks, non-git directories, and invalid flags exit 2."""
        repo = self._init_repo("guarded")
        self._commit(repo, "ok.txt", "hello\n", "init")
        (self.root / "escape.txt").write_text("outside\n", encoding="utf-8")
        plain = self.root / "plain_dir"
        plain.mkdir()
        os.symlink(repo / "ok.txt", repo / "link.txt")

        for bad in (
            ("--repo", str(repo), "--file", "../escape.txt"),
            ("--repo", str(repo), "--file", "link.txt"),
            ("--repo", str(plain)),
            ("--repo", str(repo), "--context", "-1"),
            ("--repo", str(repo), "--max-lines", "0"),
            ("--repo", str(repo), "--file", "ok.txt", "--all"),
        ):
            self.assertEqual(self._cli(*bad).returncode, 2, f"Expected exit 2 for {bad}")


if __name__ == "__main__":
    unittest.main()
