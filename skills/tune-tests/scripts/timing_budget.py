#!/usr/bin/env python3
"""Aggregate per-file setup and per-test timing logs against category budgets."""

from __future__ import annotations

import argparse
import json
import math
import re
import statistics
import sys
from dataclasses import dataclass
from pathlib import Path

NO_VALUE = "-"
UNCLASSIFIED = "Unclassified"
FILE_LINE_RE = re.compile(r"^file_ms\s+(\S+)\s+(.+)$")
TEST_LINE_RE = re.compile(r"^test_ms\s+(\S+)\s+(.+?)\s+>\s+(.*)$")


@dataclass(frozen=True)
class TestSample:
    """One recorded test duration keyed by (file, name, occurrence) so no delimiter can collide."""

    test_id: tuple[str, str, int]
    file: str
    name: str
    ms: float


@dataclass(frozen=True)
class ParsedLog:
    """Setup durations and test samples parsed from one timing log."""

    setup_ms_by_file: dict[str, float]
    tests: list[TestSample]


class InputError(ValueError):
    """Raised when a budget map or timing log violates the expected schema."""


def _parse_ms(raw: object, context: str) -> float:
    if isinstance(raw, bool):
        raise InputError(f"{context}: duration must be a number, not bool")
    try:
        value = float(raw)
    except (TypeError, ValueError) as exc:
        raise InputError(f"{context}: invalid duration {raw!r}") from exc
    if not math.isfinite(value) or value < 0:
        raise InputError(f"{context}: duration must be finite and >= 0, got {raw!r}")
    return value


