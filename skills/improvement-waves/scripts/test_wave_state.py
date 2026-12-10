#!/usr/bin/env python3
"""Tests for skills/improvement-waves/scripts/wave_state.py."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parent / "wave_state.py"


def _wave_payload(
    wave: int,
    *,
    base_rev: str | None = None,
    end_rev: str | None = None,
    audit_lens: str = "correctness-and-simplification",
    fresh: bool = True,
    gates_passed: bool = True,
    blind_review_passed: bool = True,
    items_implemented: list[dict] | None = None,
    items_reverted: list | None = None,
    items_rejected: list[dict] | None = None,
    pending_tier2: list[dict] | None = None,
    hard_blocker: str | None = None,
) -> dict:
    resolved_base = base_rev if base_rev is not None else f"rev-{wave - 1}"
    is_clean = not items_implemented and not items_reverted and hard_blocker is None
    default_end = resolved_base if is_clean else f"rev-{wave}"
    return {
        "wave": wave,
        "base_rev": resolved_base,
        "end_rev": default_end if end_rev is None else end_rev,
        "audit_lens": audit_lens,
        "advisor": {
            "fresh": fresh,
            "capability_tier": "flagship",
            "effort": "medium",
            "requested_model": "flagship-default",
            "executed_model": "flagship-default",
        },
        "gates_passed": gates_passed,
        "blind_review_passed": blind_review_passed,
        "items_implemented": [] if items_implemented is None else items_implemented,
        "items_reverted": [] if items_reverted is None else items_reverted,
        "items_rejected": [] if items_rejected is None else items_rejected,
        "pending_tier2": [] if pending_tier2 is None else pending_tier2,
        "council_runs": [],
        "hard_blocker": hard_blocker,
    }


class WaveStateTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.cwd = self.root / "unrelated_cwd"
        self.cwd.mkdir()
        self.state = self.root / "state.json"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-B", "-I", str(SCRIPT), *args],
            cwd=self.cwd,
            text=True,
            capture_output=True,
            check=False,
        )

    def init_state(self, *extra: str, base_rev: str = "rev-0") -> subprocess.CompletedProcess[str]:
        res = self.run_cli(
            "init",
            "--state",
            str(self.state),
            "--scope",
            "src/",
            "--base-rev",
            base_rev,
            *extra,
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        return res

    def record_wave(self, name: str, payload: dict) -> subprocess.CompletedProcess[str]:
        p = self.root / name
        p.write_text(json.dumps(payload), encoding="utf-8")
        return self.run_cli("record", "--state", str(self.state), "--input", str(p))

    def test_convergence_happy_path_and_markdown_status(self) -> None:
        self.init_state()
        r1 = self.record_wave(
            "w1.json",
            _wave_payload(
                1,
                base_rev="rev-0",
                end_rev="rev-1",
                items_implemented=[
                    {
                        "id": "w1-clean",
                        "axis": "cleanup",
                        "summary": "Remove unused helper",
                        "door_type": "tier0",
                    }
                ],
            ),
        )
        self.assertEqual(r1.returncode, 0, r1.stderr)
        d1 = json.loads(r1.stdout)
        self.assertEqual(d1["verdict"], "CONTINUE")
        self.assertFalse(d1["is_clean"])
        self.assertEqual(d1["clean_streak"], 0)

        r2 = self.record_wave(
            "w2.json",
            _wave_payload(2, base_rev="rev-1", end_rev="rev-1", audit_lens="correctness-and-simplification"),
        )
        self.assertEqual(r2.returncode, 0, r2.stderr)
        d2 = json.loads(r2.stdout)
        self.assertEqual(d2["verdict"], "CONTINUE")
        self.assertTrue(d2["is_clean"])
        self.assertEqual(d2["clean_streak"], 1)

        r3 = self.record_wave(
            "w3.json",
            _wave_payload(3, base_rev="rev-1", end_rev="rev-1", audit_lens="architecture-and-contracts"),
        )
        self.assertEqual(r3.returncode, 0, r3.stderr)
        d3 = json.loads(r3.stdout)
        self.assertEqual(d3["verdict"], "CONVERGED")
        self.assertTrue(d3["is_clean"])
        self.assertEqual(d3["clean_streak"], 2)

        st = self.run_cli("status", "--state", str(self.state), "--format", "markdown")
        self.assertEqual(st.returncode, 0, st.stderr)
        self.assertIn("`CONVERGED`", st.stdout)
        self.assertIn("| 3 | `architecture-and-contracts` | True |", st.stdout)

    def test_clean_streak_resets_when_later_wave_lands_items(self) -> None:
        self.init_state()
        self.assertEqual(
            self.record_wave("w1.json", _wave_payload(1, base_rev="rev-0", end_rev="rev-0", audit_lens="lens-a")).returncode,
            0,
        )
        r2 = self.record_wave(
            "w2.json",
            _wave_payload(
                2,
                base_rev="rev-0",
                end_rev="rev-2",
                audit_lens="lens-b",
                items_implemented=[
                    {
                        "id": "w2-opt",
                        "axis": "optimization",
                        "summary": "Batch query",
                        "door_type": "tier1",
                    }
                ],
            ),
        )
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertEqual(json.loads(r2.stdout)["clean_streak"], 0)

        r3 = self.record_wave("w3.json", _wave_payload(3, base_rev="rev-2", end_rev="rev-2", audit_lens="lens-a"))
        self.assertEqual(r3.returncode, 0, r3.stderr)
        self.assertEqual(json.loads(r3.stdout)["clean_streak"], 1)
        self.assertEqual(json.loads(r3.stdout)["verdict"], "CONTINUE")

        r4 = self.record_wave("w4.json", _wave_payload(4, base_rev="rev-2", end_rev="rev-2", audit_lens="lens-b"))
        self.assertEqual(r4.returncode, 0, r4.stderr)
        self.assertEqual(json.loads(r4.stdout)["verdict"], "CONVERGED")

    def test_rubber_stamp_same_clean_lens_and_full_streak_uniqueness(self) -> None:
        self.init_state("--required-clean-waves", "3")
        self.assertEqual(
            self.record_wave("w1.json", _wave_payload(1, base_rev="rev-0", end_rev="rev-0", audit_lens="lens-a")).returncode,
            0,
        )
        before = self.state.read_text(encoding="utf-8")
        r_dup_adj = self.record_wave("w2_adj.json", _wave_payload(2, base_rev="rev-0", end_rev="rev-0", audit_lens="LENS-A"))
        self.assertEqual(r_dup_adj.returncode, 1)
        self.assertIn("rotate audit_lens", r_dup_adj.stderr)
        self.assertEqual(self.state.read_text(encoding="utf-8"), before)

        self.assertEqual(
            self.record_wave("w2.json", _wave_payload(2, base_rev="rev-0", end_rev="rev-0", audit_lens="lens-b")).returncode,
            0,
        )
        r_dup_streak = self.record_wave("w3_bad.json", _wave_payload(3, base_rev="rev-0", end_rev="rev-0", audit_lens="lens-a"))
        self.assertEqual(r_dup_streak.returncode, 1)
        self.assertIn("rotate audit_lens", r_dup_streak.stderr)

        r3_ok = self.record_wave("w3_ok.json", _wave_payload(3, base_rev="rev-0", end_rev="rev-0", audit_lens="lens-c"))
        self.assertEqual(r3_ok.returncode, 0, r3_ok.stderr)
        self.assertEqual(json.loads(r3_ok.stdout)["verdict"], "CONVERGED")

    def test_clean_wave_immutability_revision_chaining_and_terminal_lock(self) -> None:
        self.init_state("--required-clean-waves", "1")
        r_drift = self.record_wave("w1_drift.json", _wave_payload(1, base_rev="wrong-rev", end_rev="wrong-rev"))
        self.assertEqual(r_drift.returncode, 1)
        self.assertIn("must match prior revision", r_drift.stderr)

        r_clean_mutated = self.record_wave("w1_mut.json", _wave_payload(1, base_rev="rev-0", end_rev="rev-1"))
        self.assertEqual(r_clean_mutated.returncode, 1)
        self.assertIn("unchanged revision", r_clean_mutated.stderr)

        r_ok = self.record_wave("w1_ok.json", _wave_payload(1, base_rev="rev-0", end_rev="rev-0"))
        self.assertEqual(r_ok.returncode, 0, r_ok.stderr)
        self.assertEqual(json.loads(r_ok.stdout)["verdict"], "CONVERGED")

        r_after_stop = self.record_wave("w2_after.json", _wave_payload(2, base_rev="rev-0", end_rev="rev-0", audit_lens="lens-b"))
        self.assertEqual(r_after_stop.returncode, 1)
        self.assertIn("terminal verdict", r_after_stop.stderr)

    def test_advisor_freshness_gate_and_blind_review_guards(self) -> None:
        self.init_state()
        r_stale = self.record_wave("w1_stale.json", _wave_payload(1, fresh=False))
        self.assertEqual(r_stale.returncode, 1)

        r_gate = self.record_wave("w1_gate.json", _wave_payload(1, gates_passed=False))
        self.assertEqual(r_gate.returncode, 1)

        r_blind = self.record_wave(
            "w1_blind.json",
            _wave_payload(
                1,
                blind_review_passed=False,
                items_implemented=[
                    {
                        "id": "w1-fix",
                        "axis": "simplification",
                        "summary": "Inline wrapper",
                        "door_type": "tier0",
                    }
                ],
            ),
        )
        self.assertEqual(r_blind.returncode, 1)

    def test_duplicate_implemented_id_across_waves_is_rejected(self) -> None:
        self.init_state()
        item = {"id": "item-1", "axis": "cleanup", "summary": "First pass", "door_type": "tier0"}
        self.assertEqual(
            self.record_wave("w1.json", _wave_payload(1, base_rev="rev-0", end_rev="rev-1", items_implemented=[item])).returncode,
            0,
        )
        r2 = self.record_wave(
            "w2.json",
            _wave_payload(2, base_rev="rev-1", end_rev="rev-2", items_implemented=[item]),
        )
        self.assertEqual(r2.returncode, 1)
        self.assertIn("already implemented", r2.stderr)

    def test_tier2_pending_decisions_and_markdown_escaping(self) -> None:
        self.init_state()
        r1 = self.record_wave(
            "w1.json",
            _wave_payload(
                1,
                base_rev="rev-0",
                end_rev="rev-1",
                items_implemented=[
                    {
                        "id": "w1-enh",
                        "axis": "enhancement",
                        "summary": "Add input check",
                        "door_type": "tier1",
                    }
                ],
                pending_tier2=[{"id": "t2-db|1", "summary": "Line1\nLine2 `drop` | sign-off"}],
            ),
        )
        self.assertEqual(r1.returncode, 0, r1.stderr)
        self.assertEqual(
            self.record_wave("w2.json", _wave_payload(2, base_rev="rev-1", end_rev="rev-1", audit_lens="lens-a")).returncode,
            0,
        )
        r3 = self.record_wave(
            "w3.json",
            _wave_payload(3, base_rev="rev-1", end_rev="rev-1", audit_lens="lens-b"),
        )
        self.assertEqual(r3.returncode, 0, r3.stderr)
        self.assertEqual(json.loads(r3.stdout)["verdict"], "CONVERGED_WITH_PENDING_DECISIONS")
        st = self.run_cli("status", "--state", str(self.state), "--format", "markdown")
        self.assertIn("Pending Tier 2 Decisions", st.stdout)
        self.assertIn(r"`t2-db\|1` (wave 1): Line1 Line2 \`drop\` \| sign-off", st.stdout)

    def test_oscillation_guard_blocks_or_allows_with_reopened_reason(self) -> None:
        self.init_state()
        r1 = self.record_wave(
            "w1.json",
            _wave_payload(1, base_rev="rev-0", end_rev="rev-0", items_rejected=[{"id": "opt-cache", "reason": "No measured gain"}]),
        )
        self.assertEqual(r1.returncode, 0, r1.stderr)

        r2_bad = self.record_wave(
            "w2_bad.json",
            _wave_payload(
                2,
                base_rev="rev-0",
                end_rev="rev-2",
                audit_lens="lens-b",
                items_implemented=[
                    {
                        "id": "opt-cache",
                        "axis": "optimization",
                        "summary": "Add cache",
                        "door_type": "tier1",
                    }
                ],
            ),
        )
        self.assertEqual(r2_bad.returncode, 1)
        self.assertIn("reopened_reason", r2_bad.stderr)

        r2_ok = self.record_wave(
            "w2_ok.json",
            _wave_payload(
                2,
                base_rev="rev-0",
                end_rev="rev-2",
                audit_lens="lens-b",
                items_implemented=[
                    {
                        "id": "opt-cache",
                        "axis": "optimization",
                        "summary": "Add cache",
                        "door_type": "tier1",
                        "reopened_reason": "Profile shows 45% latency drop on hot path",
                    }
                ],
            ),
        )
        self.assertEqual(r2_ok.returncode, 0, r2_ok.stderr)

    def test_stall_budget_and_hard_blocker(self) -> None:
        self.init_state("--max-waves", "5")
        self.assertEqual(
            self.record_wave("w1.json", _wave_payload(1, base_rev="rev-0", end_rev="rev-0", items_reverted=["slice-a"])).returncode,
            0,
        )
        r2 = self.record_wave("w2.json", _wave_payload(2, base_rev="rev-0", end_rev="rev-0", items_reverted=["slice-b"]))
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertEqual(json.loads(r2.stdout)["verdict"], "STALLED")

        self.init_state("--force", "--max-waves", "2")
        self.assertEqual(
            self.record_wave(
                "b1.json",
                _wave_payload(
                    1,
                    base_rev="rev-0",
                    end_rev="rev-1",
                    items_implemented=[
                        {
                            "id": "w1-a",
                            "axis": "cleanup",
                            "summary": "Clean A",
                            "door_type": "tier0",
                        }
                    ],
                ),
            ).returncode,
            0,
        )
        b2 = self.record_wave("b2.json", _wave_payload(2, base_rev="rev-1", end_rev="rev-1", audit_lens="lens-a"))
        self.assertEqual(b2.returncode, 0, b2.stderr)
        self.assertEqual(json.loads(b2.stdout)["verdict"], "BUDGET_REACHED")

        self.init_state("--force")
        blk = self.record_wave("blk.json", _wave_payload(1, base_rev="rev-0", end_rev="rev-0", hard_blocker="Tests broken on baseline"))
        self.assertEqual(blk.returncode, 0, blk.stderr)
        self.assertEqual(json.loads(blk.stdout)["verdict"], "BLOCKED")

    def test_symlinks_directories_duplicate_keys_missing_files_and_wave_order(self) -> None:
        self.init_state()
        missing = self.run_cli("status", "--state", str(self.root / "missing.json"))
        self.assertEqual(missing.returncode, 2)

        missing_in = self.run_cli(
            "record",
            "--state",
            str(self.state),
            "--input",
            str(self.root / "no-wave.json"),
        )
        self.assertEqual(missing_in.returncode, 2)

        dir_target = self.root / "dir_state"
        dir_target.mkdir()
        dir_init = self.run_cli(
            "init",
            "--state",
            str(dir_target),
            "--scope",
            "src/",
            "--base-rev",
            "rev-0",
            "--force",
        )
        self.assertEqual(dir_init.returncode, 1)
        self.assertIn("expected regular file", dir_init.stderr)

        sym_state = self.root / "sym_state.json"
        sym_state.symlink_to(self.state)
        self.assertEqual(self.run_cli("status", "--state", str(sym_state)).returncode, 1)

        real_in = self.root / "real_in.json"
        real_in.write_text(json.dumps(_wave_payload(1)), encoding="utf-8")
        sym_in = self.root / "sym_in.json"
        sym_in.symlink_to(real_in)
        self.assertEqual(
            self.run_cli("record", "--state", str(self.state), "--input", str(sym_in)).returncode,
            1,
        )

        dup_in = self.root / "dup.json"
        dup_in.write_text('{"wave": 1, "wave": 1}', encoding="utf-8")
        self.assertEqual(
            self.run_cli("record", "--state", str(self.state), "--input", str(dup_in)).returncode,
            1,
        )

        bad_wave = self.record_wave("w3_skip.json", _wave_payload(3))
        self.assertEqual(bad_wave.returncode, 1)


if __name__ == "__main__":
    unittest.main()
