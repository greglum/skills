"""Unit tests for preflight_scan.py and convergence_state.py."""

from __future__ import annotations

import argparse
import contextlib
from copy import deepcopy
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import convergence_state
import preflight_scan


def run_git_test(repo: Path, *args: str) -> str:
    """Run git in an isolated config environment for fixture repos."""
    env = dict(os.environ)
    env["GIT_CONFIG_GLOBAL"] = os.devnull
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["LC_ALL"] = "C"
    proc = subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=Test", "-c", "user.email=test@example.com", *args],
        capture_output=True,
        text=True,
        check=True,
        env=env,
    )
    return proc.stdout.strip()


def init_fixture_repo(base_dir: Path) -> Path:
    """Create a clean temporary git repository with one initial commit."""
    repo = base_dir / "repo"
    repo.mkdir()
    run_git_test(repo, "init", "-b", "main")
    (repo / "README.md").write_text("# Fixture\n", encoding="utf-8")
    (repo / "pyproject.toml").write_text("[project]\nname = 'fixture'\n", encoding="utf-8")
    run_git_test(repo, "add", "README.md", "pyproject.toml")
    run_git_test(repo, "commit", "-m", "Initial commit")
    return repo


def make_valid_converged_state(repo: Path, commit_sha: str, occupied: list[str] | None = None) -> dict:
    """Construct a valid CONVERGED state dictionary matching schema invariants."""
    criteria = {
        key: {"description": desc, "status": "verified", "evidence": f"Verified at {commit_sha}"}
        for key, desc in convergence_state.ACCEPTANCE_CRITERIA.items()
    }
    return {
        "schema_version": 1,
        "worktree_path": str(repo),
        "branch": "arch/converge-test",
        "base_sha": commit_sha,
        "scope": "full-repository",
        "max_rounds": 5,
        "track_state": False,
        "occupied_paths": occupied or [],
        "baseline_checks": [{"command": "pytest", "exit_code": 0, "required": True}],
        "tasks": [
            {
                "id": "T-001",
                "title": "Consolidate pricing logic",
                "domain": "Business logic and domain model",
                "priority": "high",
                "status": "done",
                "failed_attempts": 0,
                "new_hypothesis": "",
                "blocker_reason": "",
            }
        ],
        "rounds": [
            {
                "round_id": "R-001",
                "status": "done",
                "task_ids": ["T-001"],
                "commit_sha": commit_sha,
                "touched_paths": ["src/pricing.py"],
                "override_occupied_paths": [],
                "legacy_retired": True,
                "coexistence_waiver": None,
                "verification": [{"command": "pytest", "exit_code": 0, "required": True}],
                "review": {"status": "passed", "unresolved_blockers": 0, "notes": ""},
                "anti_regression": {
                    "status": "enforced_and_proven",
                    "check_ref": "tests/test_arch.py",
                    "bad_form_proof": "Legacy import failed arch test exit 1",
                },
            }
        ],
        "acceptance_criteria": criteria,
        "final_gates": [{"command": "pytest", "exit_code": 0, "required": True}],
        "stop_status": "CONVERGED",
        "stop_reason": "All high/medium tasks finished and verified.",
    }


class PreflightScanTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="conv_pre_"))
        self.repo = init_fixture_repo(self.tmp)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_clean_repo_detects_tooling_and_near_cap_files(self) -> None:
        big = self.repo / "src" / "big.py"
        big.parent.mkdir(parents=True, exist_ok=True)
        big.write_text("x = 1\n" * 460, encoding="utf-8")
        run_git_test(self.repo, "add", "src/big.py")
        run_git_test(self.repo, "commit", "-m", "Add near-cap file")

        code, report = preflight_scan.build_report(str(self.repo), 80, 20, 450, 18000)
        self.assertEqual(code, 0)
        self.assertEqual(report["blockers"], [])
        self.assertIn("pyproject.toml", report["detected_tooling"])
        near_paths = [item["path"] for item in report["near_cap_files"]]
        self.assertIn("src/big.py", near_paths)

    def test_active_index_lock_blocks_with_exit_two(self) -> None:
        git_dir = Path(run_git_test(self.repo, "rev-parse", "--git-dir"))
        if not git_dir.is_absolute():
            git_dir = self.repo / git_dir
        (git_dir / "index.lock").write_text("locked", encoding="utf-8")

        code, report = preflight_scan.build_report(str(self.repo), 80, 20, 450, 18000)
        self.assertEqual(code, 2)
        self.assertTrue(any("index.lock" in b for b in report["blockers"]))

    def test_sibling_worktree_dirty_paths_populate_occupied_paths(self) -> None:
        wt_dir = self.tmp / "wt-sibling"
        run_git_test(self.repo, "worktree", "add", "-b", "feat/other", str(wt_dir), "HEAD")
        (wt_dir / "sibling_edit.py").write_text("dirty = True\n", encoding="utf-8")

        code, report = preflight_scan.build_report(str(self.repo), 80, 20, 450, 18000)
        self.assertEqual(code, 0)
        self.assertIn("sibling_edit.py", report["occupied_paths"])

    def test_cochange_hotspots_excludes_bulk_commits(self) -> None:
        (self.repo / "src").mkdir(exist_ok=True)
        for i in range(3):
            (self.repo / "src" / "a.py").write_text(f"v={i}\n", encoding="utf-8")
            (self.repo / "src" / "b.py").write_text(f"v={i}\n", encoding="utf-8")
            run_git_test(self.repo, "add", "src/a.py", "src/b.py")
            run_git_test(self.repo, "commit", "-m", f"rule update {i}")

        bulk_dir = self.repo / "bulk"
        bulk_dir.mkdir()
        for round_idx in range(2):
            for idx in range(6):
                (bulk_dir / f"f{idx}.py").write_text(f"r={round_idx}\n", encoding="utf-8")
            run_git_test(self.repo, "add", "bulk")
            run_git_test(self.repo, "commit", "-m", f"bulk edit {round_idx}")

        code, report = preflight_scan.build_report(str(self.repo), 80, 4, 450, 18000)
        self.assertEqual(code, 0)
        pairs = [tuple(h["files"]) for h in report["cochange_hotspots"]]
        self.assertIn(("src/a.py", "src/b.py"), pairs)
        self.assertFalse(any(p[0].startswith("bulk/") for p in pairs))


class ConvergenceStateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="conv_state_"))
        self.repo = init_fixture_repo(self.tmp)
        (self.repo / "src").mkdir()
        (self.repo / "src" / "pricing.py").write_text("def total():\n    return 10\n", encoding="utf-8")
        run_git_test(self.repo, "add", "src/pricing.py")
        run_git_test(self.repo, "commit", "-m", "Consolidate pricing")
        self.head_sha = run_git_test(self.repo, "rev-parse", "HEAD")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _run_validate(self, state: dict, check_stop: bool = False) -> tuple[list[str], dict]:
        state_dir = self.repo / ".convergence"
        state_dir.mkdir(exist_ok=True)
        (state_dir / "state.json").write_text(json.dumps(state), encoding="utf-8")
        errors, _, summary = convergence_state.validate_state_data(
            state,
            self.repo.resolve(),
            state_dir.resolve(),
            check_stop=check_stop,
        )
        return errors, summary

    def test_init_and_resume_protection(self) -> None:
        occ_file = self.tmp / "preflight.json"
        occ_file.write_text(json.dumps({"occupied_paths": ["dirty.py"]}), encoding="utf-8")
        init_args = argparse.Namespace(
            worktree=str(self.repo),
            state_dir=None,
            scope="core",
            max_rounds=4,
            occupied_from=str(occ_file),
            track_state=False,
            force=False,
        )
        bad_rounds = argparse.Namespace(**{**vars(init_args), "max_rounds": 0})
        with contextlib.redirect_stdout(io.StringIO()) as err_buf:
            self.assertEqual(convergence_state.init_state(bad_rounds), 1)
        self.assertIn("--max-rounds", err_buf.getvalue())
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(convergence_state.init_state(init_args), 0)
        self.assertTrue((self.repo / ".convergence" / "state.json").is_file())
        self.assertTrue((self.repo / ".convergence" / "progress.md").is_file())
        self.assertTrue((self.repo / ".convergence" / "adr" / "ADR-0000-template.md").is_file())
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(convergence_state.init_state(init_args), 1)

        loaded = json.loads((self.repo / ".convergence" / "state.json").read_text(encoding="utf-8"))
        self.assertEqual(loaded["occupied_paths"], ["dirty.py"])
        self.assertEqual(loaded["max_rounds"], 4)

    def test_valid_converged_and_blocked_only_states_pass(self) -> None:
        state = make_valid_converged_state(self.repo, self.head_sha)
        errors, summary = self._run_validate(state, check_stop=True)
        self.assertEqual(errors, [])
        self.assertEqual(summary["done_rounds"], 1)

        blocked_state = deepcopy(state)
        blocked_state["tasks"].append(
            {
                "id": "T-002",
                "title": "Public API field rename",
                "domain": "API interfaces and data contracts",
                "priority": "high",
                "status": "pending_confirmation",
                "failed_attempts": 0,
                "new_hypothesis": "",
                "blocker_reason": "Breaking wire contract needs approval.",
            }
        )
        blocked_state["stop_status"] = "BLOCKED_ONLY"
        errors_b, _ = self._run_validate(blocked_state, check_stop=True)
        self.assertEqual(errors_b, [])

    def test_planted_defects_fail_validation(self) -> None:
        base = make_valid_converged_state(self.repo, self.head_sha, occupied=["locked.py"])

        s1 = deepcopy(base)
        s1["rounds"][0]["commit_sha"] = "deadbeefdeadbeefdeadbeefdeadbeefdeadbeef"
        errs, _ = self._run_validate(s1)
        self.assertTrue(any("not a valid commit" in e for e in errs))

        s2 = deepcopy(base)
        s2["rounds"][0]["verification"][0]["exit_code"] = 1
        errs, _ = self._run_validate(s2)
        self.assertTrue(any("exited 1" in e for e in errs))

        s3 = deepcopy(base)
        s3["rounds"][0]["legacy_retired"] = False
        s3["rounds"][0]["coexistence_waiver"] = None
        errs, _ = self._run_validate(s3)
        self.assertTrue(any("legacy_retired" in e for e in errs))

        s4 = deepcopy(base)
        s4["rounds"][0]["review"]["unresolved_blockers"] = 2
        errs, _ = self._run_validate(s4)
        self.assertTrue(any("unresolved_blockers" in e for e in errs))

        s5 = deepcopy(base)
        s5["rounds"][0]["anti_regression"]["bad_form_proof"] = ""
        errs, _ = self._run_validate(s5)
        self.assertTrue(any("bad_form_proof" in e for e in errs))

        s6 = deepcopy(base)
        s6["rounds"][0]["touched_paths"].append("locked.py")
        errs, _ = self._run_validate(s6)
        self.assertTrue(any("occupied_paths" in e for e in errs))

        s7 = deepcopy(base)
        s7["tasks"].append(
            {
                "id": "T-009",
                "title": "Break cycle",
                "domain": "Naming",
                "priority": "high",
                "status": "in_progress",
                "failed_attempts": 2,
                "new_hypothesis": "",
                "blocker_reason": "",
            }
        )
        errs, _ = self._run_validate(s7)
        self.assertTrue(any("failed_attempts=2" in e for e in errs))

        s8 = deepcopy(base)
        s8["acceptance_criteria"]["no_unapproved_cycles"]["status"] = "unverified"
        errs, _ = self._run_validate(s8, check_stop=True)
        self.assertTrue(any("no_unapproved_cycles" in e for e in errs))

        s9 = deepcopy(base)
        (self.repo / "src" / "pricing.py").write_text("def total():\n    return 99\n", encoding="utf-8")
        errs, _ = self._run_validate(s9, check_stop=True)
        self.assertTrue(any("uncommitted product changes" in e for e in errs))
        run_git_test(self.repo, "checkout", "--", "src/pricing.py")

        state_dir = self.repo / ".convergence"
        state_dir.mkdir(exist_ok=True)
        (state_dir / "state.json").write_text(json.dumps(base), encoding="utf-8")
        run_git_test(self.repo, "add", ".convergence/state.json")
        errs, _ = self._run_validate(base, check_stop=False)
        self.assertTrue(any("must not be staged or tracked" in e for e in errs))


if __name__ == "__main__":
    unittest.main()
