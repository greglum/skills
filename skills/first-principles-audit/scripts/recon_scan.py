#!/usr/bin/env python3
"""Deterministic read-only Stage-1 repository recon for first-principles-audit."""

from __future__ import annotations

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

if sys.version_info < (3, 10):
    sys.exit(f"Python 3.10 or later is required; this python3 is {sys.version.split()[0]}.")

SKIP_DIRS = frozenset({
    ".git",
    "node_modules",
    "vendor",
    "dist",
    "build",
    "target",
    ".venv",
    "venv",
    "__pycache__",
    ".next",
    ".nuxt",
    "coverage",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".tox",
    ".gradle",
    ".terraform",
})

LOCKFILES = frozenset({
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "uv.lock",
    "Cargo.lock",
    "poetry.lock",
    "Gemfile.lock",
    "composer.lock",
    "go.sum",
    "flake.lock",
})

CONTAINER_ROOTS = frozenset({"apps", "packages", "services", "crates", "src", "modules", "libs"})
TOP_DOC_HINTS = frozenset({"README.md", "ARCHITECTURE.md", "DESIGN.md", "AGENTS.md", "CLAUDE.md"})
MANIFEST_HINTS = frozenset({
    "package.json",
    "pyproject.toml",
    "Cargo.toml",
    "go.mod",
    "Package.swift",
    "Makefile",
    "pnpm-workspace.yaml",
    "pytest.ini",
    "setup.cfg",
})
GIT_KEEP_ENV = ("GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM", "GIT_CONFIG_NOSYSTEM")
MAKE_TARGET_RE = re.compile(r"^([A-Za-z0-9_./-]+)[ \t]*:(?![:=])")
NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)
READ_FLAGS = os.O_RDONLY | NOFOLLOW | getattr(os, "O_NONBLOCK", 0)


def _read_regular_bytes(path: Path, max_bytes: int | None = None) -> bytes | None:
    """Safely open a non-symlink regular file without blocking and read its bytes."""
    fd = -1
    try:
        fd = os.open(path, READ_FLAGS)
        mode = os.fstat(fd).st_mode
        if not stat.S_ISREG(mode):
            return None
        if max_bytes is not None:
            return os.read(fd, max_bytes)
        chunks: list[bytes] = []
        while chunk := os.read(fd, 65536):
            chunks.append(chunk)
        return b"".join(chunks)
    except OSError:
        return None
    finally:
        if fd >= 0:
            os.close(fd)


def _read_regular_text(path: Path) -> str | None:
    """Read UTF-8 text safely from a regular non-symlink file."""
    data = _read_regular_bytes(path)
    if data is None:
        return None
    return data.decode("utf-8", "replace")


def _classify_source(path: Path) -> tuple[str, int]:
    """Classify a candidate file as unreadable, binary (NUL prefix), or text with line count."""
    head = _read_regular_bytes(path, max_bytes=4096)
    if head is None:
        return "unreadable", 0
    if b"\x00" in head:
        return "binary", 0
    full = _read_regular_bytes(path)
    if full is None:
        return "unreadable", 0
    if not full:
        return "text", 0
    text = full.decode("utf-8", "replace")
    return "text", len(text.splitlines())


def _subsystem_key(rel_parts: tuple[str, ...]) -> str:
    """Derive a coarse subsystem bucket from a relative file path."""
    if len(rel_parts) <= 1:
        return "<root>"
    if rel_parts[0] in CONTAINER_ROOTS and len(rel_parts) >= 3:
        return f"{rel_parts[0]}/{rel_parts[1]}"
    return rel_parts[0]


