"""Planted-defect checks for chart_scan.py and palette_check.py."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).parent
SCAN = HERE / "chart_scan.py"
PALETTE = HERE / "palette_check.py"


def run(script, *args):
    return subprocess.run(
        [sys.executable, "-B", "-I", str(script), *map(str, args)],
        capture_output=True,
        text=True,
        check=False,
    )


class ChartScanTests(unittest.TestCase):
    def scan(self, files):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name, text in files.items():
                (root / name).write_text(text)
            result = run(SCAN, "--json", root)
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)

    def tells(self, data, suffix):
        row = next(r for r in data["files"] if r["file"].endswith(suffix))
        return {lead["tell"] for lead in row["leads"]}

    def test_recharts_pie_gradient_and_dual_axis(self):
        data = self.scan({"Revenue.tsx": (
            "import { PieChart, Pie, LineChart, YAxis } from 'recharts'\n"
            "<defs><linearGradient id='g'/></defs>\n"
            "<YAxis yAxisId='left'/><YAxis yAxisId='right'/>\n"
            "<LabelList dataKey='v'/>\n")})
        self.assertEqual(data["libraries"], {"recharts": 1})
        self.assertTrue({"pie-or-donut", "gradient-fill", "second-value-axis", "label-every-point",
                         "no-empty-state-in-file"} <= self.tells(data, "Revenue.tsx"))

    def test_clean_chart_with_empty_state_has_no_leads(self):
        data = self.scan({"Trend.tsx": (
            "import { LineChart, Line } from 'recharts'\n"
            "if (rows.length === 0) return <EmptyState/>\n")})
        self.assertEqual(self.tells(data, "Trend.tsx"), set())

    def test_native_platforms_and_gauge(self):
        data = self.scan({
            "Usage.swift": "import SwiftUI\nimport Charts\nGauge(value: 0.4) {}\n",
            "Stats.kt": "import com.patrykandpatrick.vico.compose.cartesian.CartesianChartHost\n",
            "chart.dart": "import 'package:fl_chart/fl_chart.dart';\n",
        })
        self.assertEqual(set(data["libraries"]), {"swift-charts", "vico", "fl_chart"})
        self.assertIn("gauge", self.tells(data, "Usage.swift"))

    def test_many_colors_and_echarts_3d(self):
        colors = ", ".join(f"'#{i}{i}{i}{i}{i}{i}'" for i in range(1, 10))
        data = self.scan({"main.js": f"import * as echarts from 'echarts'\nconst c = [{colors}]\ntype: 'bar3D'\n"})
        self.assertTrue({"many-hard-coded-colors", "3d"} <= self.tells(data, "main.js"))

    def test_files_without_charts_are_skipped(self):
        data = self.scan({"Button.tsx": "export const Button = () => <button/>\n"})
        self.assertEqual(data["files_with_charts"], 0)

    def test_missing_path_exits_2(self):
        self.assertEqual(run(SCAN, "/no/such/path/here").returncode, 2)


class PaletteCheckTests(unittest.TestCase):
    def test_ciede2000_reference_pair(self):
        sys.path.insert(0, str(HERE))
        try:
            import palette_check
        finally:
            sys.path.pop(0)
        delta = palette_check.ciede2000((50.0, 2.6772, -79.7751), (50.0, 0.0, -82.7485))
        self.assertAlmostEqual(delta, 2.0425, places=3)

    def test_red_green_fails_for_deuteranopia(self):
        result = run(PALETTE, "--json", "--bg", "#ffffff", "#d62728", "#2ca02c")
        self.assertEqual(result.returncode, 1)
        data = json.loads(result.stdout)
        failing = {r["vision"] for r in data["pairs"] if not r["pass"]}
        self.assertTrue(failing & {"protanopia", "deuteranopia"})

    def test_blue_orange_passes(self):
        result = run(PALETTE, "--bg", "#ffffff", "#0072B2", "#D55E00")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("PASS", result.stdout)

    def test_light_color_fails_contrast_on_white(self):
        result = run(PALETTE, "--json", "--bg", "#fff", "#F0E442")
        data = json.loads(result.stdout)
        self.assertFalse(data["contrast"][0]["pass"])
        self.assertEqual(result.returncode, 1)

    def test_bad_hex_exits_2(self):
        self.assertEqual(run(PALETTE, "--bg", "#fff", "blue").returncode, 2)


if __name__ == "__main__":
    unittest.main()
