#!/usr/bin/env python3
"""Inventory chart libraries and candidate chart tells in an app's source.

Prints, per file, the chart libraries it uses and leads worth checking in the render: pie or
donut, gauge, 3D, a second value axis, gradient fills, many hard-coded colors, labels on every
point, and chart files with no visible empty state. Leads are candidates, not findings.
Exit 0 when the scan ran (with or without leads), 2 on a missing path or unreadable input.
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path

EXTENSIONS = {".tsx", ".jsx", ".ts", ".js", ".mjs", ".vue", ".svelte", ".html", ".swift",
              ".kt", ".java", ".dart", ".cs", ".xaml", ".py"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", "out", "coverage", "Pods",
             ".build", "DerivedData", "vendor", ".venv", "venv", "__pycache__", ".dart_tool"}
MAX_BYTES = 2_000_000

LIBRARIES = {
    "recharts": r"""from\s+['"]recharts['"]|require\(['"]recharts['"]\)""",
    "shadcn-chart": r"""components/ui/chart['"]""",
    "tremor": r"""['"]@tremor/""",
    "echarts": r"""['"](echarts|echarts-for-react|vue-echarts|ngx-echarts)['"/]""",
    "chart.js": r"""['"](chart\.js|react-chartjs-2|vue-chartjs|ng2-charts)['"/]""",
    "nivo": r"""['"]@nivo/""",
    "visx": r"""['"]@visx/""",
    "d3": r"""from\s+['"]d3(-[a-z]+)?['"]""",
    "observable-plot": r"""['"]@observablehq/plot['"]""",
    "vega": r"""['"](vega|vega-lite|vega-embed|react-vega)['"]""",
    "highcharts": r"""['"]highcharts""",
    "apexcharts": r"""['"](apexcharts|react-apexcharts|vue3-apexcharts)['"]""",
    "ag-charts": r"""['"]ag-charts""",
    "plotly": r"""plotly""",
    "swift-charts": r"""^\s*import\s+Charts\b""",
    "vico": r"""com\.patrykandpatrick\.vico""",
    "mpandroidchart": r"""com\.github\.mikephil\.charting""",
    "fl_chart": r"""package:fl_chart/""",
    "syncfusion-charts": r"""syncfusion_flutter_charts|Syncfusion\.(UI\.Xaml\.)?Charts""",
    "livecharts": r"""LiveChartsCore|\bLiveCharts\b""",
    "oxyplot": r"""\bOxyPlot\b""",
    "scottplot": r"""\bScottPlot\b""",
}

TELLS = {
    "pie-or-donut": r"""<Pie\b|PieChart|SectorMark|\bdoughnut\b|\bdonut\b|type:\s*['"]pie['"]|PieSeries""",
    "gauge": r"""\b[Gg]auge|RadialBar|radialBar|[Ss]peedometer""",
    "3d": r"""\b(bar3D|scatter3D|surface3D|Chart3D|SurfacePlot)\b|\b3[dD]Chart|perspective\(""",
    "second-value-axis": r"""yAxisIndex:\s*[1-9]|secondary_y|secondaryYAxis|\brightAxis\b|\bendAxis\b|position:\s*['"]right['"]|orientation=['"]right['"]""",
    "gradient-fill": r"""linearGradient|LinearGradient|createLinearGradient|radialGradient|RadialGradient""",
    "label-every-point": r"""<LabelList\b|dataLabels:\s*\{\s*enabled:\s*true|chartjs-plugin-datalabels|label:\s*\{\s*show:\s*true|showValues|drawValues""",
}

EMPTY_STATE = re.compile(
    r"""[Ee]mpty|[Nn]o ?[Dd]ata|isEmpty|\.length\s*===?\s*0|ContentUnavailableView|noDataText|"""
    r"""placeholder|[Nn]othing to show|[Nn]o results""")
HEX_COLOR = re.compile(r"""['"]#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})['"]""")


def iter_files(paths: list[Path]):
    for root in paths:
        if root.is_file():
            yield root
            continue
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
            for name in sorted(filenames):
                path = Path(dirpath) / name
                if path.suffix in EXTENSIONS and not path.is_symlink():
                    yield path


def line_of(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def scan_file(path: Path) -> dict | None:
    try:
        if path.stat().st_size > MAX_BYTES:
            return None
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    libs = [name for name, pattern in LIBRARIES.items() if re.search(pattern, text, re.MULTILINE)]
    if not libs:
        return None
    leads = []
    for tell, pattern in TELLS.items():
        match = re.search(pattern, text, re.MULTILINE)
        if match:
            leads.append({"tell": tell, "line": line_of(text, match.start())})
    axis_ids = set(re.findall(r"""yAxisId=\{?['"]?([\w-]+)""", text))
    if len(axis_ids) > 1 and not any(lead["tell"] == "second-value-axis" for lead in leads):
        leads.append({"tell": "second-value-axis", "line": line_of(text, text.find("yAxisId"))})
    colors = {c.lower() for c in HEX_COLOR.findall(text)}
    if len(colors) >= 8:
        leads.append({"tell": "many-hard-coded-colors", "line": None, "count": len(colors)})
    if not EMPTY_STATE.search(text):
        leads.append({"tell": "no-empty-state-in-file", "line": None})
    return {"file": str(path), "libraries": libs, "leads": leads}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("paths", nargs="+")
    parser.add_argument("--json", action="store_true")
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return 2 if exc.code else 0
    paths = [Path(p) for p in args.paths]
    missing = [str(p) for p in paths if not p.exists()]
    if missing:
        print(f"chart_scan: missing path: {', '.join(missing)}", file=sys.stderr)
        return 2
    results = [r for r in (scan_file(p) for p in iter_files(paths)) if r]
    library_counts: dict[str, int] = {}
    for row in results:
        for lib in row["libraries"]:
            library_counts[lib] = library_counts.get(lib, 0) + 1
    summary = {"files_with_charts": len(results), "libraries": dict(sorted(library_counts.items())),
               "files": results}
    if args.json:
        print(json.dumps(summary, indent=2))
        return 0
    if not results:
        print("No chart library imports found. Check for charts drawn by hand (SVG, Canvas) or in a server-rendered layer.")
        return 0
    print("Chart libraries: " + ", ".join(f"{k} ({v} files)" for k, v in summary["libraries"].items()))
    if len(library_counts) > 1:
        print("  note: more than one chart library; confirm whether both are needed (rule B1)")
    for row in results:
        print(f"{row['file']}: {', '.join(row['libraries'])}")
        for lead in row["leads"]:
            where = f" line {lead['line']}" if lead.get("line") else ""
            extra = f" ({lead['count']})" if "count" in lead else ""
            print(f"  lead: {lead['tell']}{where}{extra}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