def load_budget_map(path: Path) -> tuple[float | None, list[tuple[str, float | None]], dict[str, str]]:
    """Load and validate the category and file budget map."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise InputError(f"{path}: cannot read budget map: {exc}") from exc
    if not isinstance(data, dict):
        raise InputError(f"{path}: budget map must be a JSON object")

    file_budget_ms: float | None = None
    if "file_budget_ms" in data and data["file_budget_ms"] is not None:
        file_budget_ms = _parse_ms(data["file_budget_ms"], f"{path}: file_budget_ms")

    raw_categories = data.get("categories")
    if not isinstance(raw_categories, list):
        raise InputError(f"{path}: 'categories' must be a list")

    categories: list[tuple[str, float | None]] = []
    declared_names: set[str] = set()
    for index, entry in enumerate(raw_categories):
        if not isinstance(entry, dict) or not isinstance(entry.get("name"), str) or not entry["name"].strip():
            raise InputError(f"{path}: categories[{index}] must have a non-empty string 'name'")
        name = entry["name"].strip()
        if name in {UNCLASSIFIED, "All"}:
            raise InputError(f"{path}: category name {name!r} is reserved")
        if name in declared_names:
            raise InputError(f"{path}: duplicate category {name!r}")
        declared_names.add(name)
        budget_ms = None
        if "budget_ms" in entry and entry["budget_ms"] is not None:
            budget_ms = _parse_ms(entry["budget_ms"], f"{path}: categories[{index}].budget_ms")
        categories.append((name, budget_ms))

    raw_files = data.get("files", {})
    if not isinstance(raw_files, dict):
        raise InputError(f"{path}: 'files' must be an object")
    files_map: dict[str, str] = {}
    for file_path, category in raw_files.items():
        if not isinstance(file_path, str) or not isinstance(category, str):
            raise InputError(f"{path}: files entries must map strings to strings")
        if not file_path.strip():
            raise InputError(f"{path}: files keys must be non-empty file paths")
        if category not in declared_names:
            raise InputError(f"{path}: {file_path} maps to undeclared category {category!r}")
        files_map[file_path] = category

    return file_budget_ms, categories, files_map


def _detect_format(text: str, requested: str) -> str:
    if requested != "auto":
        return requested
    for line in text.splitlines():
        stripped = line.lstrip()
        if stripped:
            return "json" if stripped[0] in {"[", "{"} else "lines"
    return "lines"


def _add_sample(
    source: str,
    file_path: str,
    test_name: str | None,
    ms: float,
    setup_ms_by_file: dict[str, float],
    tests: list[TestSample],
    occurrences: dict[tuple[str, str], int],
) -> None:
    """Record a setup duration (no test name) or the next occurrence of a test."""
    if "\n" in file_path or "\r" in file_path:
        raise InputError(f"{source}: file path must not contain a line break: {file_path!r}")
    if test_name is None:
        if file_path in setup_ms_by_file:
            raise InputError(f"{source}: duplicate file setup entry for {file_path!r}")
        setup_ms_by_file[file_path] = ms
        return
    occ = occurrences.get((file_path, test_name), 0)
    occurrences[(file_path, test_name)] = occ + 1
    tests.append(TestSample((file_path, test_name, occ), file_path, test_name, ms))


def _add_json_record(
    record: object,
    source: str,
    setup_ms_by_file: dict[str, float],
    tests: list[TestSample],
    occurrences: dict[tuple[str, str], int],
) -> None:
    if not isinstance(record, dict):
        raise InputError(f"{source}: JSON record must be an object")
    kind = record.get("kind")
    file_path = record.get("file")
    if not isinstance(file_path, str) or not file_path:
        raise InputError(f"{source}: record missing non-empty 'file'")
    ms = _parse_ms(record.get("ms"), f"{source} ({file_path})")
    if kind == "file":
        _add_sample(source, file_path, None, ms, setup_ms_by_file, tests, occurrences)
    elif kind == "test":
        test_name = record.get("name")
        if not isinstance(test_name, str) or not test_name:
            raise InputError(f"{source}: test record missing non-empty 'name'")
        _add_sample(source, file_path, test_name, ms, setup_ms_by_file, tests, occurrences)
    else:
        raise InputError(f"{source}: unknown record kind {kind!r}")


def parse_log(path: Path, input_format: str = "auto") -> ParsedLog:
    """Parse one line-delimited or JSON/JSONL timing log."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise InputError(f"{path}: cannot read log: {exc}") from exc

    fmt = _detect_format(text, input_format)
    setup_ms_by_file: dict[str, float] = {}
    tests: list[TestSample] = []
    occurrences: dict[tuple[str, str], int] = {}

    if fmt == "json":
        stripped = text.strip()
        if stripped.startswith("["):
            try:
                items = json.loads(stripped)
            except json.JSONDecodeError as exc:
                raise InputError(f"{path}: invalid JSON array: {exc}") from exc
            if not isinstance(items, list):
                raise InputError(f"{path}: top-level JSON must be an array or JSONL objects")
            for idx, item in enumerate(items):
                _add_json_record(item, f"{path}[{idx}]", setup_ms_by_file, tests, occurrences)
        else:
            for line_no, raw_line in enumerate(text.splitlines(), 1):
                line = raw_line.strip()
                if not line:
                    continue
                try:
                    item = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise InputError(f"{path}:{line_no}: invalid JSONL record: {exc}") from exc
                _add_json_record(item, f"{path}:{line_no}", setup_ms_by_file, tests, occurrences)
    else:
        for line_no, raw_line in enumerate(text.splitlines(), 1):
            line = raw_line.strip()
            if not line:
                continue
            file_match = FILE_LINE_RE.match(line)
            if file_match:
                ms = _parse_ms(file_match.group(1), f"{path}:{line_no}")
                _add_sample(
                    f"{path}:{line_no}", file_match.group(2).strip(), None, ms, setup_ms_by_file, tests, occurrences
                )
                continue
            test_match = TEST_LINE_RE.match(line)
            if test_match:
                ms = _parse_ms(test_match.group(1), f"{path}:{line_no}")
                file_path, test_name = test_match.group(2).strip(), test_match.group(3).strip()
                _add_sample(f"{path}:{line_no}", file_path, test_name, ms, setup_ms_by_file, tests, occurrences)
                continue
            raise InputError(f"{path}:{line_no}: unrecognized timing line: {line[:80]}")

    if not setup_ms_by_file and not tests:
        raise InputError(f"{path}: log contained no timing entries")
    return ParsedLog(setup_ms_by_file, tests)


