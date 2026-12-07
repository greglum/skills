"""Regression and contract checks for deslop tells.sh, lint.sh, and preserve.py."""

import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
TELLS = Path(os.environ.get("DESLOP_TELLS_SCRIPT") or (SCRIPTS_DIR / "tells.sh"))
LINT = Path(os.environ.get("DESLOP_LINT_SCRIPT") or (SCRIPTS_DIR / "lint.sh"))
PRESERVE = Path(os.environ.get("DESLOP_PRESERVE_SCRIPT") or (SCRIPTS_DIR / "preserve.py"))


class TellsScriptTests(unittest.TestCase):
    def run_tells(self, cwd, *args):
        return subprocess.run(
            ["sh", str(TELLS), *args],
            cwd=cwd,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_strong_weak_and_clean_exit_codes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            strong = root / "strong.md"
            strong.write_text("Let's delve into this — not just code but craft.\n", encoding="utf-8")
            res_strong = self.run_tells(root, str(strong))
            self.assertEqual(res_strong.returncode, 1, res_strong.stdout + res_strong.stderr)
            self.assertIn("[strong] stock AI words", res_strong.stdout)
            self.assertIn("[strong] dashes as connector", res_strong.stdout)
            self.assertIn("[strong] not X but Y", res_strong.stdout)

            weak = root / "weak.md"
            weak.write_text("Actually, use plain verbs rather than jargon.\n", encoding="utf-8")
            res_weak = self.run_tells(root, str(weak))
            self.assertEqual(res_weak.returncode, 0, res_weak.stdout + res_weak.stderr)
            self.assertIn("[weak] empty adverbs", res_weak.stdout)
            self.assertIn("strong: 0", res_weak.stdout)

            clean = root / "clean.md"
            clean.write_text("Plain text states one fact per sentence.\n", encoding="utf-8")
            res_clean = self.run_tells(root, str(clean))
            self.assertEqual(res_clean.returncode, 0, res_clean.stdout + res_clean.stderr)
            self.assertIn("strong: 0  weak: 0", res_clean.stdout)

    def test_word_boundaries_do_not_match_substrings(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            note = root / "clean-words.md"
            note.write_text("The delver kept a notable button and overall design.\n", encoding="utf-8")
            res = self.run_tells(root, str(note))
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("strong: 0  weak: 0", res.stdout)

    def test_pipe_in_pwd_and_leading_dash_filename(self):
        with tempfile.TemporaryDirectory() as directory:
            pipe_dir = Path(directory) / "dir|pipe"
            pipe_dir.mkdir()
            dashed = pipe_dir / "-note.md"
            dashed.write_text("We should delve into this.\n", encoding="utf-8")
            res = self.run_tells(pipe_dir, str(pipe_dir / "-note.md"))
            self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
            self.assertEqual(res.stderr, "")
            self.assertIn("-note.md:1:", res.stdout)

    def test_missing_file_returns_2(self):
        with tempfile.TemporaryDirectory() as directory:
            res = self.run_tells(directory, "missing.md")
            self.assertEqual(res.returncode, 2)
            self.assertIn("cannot read file", res.stderr)


class LintScriptTests(unittest.TestCase):
    def make_fake_vale(self, bin_dir: Path, log_path: Path, exit_code: int = 0) -> None:
        vale = bin_dir / "vale"
        vale.write_text(
            f"""#!/bin/sh
printf '%s\\n' "$*" >> "{log_path}"
if [ "$3" = "sync" ] || [ "$1" = "sync" ]; then
  cfg=""
  for a in "$@"; do
    case "$prev" in --config) cfg="$a" ;; esac
    prev="$a"
  done
  [ -n "$cfg" ] && d=$(dirname "$cfg") && mkdir -p "$d/styles/write-good" "$d/styles/proselint" "$d/styles/Readability"
  exit 0
fi
exit {exit_code}
""",
            encoding="utf-8",
        )
        vale.chmod(vale.stat().st_mode | stat.S_IXUSR)

    def run_lint(self, root: Path, bin_dir: Path, cache_dir: Path, *args):
        env = os.environ.copy()
        env["PATH"] = f"{bin_dir}:{env.get('PATH', '')}"
        env["XDG_CACHE_HOME"] = str(cache_dir)
        return subprocess.run(
            ["sh", str(LINT), *args],
            cwd=root,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_cold_cache_fails_closed_without_sync(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            bin_dir = root / "bin"
            cache_dir = root / "cache"
            bin_dir.mkdir()
            log = root / "vale.log"
            self.make_fake_vale(bin_dir, log)
            doc = root / "doc.md"
            doc.write_text("Plain text.\n", encoding="utf-8")

            res = self.run_lint(root, bin_dir, cache_dir, str(doc))
            self.assertEqual(res.returncode, 2)
            self.assertIn("--sync", res.stderr)
            self.assertFalse(log.exists(), "lint.sh invoked vale sync without --sync")

    def test_sync_flag_populates_cache_and_passes_double_dash(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            bin_dir = root / "bin"
            cache_dir = root / "cache"
            bin_dir.mkdir()
            log = root / "vale.log"
            self.make_fake_vale(bin_dir, log, exit_code=1)
            dashed = root / "-doc.md"
            dashed.write_text("Plain text.\n", encoding="utf-8")

            res = self.run_lint(root, bin_dir, cache_dir, "--all", "--sync", "--", "-doc.md")
            self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
            calls = log.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(calls), 2)
            self.assertIn(" sync", calls[0])
            self.assertIn("--minAlertLevel=suggestion -- -doc.md", calls[1])


ORIGINAL = (
    "Only 3 of 10 requests (about 30%) hit https://example.com/v1.2.3/docs on 2026-12-06.\n"
    "You must retry at least 2 times. Cost stays $12.\n"
    "Run `make check` unless the build is pinned to 1.4.2.\n"
)


class PreserveScriptTests(unittest.TestCase):
    def run_preserve(self, *args):
        return subprocess.run(
            [sys.executable, "-B", "-I", str(PRESERVE), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def write_pair(self, root: Path, original: str, revised: str):
        orig = root / "original.md"
        rev = root / "revised.md"
        orig.write_text(original, encoding="utf-8")
        rev.write_text(revised, encoding="utf-8")
        return orig, rev

    def test_altered_number_exits_1(self):
        revised = ORIGINAL.replace("Only 3 of 10", "Only 4 of 10", 1)
        with tempfile.TemporaryDirectory() as directory:
            orig, rev = self.write_pair(Path(directory), ORIGINAL, revised)
            res = self.run_preserve(str(orig), str(rev))
        self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
        self.assertIn("numbers: drift", res.stdout)
        self.assertIn("removed line 1: 3", res.stdout)
        self.assertIn("added line 1: 4", res.stdout)

    def test_dropped_only_caveat_exits_1(self):
        revised = ORIGINAL.replace("Only 3 of 10", "3 of 10", 1)
        with tempfile.TemporaryDirectory() as directory:
            orig, rev = self.write_pair(Path(directory), ORIGINAL, revised)
            res = self.run_preserve(str(orig), str(rev))
        self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
        self.assertIn("caveats: drift", res.stdout)
        self.assertIn("removed line 1: only", res.stdout)

    def test_altered_url_exits_1(self):
        revised = ORIGINAL.replace("https://example.com/v1.2.3/docs", "https://example.com/v9.9.9/docs", 1)
        with tempfile.TemporaryDirectory() as directory:
            orig, rev = self.write_pair(Path(directory), ORIGINAL, revised)
            res = self.run_preserve(str(orig), str(rev))
        self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
        self.assertIn("urls: drift", res.stdout)
        self.assertIn("https://example.com/v9.9.9/docs", res.stdout)

    def test_clean_tightening_with_same_facts_exits_0(self):
        revised = (
            "Only 3 of 10 requests, about 30%, hit https://example.com/v1.2.3/docs on 2026-12-06.\n"
            "You must retry at least 2 times. The cost stays $12.\n"
            "Run `make check` unless the build is pinned to 1.4.2.\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            orig, rev = self.write_pair(Path(directory), ORIGINAL, revised)
            res = self.run_preserve(str(orig), str(rev), "--json")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        data = json.loads(res.stdout)
        self.assertFalse(data["semantic_reword_checked"])
        self.assertIn("cannot prove", data["note"])
        self.assertTrue(data["ok"])
        for name in ("numbers", "urls", "code", "caveats"):
            self.assertEqual(data["drift"][name]["removed"], [])
            self.assertEqual(data["drift"][name]["added"], [])

    def test_altered_inline_code_exits_1(self):
        original = "Run `make check` only when 3 tests pass.\n"
        revised = "Run `make test` only when 3 tests pass.\n"
        with tempfile.TemporaryDirectory() as directory:
            orig, rev = self.write_pair(Path(directory), original, revised)
            res = self.run_preserve(str(orig), str(rev))
        self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
        self.assertIn("code: drift", res.stdout)
        self.assertIn("make check", res.stdout)
        self.assertIn("numbers: match", res.stdout)
        self.assertIn("caveats: match", res.stdout)

    def test_altered_markdown_target_exits_1(self):
        original = "See [docs](./guide.md).\n"
        revised = "See [docs](./other.md).\n"
        with tempfile.TemporaryDirectory() as directory:
            orig, rev = self.write_pair(Path(directory), original, revised)
            res = self.run_preserve(str(orig), str(rev))
        self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
        self.assertIn("urls: drift", res.stdout)
        self.assertIn("./guide.md", res.stdout)
        self.assertIn("./other.md", res.stdout)

    def test_altered_code_block_exits_1(self):
        original = "Ship 2 fixes.\n\n```\nmake check\n```\n"
        revised = "Ship 2 fixes.\n\n```\nmake test\n```\n"
        with tempfile.TemporaryDirectory() as directory:
            orig, rev = self.write_pair(Path(directory), original, revised)
            res = self.run_preserve(str(orig), str(rev))
        self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
        self.assertIn("code: drift", res.stdout)
        self.assertIn("make check", res.stdout)

    def test_double_backtick_parenthesized_target_and_ungrouped_currency(self):
        cases = [
            ("Run ``git status``.\n", "Run ``git reset``.\n", "code: drift"),
            ("See [a](guide(foo).md).\n", "See [a](guide(foo).pdf).\n", "urls: drift"),
            ("Budget is $1000.\n", "Budget is €1000.\n", "numbers: drift"),
            ("Limit is 1e3 items.\n", "Limit is 1e4 items.\n", "numbers: drift"),
            (
                "See https://en.wikipedia.org/wiki/Python_(lang) today.\n",
                "See https://en.wikipedia.org/wiki/Python_(other) today.\n",
                "urls: drift",
            ),
            ("[guide]: ./guide.md\n", "[guide]: ./other.md\n", "urls: drift"),
        ]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for idx, (left, right, expected) in enumerate(cases):
                orig = root / f"orig-{idx}.md"
                rev = root / f"rev-{idx}.md"
                orig.write_text(left, encoding="utf-8")
                rev.write_text(right, encoding="utf-8")
                res = self.run_preserve(str(orig), str(rev))
                self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
                self.assertIn(expected, res.stdout)

    def test_symlink_file_returns_2(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            orig = root / "original.md"
            orig.write_text(ORIGINAL, encoding="utf-8")
            link = root / "link.md"
            link.symlink_to(orig)
            res = self.run_preserve(str(orig), str(link))
        self.assertEqual(res.returncode, 2)
        self.assertIn("cannot read file", res.stderr)

    def test_missing_file_returns_2(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            orig = root / "original.md"
            orig.write_text(ORIGINAL, encoding="utf-8")
            res = self.run_preserve(str(orig), str(root / "missing.md"))
        self.assertEqual(res.returncode, 2)
        self.assertIn("cannot read file", res.stderr)


if __name__ == "__main__":
    unittest.main()
