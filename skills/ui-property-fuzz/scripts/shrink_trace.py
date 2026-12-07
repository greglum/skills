#!/usr/bin/env python3
"""Validate a UI action trace and shrink a failing one with ddmin.

Exit 0: the trace is valid, or a 1-minimal failing trace was written.
Exit 1: the original trace passed the check.
Exit 2: schema, CLI, unexpected check exit, or timeout error.
The check command is an argv list. `{trace}` becomes the candidate path and
`UI_TRACE_PATH` is set to that path. The check runs without a shell.
"""

from __future__ import annotations

import json
import math
import os
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

EXIT_FOUND = 0
EXIT_CLEAN = 1
EXIT_BAD = 2
ACTION_KEYS = {"action", "target", "value", "url", "meta"}
STRING_KEYS = ("target", "value", "url")
VALUE_FLAGS = {
    "--validate": "validate",
    "--trace": "trace",
    "--output": "output",
    "--markdown": "markdown",
    "--timeout": "timeout",
}


class TraceError(Exception):
    """Invalid trace, CLI, or check-command failure."""


def _reject_nonfinite(token: str) -> object:
    raise TraceError(f"non-finite JSON constant {token!r} is not allowed")


def schema_error(data: object) -> str | None:
    """Return a schema message, or None when data is a valid action trace."""
    if not isinstance(data, list):
        return "trace must be a JSON list of action objects"
    for index, step in enumerate(data):
        if not isinstance(step, dict):
            return f"step {index} must be an object"
        unknown = sorted(set(step) - ACTION_KEYS)
        if unknown:
            return f"step {index} has unsupported keys: {', '.join(unknown)}"
        action = step.get("action")
        if not isinstance(action, str) or action == "":
            return f"step {index} needs a non-empty string action"
        for key in STRING_KEYS:
            if key in step and not isinstance(step[key], str):
                return f"step {index} field {key} must be a string"
        if "meta" in step:
            try:
                json.dumps(step["meta"], allow_nan=False)
            except (TypeError, ValueError):
                return f"step {index} field meta must be finite JSON data"
    return None