def _git_env() -> dict[str, str]:
    """Return an isolated environment preventing inherited GIT_* repo redirection."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") or k in GIT_KEEP_ENV}
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GIT_NO_LAZY_FETCH"] = "1"
    env["GIT_ALLOW_PROTOCOL"] = ""
    env["GIT_NO_REPLACE_OBJECTS"] = "1"
    return env


def _run_git(repo: Path, args: list[str], binary: bool = False) -> tuple[int, str | bytes]:
    """Run one bounded read-only git command safely without locks, hooks, filters, or prompts."""
    cmd = [
        "git",
        "--no-pager",
        "--no-replace-objects",
        "--no-optional-locks",
        "-c",
        "core.fsmonitor=false",
        "-c",
        f"core.hooksPath={os.devnull}",
        "-c",
        f"core.attributesFile={os.devnull}",
        "-C",
        str(repo),
        *args,
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=not binary, env=_git_env(), timeout=5)
    except (OSError, subprocess.TimeoutExpired):
        return 1, b"" if binary else ""
    return proc.returncode, proc.stdout


def _filter_disable_args(repo: Path) -> list[str]:
    """Build -c flags neutralizing any repository-configured clean/process/smudge filters."""
    rc, out = _run_git(repo, ["config", "--includes", "--null", "--list"], binary=True)
    if rc != 0 or not isinstance(out, bytes):
        raise RuntimeError(f"Failed to inspect git filter config in {repo}")
    args: list[str] = []
    seen: set[tuple[str, str]] = set()
    for rec in out.split(b"\x00"):
        key = rec.split(b"\n", 1)[0].decode("utf-8", "surrogateescape")
        if "." not in key:
            continue
        sec, rest = key.split(".", 1)
        if "." not in rest:
            continue
        subsec, var = rest.rsplit(".", 1)
        var_low = var.lower()
        if sec.lower() != "filter" or var_low not in ("clean", "process", "smudge"):
            continue
        if "=" in key or "\n" in key:
            raise RuntimeError(f"Unsupported git filter config key: {key!r}")
        for suffix, val in ((var_low, ""), ("required", "false")):
            if (subsec, suffix) not in seen:
                seen.add((subsec, suffix))
                args.extend(["-c", f"filter.{subsec}.{suffix}={val}"])
    return args


def _parse_porcelain_z(raw: bytes) -> list[str]:
    """Extract dirty paths from `git status --porcelain=v1 -z`, including both ends of renames."""
    if not raw:
        return []
    entries = raw.split(b"\x00")
    paths: list[str] = []
    idx = 0
    while idx < len(entries):
        rec = entries[idx]
        idx += 1
        if len(rec) < 4:
            continue
        status = rec[:2].decode("utf-8", "replace")
        paths.append(rec[3:].decode("utf-8", "replace"))
        if status[0] in ("R", "C") and idx < len(entries):
            old_rec = entries[idx]
            idx += 1
            if old_rec:
                paths.append(old_rec.decode("utf-8", "replace"))
    return sorted(set(paths))


def _collect_git(repo: Path) -> tuple[dict, Counter[str]]:
    """Inspect git status and recent directory churn safely, falling back on non-git dirs."""
    rc, out = _run_git(repo, ["rev-parse", "--is-inside-work-tree"])
    if rc != 0 or str(out).strip() != "true":
        return {"is_git": False, "head": None, "dirty_files": [], "dirty_count": 0, "churn_by_dir": {}}, Counter()

    filter_args = _filter_disable_args(repo)
    head_rc, head_out = _run_git(repo, ["rev-parse", "HEAD"])
    head = str(head_out).strip() if head_rc == 0 else None

    st_rc, st_out = _run_git(repo, [*filter_args, "status", "--ignore-submodules=dirty", "--porcelain=v1", "-z"], binary=True)
    dirty_files = _parse_porcelain_z(st_out) if st_rc == 0 and isinstance(st_out, bytes) else []

    churn_rc, churn_out = _run_git(
        repo,
        ["-c", "core.quotePath=false", "log", "-n", "50", "--name-only", "-z", "--pretty=format:"],
        binary=True,
    )
    churn: Counter[str] = Counter()
    if churn_rc == 0 and isinstance(churn_out, bytes):
        for rec in churn_out.split(b"\x00"):
            if not rec:
                continue
            rel_path = rec.decode("utf-8", "replace")
            parts = Path(rel_path).parts
            if parts:
                churn[_subsystem_key(parts)] += 1
    info = {
        "is_git": True,
        "head": head,
        "dirty_files": dirty_files,
        "dirty_count": len(dirty_files),
        "churn_by_dir": dict(churn.most_common(12)),
    }
    return info, churn


def _detect_runners(repo: Path) -> dict[str, list[str]]:
    """Inspect static manifest files for test/lint/build commands without executing code."""
    runners: dict[str, list[str]] = {}
    pkg_text = _read_regular_text(repo / "package.json")
    if pkg_text is not None:
        try:
            data = json.loads(pkg_text)
            scripts = data.get("scripts")
            if isinstance(scripts, dict) and scripts:
                runners["npm_scripts"] = sorted(str(k) for k in scripts.keys())[:12]
        except ValueError:
            pass

    make_text = _read_regular_text(repo / "Makefile")
    if make_text is not None:
        targets: set[str] = set()
        for line in make_text.splitlines():
            if not line or line[0].isspace() or line.startswith(("#", ".")):
                continue
            if "=" in line.split(":", 1)[0]:
                continue
            match = MAKE_TARGET_RE.match(line)
            if match:
                targets.add(match.group(1))
        if targets:
            runners["make_targets"] = sorted(targets)[:12]

    markers: list[str] = []
    for name in ("pyproject.toml", "pytest.ini", "Cargo.toml", "go.mod", "Package.swift"):
        if _read_regular_bytes(repo / name, max_bytes=1) is not None:
            markers.append(name)
    if markers:
        runners["project_markers"] = markers
    return runners


def scan_repo(repo: Path, small_files: int = 20, small_loc: int = 3000, max_hotspots: int = 12) -> dict:
    """Scan repository layout, file counts, churn, and static test manifests safely."""
    resolved = repo.resolve(strict=True)
    root_dirs: list[str] = []
    root_files: list[str] = []
    manifests: list[str] = []
    top_docs: list[str] = []
    depth2_dirs: list[str] = []

    skipped_symlinks = 0
    skipped_lockfiles = 0
    skipped_binaries = 0
    skipped_unreadable = 0
    source_files = 0
    source_loc = 0
    subsystems: dict[str, dict[str, int]] = {}

    for entry in sorted(resolved.iterdir(), key=lambda p: p.name):
        if entry.is_symlink() or entry.name == ".git":
            continue
        if entry.is_dir():
            if entry.name in SKIP_DIRS:
                continue
            root_dirs.append(entry.name)
            try:
                for child in sorted(entry.iterdir(), key=lambda p: p.name):
                    if child.is_dir() and not child.is_symlink() and child.name not in SKIP_DIRS:
                        depth2_dirs.append(f"{entry.name}/{child.name}")
            except OSError:
                pass
        elif entry.is_file():
            root_files.append(entry.name)
            if entry.name in MANIFEST_HINTS:
                manifests.append(entry.name)
            if entry.name in TOP_DOC_HINTS:
                top_docs.append(entry.name)

    for dirpath, dirnames, filenames in os.walk(resolved, followlinks=False):
        current = Path(dirpath)
        kept_dirs: list[str] = []
        for dname in sorted(dirnames):
            dpath = current / dname
            if dpath.is_symlink():
                skipped_symlinks += 1
                continue
            if dname in SKIP_DIRS:
                continue
            kept_dirs.append(dname)
        dirnames[:] = kept_dirs

        for fname in sorted(filenames):
            if fname == ".git":
                continue
            fpath = current / fname
            if fpath.is_symlink():
                skipped_symlinks += 1
                continue
            if fname in LOCKFILES:
                skipped_lockfiles += 1
                continue
            kind, lines = _classify_source(fpath)
            if kind == "binary":
                skipped_binaries += 1
                continue
            if kind == "unreadable":
                skipped_unreadable += 1
                continue
            source_files += 1
            source_loc += lines
            rel = fpath.relative_to(resolved)
            key = _subsystem_key(rel.parts)
            bucket = subsystems.setdefault(key, {"files": 0, "loc": 0})
            bucket["files"] += 1
            bucket["loc"] += lines

    git_info, churn_map = _collect_git(resolved)
    ranked: list[dict[str, object]] = []
    for name, stats in subsystems.items():
        churn = churn_map.get(name, 0)
        score = stats["loc"] + stats["files"] * 50 + churn * 100
        ranked.append({
            "subsystem": name,
            "files": stats["files"],
            "loc": stats["loc"],
            "recent_churn": churn,
            "score": score,
        })
    ranked.sort(key=lambda item: (-int(item["score"]), str(item["subsystem"])))

    mode = "single-agent" if source_files <= small_files and source_loc <= small_loc else "swarm"
    return {
        "recommended_mode": mode,
        "thresholds": {"small_files": small_files, "small_loc": small_loc},
        "root_layout": {
            "root_dirs": root_dirs[:40],
            "depth2_dirs": depth2_dirs[:60],
            "root_files": root_files[:40],
            "manifests": manifests,
            "top_docs": top_docs,
        },
        "totals": {
            "source_files": source_files,
            "source_loc": source_loc,
            "skipped_symlinks": skipped_symlinks,
            "skipped_lockfiles": skipped_lockfiles,
            "skipped_binaries": skipped_binaries,
            "skipped_unreadable": skipped_unreadable,
        },
        "git": git_info,
        "subsystems": ranked[:max_hotspots],
        "detected_runners": _detect_runners(resolved),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read-only repository recon scanner.")
    parser.add_argument("--repo", default=".", help="Target repository directory.")
    parser.add_argument("--small-files", type=int, default=20, help="File threshold for single-agent mode.")
    parser.add_argument("--small-loc", type=int, default=3000, help="LOC threshold for single-agent mode.")
    parser.add_argument("--max-hotspots", type=int, default=12, help="Maximum subsystem entries to return.")
    args = parser.parse_args(argv)

    if args.small_files < 0 or args.small_loc < 0 or args.max_hotspots < 0:
        print(json.dumps({"error": "Thresholds and --max-hotspots must be non-negative"}), file=sys.stderr)
        return 2

    target = Path(args.repo)
    if target.is_symlink() or not target.exists() or not target.is_dir():
        print(json.dumps({"error": f"Invalid target directory: {args.repo}"}), file=sys.stderr)
        return 2
    try:
        payload = scan_repo(
            target,
            small_files=args.small_files,
            small_loc=args.small_loc,
            max_hotspots=args.max_hotspots,
        )
    except (OSError, RuntimeError, ValueError) as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        return 2
    print(json.dumps(payload, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
