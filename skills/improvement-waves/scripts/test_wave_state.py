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
    capability_tier: str = "flagship",
    effort: str = "medium",
    advisor_attests_clean: bool | None = None,
    gates_passed: bool = True,
    blind_review_passed: bool = True,
    self_review_disclosed: bool | None = None,
    items_implemented: list[dict] | None = None,
    items_reverted: list | None = None,
    open_material_items: list[dict] | None = None,
    items_rejected: list[dict] | None = None,
    pending_tier2: list[dict] | None = None,
    council_runs: list | None = None,
    hard_blocker: str | None = None,
) -> dict:
    resolved_base = base_rev if base_rev is not None else f"rev-{wave - 1}"
    impl = [] if items_implemented is None else items_implemented
    reverted = [] if items_reverted is None else items_reverted
    open_items = [] if open_material_items is None else open_material_items
    is_clean = not impl and not reverted and not open_items and hard_blocker is None
    default_end = resolved_base if is_clean else f"rev-{wave}"
    payload = {
        "wave": wave,
        "base_rev": resolved_base,
        "end_rev": default_end if end_rev is None else end_rev,
        "audit_lens": audit_lens,
        "advisor": {
            "fresh": fresh,
            "capability_tier": capability_tier,
            "effort": effort,
            "requested_model": "flagship-default",
            "executed_model": "flagship-default",
        },
        "advisor_attests_clean": is_clean if advisor_attests_clean is None else advisor_attests_clean,
        "gates_passed": gates_passed,
        "blind_review_passed": blind_review_passed,
        "items_implemented": impl,
        "items_reverted": reverted,
        "open_material_items": open_items,
        "items_rejected": [] if items_rejected is None else items_rejected,
        "pending_tier2": [] if pending_tier2 is None else pending_tier2,
        "council_runs": [] if council_runs is None else council_runs,
        "hard_blocker": hard_blocker,
    }
    if self_review_disclosed is not None:
        payload["self_review_disclosed"] = self_review_disclosed
    return payload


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
                    {"id": "w1-clean", "axis": "cleanup", "summary": "Remove unused helper", "door_type": "tier0"}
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
        self.assertEqual(json.loads(r2.stdout)["clean_streak"], 1)

        r3 = self.record_wave(
            "w3.json",
            _wave_payload(3, base_rev="rev-1", end_rev="rev-1", audit_lens="architecture-and-contracts"),
        )
        self.assertEqual(r3.returncode, 0, r3.stderr)
        self.assertEqual(json.loads(r3.stdout)["verdict"], "CONVERGED")

        st = self.run_cli("status", "--state", str(self.state), "--format", "markdown")
        self.assertEqual(st.returncode, 0, st.stderr)
        self.assertIn("`CONVERGED`", st.stdout)
        self.assertIn("| 3 | `architecture-and-contracts` | True |", st.stdout)

    def test_sequential_mode_and_midrun_unavailable_blocker(self) -> None:
        self.init_state("--delegation-mode", "sequential", "--required-clean-waves", "1")
        r_no_disclose = self.record_wave(
            "s1_bad.json",
            _wave_payload(
                1,
                base_rev="rev-0",
                end_rev="rev-1",
                fresh=False,
                capability_tier="host-sequential",
                blind_review_passed=False,
                self_review_disclosed=False,
                items_implemented=[{"id": "s1", "axis": "cleanup", "summary": "Fix", "door_type": "tier0"}],
            ),
        )
        self.assertEqual(r_no_disclose.returncode, 1)

        r1 = self.record_wave(
            "s1.json",
            _wave_payload(
                1,
                base_rev="rev-0",
                end_rev="rev-1",
                fresh=False,
                capability_tier="host-sequential",
                blind_review_passed=False,
                self_review_disclosed=True,
                items_implemented=[{"id": "s1", "axis": "cleanup", "summary": "Fix", "door_type": "tier0"}],
            ),
        )
        self.assertEqual(r1.returncode, 0, r1.stderr)

        r2 = self.record_wave(
            "s2.json",
            _wave_payload(
                2,
                base_rev="rev-1",
                end_rev="rev-1",
                fresh=False,
                capability_tier="host-sequential",
                blind_review_passed=False,
            ),
        )
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertEqual(json.loads(r2.stdout)["verdict"], "CONVERGED_SEQUENTIAL_UNVERIFIED")

        self.init_state("--force", "--delegation-mode", "delegated")
        blk = self.record_wave(
            "blk_unavail.json",
            _wave_payload(
                1,
                base_rev="rev-0",
                end_rev="rev-0",
                fresh=False,
                advisor_attests_clean=False,
                hard_blocker="Fresh advisor unavailable",
            ),
        )
        self.assertEqual(blk.returncode, 0, blk.stderr)
        self.assertEqual(json.loads(blk.stdout)["verdict"], "BLOCKED")

        self.init_state("--force", "--delegation-mode", "delegated")
        blk_rev_dirty = self.record_wave(
            "blk_reviewer_dirty.json",
            _wave_payload(
                1,
                base_rev="rev-0",
                end_rev="rev-1",
                fresh=True,
                advisor_attests_clean=False,
                blind_review_passed=False,
                open_material_items=[{"id": "unrev-1", "summary": "Unreverted change"}],
                hard_blocker="Independent blind reviewer unavailable after integration",
            ),
        )
        self.assertEqual(blk_rev_dirty.returncode, 1)
        self.assertIn("unchanged revision", blk_rev_dirty.stderr)

        blk_rev = self.record_wave(
            "blk_reviewer.json",
            _wave_payload(
                1,
                base_rev="rev-0",
                end_rev="rev-0",
                fresh=True,
                advisor_attests_clean=False,
                blind_review_passed=False,
                open_material_items=[{"id": "unrev-1", "summary": "Isolated unreviewed branch off active checkout"}],
                hard_blocker="Independent blind reviewer unavailable after integration",
            ),
        )
        self.assertEqual(blk_rev.returncode, 0, blk_rev.stderr)
        self.assertEqual(json.loads(blk_rev.stdout)["verdict"], "BLOCKED")

    def test_open_material_items_and_clean_attestation_guards(self) -> None:
        self.init_state()
        r_contra = self.record_wave(
            "w1_contra.json",
            _wave_payload(
                1,
                base_rev="rev-0",
                end_rev="rev-0",
                advisor_attests_clean=True,
                open_material_items=[{"id": "m1", "summary": "Open fix"}],
            ),
        )
        self.assertEqual(r_contra.returncode, 1)

        r_not_clean = self.record_wave(
            "w1_open.json",
            _wave_payload(1, base_rev="rev-0", end_rev="rev-0", advisor_attests_clean=False),
        )
        self.assertEqual(r_not_clean.returncode, 0, r_not_clean.stderr)
        self.assertFalse(json.loads(r_not_clean.stdout)["is_clean"])
        self.assertEqual(json.loads(r_not_clean.stdout)["clean_streak"], 0)

        r2_open = self.record_wave(
            "w2_open.json",
            _wave_payload(
                2,
                base_rev="rev-0",
                end_rev="rev-0",
                advisor_attests_clean=False,
                open_material_items=[{"id": "m1", "summary": "Open fix"}],
            ),
        )
        self.assertEqual(r2_open.returncode, 0, r2_open.stderr)
        r3_open = self.record_wave(
            "w3_open.json",
            _wave_payload(
                3,
                base_rev="rev-0",
                end_rev="rev-0",
                advisor_attests_clean=False,
                open_material_items=[{"id": "m1", "summary": "Open fix"}],
            ),
        )
        self.assertEqual(r3_open.returncode, 0, r3_open.stderr)
        self.assertEqual(json.loads(r3_open.stdout)["verdict"], "STALLED")

    def test_advisor_tier_effort_and_freshness_enforcement(self) -> None:
        self.init_state()
        self.assertEqual(
            self.record_wave("bad_tier.json", _wave_payload(1, capability_tier="local-triage")).returncode,
            1,
        )
        self.assertEqual(
            self.record_wave("bad_workhorse.json", _wave_payload(1, capability_tier="workhorse")).returncode,
            1,
        )
        self.assertEqual(
            self.record_wave("bad_effort.json", _wave_payload(1, effort="low")).returncode,
            1,
        )
        self.assertEqual(
            self.record_wave(
                "stale_impl.json",
                _wave_payload(
                    1,
                    fresh=False,
                    items_implemented=[{"id": "x1", "axis": "cleanup", "summary": "Fix", "door_type": "tier0"}],
                ),
            ).returncode,
            1,
        )

    def test_clean_streak_resets_and_full_streak_lens_uniqueness(self) -> None:
        self.init_state("--required-clean-waves", "3")
        self.assertEqual(
            self.record_wave("w1.json", _wave_payload(1, base_rev="rev-0", end_rev="rev-0", audit_lens="lens-a")).returncode,
            0,
        )
        before = self.state.read_text(encoding="utf-8")
        r_dup_adj = self.record_wave("w2_adj.json", _wave_payload(2, base_rev="rev-0", end_rev="rev-0", audit_lens="LENS-A"))
        self.assertEqual(r_dup_adj.returncode, 1)
        self.assertEqual(self.state.read_text(encoding="utf-8"), before)

        r2_impl = self.record_wave(
            "w2_impl.json",
            _wave_payload(
                2,
                base_rev="rev-0",
                end_rev="rev-2",
                audit_lens="lens-b",
                items_implemented=[{"id": "w2-opt", "axis": "optimization", "summary": "Batch query", "door_type": "tier1"}],
            ),
        )
        self.assertEqual(r2_impl.returncode, 0, r2_impl.stderr)
        self.assertEqual(json.loads(r2_impl.stdout)["clean_streak"], 0)

        self.assertEqual(
            self.record_wave("w3.json", _wave_payload(3, base_rev="rev-2", end_rev="rev-2", audit_lens="lens-a")).returncode,
            0,
        )
        self.assertEqual(
            self.record_wave("w4.json", _wave_payload(4, base_rev="rev-2", end_rev="rev-2", audit_lens="lens-b")).returncode,
            0,
        )
        self.assertEqual(
            self.record_wave("w5_dup.json", _wave_payload(5, base_rev="rev-2", end_rev="rev-2", audit_lens="lens-a")).returncode,
            1,
        )
        r5_ok = self.record_wave("w5_ok.json", _wave_payload(5, base_rev="rev-2", end_rev="rev-2", audit_lens="lens-c"))
        self.assertEqual(r5_ok.returncode, 0, r5_ok.stderr)
        self.assertEqual(json.loads(r5_ok.stdout)["verdict"], "CONVERGED")

    def test_clean_wave_immutability_revision_chaining_and_terminal_lock(self) -> None:
        self.init_state("--required-clean-waves", "1")
        self.assertEqual(
            self.record_wave("w1_drift.json", _wave_payload(1, base_rev="wrong-rev", end_rev="wrong-rev")).returncode,
            1,
        )
        self.assertEqual(
            self.record_wave("w1_mut.json", _wave_payload(1, base_rev="rev-0", end_rev="rev-1", advisor_attests_clean=True)).returncode,
            1,
        )
        self.assertEqual(
            self.record_wave(
                "w1_unrev_chg.json",
                _wave_payload(
                    1,
                    base_rev="rev-0",
                    end_rev="rev-1",
                    advisor_attests_clean=False,
                    gates_passed=False,
                    blind_review_passed=False,
                ),
            ).returncode,
            1,
        )
        self.assertEqual(
            self.record_wave(
                "w1_rev_chg.json",
                _wave_payload(
                    1,
                    base_rev="rev-0",
                    end_rev="rev-1",
                    advisor_attests_clean=False,
                    gates_passed=False,
                    blind_review_passed=False,
                    items_reverted=["slice-a"],
                ),
            ).returncode,
            1,
        )
        r_ok = self.record_wave("w1_ok.json", _wave_payload(1, base_rev="rev-0", end_rev="rev-0"))
        self.assertEqual(r_ok.returncode, 0, r_ok.stderr)
        self.assertEqual(json.loads(r_ok.stdout)["verdict"], "CONVERGED")
        self.assertEqual(
            self.record_wave("w2_after.json", _wave_payload(2, base_rev="rev-0", end_rev="rev-0", audit_lens="lens-b")).returncode,
            1,
        )

    def test_tier2_completion_clears_pending_and_markdown_escapes(self) -> None:
        self.init_state()
        r1 = self.record_wave(
            "w1.json",
            _wave_payload(
                1,
                base_rev="rev-0",
                end_rev="rev-1",
                items_implemented=[{"id": "w1-enh", "axis": "enhancement", "summary": "Add check", "door_type": "tier1"}],
                pending_tier2=[
                    {"id": "t2-resolved", "summary": "Authorized migration"},
                    {"id": "t2-db|1", "summary": "Line1\nLine2 `drop` | sign-off"},
                ],
            ),
        )
        self.assertEqual(r1.returncode, 0, r1.stderr)
        r2_wrong_door = self.record_wave(
            "w2_wrong_door.json",
            _wave_payload(
                2,
                base_rev="rev-1",
                end_rev="rev-2",
                items_implemented=[{"id": "t2-resolved", "axis": "enhancement", "summary": "Bypass door", "door_type": "tier1"}],
            ),
        )
        self.assertEqual(r2_wrong_door.returncode, 1)
        self.assertIn("tier2_authorized", r2_wrong_door.stderr)
        r2 = self.record_wave(
            "w2.json",
            _wave_payload(
                2,
                base_rev="rev-1",
                end_rev="rev-2",
                items_implemented=[{"id": "t2-resolved", "axis": "enhancement", "summary": "Run migration", "door_type": "tier2_authorized"}],
            ),
        )
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertEqual(json.loads(r2.stdout)["pending_tier2_count"], 1)

        self.assertEqual(
            self.record_wave("w3.json", _wave_payload(3, base_rev="rev-2", end_rev="rev-2", audit_lens="lens-a")).returncode,
            0,
        )
        r4 = self.record_wave("w4.json", _wave_payload(4, base_rev="rev-2", end_rev="rev-2", audit_lens="lens-b"))
        self.assertEqual(r4.returncode, 0, r4.stderr)
        self.assertEqual(json.loads(r4.stdout)["verdict"], "CONVERGED_WITH_PENDING_DECISIONS")
        st = self.run_cli("status", "--state", str(self.state), "--format", "markdown")
        self.assertIn(r"`t2-db\|1` (wave 1): Line1 Line2 \`drop\` \| sign-off", st.stdout)
        self.assertNotIn("t2-resolved` (wave", st.stdout)

        self.init_state("--force", "--required-clean-waves", "1")
        self.assertEqual(
            self.record_wave(
                "c1.json",
                _wave_payload(
                    1,
                    base_rev="rev-0",
                    end_rev="rev-1",
                    items_implemented=[{"id": "a", "axis": "cleanup", "summary": "A", "door_type": "tier0"}],
                    pending_tier2=[{"id": "t2-only", "summary": "Approve"}],
                ),
            ).returncode,
            0,
        )
        self.assertEqual(
            self.record_wave(
                "c2.json",
                _wave_payload(
                    2,
                    base_rev="rev-1",
                    end_rev="rev-2",
                    items_implemented=[{"id": "t2-only", "axis": "cleanup", "summary": "Done", "door_type": "tier2_authorized"}],
                ),
            ).returncode,
            0,
        )
        c3 = self.record_wave("c3.json", _wave_payload(3, base_rev="rev-2", end_rev="rev-2", audit_lens="lens-a"))
        self.assertEqual(c3.returncode, 0, c3.stderr)
        self.assertEqual(json.loads(c3.stdout)["verdict"], "CONVERGED")

    def test_duplicate_implemented_oscillation_and_budget(self) -> None:
        self.init_state("--max-waves", "3")
        r1 = self.record_wave(
            "w1.json",
            _wave_payload(
                1,
                base_rev="rev-0",
                end_rev="rev-1",
                items_implemented=[{"id": "item-1", "axis": "cleanup", "summary": "Clean", "door_type": "tier0"}],
                items_rejected=[{"id": "opt-cache", "reason": "No measured gain"}],
            ),
        )
        self.assertEqual(r1.returncode, 0, r1.stderr)
        self.assertEqual(
            self.record_wave(
                "w2_dup.json",
                _wave_payload(
                    2,
                    base_rev="rev-1",
                    end_rev="rev-2",
                    items_implemented=[{"id": "item-1", "axis": "cleanup", "summary": "Again", "door_type": "tier0"}],
                ),
            ).returncode,
            1,
        )
        self.assertEqual(
            self.record_wave(
                "w2_osc.json",
                _wave_payload(
                    2,
                    base_rev="rev-1",
                    end_rev="rev-2",
                    items_implemented=[{"id": "opt-cache", "axis": "optimization", "summary": "Cache", "door_type": "tier1"}],
                ),
            ).returncode,
            1,
        )
        r2_park_impl = self.record_wave(
            "w2_park_impl.json",
            _wave_payload(
                2,
                base_rev="rev-1",
                end_rev="rev-1",
                audit_lens="lens-a",
                pending_tier2=[{"id": "item-1", "summary": "Park already implemented"}],
            ),
        )
        self.assertEqual(r2_park_impl.returncode, 1)
        self.assertIn("already-implemented", r2_park_impl.stderr)

        r2 = self.record_wave(
            "w2_ok.json",
            _wave_payload(
                2,
                base_rev="rev-1",
                end_rev="rev-2",
                items_implemented=[
                    {
                        "id": "opt-cache",
                        "axis": "optimization",
                        "summary": "Cache",
                        "door_type": "tier1",
                        "reopened_reason": "45% measured improvement",
                    }
                ],
            ),
        )
        self.assertEqual(r2.returncode, 0, r2.stderr)
        r3 = self.record_wave("w3.json", _wave_payload(3, base_rev="rev-2", end_rev="rev-2", audit_lens="lens-a"))
        self.assertEqual(r3.returncode, 0, r3.stderr)
        self.assertEqual(json.loads(r3.stdout)["verdict"], "BUDGET_REACHED")

    def test_size_cap_preservation_nan_symlinks_dirs_and_missing_files(self) -> None:
        self.init_state()
        big_summary = "x" * 300000
        self.assertEqual(
            self.record_wave(
                "w1_big.json",
                _wave_payload(
                    1,
                    base_rev="rev-0",
                    end_rev="rev-1",
                    items_implemented=[{"id": "big-1", "axis": "cleanup", "summary": big_summary, "door_type": "tier0"}],
                ),
            ).returncode,
            0,
        )
        before_big = self.state.read_text(encoding="utf-8")
        r2_overflow = self.record_wave(
            "w2_big.json",
            _wave_payload(
                2,
                base_rev="rev-1",
                end_rev="rev-2",
                items_implemented=[{"id": "big-2", "axis": "cleanup", "summary": big_summary, "door_type": "tier0"}],
            ),
        )
        self.assertEqual(r2_overflow.returncode, 1)
        self.assertIn("exceeds", r2_overflow.stderr)
        self.assertEqual(self.state.read_text(encoding="utf-8"), before_big)
        self.assertEqual(self.run_cli("status", "--state", str(self.state)).returncode, 0)

        nan_path = self.root / "nan.json"
        nan_path.write_text(
            json.dumps(_wave_payload(2, base_rev="rev-1", end_rev="rev-1")).replace('"council_runs": []', '"council_runs": [NaN]'),
            encoding="utf-8",
        )
        r_nan = self.run_cli("record", "--state", str(self.state), "--input", str(nan_path))
        self.assertEqual(r_nan.returncode, 1)
        self.assertIn("nonstandard JSON constant", r_nan.stderr)

        inf_path = self.root / "inf_float.json"
        inf_path.write_text(
            json.dumps(_wave_payload(2, base_rev="rev-1", end_rev="rev-1")).replace('"council_runs": []', '"council_runs": [1e999]'),
            encoding="utf-8",
        )
        r_inf = self.run_cli("record", "--state", str(self.state), "--input", str(inf_path))
        self.assertEqual(r_inf.returncode, 1)
        self.assertIn("non-finite JSON float", r_inf.stderr)

        self.assertEqual(self.run_cli("status", "--state", str(self.root / "missing.json")).returncode, 2)
        self.assertEqual(
            self.run_cli("record", "--state", str(self.state), "--input", str(self.root / "no-wave.json")).returncode,
            2,
        )
        dir_target = self.root / "dir_state"
        dir_target.mkdir()
        self.assertEqual(
            self.run_cli("init", "--state", str(dir_target), "--scope", "src/", "--base-rev", "rev-0", "--force").returncode,
            1,
        )
        sym_state = self.root / "sym_state.json"
        sym_state.symlink_to(self.state)
        self.assertEqual(self.run_cli("status", "--state", str(sym_state)).returncode, 1)


if __name__ == "__main__":
    unittest.main()
