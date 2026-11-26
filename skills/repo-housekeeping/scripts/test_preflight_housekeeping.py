"""Planted-defect and contract tests for preflight_housekeeping.py."""

from __future__ import annotations

import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parent / "preflight_housekeeping.py"


def git(cwd: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    """Run git in a temporary fixture repository."""
    return subprocess.run(
        ["git", "-C", str(cwd), *args],
        capture_output=True,
        text=True,
        check=check,
    )


def init_repo(root: Path) -> None:
    """Create a synthetic main-branch repository with control files."""
    git(root, "init", "-b", "main")
    git(root, "config", "user.name", "Test User")
    git(root, "config", "user.email", "test@example.com")
    (root / "AGENTS.md").write_text("# Agents\n", encoding="utf-8")
    (root / "REVIEW.md").write_text("# Review\n", encoding="utf-8")
    (root / "src").mkdir()
    (root / "src" / "app.py").write_text("def ok() -> int:\n    return 1\n", encoding="utf-8")
    (root / "src" / "old_name.py").write_text("X = 1\n" * 60, encoding="utf-8")
    git(root, "add", ".")
    git(root, "commit", "-m", "init")


def run_preflight(*args: str, env_override: dict[str, str] | None = None) -> tuple[int, dict]:
    """Execute preflight_housekeeping.py and parse its JSON output."""
    env = os.environ.copy()
    if env_override is not None:
        env.update(env_override)
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    return proc.returncode, json.loads(proc.stdout)


class PreflightHousekeepingTests(unittest.TestCase):
    def test_clean_repo_and_index_non_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            init_repo(repo)
            (repo / "docs").mkdir()
            (repo / "docs" / "agents.md").write_text("# Local agents\n", encoding="utf-8")
            git(repo, "add", "docs/agents.md")
            git(repo, "commit", "-m", "add lowercase docs agents")
            before_sha = git(repo, "rev-parse", "HEAD").stdout.strip()
            app_path = repo / "src" / "app.py"
            os.utime(app_path, (1, 1))
            index_before = (repo / ".git" / "index").read_bytes()

            code, report = run_preflight("--repo", str(repo), "--merge-hold", str(repo / "nonexistent-hold"), "--json")

            self.assertEqual(code, 0)
            self.assertEqual(report["blockers"], [])
            self.assertEqual(report["head_branch"], "main")
            self.assertEqual(report["head_sha"], before_sha)
            self.assertEqual(report["dirty_files"]["count"], 0)
            self.assertIn("AGENTS.md", report["repo_controls"]["instruction_files"])
            self.assertIn("REVIEW.md", report["repo_controls"]["instruction_files"])
            self.assertIn("docs/agents.md", report["repo_controls"]["instruction_files"])
            self.assertEqual(sum(1 for p in report["repo_controls"]["instruction_files"] if p.lower() == "docs/agents.md"), 1)
            self.assertEqual(report["open_prs"]["status"], "SKIPPED")
            self.assertEqual((repo / ".git" / "index").read_bytes(), index_before)
            self.assertEqual(git(repo, "status", "--porcelain").stdout.strip(), "")

            linked_skill = Path(tmp) / "linked-skill"
            linked_skill.symlink_to(SCRIPT.parent.parent)
            linked_proc = subprocess.run(
                [sys.executable, str(linked_skill / "scripts" / "preflight_housekeeping.py"), "--repo", str(repo), "--merge-hold", str(repo / "nonexistent-hold"), "--json"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(linked_proc.returncode, 0)
            self.assertEqual(json.loads(linked_proc.stdout)["head_sha"], before_sha)

    def test_renames_and_sibling_worktree_occupied_paths(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            repo = base / "repo"
            wt = base / "sibling-wt"
            wt_orphan = base / "orphan-wt"
            repo.mkdir()
            init_repo(repo)

            git(repo, "worktree", "add", "-b", "feat/sibling", str(wt), "main")
            git(wt, "mv", "src/old_name.py", "src/renamed_on_sibling.py")
            git(wt, "commit", "-m", "sibling rename")
            (wt / "src" / "sibling_dirty.py").write_text("DIRTY = True\n", encoding="utf-8")

            git(repo, "worktree", "add", "--orphan", "-b", "feat/orphan", str(wt_orphan))
            (wt_orphan / "orphan_only.py").write_text("ORPHAN = 1\n", encoding="utf-8")
            git(wt_orphan, "add", "orphan_only.py")
            git(wt_orphan, "commit", "-m", "orphan commit")

            (repo / "src" / "local_target.py").write_text("LOCAL = 1\n" * 60, encoding="utf-8")
            git(repo, "add", "src/local_target.py")
            git(repo, "commit", "-m", "add local target")
            git(repo, "mv", "src/local_target.py", "src/local_renamed.py")

            code, report = run_preflight("--repo", str(repo), "--merge-hold", str(base / "missing-hold"))

            self.assertEqual(code, 0)
            self.assertIn("src/old_name.py", report["occupied_paths"])
            self.assertIn("src/renamed_on_sibling.py", report["occupied_paths"])
            self.assertIn("src/sibling_dirty.py", report["occupied_paths"])
            self.assertIn("orphan_only.py", report["occupied_paths"])
            self.assertIn("src/local_target.py", report["occupied_paths"])
            self.assertIn("src/local_renamed.py", report["occupied_paths"])
            self.assertTrue(any(entry["orphan"] for entry in report["worktrees"] if entry["branch"] == "feat/orphan"))

    def test_planted_blockers_ops_holds_and_missing_worktree(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            repo = base / "repo"
            missing_wt = base / "vanished-wt"
            repo.mkdir()
            init_repo(repo)
            sha = git(repo, "rev-parse", "HEAD").stdout.strip()

            git(repo, "worktree", "add", "-b", "feat/vanished", str(missing_wt), "main")
            for root_dir, dirs, files in os.walk(missing_wt, topdown=False):
                for name in files:
                    (Path(root_dir) / name).unlink()
                for name in dirs:
                    (Path(root_dir) / name).rmdir()
            missing_wt.rmdir()

            (repo / ".git" / "MERGE_HEAD").write_text(f"{sha}\n", encoding="utf-8")
            (repo / ".git" / "index.lock").write_text("", encoding="utf-8")
            hold = base / "merge-hold"
            hold.write_text("until=2099-01-01T00:00:00Z\nsource=deploy\nallow=1054\n", encoding="utf-8")

            code, report = run_preflight("--repo", str(repo), "--merge-hold", str(hold))
            self.assertEqual(code, 2)
            self.assertEqual(len(report["blockers"]), 3)

            (repo / ".git" / "MERGE_HEAD").unlink()
            (repo / ".git" / "index.lock").unlink()
            git(repo, "worktree", "prune")
            hold.write_bytes(b"\xff\xfe\x00")
            utf_code, utf_report = run_preflight("--repo", str(repo), "--merge-hold", str(hold))
            self.assertEqual(utf_code, 2)
            self.assertTrue(utf_report["merge_holds"][0]["active"])

            hold.write_text("until=2020-01-01T00:00:00Z\nsource=old\n", encoding="utf-8")
            ok_code, ok_report = run_preflight("--repo", str(repo), "--merge-hold", str(hold))
            self.assertEqual(ok_code, 0)
            self.assertFalse(ok_report["merge_holds"][0]["active"])

    def test_near_cap_dedup_symlink_binary_and_companions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            repo = base / "repo"
            skills_dir = base / "skills"
            repo.mkdir()
            init_repo(repo)

            large_text = ("x = '" + "a" * 34 + "'\n") * 460
            (repo / "src" / "oversized.py").write_text(large_text, encoding="utf-8")
            (repo / "src" / "blob.custombin").write_bytes(b"\x00\x01\x02" * 7000)
            (repo / "src" / "link.py").symlink_to(repo / "src" / "oversized.py")
            git(repo, "add", "src/oversized.py", "src/blob.custombin", "src/link.py")
            git(repo, "commit", "-m", "add large, binary, and symlink")

            (repo / "src" / "conflict.py").write_text("line\n" * 470, encoding="utf-8")
            git(repo, "add", "src/conflict.py")
            git(repo, "commit", "-m", "base conflict file")
            git(repo, "checkout", "-b", "side")
            (repo / "src" / "conflict.py").write_text("side\n" * 470, encoding="utf-8")
            git(repo, "commit", "-am", "side change")
            git(repo, "checkout", "main")
            (repo / "src" / "conflict.py").write_text("main\n" * 470, encoding="utf-8")
            git(repo, "commit", "-am", "main change")
            merge_proc = git(repo, "merge", "side", check=False)
            self.assertNotEqual(merge_proc.returncode, 0)
            (repo / ".git" / "MERGE_HEAD").unlink()

            for name in ("retro-guardrails", "encode-correction", "delete-comment", "delete-first"):
                folder = skills_dir / name
                folder.mkdir(parents=True)
                (folder / "SKILL.md").write_text(f"---\nname: {name}\ndescription: test\n---\n", encoding="utf-8")

            code, report = run_preflight("--repo", str(repo), "--merge-hold", str(base / "no-hold"), "--skills-dir", str(skills_dir))
            self.assertEqual(code, 0)
            flagged_paths = [row["path"] for row in report["near_cap_files"]["files"]]
            self.assertEqual(sorted(flagged_paths), ["src/conflict.py", "src/oversized.py"])
            self.assertEqual(flagged_paths.count("src/conflict.py"), 1)
            self.assertIn("retro-guardrails", report["companions"]["present"])
            self.assertEqual(report["companions"]["explicit_only_present"], ["delete-comment"])
            self.assertEqual(report["companions"]["confirmation_gated_present"], ["delete-first"])

    def test_gh_ok_malformed_and_missing_paths(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            repo = base / "repo"
            fake_bin = base / "bin"
            repo.mkdir()
            fake_bin.mkdir()
            init_repo(repo)
            real_git = shutil.which("git")
            self.assertIsNotNone(real_git)
            fake_git = fake_bin / "git"
            fake_git.write_text(f"#!/bin/sh\nexec {shlex.quote(real_git)} \"$@\"\n", encoding="utf-8")
            fake_git.chmod(0o755)
            fake_gh = fake_bin / "gh"

            fake_gh.write_text(
                '#!/bin/sh\necho \'[{"number": 42, "title": "Open", "headRefName": "x", "baseRefName": "main", "isDraft": false, "files": [{"path": "src/pr_owned.py"}]}]\'\n',
                encoding="utf-8",
            )
            fake_gh.chmod(0o755)
            code_ok, report_ok = run_preflight(
                "--repo", str(repo), "--with-gh", "--merge-hold", str(base / "no-hold"), env_override={"PATH": str(fake_bin)}
            )
            self.assertEqual(code_ok, 0)
            self.assertEqual(report_ok["open_prs"]["status"], "OK")
            self.assertIn("src/pr_owned.py", report_ok["occupied_paths"])

            for bad_json in ("{}", "null", "not-json"):
                fake_gh.write_text(f"#!/bin/sh\necho '{bad_json}'\n", encoding="utf-8")
                code_bad, report_bad = run_preflight(
                    "--repo", str(repo), "--with-gh", "--merge-hold", str(base / "no-hold"), env_override={"PATH": str(fake_bin)}
                )
                self.assertEqual(code_bad, 0)
                self.assertEqual(report_bad["open_prs"]["status"], "UNAVAILABLE")

            fake_gh.unlink()
            code_miss, report_miss = run_preflight(
                "--repo", str(repo), "--with-gh", "--merge-hold", str(base / "no-hold"), env_override={"PATH": str(fake_bin)}
            )
            self.assertEqual(code_miss, 0)
            self.assertEqual(report_miss["open_prs"]["status"], "UNAVAILABLE")

    def test_invalid_inputs_exit_one(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            code, report = run_preflight("--repo", tmp, "--merge-hold", str(Path(tmp) / "no-hold"))
            self.assertEqual(code, 1)
            self.assertIn("error", report)
            neg_code, neg_report = run_preflight("--repo", tmp, "--max-near-cap", "-1")
            self.assertEqual(neg_code, 1)
            self.assertIn("error", neg_report)


if __name__ == "__main__":
    unittest.main()
