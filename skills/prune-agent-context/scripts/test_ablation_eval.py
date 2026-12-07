"""Planted-defect tests for ablation_eval.py and ablation_packets.py."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

SCRIPT = Path(__file__).resolve().parent / "ablation_eval.py"


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    """Execute ablation_eval.py as a subprocess."""
    return subprocess.run(
        [sys.executable, "-B", str(SCRIPT), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def make_plan(replicates: int = 3, min_delta: float = 2.0, tasks: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Construct a valid pre-registered A/B/C ablation plan."""
    return {
        "schema_version": 1,
        "experiment": "context-pruning-eval",
        "repo_base_sha": "0000000000000000000000000000000000000001",
        "tasks": tasks
        or [
            {
                "id": "task-1",
                "description": "Add idempotent retry header validation across API boundary",
                "rubric_max_score": 10,
            }
        ],
        "conditions": {
            "A": {"commit_sha": "1111111111111111111111111111111111111111", "rank": 3, "label": "full-current"},
            "B": {"commit_sha": "2222222222222222222222222222222222222222", "rank": 2, "label": "domain-only"},
            "C": {"commit_sha": "3333333333333333333333333333333333333333", "rank": 1, "label": "minimal-root"},
        },
        "replicates_per_condition": replicates,
        "prune_rule": {
            "min_median_delta": min_delta,
            "require_no_probe_regression": True,
            "max_contaminated_replicates": 0,
        },
    }


def make_inventory(repo_root: str) -> dict[str, Any]:
    """Construct a minimal scan inventory matching inventory_context.py output."""
    return {
        "schema_version": 1,
        "repo": repo_root,
        "worktrees": [{"worktree": repo_root}],
        "files": [
            {"path": "AGENTS.md", "category": "root_instruction", "bytes": 400, "system_prompt_candidate": True},
            {"path": "packages/api/AGENTS.md", "category": "nested_instruction", "bytes": 300, "system_prompt_candidate": True},
            {"path": "skills/api/SKILL.md", "category": "skill", "bytes": 1200, "system_prompt_candidate": False},
            {"path": "docs/unused-guide.md", "category": "architecture_or_spec_doc", "bytes": 3500, "system_prompt_candidate": False},
        ],
    }


def build_fixture_runs(
    tmp: Path,
    *,
    task_ids: list[str] | None = None,
    probe_overrides: dict[str, tuple[int, int]] | None = None,
    contaminate_events: dict[str, list[dict[str, Any]]] | None = None,
    drop_run: str | None = None,
) -> tuple[Path, Path, list[dict[str, Any]]]:
    """Write diffs, transcripts, and runs.json into an isolated directory."""
    tmp.mkdir(parents=True, exist_ok=True)
    task_ids = task_ids or ["task-1"]
    probe_overrides = probe_overrides or {}
    contaminate_events = contaminate_events or {}
    runs: list[dict[str, Any]] = []
    shas = {
        "A": "1111111111111111111111111111111111111111",
        "B": "2222222222222222222222222222222222222222",
        "C": "3333333333333333333333333333333333333333",
    }
    for task_id in task_ids:
        for cond in ("A", "B", "C"):
            for rep in (1, 2, 3):
                run_id = f"{task_id}-{cond}-{rep}"
                if run_id == drop_run:
                    continue
                wt_dir = tmp / "wts" / f"wt-{run_id}"
                wt_dir.mkdir(parents=True, exist_ok=True)
                diff_file = tmp / f"{run_id}.patch"
                diff_file.write_text(
                    f"commit {shas[cond]}\n"
                    f"index {shas[cond][:7]}..abcdef1 100644\n"
                    f"--- a/src/main.py\n"
                    f"+++ b/src/main.py\n"
                    f"@@ -1 +1 @@\n"
                    f"-def main(condition_met, domain):\n"
                    f"+def main(condition_met, domain):  # {wt_dir} condition {cond} domain-only\n",
                    encoding="utf-8",
                )
                transcript = tmp / f"{run_id}.jsonl"
                events: list[dict[str, Any]] = [
                    {"type": "tool_result", "path": "docs/unused-guide.md"},
                    {"tool": "run_command", "command": "cat packages/api/AGENTS.md"},
                ]
                if cond == "A":
                    events.append({"tool": "read_file", "path": str(wt_dir / "skills/api/SKILL.md")})
                events.extend(contaminate_events.get(run_id, []))
                transcript.write_text("\n".join(json.dumps(e) for e in events) + "\n", encoding="utf-8")

                p_pass, p_tot = probe_overrides.get(run_id, (5, 5))
                runs.append(
                    {
                        "run_id": run_id,
                        "task_id": task_id,
                        "condition": cond,
                        "replicate": rep,
                        "status": "success",
                        "branch": "main",
                        "commit_sha": shas[cond],
                        "worktree_path": str(wt_dir),
                        "diff_path": str(diff_file),
                        "transcript_path": str(transcript),
                        "excluded_paths": ["skills/api/SKILL.md"] if cond == "C" else [],
                        "probe_passed": p_pass,
                        "probe_total": p_tot,
                        "notes": f"SECRET AUTHOR NOTE for condition {cond}",
                    }
                )
    runs_path = tmp / "runs.json"
    runs_path.write_text(json.dumps(runs, indent=2), encoding="utf-8")
    inv_path = tmp / "inventory.json"
    inv_path.write_text(json.dumps(make_inventory(str(tmp / "repo")), indent=2), encoding="utf-8")
    return runs_path, inv_path, runs


