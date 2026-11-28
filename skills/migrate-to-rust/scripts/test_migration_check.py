"""Planted-defect tests for safe Rust migration scanner, parity checker, and ledger."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name("migration_check.py")


def run_cli(*args: str) -> tuple[subprocess.CompletedProcess[str], dict | None]:
    proc = subprocess.run(
        [sys.executable, "-B", "-I", str(SCRIPT), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    payload = None
    if proc.stdout.strip():
        payload = json.loads(proc.stdout)
    return proc, payload


class MigrationCheckTests(unittest.TestCase):
    def test_scan_before_detects_legacy_hazards_over_limit_and_symlink_escape(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_in, tempfile.TemporaryDirectory() as tmp_out:
            src = Path(tmp_in)
            outside = Path(tmp_out) / "secret.c"
            outside.write_text("int hidden = 1;\n", encoding="utf-8")
            (src / "escape.c").symlink_to(outside)

            lines = [
                "#include <stdlib.h>",
                "#include <string.h>",
                "void legacy(const char *in) {",
                "    char *buf = (char *)malloc(64);",
                "    int *nums = (int *)malloc(16);",
                "    strcpy(buf, in);",
                "    free(buf);",
                "    free(nums);",
                "}",
            ]
            lines.extend([f"int step_{i}(int x) {{ return x + {i}; }}" for i in range(400)])
            (src / "legacy.c").write_text("\n".join(lines) + "\n", encoding="utf-8")

            proc, data = run_cli("scan", "--dir", str(src), "--phase", "before")
            self.assertEqual(proc.returncode, 0)
            assert data is not None
            self.assertEqual(data["status"], "recorded")
            self.assertEqual(data["files_scanned"], 1)
            self.assertGreater(data["non_blank_loc"], 400)
            self.assertEqual(len(data["files_over_max_loc"]), 1)
            self.assertGreaterEqual(data["skipped_symlinks"], 1)
            self.assertGreaterEqual(data["hazards"]["manual_alloc"], 4)
            self.assertGreaterEqual(data["hazards"]["unsafe_c_string"], 1)
            self.assertGreaterEqual(data["hazards"]["raw_pointer_decl"], 2)

    def test_scan_after_catches_unsafe_missing_forbid_and_over_limit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            unsafe_dir = root / "unsafe_case"
            unsafe_dir.mkdir()
            (unsafe_dir / "lib.rs").write_text(
                "#![forbid(unsafe_code)]\npub fn bad() { unsafe { let _x = 1; } }\n",
                encoding="utf-8",
            )
            proc, data = run_cli("scan", "--dir", str(unsafe_dir), "--phase", "after")
            self.assertEqual(proc.returncode, 1)
            assert data is not None
            self.assertEqual(data["status"], "fail")
            self.assertEqual(data["hazards"]["unsafe_blocks"], 1)

            no_forbid_dir = root / "no_forbid"
            no_forbid_dir.mkdir()
            (no_forbid_dir / "lib.rs").write_text("pub fn add(a: i32, b: i32) -> i32 { a + b }\n", encoding="utf-8")
            proc, data = run_cli("scan", "--dir", str(no_forbid_dir), "--phase", "after")
            self.assertEqual(proc.returncode, 1)
            assert data is not None
            self.assertFalse(data["forbid_unsafe_code"])
            self.assertIn("missing_forbid_unsafe_code", data["violations"])

            long_dir = root / "long_case"
            long_dir.mkdir()
            long_lines = ["#![forbid(unsafe_code)]"] + [f"pub fn f_{i}() -> i32 {{ {i} }}" for i in range(405)]
            (long_dir / "lib.rs").write_text("\n".join(long_lines) + "\n", encoding="utf-8")
            proc, data = run_cli("scan", "--dir", str(long_dir), "--phase", "after")
            self.assertEqual(proc.returncode, 1)
            assert data is not None
            self.assertEqual(len(data["files_over_max_loc"]), 1)

            clean_dir = root / "clean_case"
            clean_dir.mkdir()
            (clean_dir / "lib.rs").write_text(
                "#![forbid(unsafe_code)]\npub fn ok(x: u64) -> u64 { x.saturating_add(1) }\n",
                encoding="utf-8",
            )
            proc, data = run_cli("scan", "--dir", str(clean_dir), "--phase", "after")
            self.assertEqual(proc.returncode, 0)
            assert data is not None
            self.assertEqual(data["status"], "pass")
            self.assertTrue(data["forbid_unsafe_code"])
            self.assertEqual(data["violations"], [])

            missing_proc, _ = run_cli("scan", "--dir", str(root / "does_not_exist"), "--phase", "after")
            self.assertEqual(missing_proc.returncode, 2)

            sym_out = root / "sym.json"
            sym_out.symlink_to(root / "target.json")
            sym_proc, _ = run_cli("scan", "--dir", str(clean_dir), "--phase", "after", "--json-out", str(sym_out))
            self.assertEqual(sym_proc.returncode, 2)

    def test_parity_tolerance_nan_exit_code_and_exec(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            a_json = root / "a.json"
            b_json = root / "b.json"
            a_json.write_text('{"energy": 1.000000, "ok": true}', encoding="utf-8")
            b_json.write_text('{"energy": 1.000002, "ok": true}', encoding="utf-8")

            proc, data = run_cli("parity", "--legacy", str(a_json), "--rust", str(b_json), "--max-abs-error", "1e-5")
            self.assertEqual(proc.returncode, 0)
            assert data is not None
            self.assertEqual(data["status"], "pass")

            proc, data = run_cli("parity", "--legacy", str(a_json), "--rust", str(b_json), "--max-abs-error", "1e-6")
            self.assertEqual(proc.returncode, 1)
            assert data is not None
            self.assertEqual(data["mismatches"][0]["reason"], "abs_tolerance_exceeded")

            proc, data = run_cli("parity", "--legacy", str(a_json), "--rust", str(b_json), "--max-rel-error", "1e-6")
            self.assertEqual(proc.returncode, 1)
            assert data is not None
            self.assertEqual(data["mismatches"][0]["reason"], "rel_tolerance_exceeded")

            b_json.write_text('{"energy": 1.000000, "ok": 1}', encoding="utf-8")
            proc, data = run_cli("parity", "--legacy", str(a_json), "--rust", str(b_json))
            self.assertEqual(proc.returncode, 1)
            assert data is not None
            self.assertEqual(data["mismatches"][0]["reason"], "type_or_bool_mismatch")

            a_json.write_text('{"energy": 1.0, "ok": true}', encoding="utf-8")
            b_json.write_text('{"energy": 1.0, "ok": true}', encoding="utf-8")
            proc, data = run_cli(
                "parity", "--legacy", str(a_json), "--rust", str(b_json),
                "--legacy-exit", "0", "--rust-exit", "1",
            )
            self.assertEqual(proc.returncode, 1)
            assert data is not None
            self.assertEqual(data["mismatches"][0]["reason"], "exit_code_mismatch")

            nan_a = root / "nan_a.csv"
            nan_b = root / "nan_b.csv"
            nan_a.write_text("step,val\n1,NaN\n", encoding="utf-8")
            nan_b.write_text("step,val\n1,NaN\n", encoding="utf-8")
            proc, data = run_cli("parity", "--legacy", str(nan_a), "--rust", str(nan_b))
            self.assertEqual(proc.returncode, 1)
            assert data is not None
            self.assertEqual(data["mismatches"][0]["reason"], "non_finite_value")

            proc, _ = run_cli("parity", "--legacy", str(nan_a), "--rust", str(nan_b), "--allow-nan")
            self.assertEqual(proc.returncode, 0)

            nan_b.write_text("step,val\n1,1.0\n", encoding="utf-8")
            proc, data = run_cli("parity", "--legacy", str(nan_a), "--rust", str(nan_b), "--allow-nan")
            self.assertEqual(proc.returncode, 1)
            assert data is not None
            self.assertEqual(data["mismatches"][0]["reason"], "nan_inf_mismatch")

            txt_a = root / "a.txt"
            txt_b = root / "b.txt"
            txt_a.write_text("step 1 energy=10.0000\n", encoding="utf-8")
            txt_b.write_text("step 1 energy=10.0005\n", encoding="utf-8")
            proc, _ = run_cli("parity", "--legacy", str(txt_a), "--rust", str(txt_b), "--max-abs-error", "1e-4")
            self.assertEqual(proc.returncode, 1)
            proc, _ = run_cli("parity", "--legacy", str(txt_a), "--rust", str(txt_b), "--max-abs-error", "1e-3")
            self.assertEqual(proc.returncode, 0)

            no_exec, _ = run_cli("parity", "--legacy-cmd", "echo 1", "--rust-cmd", "echo 1")
            self.assertEqual(no_exec.returncode, 2)

            py_cmd_a = f"{sys.executable} -B -I -c \"print('1.000')\""
            py_cmd_b = f"{sys.executable} -B -I -c \"print('1.000')\""
            exec_ok, _ = run_cli("parity", "--legacy-cmd", py_cmd_a, "--rust-cmd", py_cmd_b, "--exec")
            self.assertEqual(exec_ok.returncode, 0)

    def test_ledger_budget_and_html_escaping(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ledger = root / "ledger.json"
            html_out = root / "summary.html"
            rust_dir = root / "rust_src"
            rust_dir.mkdir()
            (rust_dir / "lib.rs").write_text("#![forbid(unsafe_code)]\npub fn id(x: u32) -> u32 { x }\n", encoding="utf-8")

            proc, _ = run_cli(
                "ledger", "init",
                "--out", str(ledger),
                "--project", 'Sim<script>alert("xss")</script>',
                "--legacy-lang", "C++",
            )
            self.assertEqual(proc.returncode, 0)

            proc, _ = run_cli("ledger", "record-scan", "--ledger", str(ledger), "--phase", "after", "--dir", str(rust_dir))
            self.assertEqual(proc.returncode, 0)

            for stage, ms in (
                ("legacy_baseline", "100.0"),
                ("safe_rust", "40.0"),
                ("soa_simd", "15.0"),
                ("pgo_lto", "5.0"),
            ):
                proc, _ = run_cli(
                    "ledger", "record-benchmark",
                    "--ledger", str(ledger),
                    "--stage", stage,
                    "--wall-time-ms", ms,
                    "--peak-rss-mb", "12.5",
                    "--notes", f"{stage} note",
                )
                self.assertEqual(proc.returncode, 0)

            for idx in range(1, 5):
                proc, data = run_cli(
                    "ledger", "record-iteration",
                    "--ledger", str(ledger),
                    "--kind", "test",
                    "--iteration", str(idx),
                    "--passed", "10",
                    "--failed", "1",
                    "--summary", f"iter {idx}",
                    "--fix", "fixed<script>bad()</script>",
                )
                self.assertEqual(proc.returncode, 0)
                assert data is not None
                self.assertFalse(data["budget_exceeded"])

            proc, data = run_cli(
                "ledger", "record-iteration",
                "--ledger", str(ledger),
                "--kind", "test",
                "--iteration", "5",
                "--passed", "10",
                "--failed", "1",
                "--summary", "final attempt",
                "--fix", "documented remaining gap",
            )
            self.assertEqual(proc.returncode, 0)
            assert data is not None
            self.assertTrue(data["budget_exhausted"])
            self.assertIn("exhausted", data["warning"])

            proc, data = run_cli(
                "ledger", "record-iteration",
                "--ledger", str(ledger),
                "--kind", "test",
                "--iteration", "6",
                "--passed", "11",
                "--failed", "0",
            )
            self.assertEqual(proc.returncode, 1)
            assert data is not None
            self.assertTrue(data["budget_exceeded"])

            proc, summary = run_cli("ledger", "summary", "--ledger", str(ledger), "--html", str(html_out))
            self.assertEqual(proc.returncode, 0)
            assert summary is not None
            self.assertTrue(summary["html_written"])
            self.assertEqual(summary["max_iterations_budget"], 5)
            pgo = [b for b in summary["benchmarks"] if b["stage"] == "pgo_lto"][0]
            self.assertEqual(pgo["speedup_vs_legacy"], 20.0)

            rendered = html_out.read_text(encoding="utf-8")
            self.assertNotIn("<script>", rendered)
            self.assertIn("&lt;script&gt;alert(&quot;xss&quot;)&lt;/script&gt;", rendered)
            self.assertIn("&lt;script&gt;bad()&lt;/script&gt;", rendered)
            self.assertNotIn("http://", rendered)
            self.assertNotIn("https://", rendered)

            bad_scan = root / "bad_scan.json"
            bad_scan.write_text('{"files_scanned": 1}\n', encoding="utf-8")
            proc, _ = run_cli("ledger", "record-scan", "--ledger", str(ledger), "--phase", "after", "--scan-json", str(bad_scan))
            self.assertEqual(proc.returncode, 2)
            proc, _ = run_cli("ledger", "record-scan", "--ledger", str(ledger), "--phase", "after", "--dir", str(rust_dir), "--max-loc", "0")
            self.assertEqual(proc.returncode, 2)

    def test_planted_edge_cases_strict_empty_int_precision_nan_isclose_and_exec(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            empty_dir = root / "empty"
            empty_dir.mkdir()
            proc, data = run_cli("scan", "--dir", str(empty_dir), "--phase", "after")
            self.assertEqual(proc.returncode, 1)
            assert data is not None
            self.assertIn("no_rust_source_files", data["violations"])

            strict_dir = root / "strict"
            strict_dir.mkdir()
            (strict_dir / "lib.rs").write_text(
                "#![forbid(unsafe_code)]\npub fn f(x: Option<i32>) -> i32 { if x.is_none() { panic!(\"bad\"); } x.unwrap() }\n",
                encoding="utf-8",
            )
            proc, _ = run_cli("scan", "--dir", str(strict_dir), "--phase", "after")
            self.assertEqual(proc.returncode, 0)
            proc, data = run_cli("scan", "--dir", str(strict_dir), "--phase", "after", "--strict")
            self.assertEqual(proc.returncode, 1)
            assert data is not None
            self.assertIn("unwrap_expect_calls:1", data["violations"])
            self.assertIn("panic_macros:1", data["violations"])

            int_a, int_b = root / "int_a.json", root / "int_b.json"
            int_a.write_text(f'{{"id": {2**53}, "big": {10**400}}}', encoding="utf-8")
            int_b.write_text(f'{{"id": {2**53 + 1}, "big": {10**400}}}', encoding="utf-8")
            proc, data = run_cli("parity", "--legacy", str(int_a), "--rust", str(int_b))
            self.assertEqual(proc.returncode, 1)
            assert data is not None
            self.assertEqual(data["mismatches"][0]["location"], "root.id")

            int_b.write_text(f'{{"id": {2**53}, "big": {10**400 + 1}}}', encoding="utf-8")
            proc, data = run_cli("parity", "--legacy", str(int_a), "--rust", str(int_b))
            self.assertEqual(proc.returncode, 1)
            assert data is not None
            self.assertEqual(data["mismatches"][0]["location"], "root.big")

            proc, data = run_cli("parity", "--legacy", str(int_a), "--rust", str(int_b), "--max-rel-error", "0")
            self.assertEqual(proc.returncode, 1)
            assert data is not None
            self.assertEqual(data["mismatches"][0]["reason"], "rel_tolerance_exceeded")

            int_b.write_text(f'{{"id": {2**53}, "big": {10**400 + 10**381}}}', encoding="utf-8")
            proc, data = run_cli("parity", "--legacy", str(int_a), "--rust", str(int_b), "--max-rel-error", "1e-20")
            self.assertEqual(proc.returncode, 1)
            assert data is not None
            self.assertEqual(data["mismatches"][0]["reason"], "rel_tolerance_exceeded")

            mix_a, mix_b = root / "mix_a.json", root / "mix_b.json"
            mix_a.write_text(f'{{"id": {2**53 + 1}}}', encoding="utf-8")
            mix_b.write_text(f'{{"id": {float(2**53)!r}}}', encoding="utf-8")
            proc, data = run_cli("parity", "--legacy", str(mix_a), "--rust", str(mix_b), "--max-abs-error", "0")
            self.assertEqual(proc.returncode, 1)
            assert data is not None
            self.assertEqual(data["mismatches"][0]["reason"], "abs_tolerance_exceeded")

            na, nb = root / "nan_a.txt", root / "nan_b.txt"
            na.write_text("NaN\n", encoding="utf-8")
            nb.write_text("nan\n", encoding="utf-8")
            proc, data = run_cli("parity", "--legacy", str(na), "--rust", str(nb))
            self.assertEqual(proc.returncode, 1)
            assert data is not None
            self.assertEqual(data["format"], "text")
            proc, _ = run_cli("parity", "--legacy", str(na), "--rust", str(nb), "--allow-nan")
            self.assertEqual(proc.returncode, 0)

            za, zb = root / "za.txt", root / "zb.txt"
            za.write_text("0.0\n", encoding="utf-8")
            zb.write_text("1e-12\n", encoding="utf-8")
            proc, _ = run_cli("parity", "--legacy", str(za), "--rust", str(zb), "--max-abs-error", "1e-9", "--max-rel-error", "1e-6")
            self.assertEqual(proc.returncode, 0)
            zb.write_text("1e-3\n", encoding="utf-8")
            proc, data = run_cli("parity", "--legacy", str(za), "--rust", str(zb), "--max-abs-error", "1e-9", "--max-rel-error", "1e-6")
            self.assertEqual(proc.returncode, 1)
            assert data is not None
            self.assertEqual(data["mismatches"][0]["reason"], "tolerance_exceeded")

            c1 = f'{sys.executable} -B -I -c "import sys; print(1); sys.exit(2)"'
            c2 = f'{sys.executable} -B -I -c "import sys; print(2); sys.exit(3)"'
            proc, data = run_cli("parity", "--legacy-cmd", c1, "--rust-cmd", c2, "--exec")
            self.assertEqual(proc.returncode, 1)
            assert data is not None
            reasons = {m["reason"] for m in data["mismatches"]}
            self.assertIn("exit_code_mismatch", reasons)
            self.assertIn("abs_tolerance_exceeded", reasons)


if __name__ == "__main__":
    unittest.main()
