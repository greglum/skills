"""Planted-defect checks for switcher_scan.py across web and native sources."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCANNER = Path(__file__).with_name("switcher_scan.py")


def run(*args):
    return subprocess.run(
        [sys.executable, "-B", "-I", str(SCANNER), *map(str, args)],
        capture_output=True,
        text=True,
        check=False,
    )


class SwitcherScanTests(unittest.TestCase):
    def test_nested_web_tabs_are_a_lead(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "Page.tsx").write_text(
                "<Tabs>\n  <TabList><Tab>A</Tab></TabList>\n  <Tabs><TabList><Tab>B</Tab></TabList></Tabs>\n</Tabs>\n"
            )
            result = run("--json", root)
            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.loads(result.stdout)
            leads = data["files"][0]["leads"]
            self.assertTrue(any("stacked switchers" in lead for lead in leads))

    def test_single_switcher_is_listed_without_a_lead(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "View.swift").write_text(
                'Picker("Mode", selection: $mode) { Text("List") }\n  .pickerStyle(.segmented)\n'
            )
            data = json.loads(run("--json", root).stdout)
            self.assertEqual(data["files"][0]["counts"], {"segmented": 1})
            self.assertEqual(data["files"][0]["leads"], [])

    def test_native_destination_beside_top_tabs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "Home.kt").write_text("NavigationBar(\n) {}\nPrimaryTabRow(selectedTabIndex = 0) {}\n")
            (root / "Main.xaml").write_text("<NavigationView>\n  <TabView />\n</NavigationView>\n")
            data = json.loads(run("--json", root).stdout)
            self.assertEqual(len(data["files"]), 2)
            for entry in data["files"]:
                self.assertTrue(any("destination control" in lead for lead in entry["leads"]), entry)

    def test_link_tabs_beside_panel_tabs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "Shell.tsx").write_text("<NavTabs items={x} />\n<Tabs><TabList /></Tabs>\n")
            data = json.loads(run("--json", root).stdout)
            self.assertTrue(any("navigation tabs beside panel tabs" in lead for lead in data["files"][0]["leads"]))

    def test_tests_and_dependencies_are_skipped_by_default(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "node_modules").mkdir()
            (root / "node_modules" / "Lib.tsx").write_text("<Tabs><Tabs></Tabs></Tabs>\n")
            (root / "Page.test.tsx").write_text("<Tabs><Tabs></Tabs></Tabs>\n")
            self.assertEqual(json.loads(run("--json", root).stdout)["files"], [])
            included = json.loads(run("--json", "--include-tests", root).stdout)["files"]
            self.assertEqual([Path(f["file"]).name for f in included], ["Page.test.tsx"])

    def test_missing_path_exits_2(self):
        with tempfile.TemporaryDirectory() as directory:
            result = run(Path(directory) / "missing")
            self.assertEqual(result.returncode, 2)
            self.assertIn("no such file", result.stderr)

    def test_text_output_reports_counts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "a.dart").write_text("TabBar(\ntabs: [],\n)\nSegmentedButton<int>(\n)\n")
            result = run(root)
            self.assertEqual(result.returncode, 0)
            self.assertIn("segmented=1, tabs=1", result.stdout)
            self.assertIn("1 with leads", result.stdout)


if __name__ == "__main__":
    unittest.main()