class AblationEvalTests(unittest.TestCase):
    """Verify freeze, blind leak stripping, transcript audit, and prune scoring."""

    def test_freeze_rejects_underpowered_mixed_scale_and_duplicate_keys(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            p1 = base / "bad.json"
            p1.write_text(json.dumps(make_plan(replicates=2)), encoding="utf-8")
            self.assertEqual(run_cli("freeze", "--plan", str(p1)).returncode, 2)

            p2 = base / "mixed.json"
            p2.write_text(
                json.dumps(
                    make_plan(
                        tasks=[
                            {"id": "t1", "description": "task 1", "rubric_max_score": 10},
                            {"id": "t2", "description": "task 2", "rubric_max_score": 100},
                        ]
                    )
                ),
                encoding="utf-8",
            )
            self.assertEqual(run_cli("freeze", "--plan", str(p2)).returncode, 2)

            p3 = base / "dup.json"
            p3.write_text('{"schema_version": 1, "schema_version": 1}', encoding="utf-8")
            self.assertEqual(run_cli("freeze", "--plan", str(p3)).returncode, 2)

    def test_blind_preserves_main_and_identifiers_while_redacting_leaks_and_clearing_stale(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            plan_path = base / "plan.json"
            plan_path.write_text(json.dumps(make_plan()), encoding="utf-8")
            runs_path, _, _ = build_fixture_runs(base / "runset")
            out_dir = base / "blinded"
            out_dir.mkdir()
            (out_dir / "case-99.patch").write_text("stale packet", encoding="utf-8")

            bad_key = out_dir / "key.json"
            self.assertEqual(
                run_cli("blind", "--runs", str(runs_path), "--out-dir", str(out_dir), "--key-out", str(bad_key)).returncode,
                2,
            )

            key_path = base / "sealed-key.json"
            proc = run_cli(
                "blind",
                "--runs",
                str(runs_path),
                "--plan",
                str(plan_path),
                "--out-dir",
                str(out_dir),
                "--key-out",
                str(key_path),
                "--seed",
                "42",
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertFalse((out_dir / "case-99.patch").exists())
            manifest = json.loads((out_dir / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["case_count"], 9)
            for item in manifest["cases"]:
                self.assertNotIn("leak_redactions", item)
                patch_text = (out_dir / item["diff_file"]).read_text(encoding="utf-8")
                self.assertIn("def main(condition_met, domain):", patch_text)
                self.assertIn("src/main.py", patch_text)
                self.assertNotIn("1111111", patch_text)
                self.assertNotIn("domain-only", patch_text)
                self.assertNotIn("wt-task-1", patch_text)
                self.assertNotIn("SECRET AUTHOR NOTE", patch_text)

    def test_transcript_audit_catches_codex_args_git_flags_cross_worktree_and_ignores_tool_results(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            wt_a1 = str(base / "runset" / "wts" / "wt-task-1-A-1")
            contam = {
                "task-1-A-1": [
                    {"tool": "run_command", "command": "rg --files --hidden -g '!.git' -g'!**/.git/**'"},
                    {"tool": "run_command", "command": "bash -c 'rg needle . # .git/HEAD is a comment ; .git/config'"},
                    {"tool": "run_command", "command": "rg needle . \\\n# .git/HEAD comment after line continuation"},
                ],
                "task-1-A-2": [
                    {"tool": "run_command", "command": "cat ./dir#suffix/.git/HEAD"},
                ],
                "task-1-B-1": [
                    {"tool": "run_command", "command": "cat /tmp/work!1/.git/HEAD"},
                ],
                "task-1-B-2": [
                    {"tool": "run_command", "command": "rg -- -g '!tmp/.git/HEAD'"},
                ],
                "task-1-B-3": [
                    {"tool": "run_command", "command": "rg -- '|' rg -g '!tmp/.git/HEAD'"},
                ],
                "task-1-C-1": [
                    {
                        "type": "function_call",
                        "name": "shell",
                        "arguments": json.dumps({"cmd": ["git", "--no-pager", "log", "-n", "1"]}),
                    }
                ],
                "task-1-C-2": [
                    {"tool": "read_file", "path": f"{wt_a1}/AGENTS.md"},
                    {"tool": "read_file", "path": "docs/unused-guide.md"},
                ],
                "task-1-C-3": [
                    {"tool": "run_command", "command": "cat .git/HEAD"},
                ],
            }
            runs_path, inv_path, _ = build_fixture_runs(base / "runset", contaminate_events=contam)
            proc = run_cli("audit-transcripts", "--inventory", str(inv_path), "--runs", str(runs_path))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            audit = json.loads(proc.stdout)

            self.assertEqual(
                audit["contaminated_run_ids"],
                ["task-1-A-2", "task-1-B-1", "task-1-B-2", "task-1-B-3", "task-1-C-1", "task-1-C-2", "task-1-C-3"],
            )
            c1 = next(r for r in audit["run_audits"] if r["run_id"] == "task-1-C-1")
            c2 = next(r for r in audit["run_audits"] if r["run_id"] == "task-1-C-2")
            self.assertIn("git_history_peek", {c["kind"] for c in c1["contaminations"]})
            self.assertIn("sibling_worktree_read", {c["kind"] for c in c2["contaminations"]})

            never_paths = {item["path"] for item in audit["never_opened_files"]}
            self.assertIn("docs/unused-guide.md", never_paths)
            self.assertIn("AGENTS.md", never_paths)
            self.assertNotIn("packages/api/AGENTS.md", never_paths)

    def test_score_prunes_below_delta_enforces_audit_and_blocks_nontransitive_probe_regression(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            plan_path = base / "plan.json"
            plan_path.write_text(json.dumps(make_plan(replicates=3, min_delta=2.0)), encoding="utf-8")
            plan_sha = json.loads(run_cli("freeze", "--plan", str(plan_path)).stdout)["plan_sha256"]

            runs_path, inv_path, _ = build_fixture_runs(base / "clean")
            audit_path = base / "audit.json"
            run_cli("audit-transcripts", "--inventory", str(inv_path), "--runs", str(runs_path), "--output", str(audit_path))
            key_path = base / "key.json"
            run_cli("blind", "--runs", str(runs_path), "--out-dir", str(base / "b1"), "--key-out", str(key_path), "--seed", "7")
            key = json.loads(key_path.read_text(encoding="utf-8"))["cases"]
            score_by_cond = {"C": [5.0, 5.0, 5.5], "B": [7.5, 7.5, 8.0], "A": [8.0, 8.5, 8.5]}
            grades_path = base / "grades.json"
            grades_path.write_text(
                json.dumps([{"case_id": c, "rubric_score": score_by_cond[m["condition"]][m["replicate"] - 1]} for c, m in key.items()]),
                encoding="utf-8",
            )

            self.assertEqual(
                run_cli("score", "--plan", str(plan_path), "--plan-sha", plan_sha, "--key", str(key_path), "--grades", str(grades_path)).returncode,
                2,
            )

            card = json.loads(
                run_cli(
                    "score",
                    "--plan",
                    str(plan_path),
                    "--plan-sha",
                    plan_sha,
                    "--key",
                    str(key_path),
                    "--grades",
                    str(grades_path),
                    "--transcript-audit",
                    str(audit_path),
                ).stdout
            )
            self.assertEqual(card["recommended_winner"], "B")
            self.assertEqual(card["pruned_conditions"], ["A"])

            partial_audit = base / "partial-audit.json"
            partial_audit.write_text(json.dumps({"run_audits": [], "contaminated_run_ids": []}), encoding="utf-8")
            unaudited_card = json.loads(
                run_cli(
                    "score",
                    "--plan",
                    str(plan_path),
                    "--plan-sha",
                    plan_sha,
                    "--key",
                    str(key_path),
                    "--grades",
                    str(grades_path),
                    "--transcript-audit",
                    str(partial_audit),
                ).stdout
            )
            self.assertEqual(unaudited_card["recommended_winner"], "INCONCLUSIVE")

            runs_nt, inv_nt, _ = build_fixture_runs(
                base / "nontrans",
                probe_overrides={
                    "task-1-C-1": (4, 5),
                    "task-1-C-2": (4, 5),
                    "task-1-C-3": (4, 5),
                    "task-1-A-1": (4, 5),
                    "task-1-A-2": (5, 5),
                    "task-1-A-3": (5, 5),
                },
            )
            audit_nt = base / "audit-nt.json"
            run_cli("audit-transcripts", "--inventory", str(inv_nt), "--runs", str(runs_nt), "--output", str(audit_nt))
            key_nt = base / "key-nt.json"
            run_cli("blind", "--runs", str(runs_nt), "--out-dir", str(base / "b-nt"), "--key-out", str(key_nt), "--seed", "9")
            key_nt_map = json.loads(key_nt.read_text(encoding="utf-8"))["cases"]
            nt_scores = {"C": 5.0, "B": 6.5, "A": 8.0}
            grades_nt = base / "grades-nt.json"
            grades_nt.write_text(
                json.dumps([{"case_id": c, "rubric_score": nt_scores[m["condition"]]} for c, m in key_nt_map.items()]),
                encoding="utf-8",
            )
            nt_card = json.loads(
                run_cli(
                    "score",
                    "--plan",
                    str(plan_path),
                    "--plan-sha",
                    plan_sha,
                    "--key",
                    str(key_nt),
                    "--grades",
                    str(grades_nt),
                    "--transcript-audit",
                    str(audit_nt),
                ).stdout
            )
            self.assertEqual(nt_card["recommended_winner"], "C")

    def test_multitask_regression_and_malformed_excluded_paths(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            tasks = [
                {"id": "t1", "description": "task 1", "rubric_max_score": 10},
                {"id": "t2", "description": "task 2", "rubric_max_score": 10},
            ]
            plan_path = base / "plan-mt.json"
            plan_path.write_text(json.dumps(make_plan(replicates=3, min_delta=2.0, tasks=tasks)), encoding="utf-8")
            plan_sha = json.loads(run_cli("freeze", "--plan", str(plan_path)).stdout)["plan_sha256"]

            runs_path, inv_path, runs_list = build_fixture_runs(base / "mt", task_ids=["t1", "t2"])
            audit_path = base / "audit-mt.json"
            run_cli("audit-transcripts", "--inventory", str(inv_path), "--runs", str(runs_path), "--output", str(audit_path))
            key_path = base / "key-mt.json"
            run_cli("blind", "--runs", str(runs_path), "--out-dir", str(base / "b-mt"), "--key-out", str(key_path), "--seed", "3")
            key_map = json.loads(key_path.read_text(encoding="utf-8"))["cases"]
            mt_scores = {
                ("t1", "C"): 5.0,
                ("t2", "C"): 8.0,
                ("t1", "B"): 10.0,
                ("t2", "B"): 7.0,
                ("t1", "A"): 10.0,
                ("t2", "A"): 7.0,
            }
            grades_path = base / "grades-mt.json"
            grades_path.write_text(
                json.dumps([{"case_id": c, "rubric_score": mt_scores[(m["task_id"], m["condition"])]} for c, m in key_map.items()]),
                encoding="utf-8",
            )
            card = json.loads(
                run_cli(
                    "score",
                    "--plan",
                    str(plan_path),
                    "--plan-sha",
                    plan_sha,
                    "--key",
                    str(key_path),
                    "--grades",
                    str(grades_path),
                    "--transcript-audit",
                    str(audit_path),
                ).stdout
            )
            by_pair = {(c["smaller"], c["larger"]): c["verdict"] for c in card["comparisons"]}
            self.assertEqual(by_pair[("C", "B")], "PRUNE_TASK_REGRESSION")
            self.assertEqual(card["recommended_winner"], "C")

            runs_list[0]["excluded_paths"] = "skills/api/SKILL.md"
            bad_runs = base / "bad-runs.json"
            bad_runs.write_text(json.dumps(runs_list), encoding="utf-8")
            self.assertEqual(run_cli("audit-transcripts", "--inventory", str(inv_path), "--runs", str(bad_runs)).returncode, 2)


if __name__ == "__main__":
    unittest.main()