def load_trace(path: Path) -> list:
    """Load and schema-check a regular UTF-8 trace file without following symlinks."""
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    fd = -1
    try:
        fd = os.open(path, flags)
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise TraceError(f"{path}: must be a regular file")
        with os.fdopen(fd, "rb") as handle:
            fd = -1
            raw = handle.read().decode("utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise TraceError(f"cannot read {path}: {exc}") from exc
    finally:
        if fd >= 0:
            os.close(fd)
    try:
        data = json.loads(raw, parse_constant=_reject_nonfinite)
    except json.JSONDecodeError as exc:
        raise TraceError(f"invalid JSON in {path}: {exc}") from exc
    message = schema_error(data)
    if message:
        raise TraceError(f"{path}: {message}")
    return data


def parse_timeout(raw: str | None) -> float:
    """Parse a positive timeout in seconds. None selects 30."""
    if raw is None:
        return 30.0
    try:
        value = float(raw)
    except ValueError as exc:
        raise TraceError(f"invalid timeout {raw!r}") from exc
    if not math.isfinite(value) or value <= 0:
        raise TraceError(f"timeout must be a positive number of seconds, got {raw!r}")
    return value


def parse_cli(argv: list[str]) -> dict[str, str | list[str] | None]:
    """Split shrinker flags from the check command. Everything after --check-cmd is passed verbatim."""
    if argv in (["-h"], ["--help"]):
        print(__doc__, end="")
        raise SystemExit(EXIT_FOUND)
    values: dict[str, str | list[str] | None] = {name: None for name in (*VALUE_FLAGS.values(), "check_cmd")}
    index = 0
    while index < len(argv):
        token = argv[index]
        if token == "--check-cmd":
            values["check_cmd"] = list(argv[index + 1 :])
            break
        if token in VALUE_FLAGS:
            if index + 1 >= len(argv):
                raise TraceError(f"{token} needs a value")
            values[VALUE_FLAGS[token]] = argv[index + 1]
            index += 2
            continue
        if token in ("-h", "--help"):
            print(__doc__, end="")
            raise SystemExit(EXIT_FOUND)
        raise TraceError(f"unknown argument {token!r}")
    return values


def run_check(cmd: list[str], trace_path: Path, timeout: float) -> int:
    """Run one candidate. Exit 1 violates, 0 passes, any other code errors."""
    argv = [part.replace("{trace}", str(trace_path)) for part in cmd]
    env = dict(os.environ)
    env["UI_TRACE_PATH"] = str(trace_path)
    try:
        completed = subprocess.run(
            argv,
            env=env,
            timeout=timeout,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise TraceError(f"check command timed out after {timeout:g}s") from exc
    except OSError as exc:
        raise TraceError(f"check command failed to start: {exc}") from exc
    return completed.returncode


def partitions(data: list, parts: int) -> list[list]:
    """Split data into up to `parts` non-empty contiguous groups, in order."""
    count = len(data)
    spans = [((index * count) // parts, ((index + 1) * count) // parts) for index in range(parts)]
    return [data[start:end] for start, end in spans if start < end]


def ddmin(data: list, fails) -> list:
    """Return a failing subsequence. `fails` is deterministic."""
    current = list(data)
    parts = 2
    while len(current) >= 2:
        groups = partitions(current, min(parts, len(current)))
        reduced: list | None = None
        next_parts = parts
        for group in groups:
            if len(group) < len(current) and fails(group):
                reduced, next_parts = group, 2
                break
        if reduced is None:
            for index in range(len(groups)):
                complement = [item for group_index, group in enumerate(groups) if group_index != index for item in group]
                if len(complement) < len(current) and fails(complement):
                    reduced, next_parts = complement, max(len(groups) - 1, 2)
                    break
        if reduced is None:
            if parts >= len(current):
                break
            parts = min(parts * 2, len(current))
            continue
        current, parts = reduced, next_parts
    return current


def one_minimal(data: list, fails) -> list:
    """Drop every single step whose removal still fails."""
    current = list(data)
    changed = True
    while changed and current:
        changed = False
        for index in range(len(current)):
            trial = current[:index] + current[index + 1 :]
            if fails(trial):
                current, changed = trial, True
                break
    return current


def format_step(index: int, step: dict) -> str:
    """Render one numbered action for the Markdown repro."""
    def cell(value: object) -> str:
        return " ".join(str(value).replace("`", "'").split())

    bits = [f"{index}. `{cell(step['action'])}`"]
    bits.extend(f"{key}=`{cell(step[key])}`" for key in STRING_KEYS if key in step)
    if "meta" in step:
        bits.append("meta=`" + cell(json.dumps(step["meta"], separators=(",", ":"))) + "`")
    return " ".join(bits)


def render_repro(before: int, steps: list, payload: str) -> str:
    """Markdown repro for diagnosing-bugs, tdd, or a pull request."""
    guarantee = (
        "Dropping any one remaining action makes the check pass."
        if steps
        else "The empty trace still fails the check."
    )
    body = "\n".join(format_step(index, step) for index, step in enumerate(steps, 1))
    return (
        "# Minimized UI failure\n\n"
        f"Shrunk {before} actions to {len(steps)}.\n{guarantee}\n\n"
        f"## Steps\n\n{body}\n\n"
        "## Handoff\n\n"
        "Replay this trace with the same check command.\n"
        "Exit 1 means the property still fails; exit 0 means it holds or cannot reach the state.\n"
        "Give the trace to `diagnosing-bugs` for the cause.\n"
        "After the cause is known, `tdd` can pin the regression test.\n\n"
        f"## Trace\n\n```json\n{payload.rstrip(chr(10))}\n```\n"
    )


def candidate_fails(cmd: list[str], timeout: float, work: Path):
    """Return a predicate that writes each candidate and runs the check. Exit 1 violates, 0 passes, others error."""
    path = work / "candidate.json"
    calls = {"n": 0}

    def fails(steps: list) -> bool:
        calls["n"] += 1
        if calls["n"] > 10000:
            raise TraceError("check command exceeded 10000 runs")
        path.write_text(json.dumps(steps, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        code = run_check(cmd, path, timeout)
        if code == 0:
            return False
        if code == 1:
            return True
        raise TraceError(f"check command exited {code}; reserve exit 1 for a property violation and 0 for pass")

    return fails


def _same_destination(left: Path, right: Path) -> bool:
    if left.resolve() == right.resolve():
        return True
    try:
        if left.exists() and right.exists() and os.path.samefile(left, right):
            return True
    except OSError:
        return False
    return False


def _validate_destinations(trace: Path, output: Path, markdown: Path | None) -> None:
    if output.is_symlink():
        raise TraceError(f"refusing to write through symlink output: {output}")
    if output.exists():
        raise TraceError(f"refusing to overwrite existing output: {output}")
    if _same_destination(trace, output):
        raise TraceError("output path must differ from the input trace")
    if markdown is not None:
        if markdown.is_symlink():
            raise TraceError(f"refusing to write through symlink markdown output: {markdown}")
        if markdown.exists():
            raise TraceError(f"refusing to overwrite existing markdown output: {markdown}")
        if _same_destination(trace, markdown):
            raise TraceError("markdown path must differ from the input trace")
        if _same_destination(output, markdown):
            raise TraceError("markdown path must differ from the JSON output path")


def _stage_and_publish(pairs: list[tuple[Path, str]]) -> None:
    staged: list[tuple[Path, Path]] = []
    published: list[Path] = []
    try:
        for target, content in pairs:
            fd, tmp_name = tempfile.mkstemp(prefix=f".{target.name}.", dir=str(target.parent))
            tmp_path = Path(tmp_name)
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as handle:
                    fd = -1
                    handle.write(content)
            finally:
                if fd >= 0:
                    os.close(fd)
            staged.append((tmp_path, target))
        for tmp_path, target in staged:
            os.link(tmp_path, target)
            published.append(target)
    except Exception:
        for target in published:
            target.unlink(missing_ok=True)
        raise
    finally:
        for tmp_path, _target in staged:
            tmp_path.unlink(missing_ok=True)


def shrink(trace: Path, cmd: list[str], timeout: float, output: Path, markdown: Path | None) -> int:
    """Shrink `trace` and write the result. Return the process exit code."""
    _validate_destinations(trace, output, markdown)
    actions = load_trace(trace)
    with tempfile.TemporaryDirectory(prefix="ui-trace-") as folder:
        fails = candidate_fails(cmd, timeout, Path(folder))
        if not fails(actions):
            print(f"original trace passed: {trace}", file=sys.stderr)
            return EXIT_CLEAN
        shrunk = one_minimal(ddmin(list(actions), fails), fails)
        if not fails(shrunk):
            raise TraceError("internal shrink lost the failure")
    payload = json.dumps(shrunk, indent=2, allow_nan=False) + "\n"
    outputs: list[tuple[Path, str]] = [(output, payload)]
    if markdown is not None:
        outputs.append((markdown, render_repro(len(actions), shrunk, payload)))
    try:
        _stage_and_publish(outputs)
    except OSError as exc:
        raise TraceError(f"cannot write result: {exc}") from exc
    print(f"shrunk {len(actions)} -> {len(shrunk)} {output}")
    return EXIT_FOUND


def main(argv: list[str] | None = None) -> int:
    """CLI entry. Exit codes are documented in the module docstring."""
    try:
        opts = parse_cli(list(sys.argv[1:] if argv is None else argv))
        extras = (opts["trace"], opts["check_cmd"], opts["output"], opts["markdown"], opts["timeout"])
        if opts["validate"]:
            if any(bit is not None for bit in extras):
                raise TraceError("--validate does not take shrink flags")
            load_trace(Path(str(opts["validate"])))
            print(f"valid {opts['validate']}")
            return EXIT_FOUND
        if not opts["trace"]:
            raise TraceError("pass --validate TRACE or --trace TRACE --check-cmd CMD")
        command = opts["check_cmd"]
        if not command:
            raise TraceError("--check-cmd is required with --trace")
        timeout = parse_timeout(None if opts["timeout"] is None else str(opts["timeout"]))
        trace = Path(str(opts["trace"]))
        output = Path(str(opts["output"])) if opts["output"] else trace.with_suffix(".shrunk.json")
        markdown = Path(str(opts["markdown"])) if opts["markdown"] else None
        return shrink(trace, list(command), timeout, output, markdown)
    except TraceError as exc:
        print(f"shrink_trace: {exc}", file=sys.stderr)
        return EXIT_BAD


if __name__ == "__main__":
    sys.exit(main())