def median_ms_by_test(rerun_logs: list[ParsedLog]) -> dict[tuple[str, str, int], float]:
    """Compute per-test median durations across rerun logs."""
    samples: dict[tuple[str, str, int], list[float]] = {}
    for log in rerun_logs:
        for sample in log.tests:
            samples.setdefault(sample.test_id, []).append(sample.ms)
    return {test_id: float(statistics.median(values)) for test_id, values in samples.items()}


def median_setup_ms_by_file(rerun_logs: list[ParsedLog]) -> dict[str, float]:
    """Compute per-file setup median durations across rerun logs."""
    samples: dict[str, list[float]] = {}
    for log in rerun_logs:
        for file_path, setup_ms in log.setup_ms_by_file.items():
            samples.setdefault(file_path, []).append(setup_ms)
    return {file_path: float(statistics.median(values)) for file_path, values in samples.items()}


def format_duration(ms: float) -> str:
    """Format milliseconds into compact human-readable durations."""
    if ms < 9.95:
        rounded = round(ms, 1)
        return f"{int(rounded) if rounded.is_integer() else rounded} ms"
    if ms < 999.5:
        return f"{round(ms)} ms"
    if ms < 59_950:
        return f"{ms / 1000:.1f} sec"
    total_seconds = round(ms / 1000)
    if total_seconds < 3600:
        return f"{total_seconds // 60}m {total_seconds % 60}sec"
    total_minutes = round(total_seconds / 60)
    return f"{total_minutes // 60}h {total_minutes % 60}m"


def format_percent(part: float, whole: float) -> str:
    """Format a percentage share or dash when the denominator is zero."""
    return NO_VALUE if whole == 0 else f"{(part / whole) * 100:.1f}%"


def summarize_categories(
    pass_log: ParsedLog,
    categories: list[tuple[str, float | None]],
    files_map: dict[str, str],
    medians: dict[tuple[str, str, int], float],
    file_budget_ms: float | None,
    file_medians: dict[str, float] | None = None,
) -> dict[str, object]:
    """Summarize setup, test durations, and over-budget counts per category."""
    rows: dict[str, dict[str, object]] = {
        name: {
            "name": name,
            "budget_ms": budget_ms,
            "total_ms": 0.0,
            "setup_ms": 0.0,
            "tests": 0,
            "tests_ms": 0.0,
            "over_budget": 0,
        }
        for name, budget_ms in categories
    }
    rows[UNCLASSIFIED] = {
        "name": UNCLASSIFIED,
        "budget_ms": None,
        "total_ms": 0.0,
        "setup_ms": 0.0,
        "tests": 0,
        "tests_ms": 0.0,
        "over_budget": 0,
    }

    over_files: set[str] = set()
    over_tests: list[dict[str, object]] = []
    resolved_file_medians = file_medians or {}

    for file_path, setup_ms in pass_log.setup_ms_by_file.items():
        cat = files_map.get(file_path, UNCLASSIFIED)
        row = rows[cat]
        row["setup_ms"] = float(row["setup_ms"]) + setup_ms
        row["total_ms"] = float(row["total_ms"]) + setup_ms
        effective_setup_ms = resolved_file_medians.get(file_path, setup_ms)
        if file_budget_ms is not None and effective_setup_ms > file_budget_ms:
            over_files.add(file_path)

    for sample in pass_log.tests:
        cat = files_map.get(sample.file, UNCLASSIFIED)
        row = rows[cat]
        row["tests"] = int(row["tests"]) + 1
        row["tests_ms"] = float(row["tests_ms"]) + sample.ms
        row["total_ms"] = float(row["total_ms"]) + sample.ms
        budget_ms = row["budget_ms"]
        effective_ms = medians.get(sample.test_id, sample.ms)
        if isinstance(budget_ms, float) and effective_ms > budget_ms:
            row["over_budget"] = int(row["over_budget"]) + 1
            over_files.add(sample.file)
            over_tests.append(
                {
                    "file": sample.file,
                    "name": sample.name,
                    "category": cat,
                    "effective_ms": effective_ms,
                    "budget_ms": budget_ms,
                }
            )

    active_rows = [row for row in rows.values() if int(row["tests"]) > 0 or float(row["setup_ms"]) > 0]
    all_row = {
        "name": "All",
        "budget_ms": None,
        "total_ms": sum(float(r["total_ms"]) for r in active_rows),
        "setup_ms": sum(float(r["setup_ms"]) for r in active_rows),
        "tests": sum(int(r["tests"]) for r in active_rows),
        "tests_ms": sum(float(r["tests_ms"]) for r in active_rows),
        "over_budget": sum(int(r["over_budget"]) for r in active_rows),
    }
    return {
        "rows": active_rows,
        "all": all_row,
        "over_budget_files": sorted(over_files),
        "over_budget_tests": over_tests,
    }


