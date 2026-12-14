#!/usr/bin/env python3
"""List navigation and view-switcher controls per source file and flag files that stack them.

Output is a list of leads for a reviewer to confirm in the rendered screen, not a list of defects.
Exit status: 0 when the scan ran, 2 on a missing path or unreadable input.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

if sys.version_info < (3, 10):
    sys.exit(f"Python 3.10 or later is required; this python3 is {sys.version.split()[0]}.")

SUFFIXES = {
    ".tsx", ".jsx", ".ts", ".js", ".vue", ".svelte", ".html", ".astro",
    ".swift", ".kt", ".java", ".xml", ".dart", ".xaml", ".cs", ".razor",
}
SKIP_DIRS = {
    ".git", "node_modules", "dist", "build", ".next", ".nuxt", "out", "coverage",
    "Pods", ".build", "DerivedData", ".gradle", "bin", "obj", ".dart_tool", "vendor",
}
TEST_MARKERS = (".test.", ".spec.", ".stories.", "__tests__", "Tests.swift", "Test.kt", "_test.dart")

PATTERNS: dict[str, list[str]] = {
    "destination": [
        r"\bUITabBarController\b",
        r"\bTabView\s*[({]",
        r"\bNavigationSplitView\b",
        r"\bNavigationBar\s*\(",
        r"\bNavigationRail\s*\(",
        r"\bNavigationSuiteScaffold\b",
        r"\bBottomNavigationBar\s*\(",
        r"\bBottomNavigationView\b",
        r"\bNavigationRailView\b",
        r"\bCupertinoTabScaffold\b",
        r"<NavigationView\b",
    ],
    "link-tabs": [
        r"<(?:NavTabs|TabNav|TabLinks?|NavTab)\b",
        r"<nav\b[^>]*\brole=[\"']tablist[\"']",
    ],
    "tabs": [
        r"<(?:Tabs|TabList|TabsList|TabGroup|Tab\.List|TabPanels)\b",
        r"\brole=[\"']tablist[\"']",
        r"<(?:mat-tab-group|el-tabs|v-tabs|a-tabs|n-tabs|sl-tab-group|md-tabs)\b",
        r"\b(?:Primary|Secondary|Scrollable)?TabRow\s*\(",
        r"\bTabLayout\b",
        r"\bTabBar\s*\(",
        r"<(?:TabView|TabControl|Pivot)\b",
        r"\bNSTabView\b",
    ],
    "segmented": [
        r"<(?:SegmentedControl|Segmented|ToggleGroup|ContentSwitcher|SegmentedButtons?|ButtonToggleGroup)\b",
        r"\.pickerStyle\(\s*\.segmented\s*\)",
        r"\bSegmentedPickerStyle\b",
        r"\bUISegmentedControl\b",
        r"\bNSSegmentedControl\b",
        r"\b(?:Single|Multi)ChoiceSegmentedButtonRow\b",
        r"\bMaterialButtonToggleGroup\b",
        r"\bCupertino(?:Sliding)?SegmentedControl\b",
        r"\bSegmentedButton\s*[<(]",
        r"<SelectorBar\b",
    ],
}
COMPILED = {kind: [re.compile(p) for p in pats] for kind, pats in PATTERNS.items()}
SWITCHERS = ("link-tabs", "tabs", "segmented")


def iter_files(paths: list[Path], include_tests: bool):
    """Yield candidate source files under the given paths in a stable order."""
    for root in paths:
        if root.is_file():
            yield root
            continue
        for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
            dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.startswith("."))
            for name in sorted(filenames):
                path = Path(dirpath) / name
                if path.suffix not in SUFFIXES or path.is_symlink():
                    continue
                if not include_tests and any(m in str(path) for m in TEST_MARKERS):
                    continue
                yield path


def scan_text(text: str) -> list[tuple[int, str, str]]:
    """Return (line, kind, matched text) for each control found in the text."""
    hits = []
    for number, line in enumerate(text.splitlines(), 1):
        for kind, patterns in COMPILED.items():
            for pattern in patterns:
                match = pattern.search(line)
                if match:
                    hits.append((number, kind, match.group(0).strip()))
                    break
    return hits


def leads_for(counts: dict[str, int]) -> list[str]:
    """Name the stacking patterns a file's control counts suggest."""
    leads = []
    switcher_total = sum(counts.get(k, 0) for k in SWITCHERS)
    switcher_kinds = sum(1 for k in SWITCHERS if counts.get(k, 0))
    if switcher_total >= 2:
        leads.append(f"stacked switchers ({switcher_total} in {switcher_kinds} kind(s)); check N2/N3")
    if counts.get("link-tabs") and counts.get("tabs"):
        leads.append("navigation tabs beside panel tabs; check N1/N4")
    if counts.get("destination") and switcher_total:
        leads.append("destination control beside an in-screen switcher; check N1/N5")
    return leads


def scan(paths: list[Path], include_tests: bool) -> tuple[list[dict], list[str]]:
    """Scan files and return per-file results plus read errors."""
    results, errors = [], []
    for path in iter_files(paths, include_tests):
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError as error:
            errors.append(f"{path}: cannot read: {error}")
            continue
        hits = scan_text(text)
        if not hits:
            continue
        counts: dict[str, int] = {}
        for _, kind, _ in hits:
            counts[kind] = counts.get(kind, 0) + 1
        results.append({
            "file": str(path),
            "counts": counts,
            "hits": [{"line": n, "kind": k, "match": m} for n, k, m in hits],
            "leads": leads_for(counts),
        })
    return results, errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--json", action="store_true", help="print machine-readable output")
    parser.add_argument("--include-tests", action="store_true", help="also scan test and story files")
    args = parser.parse_args(argv)
    missing = [p for p in args.paths if not p.exists()]
    if missing:
        for p in missing:
            print(f"{p}: no such file or directory", file=sys.stderr)
        return 2
    results, errors = scan(args.paths, args.include_tests)
    for error in errors:
        print(error, file=sys.stderr)
    if args.json:
        print(json.dumps({"files": results, "errors": errors}, indent=2))
    else:
        led = [r for r in results if r["leads"]]
        for r in results:
            summary = ", ".join(f"{k}={v}" for k, v in sorted(r["counts"].items()))
            print(f"{r['file']}: {summary}")
            for h in r["hits"]:
                print(f"  {r['file']}:{h['line']} {h['kind']} {h['match']}")
            for lead in r["leads"]:
                print(f"  lead: {lead}")
        print(f"{len(results)} file(s) with controls, {len(led)} with leads. Leads are candidates; confirm each on the rendered screen.")
    return 2 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
