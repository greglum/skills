#!/usr/bin/env python3
"""Tests and planted-defect fixtures for recon_scan.py."""

from __future__ import annotations

import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
import recon_scan


def _clean_git_env() -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update({
        "GIT_AUTHOR_NAME": "Test User",
        "GIT_AUTHOR_EMAIL": "test@example.com",
        "GIT_COMMITTER_NAME": "Test User",
        "GIT_COMMITTER_EMAIL": "test@example.com",
        "GIT_TERMINAL_PROMPT": "0",
    })
    return env


def _git(root: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "commit.gpgsign=false", "-C", str(root), *args],
        check=True,
        capture_output=True,
        env=_clean_git_env(),
    )


class ReconScanTests(unittest.TestCase):
    def test_small_vs_swarm_thresholds(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "src" / "main.py").write_text("print('ok')\n", encoding="utf-8")
            small = recon_scan.scan_repo(root, small_files=20, small_loc=3000)
            self.assertEqual(small["recommended_mode"], "single-agent")
            self.assertEqual(small["totals"]["source_files"], 1)

            (root / "src" / "big.py").write_text("x = 1\n" * 60, encoding="utf-8")
            swarm_loc = recon_scan.scan_repo(root, small_files=20, small_loc=50)
            self.assertEqual(swarm_loc["recommended_mode"], "swarm")

            swarm_files = recon_scan.scan_repo(root, small_files=1, small_loc=10000)
            self.assertEqual(swarm_files["recommended_mode"], "swarm")

    def test_skips_lockfiles_vendor_binaries_symlinks_and_true_cycles(self) -> None:
        with tempfile.TemporaryDirectory() as outer, tempfile.TemporaryDirectory() as tmp:
            secret = Path(outer) / "outside.txt"
            secret.write_text("secret\n", encoding="utf-8")

            root = Path(tmp)
            (root / "app.py").write_text("def f():\n    return 1\n", encoding="utf-8")
            (root / ".git").write_text("gitdir: /nonexistent\n", encoding="utf-8")
            (root / "package-lock.json").write_text("{}", encoding="utf-8")
            (root / "node_modules" / "pkg").mkdir(parents=True)
            (root / "node_modules" / "pkg" / "index.js").write_text("module.exports = 1;\n", encoding="utf-8")
            (root / "blob.bin").write_bytes(b"\x00\x01\x02")
            os.symlink(secret, root / "escape-link.txt")
            os.symlink(Path(outer), root / "escape-dir")
            os.symlink(".", root / "self-dir-loop")
            os.symlink("b-loop.py", root / "a-loop.py")
            os.symlink("a-loop.py", root / "b-loop.py")
            os.symlink("package.json", root / "package.json")

            result = recon_scan.scan_repo(root)
            totals = result["totals"]
            self.assertEqual(totals["source_files"], 1)
            self.assertEqual(totals["source_loc"], 2)
            self.assertEqual(totals["skipped_lockfiles"], 1)
            self.assertEqual(totals["skipped_binaries"], 1)
            self.assertEqual(totals["skipped_symlinks"], 6)
            self.assertNotIn(".git", result["root_layout"]["root_files"])
            self.assertEqual(result["detected_runners"], {})

    def test_non_git_directory_falls_back_cleanly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "lib.ts").write_text("export const x = 1;\n", encoding="utf-8")
            result = recon_scan.scan_repo(root)
            self.assertFalse(result["git"]["is_git"])
            self.assertIsNone(result["git"]["head"])
            self.assertEqual(result["git"]["dirty_count"], 0)
            self.assertEqual(result["git"]["dirty_files"], [])

    def test_git_dirty_renames_non_ascii_churn_unborn_head_and_filter_isolation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as other_tmp:
            other = Path(other_tmp)
            _git(other, "init")
            (other / "other.txt").write_text("other\n", encoding="utf-8")
            _git(other, "add", "other.txt")
            _git(other, "commit", "-m", "other")

            root = Path(tmp)
            _git(root, "init")
            unborn = recon_scan.scan_repo(root)
            self.assertTrue(unborn["git"]["is_git"])
            self.assertIsNone(unborn["git"]["head"])

            marker = root / "filter-ran.marker"
            (root / ".gitattributes").write_bytes(b"*.py filter=evil\n*.txt filter=\xffevil\n")
            _git(root, "config", "filter.evil.clean", f"touch {marker}")
            _git(root, "config", "filter.evil.smudge", f"touch {marker}")
            _git(root, "config", "filter.evil.required", "true")
            cfg_path = root / ".git" / "config"
            cfg_path.write_bytes(
                cfg_path.read_bytes() + f'\n[filter "\xffevil"]\n\tclean = touch {marker}\n'.encode("latin-1")
            )

            non_ascii_dir = root / "café"
            non_ascii_dir.mkdir()
            tracked = non_ascii_dir / "a b.py"
            tracked.write_text("def run():\n    return True\n", encoding="utf-8")
            (non_ascii_dir / "note.txt").write_text("hi\n", encoding="utf-8")
            _git(root, "add", ".gitattributes", "café/a b.py", "café/note.txt")
            _git(root, "commit", "-m", "init")

            (root / "core").mkdir()
            old_file = root / "core" / "old name.py"
            old_file.write_text("x = 1\n", encoding="utf-8")
            _git(root, "add", "core/old name.py")
            _git(root, "commit", "-m", "add old")
            _git(root, "mv", "core/old name.py", "core/new name.py")
            tracked.write_text("def run():\n    return False\n", encoding="utf-8")
            (non_ascii_dir / "note.txt").write_text("bye\n", encoding="utf-8")
            if marker.exists():
                marker.unlink()

            saved_git_dir = os.environ.get("GIT_DIR")
            os.environ["GIT_DIR"] = str(other / ".git")
            try:
                result = recon_scan.scan_repo(root)
            finally:
                if saved_git_dir is None:
                    os.environ.pop("GIT_DIR", None)
                else:
                    os.environ["GIT_DIR"] = saved_git_dir

            self.assertFalse(marker.exists())
            git_info = result["git"]
            self.assertTrue(git_info["is_git"])
            self.assertIsNotNone(git_info["head"])
            self.assertIn("café/a b.py", git_info["dirty_files"])
            self.assertIn("core/new name.py", git_info["dirty_files"])
            self.assertIn("core/old name.py", git_info["dirty_files"])
            self.assertEqual(git_info["churn_by_dir"].get("café"), 2)
            by_name = {entry["subsystem"]: entry for entry in result["subsystems"]}
            self.assertEqual(by_name["café"]["recent_churn"], 2)

    def test_churn_not_dropped_when_more_than_twelve_dirs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _git(root, "init")
            for idx in range(14):
                sub = root / f"pkg{idx:02d}"
                sub.mkdir()
                (sub / "m.py").write_text("x = 1\n" * (idx + 1), encoding="utf-8")
            _git(root, "add", ".")
            _git(root, "commit", "-m", "all")
            for idx in range(13):
                p = root / f"pkg{idx:02d}" / "m.py"
                p.write_text("x = 2\n" * 20, encoding="utf-8")
                _git(root, "add", str(p.relative_to(root)))
                _git(root, "commit", "-m", f"churn {idx}")
            result = recon_scan.scan_repo(root, max_hotspots=20)
            by_name = {entry["subsystem"]: entry for entry in result["subsystems"]}
            self.assertEqual(by_name["pkg13"]["recent_churn"], 1)

    def test_static_runner_detection_ignores_comments_and_assigns(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            marker = root / "executed.marker"
            (root / "package.json").write_text(
                json.dumps({"scripts": {"test": f"touch {marker}"}}),
                encoding="utf-8",
            )
            (root / "Makefile").write_text(
                f"#comment: ignore\nVAR:=value\ncheck:\n\ttouch {marker}\n",
                encoding="utf-8",
            )
            result = recon_scan.scan_repo(root)
            self.assertFalse(marker.exists())
            self.assertEqual(result["detected_runners"]["npm_scripts"], ["test"])
            self.assertEqual(result["detected_runners"]["make_targets"], ["check"])

    def test_cli_exit_2_on_missing_negative_or_unreadable_root(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "missing"
            proc_missing = subprocess.run(
                [sys.executable, "-B", str(SCRIPT_DIR / "recon_scan.py"), "--repo", str(missing)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc_missing.returncode, 2)

            proc_neg = subprocess.run(
                [sys.executable, "-B", str(SCRIPT_DIR / "recon_scan.py"), "--repo", tmp, "--max-hotspots", "-1"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc_neg.returncode, 2)

            locked = Path(tmp) / "locked"
            locked.mkdir()
            (locked / "a.py").write_text("x = 1\n", encoding="utf-8")
            os.chmod(locked, stat.S_IXUSR)
            try:
                proc_perm = subprocess.run(
                    [sys.executable, "-B", str(SCRIPT_DIR / "recon_scan.py"), "--repo", str(locked)],
                    capture_output=True,
                    text=True,
                )
                if proc_perm.returncode != 0:
                    self.assertEqual(proc_perm.returncode, 2)
                    self.assertIn("error", proc_perm.stderr)
            finally:
                os.chmod(locked, stat.S_IRWXU)


if __name__ == "__main__":
    unittest.main()