def _md_cell(value: str) -> str:
    """Escape Markdown table delimiters and collapse line breaks inside a cell."""
    escaped = value.replace("\\", "\\\\").replace("|", "\\|")
    return " ".join(escaped.splitlines()) if ("\n" in escaped or "\r" in escaped) else escaped


def render_markdown(summary: dict[str, object]) -> str:
    """Render the category budget summary as a Markdown table."""
    rows = list(summary["rows"])
    all_row = summary["all"]
    suite_ms = float(all_row["total_ms"])
    budgeted_tests = sum(int(r["tests"]) for r in rows if r["budget_ms"] is not None)
    header = ["Category", "Total", "Setup", "Time share", "Tests", "Avg per test", "Budget", "Over budget", "% over budget"]
    lines = [
        "| " + " | ".join(header) + " |",
        "| " + " | ".join("---" for _ in header) + " |",
    ]
    for row in [*rows, all_row]:
        has_budget = row["budget_ms"] is not None
        is_all = row["name"] == "All"
        tests = int(row["tests"])
        avg_cell = NO_VALUE if tests == 0 else format_duration(float(row["tests_ms"]) / tests)
        budget_cell = format_duration(float(row["budget_ms"])) if has_budget else NO_VALUE
        over_cell = str(row["over_budget"]) if (has_budget or (is_all and budgeted_tests > 0)) else NO_VALUE
        if has_budget:
            pct_cell = format_percent(int(row["over_budget"]), tests)
        elif is_all and budgeted_tests > 0:
            pct_cell = format_percent(int(row["over_budget"]), budgeted_tests)
        else:
            pct_cell = NO_VALUE
        cells = [
            _md_cell(str(row["name"])),
            format_duration(float(row["total_ms"])),
            format_duration(float(row["setup_ms"])),
            format_percent(float(row["total_ms"]), suite_ms),
            str(tests),
            avg_cell,
            budget_cell,
            over_cell,
            pct_cell,
        ]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line parser."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--map", required=True, type=Path, help="Path to category/file budget map JSON.")
    parser.add_argument(
        "--over",
        action="store_true",
        help="Print sorted unique files exceeding file or category budgets, one per line.",
    )
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument("--input-format", choices=("auto", "lines", "json"), default="auto")
    parser.add_argument("logs", nargs="+", type=Path, help="Initial pass log followed by optional rerun logs.")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run timing budget aggregation. Validation and input errors exit 2."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        file_budget_ms, categories, files_map = load_budget_map(args.map)
        pass_log = parse_log(args.logs[0], args.input_format)
        rerun_logs = [parse_log(path, args.input_format) for path in args.logs[1:]]
        medians = median_ms_by_test(rerun_logs)
        file_medians = median_setup_ms_by_file(rerun_logs)
        summary = summarize_categories(
            pass_log, categories, files_map, medians, file_budget_ms, file_medians
        )
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.over:
        for file_path in summary["over_budget_files"]:
            print(file_path)
    elif args.format == "json":
        print(json.dumps(summary, indent=2, sort_keys=True))
    else:
        print(render_markdown(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
