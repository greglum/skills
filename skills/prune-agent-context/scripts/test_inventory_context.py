"""Planted-defect tests for inventory_context.py."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "inventory_context.py"


def git(repo: Path, *args: str) -> str:
    """Run a hermetic git command inside a temp fixture repository."""
    cmd = [
        "git",
        "-C",
        str(repo),
        "-c",
        "user.name=Test User",
        "-c",
        "user.email=test@example.com",
        "-c",
        "commit.gpgsign=false",
        *args,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return proc.stdout.strip()


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    """Execute inventory_context.py as a subprocess."""
    return subprocess.run(
        [sys.executable, "-B", str(SCRIPT), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def init_sample_repo(root: Path) -> str:
    """Create a minimal repository containing code plus multiple agent-context categories."""
    git(root, "init", "-b", "main")
    files = {
        "AGENTS.md": "# Root rules\nUse pytest.\n",
        "packages/api/CLAUDE.md": "API specific guidance.\n",
        ".cursor/rules/style.mdc": "Keep modules small.\n",
        "skills/deploy/SKILL.md": "---\nname: deploy\n---\nDeploy steps.\n",
        "skills/deploy/scripts/check.py": "print('ok')\n",
        "docs/architecture.md": "# Architecture\nLayer diagram.\n",
        "src/app.py": "def add(a: int, b: int) -> int:\n    return a + b\n",
    }
    for rel, content in files.items():
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
    (root / "CLAUDE.md").symlink_to("AGENTS.md")
    git(root, "add", ".")
    git(root, "commit", "-m", "base commit")
    return git(root, "rev-parse", "HEAD")


class InventoryContextTests(unittest.TestCase):
    """Verify inventory scanning, occupied-path detection, and ablation commit isolation."""

    def test_scan_classifies_context_files_symlinks_and_occupied_worktree_paths(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            repo = base / "repo"
            repo.mkdir()
            init_sample_repo(repo)

            (repo / "AGENTS.md").write_text("# Dirty local edit\n", encoding="utf-8")
            wt_dir = base / "sibling-wt"
            git(repo, "worktree", "add", "-b", "feat/other", str(wt_dir), "HEAD")
            (wt_dir / "docs/architecture.md").write_text("# Sibling edit\n", encoding="utf-8")

            proc = run_cli("scan", "--repo", str(repo), "--json")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            data = json.loads(proc.stdout)

            by_path = {item["path"]: item for item in data["files"]}
            self.assertNotIn("src/app.py", by_path)
            self.assertEqual(by_path["AGENTS.md"]["category"], "root_instruction")
            self.assertEqual(by_path["packages/api/CLAUDE.md"]["category"], "nested_instruction")
            self.assertEqual(by_path[".cursor/rules/style.mdc"]["category"], "harness_rule")
            self.assertEqual(by_path["skills/deploy/SKILL.md"]["category"], "skill")
            self.assertEqual(by_path["docs/architecture.md"]["category"], "architecture_or_spec_doc")
            self.assertTrue(by_path["AGENTS.md"]["occupied"])
            self.assertTrue(by_path["docs/architecture.md"]["occupied"])
            self.assertFalse(by_path["skills/deploy/SKILL.md"]["occupied"])
            self.assertEqual(data["skipped_symlinks"], [{"path": "CLAUDE.md", "category": "root_instruction"}])

    def test_scan_detects_sibling_worktree_blocker(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            repo = base / "repo"
            repo.mkdir()
            init_sample_repo(repo)
            wt_dir = base / "sibling-wt"
            git(repo, "worktree", "add", "-b", "feat/other", str(wt_dir), "HEAD")
            wt_gdir = Path(git(wt_dir, "rev-parse", "--absolute-git-dir"))
            (wt_gdir / "MERGE_HEAD").write_text("0" * 40 + "\n", encoding="utf-8")

            proc = run_cli("scan", "--repo", str(repo), "--json")
            self.assertEqual(proc.returncode, 1)
            data = json.loads(proc.stdout)
            self.assertTrue(any("merge in progress" in b for b in data["blockers"]))

    def test_verify_commits_allows_deleting_skill_scripts_in_condition_c(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            sha_a = init_sample_repo(repo)

            git(repo, "checkout", "-b", "cond-b", sha_a)
            (repo / ".cursor/rules/style.mdc").unlink()
            (repo / "AGENTS.md").write_text("# Domain rules only\n", encoding="utf-8")
            git(repo, "add", "-A")
            git(repo, "commit", "-m", "domain only")
            sha_b = git(repo, "rev-parse", "HEAD")

            git(repo, "checkout", "-b", "cond-c", sha_b)
            (repo / "skills/deploy/SKILL.md").unlink()
            (repo / "skills/deploy/scripts/check.py").unlink()
            (repo / "docs/architecture.md").unlink()
            (repo / "AGENTS.md").write_text("# Minimal\nRun pytest.\n", encoding="utf-8")
            git(repo, "add", "-A")
            git(repo, "commit", "-m", "minimal root")
            sha_c = git(repo, "rev-parse", "HEAD")

            proc = run_cli(
                "verify-commits",
                "--repo",
                str(repo),
                "--commits",
                f"A:{sha_a}",
                f"B:{sha_b}",
                f"C:{sha_c}",
                "--json",
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            data = json.loads(proc.stdout)
            self.assertTrue(data["clean"])
            self.assertEqual(data["confounded_paths"], [])
            self.assertIn("skills/deploy/scripts/check.py", data["changed_context_paths"])

    def test_verify_commits_catches_planted_source_code_drift_and_identical_trees(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            sha_a = init_sample_repo(repo)

            git(repo, "checkout", "-b", "cond-b", sha_a)
            (repo / "AGENTS.md").write_text("# Shorter\n", encoding="utf-8")
            (repo / "src/app.py").write_text("def add(a: int, b: int) -> int:\n    return a + b + 0\n", encoding="utf-8")
            git(repo, "add", "-A")
            git(repo, "commit", "-m", "accidental code edit")
            sha_b = git(repo, "rev-parse", "HEAD")

            proc = run_cli("verify-commits", "--repo", str(repo), "--commits", f"A:{sha_a}", f"B:{sha_b}", "--json")
            self.assertEqual(proc.returncode, 1)
            self.assertEqual(json.loads(proc.stdout)["confounded_paths"], ["src/app.py"])

            git(repo, "checkout", "-b", "empty-b", sha_a)
            git(repo, "commit", "--allow-empty", "-m", "noop")
            sha_empty = git(repo, "rev-parse", "HEAD")
            proc2 = run_cli("verify-commits", "--repo", str(repo), "--commits", f"A:{sha_a}", f"B:{sha_empty}", "--json")
            self.assertEqual(proc2.returncode, 1)
            self.assertEqual(json.loads(proc2.stdout)["identical_tree_pairs"], [["A", "B"]])

    def test_rejects_option_like_refs_and_non_git_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            init_sample_repo(repo)
            self.assertEqual(run_cli("scan", "--repo", str(repo), "--ref", "--all").returncode, 2)
            self.assertEqual(
                run_cli("verify-commits", "--repo", str(repo), "--commits", "A:--all", "B:HEAD").returncode,
                2,
            )
            self.assertEqual(run_cli("scan", "--repo", tmp, "--json").returncode, 2)


if __name__ == "__main__":
    unittest.main()
