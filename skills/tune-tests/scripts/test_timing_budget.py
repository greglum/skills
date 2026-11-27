#!/usr/bin/env python3
"""Tests for timing_budget.py using synthetic timing fixtures."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("timing_budget.py")


def _run_cli(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        check=False,
        capture_output=True,
        text=True,
    )


class TimingBudgetTests(unittest.TestCase):
    """Exercise category aggregation, median reruns, --over output, and error exits."""

    def test_median_rerun_clears_single_spike_and_flags_consistent_slow_test(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            map_path = root / "map.json"
            map_path.write_text(
                json.dumps(
                    {
                        "file_budget_ms": 100,
                        "categories": [
                            {"name": "Pure", "budget_ms": 5},
                            {"name": "Browser"},
                        ],
                        "files": {
                            "tests/pure.test.ts": "Pure",
                            "tests/slow_setup.test.ts": "Pure",
                            "tests/e2e.test.ts": "Browser",
                        },
                    }
                ),
                encoding="utf-8",
            )
            pass_log = root / "pass.log"
            pass_log.write_text(
                "\n".join(
                    [
                        "file_ms 12.0 tests/pure.test.ts",
                        "test_ms 14.0 tests/pure.test.ts > spiked once",
                        "test_ms 9.5 tests/pure.test.ts > duplicate name",
                        "test_ms 1.0 tests/pure.test.ts > duplicate name",
                        "file_ms 150.0 tests/slow_setup.test.ts",
                        "test_ms 2.0 tests/slow_setup.test.ts > fast test",
                        "file_ms 40.0 tests/e2e.test.ts",
                        "test_ms 250.0 tests/e2e.test.ts > flow",
                        "file_ms 10.0 tests/extra.test.ts",
                        "test_ms 3.0 tests/extra.test.ts > unmapped",
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            rerun_1 = root / "rerun-1.log"
            rerun_1.write_text(
                "\n".join(
                    [
                        "test_ms 2.0 tests/pure.test.ts > spiked once",
                        "test_ms 8.0 tests/pure.test.ts > duplicate name",
                        "test_ms 1.2 tests/pure.test.ts > duplicate name",
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            rerun_2 = root / "rerun-2.log"
            rerun_2.write_text(
                "\n".join(
                    [
                        "test_ms 2.5 tests/pure.test.ts > spiked once",
                        "test_ms 7.0 tests/pure.test.ts > duplicate name",
                        "test_ms 0.8 tests/pure.test.ts > duplicate name",
                    ]
                )
                + "\n",
                encoding="utf-8",
            )

            over_res = _run_cli(["--map", str(map_path), "--over", str(pass_log)])
            self.assertEqual(over_res.returncode, 0, over_res.stderr)
            self.assertEqual(
                over_res.stdout.strip().splitlines(),
                ["tests/pure.test.ts", "tests/slow_setup.test.ts"],
            )

            json_res = _run_cli(
                ["--map", str(map_path), "--format", "json", str(pass_log), str(rerun_1), str(rerun_2)]
            )
            self.assertEqual(json_res.returncode, 0, json_res.stderr)
            payload = json.loads(json_res.stdout)
            rows_by_name = {row["name"]: row for row in payload["rows"]}
            self.assertEqual(rows_by_name["Pure"]["over_budget"], 1)
            self.assertEqual(rows_by_name["Unclassified"]["tests"], 1)
            self.assertEqual(payload["over_budget_tests"][0]["effective_ms"], 7.5)

            md_res = _run_cli(["--map", str(map_path), str(pass_log), str(rerun_1), str(rerun_2)])
            self.assertEqual(md_res.returncode, 0, md_res.stderr)
            self.assertIn("| Pure |", md_res.stdout)
            self.assertIn("| Unclassified |", md_res.stdout)

    def test_jsonl_input_matches_line_format(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            map_path = root / "map.json"
            map_path.write_text(
                json.dumps(
                    {
                        "file_budget_ms": 50,
                        "categories": [{"name": "Unit", "budget_ms": 5}],
                        "files": {"a.py": "Unit"},
                    }
                ),
                encoding="utf-8",
            )
            line_log = root / "pass.log"
            line_log.write_text("file_ms 10 a.py\ntest_ms 6 a.py > slow\n", encoding="utf-8")
            jsonl_log = root / "pass.jsonl"
            jsonl_log.write_text(
                json.dumps({"kind": "file", "file": "a.py", "ms": 10})
                + "\n"
                + json.dumps({"kind": "test", "file": "a.py", "name": "slow", "ms": 6})
                + "\n",
                encoding="utf-8",
            )
            r1 = _run_cli(["--map", str(map_path), "--format", "json", str(line_log)])
            r2 = _run_cli(["--map", str(map_path), "--format", "json", str(jsonl_log)])
            self.assertEqual(r1.returncode, 0)
            self.assertEqual(r1.stdout, r2.stdout)

    def test_invalid_inputs_exit_two(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            bad_map = root / "bad_map.json"
            bad_map.write_text(
                json.dumps({"categories": [{"name": "Unit"}], "files": {"a.py": "Missing"}}),
                encoding="utf-8",
            )
            good_log = root / "ok.log"
            good_log.write_text("file_ms 1 a.py\n", encoding="utf-8")
            self.assertEqual(_run_cli(["--map", str(bad_map), str(good_log)]).returncode, 2)

            good_map = root / "map.json"
            good_map.write_text(
                json.dumps({"categories": [{"name": "Unit", "budget_ms": 5}], "files": {"a.py": "Unit"}}),
                encoding="utf-8",
            )
            for label, content in (
                ("negative", "test_ms -1 a.py > bad\n"),
                ("nan", "test_ms nan a.py > bad\n"),
                ("empty", "\n"),
                ("duplicate-file-line", "file_ms 1 a.py\nfile_ms 2 a.py\n"),
                (
                    "duplicate-file-json",
                    json.dumps([{"kind": "file", "file": "a.py", "ms": 1}, {"kind": "file", "file": "a.py", "ms": 2}]),
                ),
            ):
                with self.subTest(label=label):
                    bad_log = root / f"{label}.log"
                    bad_log.write_text(content, encoding="utf-8")
                    self.assertEqual(_run_cli(["--map", str(good_map), str(bad_log)]).returncode, 2)

            for label, bad_data in (
                ("empty-file-path", {"categories": [{"name": "Unit"}], "files": {"": "Unit"}}),
                ("reserved-all", {"categories": [{"name": "All"}]}),
                ("reserved-unclassified", {"categories": [{"name": "Unclassified"}]}),
                ("duplicate-category", {"categories": [{"name": "Unit"}, {"name": "Unit"}]}),
                ("bool-file-budget", {"file_budget_ms": True, "categories": [{"name": "Unit"}]}),
                ("bool-cat-budget", {"categories": [{"name": "Unit", "budget_ms": False}]}),
            ):
                with self.subTest(label=label):
                    bad_map_path = root / f"{label}.json"
                    bad_map_path.write_text(json.dumps(bad_data), encoding="utf-8")
                    self.assertEqual(_run_cli(["--map", str(bad_map_path), str(good_log)]).returncode, 2)

            bool_log = root / "bool.json"
            bool_log.write_text(json.dumps([{"kind": "file", "file": "a.py", "ms": True}]), encoding="utf-8")
            self.assertEqual(_run_cli(["--map", str(good_map), str(bool_log)]).returncode, 2)

    def test_rerun_file_setup_median_and_json_array_with_input_format(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            map_path = root / "map.json"
            map_path.write_text(
                json.dumps(
                    {
                        "file_budget_ms": 100,
                        "categories": [{"name": "Unit", "budget_ms": 50}],
                        "files": {"spike.py": "Unit", "steady.py": "Unit"},
                    }
                ),
                encoding="utf-8",
            )
            pass_log = root / "pass.json"
            pass_log.write_text(
                json.dumps(
                    [
                        {"kind": "file", "file": "spike.py", "ms": 150.0},
                        {"kind": "test", "file": "spike.py", "name": "fast", "ms": 5.0},
                        {"kind": "file", "file": "steady.py", "ms": 80.0},
                        {"kind": "test", "file": "steady.py", "name": "fast", "ms": 5.0},
                    ]
                ),
                encoding="utf-8",
            )
            rerun_1 = root / "rerun-1.log"
            rerun_1.write_text("file_ms 30.0 spike.py\nfile_ms 120.0 steady.py\n", encoding="utf-8")
            rerun_2 = root / "rerun-2.log"
            rerun_2.write_text("file_ms 40.0 spike.py\nfile_ms 140.0 steady.py\n", encoding="utf-8")

            res = _run_cli(
                ["--map", str(map_path), "--input-format", "auto", "--format", "json", str(pass_log), str(rerun_1), str(rerun_2)]
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["over_budget_files"], ["steady.py"])
            self.assertEqual(payload["rows"][0]["setup_ms"], 230.0)

            forced_json = _run_cli(["--map", str(map_path), "--input-format", "json", str(pass_log)])
            self.assertEqual(forced_json.returncode, 0, forced_json.stderr)

            mismatch = _run_cli(["--map", str(map_path), "--input-format", "lines", str(pass_log)])
            self.assertEqual(mismatch.returncode, 2)

    def test_delimiter_lookalike_names_keep_separate_medians_and_paths_reject_line_breaks(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            map_path = root / "map.json"
            map_path.write_text(
                json.dumps({"categories": [{"name": "Unit", "budget_ms": 5}], "files": {"a": "Unit", "a > b": "Unit"}}),
                encoding="utf-8",
            )
            pass_log = root / "pass.json"
            pass_log.write_text(
                json.dumps(
                    [
                        {"kind": "test", "file": "a", "name": "b > c", "ms": 1.0},
                        {"kind": "test", "file": "a > b", "name": "c", "ms": 1.0},
                    ]
                ),
                encoding="utf-8",
            )
            rerun = root / "rerun.json"
            rerun.write_text(json.dumps([{"kind": "test", "file": "a > b", "name": "c", "ms": 50.0}]), encoding="utf-8")
            res = _run_cli(["--map", str(map_path), "--over", str(pass_log), str(rerun)])
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(res.stdout.splitlines(), ["a > b"])

            for label, file_path in (("newline", "a\nforged.py"), ("carriage-return", "a\rforged.py")):
                with self.subTest(label=label):
                    bad_log = root / f"{label}.json"
                    bad_log.write_text(json.dumps([{"kind": "file", "file": file_path, "ms": 99.0}]), encoding="utf-8")
                    bad = _run_cli(["--map", str(map_path), "--over", str(bad_log)])
                    self.assertEqual((bad.returncode, bad.stdout), (2, ""))
                    self.assertIn("line break", bad.stderr)

    def test_render_markdown_escapes_category_pipes_and_newlines(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for label, category, expected in (
                ("pipe", "A | B\nC", "| A \\| B C |"),
                ("backslash-pipe", "A \\| B\nC", "| A \\\\\\| B C |"),
            ):
                with self.subTest(label=label):
                    map_path = root / f"{label}-map.json"
                    map_path.write_text(
                        json.dumps({"categories": [{"name": category, "budget_ms": 50}], "files": {"a.py": category}}),
                        encoding="utf-8",
                    )
                    log_path = root / f"{label}.log"
                    log_path.write_text("file_ms 2.0 a.py\ntest_ms 8.0 a.py > fast\n", encoding="utf-8")
                    res = _run_cli(["--map", str(map_path), "--format", "markdown", str(log_path)])
                    self.assertEqual(res.returncode, 0, res.stderr)
                    self.assertIn(expected, res.stdout)


if __name__ == "__main__":
    unittest.main()
