#!/usr/bin/env python3
"""Subprocess python3 -B -I isolation tests for harden-skill CLIs."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
INSPECT_SCRIPT = SCRIPTS_DIR / "inspect_skill.py"
APPLY_SCRIPT = SCRIPTS_DIR / "apply_candidate.py"
IMPORT_SCRIPT = SCRIPTS_DIR / "import_codex_receipt.py"


class CliIsolationTests(unittest.TestCase):
    """Verify CLI entrypoints run cleanly under python3 -B -I from any cwd."""

    def _run_isolated(self, script: Path, *args: str, cwd: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-B", "-I", str(script), *args],
            cwd=str(cwd),
            capture_output=True,
            text=True,
            check=False,
        )

    def test_inspect_skill_isolated_help_json_and_missing_target(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            neutral_cwd = root / "elsewhere"
            neutral_cwd.mkdir()
            skill_dir = root / "valid-skill"
            skill_dir.mkdir()
            (skill_dir / "SKILL.md").write_text(
                "---\nname: valid-skill\ndescription: Run isolated inspection test.\n---\n\n# Valid\n\nExecute step 1.\n",
                encoding="utf-8",
            )

            help_res = self._run_isolated(INSPECT_SCRIPT, "--help", cwd=neutral_cwd)
            self.assertEqual(help_res.returncode, 0, help_res.stderr)
            self.assertIn("skill_directory", help_res.stdout)

            ok_res = self._run_isolated(
                INSPECT_SCRIPT, str(skill_dir), "--profile", "catalog", "--format", "json", cwd=neutral_cwd
            )
            self.assertEqual(ok_res.returncode, 0, ok_res.stderr)
            report = json.loads(ok_res.stdout)
            self.assertEqual(report["summary"]["errors"], 0)

            missing_res = self._run_isolated(INSPECT_SCRIPT, str(root / "absent-skill"), cwd=neutral_cwd)
            self.assertEqual(missing_res.returncode, 2)

    def test_apply_candidate_isolated_help_dry_run_and_apply(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            neutral_cwd = root / "elsewhere"
            neutral_cwd.mkdir()
            target = root / "target-skill"
            candidate = root / "candidate-skill"
            target.mkdir()
            candidate.mkdir()
            (target / "SKILL.md").write_text(
                "---\nname: target-skill\ndescription: Baseline.\n---\n\n# Baseline\n", encoding="utf-8"
            )
            (candidate / "SKILL.md").write_text(
                "---\nname: target-skill\ndescription: Candidate.\n---\n\n# Candidate\n", encoding="utf-8"
            )
            base_manifest = root / "baseline.json"
            cand_manifest = root / "candidate.json"
            rollback_root = root / "rollback"

            help_res = self._run_isolated(APPLY_SCRIPT, "--help", cwd=neutral_cwd)
            self.assertEqual(help_res.returncode, 0, help_res.stderr)
            self.assertIn("apply-bundle", help_res.stdout)

            snap_base = self._run_isolated(APPLY_SCRIPT, "snapshot", str(target), str(base_manifest), cwd=neutral_cwd)
            self.assertEqual(snap_base.returncode, 0, snap_base.stderr)
            snap_cand = self._run_isolated(APPLY_SCRIPT, "snapshot", str(candidate), str(cand_manifest), cwd=neutral_cwd)
            self.assertEqual(snap_cand.returncode, 0, snap_cand.stderr)

            dry_res = self._run_isolated(
                APPLY_SCRIPT,
                "apply",
                str(target),
                str(candidate),
                str(base_manifest),
                "--candidate-manifest",
                str(cand_manifest),
                cwd=neutral_cwd,
            )
            self.assertEqual(dry_res.returncode, 0, dry_res.stderr)
            self.assertEqual(json.loads(dry_res.stdout)["mode"], "dry-run")

            apply_res = self._run_isolated(
                APPLY_SCRIPT,
                "apply",
                str(target),
                str(candidate),
                str(base_manifest),
                "--candidate-manifest",
                str(cand_manifest),
                "--apply",
                "--rollback-root",
                str(rollback_root),
                cwd=neutral_cwd,
            )
            self.assertEqual(apply_res.returncode, 0, apply_res.stderr)
            self.assertEqual(json.loads(apply_res.stdout)["mode"], "applied")
            self.assertIn("# Candidate", (target / "SKILL.md").read_text(encoding="utf-8"))

            import_res = self._run_isolated(IMPORT_SCRIPT, "--help", cwd=neutral_cwd)
            self.assertEqual(import_res.returncode, 0, import_res.stderr)


if __name__ == "__main__":
    unittest.main()
