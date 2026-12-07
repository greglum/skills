#!/usr/bin/env python3
"""Planted-defect and delta-debug tests for shrink_trace."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "shrink_trace.py"

ORACLE = """\
import json, os, sys
path = sys.argv[1] if len(sys.argv) > 1 else os.environ["UI_TRACE_PATH"]
names = [step["action"] for step in json.load(open(path, encoding="utf-8"))]
if "type_draft" in names and "switch_tab" in names and names.index("type_draft") < names.index("switch_tab"):
    raise SystemExit(1)
raise SystemExit(0)
"""

TWELVE = [
    {"action": "open", "url": "http://127.0.0.1/app"},
    {"action": "click", "target": "nav-home"},
    {"action": "type_draft", "target": "composer", "value": "keep me"},
    {"action": "scroll", "target": "main"},
    {"action": "hover", "target": "avatar"},
    {"action": "click", "target": "help"},
    {"action": "press", "target": "Escape"},
    {"action": "switch_tab", "target": "notes"},
    {"action": "click", "target": "save"},
    {"action": "wait", "value": "100"},
    {"action": "click", "target": "back"},
    {"action": "reload"},
]


def run(args: list[str]) -> subprocess.CompletedProcess[str]:
    """Run the shrinker CLI under isolated Python."""
    return subprocess.run(
        [sys.executable, "-B", "-I", str(SCRIPT), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def write_trace(folder: Path, name: str, payload: object) -> Path:
    """Write a JSON fixture and return its path."""
    path = folder / name
    if isinstance(payload, str):
        path.write_text(payload, encoding="utf-8")
    else:
        path.write_text(json.dumps(payload), encoding="utf-8")
    return path


class ShrinkTraceTest(unittest.TestCase):
    """CLI contract for validation and ddmin."""

    def test_validate_accepts_optional_fields(self) -> None:
        """A list with action plus optional target, value, url, and meta is valid."""
        with tempfile.TemporaryDirectory() as folder:
            path = write_trace(
                Path(folder),
                "ok.json",
                [
                    {
                        "action": "type_draft",
                        "target": "composer",
                        "value": "keep me",
                        "url": "http://127.0.0.1/app",
                        "meta": {"seed": 1, "tags": ["draft"]},
                    }
                ],
            )
            result = run(["--validate", str(path)])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("valid", result.stdout)

    def test_validate_rejects_planted_defects(self) -> None:
        """Malformed traces exit 2, including invalid JSON and schema misses."""
        cases = {
            "not-a-list": ({"action": "click"}, "list"),
            "empty-action": ([{"action": ""}], "non-empty"),
            "missing-action": ([{}], "non-empty"),
            "step-not-object": (["click"], "object"),
            "bad-target": ([{"action": "click", "target": 1}], "string"),
            "unknown-key": ([{"action": "click", "bogus": True}], "unsupported"),
            "invalid-json": ("{not json", "JSON"),
        }
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name, (payload, needle) in cases.items():
                with self.subTest(name=name):
                    path = write_trace(root, f"{name}.json", payload)
                    result = run(["--validate", str(path)])
                    self.assertEqual(result.returncode, 2, result.stderr)
                    self.assertIn(needle, result.stderr)

    def test_shrink_rejects_malformed_trace(self) -> None:
        """Shrink mode reports schema errors as exit 2 and writes nothing."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            trace = write_trace(root, "bad.json", [{"action": ""}])
            output = root / "shrunk.json"
            result = run(
                [
                    "--trace",
                    str(trace),
                    "--output",
                    str(output),
                    "--check-cmd",
                    sys.executable,
                    "-B",
                    "-I",
                    "-c",
                    "raise SystemExit(0)",
                ]
            )
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertFalse(output.exists())

    def test_ddmin_shrinks_twelve_steps_to_draft_and_tab(self) -> None:
        """Only type_draft before switch_tab fails, so a 12-step trace shrinks to those two."""
        expected = [TWELVE[2], TWELVE[7]]
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            trace = write_trace(root, "twelve.json", TWELVE)
            output = root / "shrunk.json"
            markdown = root / "repro.md"
            result = run(
                [
                    "--trace",
                    str(trace),
                    "--output",
                    str(output),
                    "--markdown",
                    str(markdown),
                    "--timeout",
                    "10",
                    "--check-cmd",
                    sys.executable,
                    "-B",
                    "-I",
                    "-c",
                    ORACLE,
                    "{trace}",
                ]
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(output.read_text(encoding="utf-8")), expected)
            text = markdown.read_text(encoding="utf-8")
        self.assertIn("Shrunk 12 actions to 2.", text)
        self.assertLess(text.index("type_draft"), text.index("switch_tab"))
        self.assertIn("diagnosing-bugs", text)
        self.assertIn("```json", text)

    def test_env_path_shrinks_without_placeholder(self) -> None:
        """A check command that reads only UI_TRACE_PATH still receives the candidate."""
        steps = [
            {"action": "open", "url": "http://127.0.0.1/app"},
            {"action": "type_draft", "target": "composer", "value": "keep me"},
            {"action": "scroll", "target": "main"},
            {"action": "switch_tab", "target": "notes"},
        ]
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            trace = write_trace(root, "env.json", steps)
            output = root / "shrunk.json"
            result = run(
                [
                    "--trace",
                    str(trace),
                    "--output",
                    str(output),
                    "--check-cmd",
                    sys.executable,
                    "-B",
                    "-I",
                    "-c",
                    ORACLE,
                ]
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            found = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(found, [steps[1], steps[3]])

    def test_original_pass_exits_1(self) -> None:
        """A check that passes on the original trace exits 1 and writes no repro."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            trace = write_trace(root, "clean.json", TWELVE)
            output = root / "shrunk.json"
            result = run(
                [
                    "--trace",
                    str(trace),
                    "--output",
                    str(output),
                    "--check-cmd",
                    sys.executable,
                    "-B",
                    "-I",
                    "-c",
                    "raise SystemExit(0)",
                ]
            )
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertFalse(output.exists())

    def test_timeout_exits_2(self) -> None:
        """A candidate that exceeds --timeout is a shrinker error, not a passing trace."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            trace = write_trace(root, "slow.json", [{"action": "wait", "value": "5"}])
            output = root / "shrunk.json"
            result = run(
                [
                    "--trace",
                    str(trace),
                    "--timeout",
                    "0.5",
                    "--output",
                    str(output),
                    "--check-cmd",
                    sys.executable,
                    "-B",
                    "-I",
                    "-c",
                    "import time; time.sleep(5)",
                ]
            )
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("timed out", result.stderr)
        self.assertFalse(output.exists())

    def test_child_exit_2_and_flag_forwarding_and_invalid_encoding(self) -> None:
        """Child exit 2 errors out instead of shrinking, --check-cmd forwards flags verbatim, and bad UTF-8/NaN exit 2."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            trace = write_trace(root, "ok.json", TWELVE[:4])
            output = root / "shrunk.json"
            bad_exit = run(
                [
                    "--trace",
                    str(trace),
                    "--output",
                    str(output),
                    "--check-cmd",
                    sys.executable,
                    "-B",
                    "-I",
                    "-c",
                    "raise SystemExit(2)",
                ]
            )
            self.assertEqual(bad_exit.returncode, 2, bad_exit.stderr)
            self.assertFalse(output.exists())

            flag_forward = run(
                [
                    "--trace",
                    str(trace),
                    "--output",
                    str(output),
                    "--check-cmd",
                    sys.executable,
                    "-B",
                    "-I",
                    "-c",
                    "import sys; raise SystemExit(1 if '--trace' in sys.argv and '--help' in sys.argv else 0)",
                    "--trace",
                    "{trace}",
                    "--help",
                ]
            )
            self.assertEqual(flag_forward.returncode, 0, flag_forward.stderr)

            bad_utf8 = root / "bad-utf8.json"
            bad_utf8.write_bytes(b"\xff\xfe")
            self.assertEqual(run(["--validate", str(bad_utf8)]).returncode, 2)

            nan_trace = write_trace(root, "nan.json", '[{"action": "click", "meta": {"x": NaN}}]')
            self.assertEqual(run(["--validate", str(nan_trace)]).returncode, 2)

            same_md = run(
                [
                    "--trace",
                    str(trace),
                    "--output",
                    str(output),
                    "--markdown",
                    str(output),
                    "--check-cmd",
                    sys.executable,
                    "-B",
                    "-I",
                    "-c",
                    "raise SystemExit(1)",
                ]
            )
            self.assertEqual(same_md.returncode, 2, same_md.stderr)

            target_file = root / "real.txt"
            target_file.write_text("keep", encoding="utf-8")
            link_out = root / "link.json"
            link_out.symlink_to(target_file)
            sym_res = run(
                [
                    "--trace",
                    str(trace),
                    "--output",
                    str(link_out),
                    "--check-cmd",
                    sys.executable,
                    "-B",
                    "-I",
                    "-c",
                    "raise SystemExit(1)",
                ]
            )
            self.assertEqual(sym_res.returncode, 2, sym_res.stderr)
            self.assertEqual(target_file.read_text(encoding="utf-8"), "keep")

            non_utf8_out = root / "non-utf8.json"
            non_utf8_res = run(
                [
                    "--trace",
                    str(trace),
                    "--output",
                    str(non_utf8_out),
                    "--check-cmd",
                    sys.executable,
                    "-B",
                    "-I",
                    "-c",
                    "import sys; sys.stdout.buffer.write(b'\\xff\\xfe'); raise SystemExit(1)",
                ]
            )
            self.assertEqual(non_utf8_res.returncode, 0, non_utf8_res.stderr)

            existing_md = root / "existing.md"
            existing_md.write_text("keep-md", encoding="utf-8")
            fresh_json = root / "fresh.json"
            collide_res = run(
                [
                    "--trace",
                    str(trace),
                    "--output",
                    str(fresh_json),
                    "--markdown",
                    str(existing_md),
                    "--check-cmd",
                    sys.executable,
                    "-B",
                    "-I",
                    "-c",
                    "raise SystemExit(1)",
                ]
            )
            self.assertEqual(collide_res.returncode, 2, collide_res.stderr)
            self.assertEqual(existing_md.read_text(encoding="utf-8"), "keep-md")
            self.assertFalse(fresh_json.exists())


if __name__ == "__main__":
    unittest.main()
