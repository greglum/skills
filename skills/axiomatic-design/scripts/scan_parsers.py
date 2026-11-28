"""Language-specific static import scanners for TS/JS, Rust, and Python."""

from __future__ import annotations

import ast
from collections import defaultdict
from pathlib import Path, PurePosixPath
import re
from typing import Any, Callable

TS_EXTS = (".ts", ".tsx", ".mts", ".mjs", ".js")

_TS_STATIC_RE = re.compile(
    r"""(?:import|export)\s+(?:type\s+)?(?:[^;'"]*?\s+from\s+|)['"]([^'"]+)['"]"""
    r"""|import\s*\(\s*['"]([^'"]+)['"]\s*(?:,|\))"""
    r"""|require\s*\(\s*['"]([^'"]+)['"]\s*\)"""
    r"""|new\s+URL\s*\(\s*['"]([^'"]+)['"]\s*,\s*import\.meta\.url\s*\)""",
    re.S,
)
_TS_DYN_RE = re.compile(r"""import\s*\(\s*([^)'"\s][^)]*)\)""")
_RUST_USE_RE = re.compile(r"""\buse\s+crate::([^;]+);""", re.S)
_RUST_PATH_RE = re.compile(r"""\bcrate::([a-zA-Z_][a-zA-Z0-9_]*)""")


def _is_ident_char(ch: str) -> bool:
    return ch.isascii() and (ch.isalnum() or ch == "_")


def _match_rust_raw_string(text: str, i: int) -> tuple[int, int] | None:
    n = len(text)
    if text[i] == "r":
        if i > 0 and _is_ident_char(text[i - 1]):
            return None
        start = i + 1
    elif text[i] in ("b", "c") and i + 1 < n and text[i + 1] == "r":
        if i > 0 and _is_ident_char(text[i - 1]):
            return None
        start = i + 2
    else:
        return None
    k = start
    while k < n and text[k] == "#":
        k += 1
    if k < n and text[k] == '"':
        return k + 1, k - start
    return None


def _scrub_comments(text: str, strip_strings: bool = False, rust: bool = False) -> str:
    out: list[str] = []
    i, n = 0, len(text)
    block_depth = 0
    while i < n:
        if block_depth > 0:
            if rust and text[i : i + 2] == "/*":
                block_depth += 1
                i += 2
            elif text[i : i + 2] == "*/":
                block_depth -= 1
                i += 2
            else:
                out.append("\n" if text[i] == "\n" else " ")
                i += 1
            continue
        if text[i : i + 2] == "//":
            while i < n and text[i] != "\n":
                i += 1
            continue
        if text[i : i + 2] == "/*":
            block_depth = 1
            i += 2
            continue
        if rust:
            raw = _match_rust_raw_string(text, i)
            if raw is not None:
                body_start, hashes = raw
                out.append(" " if strip_strings else text[i:body_start])
                i = body_start
                closer = '"' + ("#" * hashes)
                while i < n:
                    if text.startswith(closer, i):
                        if not strip_strings:
                            out.append(closer)
                        i += len(closer)
                        break
                    ch = text[i]
                    out.append("\n" if ch == "\n" else (" " if strip_strings else ch))
                    i += 1
                continue
        if text[i] == "'":
            if rust:
                if i + 1 < n and text[i + 1] == "\\":
                    k = i + 2 + (1 if i + 2 < n else 0)
                    while k < n and text[k] not in ("'", "\n"):
                        k += 1
                    if k < n and text[k] == "'":
                        out.append("   " if strip_strings else text[i : k + 1])
                        i = k + 1
                        continue
                elif i + 2 < n and text[i + 1] not in ("\n", "'") and text[i + 2] == "'":
                    out.append("   " if strip_strings else text[i : i + 3])
                    i += 3
                    continue
                out.append("'")
                i += 1
                continue
            out.append(" " if strip_strings else "'")
            i += 1
            while i < n:
                ch = text[i]
                if ch == "\\" and i + 1 < n:
                    nxt = text[i + 1]
                    out.append("\n" if nxt == "\n" else ("  " if strip_strings else "\\" + nxt))
                    i += 2
                    continue
                out.append("\n" if ch == "\n" else (" " if strip_strings else ch))
                i += 1
                if ch == "'":
                    break
            continue
        if text[i] in ('"', "`") and not (rust and text[i] == "`"):
            quote = text[i]
            out.append(" " if strip_strings else quote)
            i += 1
            while i < n:
                ch = text[i]
                if ch == "\\" and i + 1 < n:
                    nxt = text[i + 1]
                    out.append("\n" if nxt == "\n" else ("  " if strip_strings else "\\" + nxt))
                    i += 2
                    continue
                if ch == quote:
                    out.append(" " if strip_strings else quote)
                    i += 1
                    break
                out.append("\n" if ch == "\n" else (" " if strip_strings else ch))
                i += 1
            continue
        out.append(text[i])
        i += 1
    return "".join(out)


def _strip_rust_cfg_test(src: str) -> list[tuple[int, str]]:
    cleaned = _scrub_comments(src, strip_strings=True, rust=True)
    kept: list[tuple[int, str]] = []
    in_test = False
    pending_test = False
    depth = 0
    for lineno, line in enumerate(cleaned.splitlines(), 1):
        stripped = line.strip()
        if not in_test and stripped.startswith("#[cfg(test)]"):
            rest = stripped[len("#[cfg(test)]") :].strip()
            if "{" in rest:
                depth = rest.count("{") - rest.count("}")
                in_test = depth > 0
                pending_test = False
            elif rest.endswith(";") and not rest.startswith("#["):
                pending_test = False
            else:
                pending_test = True
            continue
        if pending_test:
            if "{" in line:
                depth = line.count("{") - line.count("}")
                in_test = depth > 0
                pending_test = False
            elif ";" in line and not stripped.startswith("#["):
                pending_test = False
            continue
        if in_test:
            depth += line.count("{") - line.count("}")
            if depth <= 0:
                in_test = False
            continue
        kept.append((lineno, line))
    return kept


def _strip_nested_braces(text: str) -> str:
    out: list[str] = []
    depth = 0
    for ch in text:
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth = max(0, depth - 1)
        elif depth == 0:
            out.append(ch)
    return "".join(out)


def _resolve_ts(src_rel: str, spec: str, fset: set[str]) -> str | None:
    if not spec.startswith("."):
        return None
    clean = spec.split("?", 1)[0].split("#", 1)[0]
    parts: list[str] = []
    for part in (PurePosixPath(src_rel).parent / clean).parts:
        if part == "..":
            if parts:
                parts.pop()
        elif part not in ("", "."):
            parts.append(part)
    norm = "/".join(parts)
    candidates = [norm, *(f"{norm}{ext}" for ext in TS_EXTS), *(f"{norm}/index{ext}" for ext in TS_EXTS)]
    for cand in candidates:
        if cand in fset:
            return cand
    return None


def scan_ts(
    root: Path,
    files: list[str],
    read_text: Callable[[Path], str],
) -> tuple[list[tuple[str, str, int]], list[dict[str, Any]]]:
    fset = set(files)
    edges: list[tuple[str, str, int]] = []
    hints: list[dict[str, Any]] = []
    for rel in files:
        cleaned = _scrub_comments(read_text(root / rel), strip_strings=False, rust=False)
        for match in _TS_STATIC_RE.finditer(cleaned):
            spec = next(g for g in match.groups() if g is not None)
            target = _resolve_ts(rel, spec, fset)
            if target and target != rel:
                edges.append((rel, target, cleaned.count("\n", 0, match.start()) + 1))
        for match in _TS_DYN_RE.finditer(cleaned):
            hints.append({"file": rel, "line": cleaned.count("\n", 0, match.start()) + 1, "reason": "non-literal dynamic import()"})
    return edges, hints


def rust_mod_for(rel: str) -> str:
    parts = PurePosixPath(rel).parts
    if parts[0] in ("lib.rs", "main.rs"):
        return "_root"
    return parts[0][:-3] if len(parts) == 1 and parts[0].endswith(".rs") else parts[0]


def scan_rust(
    root: Path,
    files: list[str],
    read_text: Callable[[Path], str],
) -> tuple[list[tuple[str, str, int]], list[dict[str, Any]]]:
    by_mod: dict[str, list[str]] = defaultdict(list)
    for rel in files:
        by_mod[rust_mod_for(rel)].append(rel)
    edges: list[tuple[str, str, int]] = []
    for rel in files:
        src_mod = rust_mod_for(rel)
        lines = _strip_rust_cfg_test(read_text(root / rel))
        joined = "\n".join(ln for _, ln in lines)
        line_nums = [num for num, _ in lines]
        seen: set[tuple[str, int]] = set()
        for lineno, line in lines:
            for mod in _RUST_PATH_RE.findall(line):
                if mod in by_mod and mod != src_mod and (mod, lineno) not in seen:
                    seen.add((mod, lineno))
                    edges.append((rel, by_mod[mod][0], lineno))
        for match in _RUST_USE_RE.finditer(joined):
            idx = joined.count("\n", 0, match.start())
            lineno = line_nums[min(idx, len(line_nums) - 1)] if line_nums else 1
            body = match.group(1)
            head = body.split("{", 1)[0].split("::", 1)[0].split(" as ", 1)[0].strip()
            mods = [head] if head else []
            if not head and "{" in body:
                inner = body.split("{", 1)[1].rsplit("}", 1)[0]
                mods = [
                    seg.strip().split("::", 1)[0].split(" as ", 1)[0].strip()
                    for seg in _strip_nested_braces(inner).split(",")
                ]
            for mod in mods:
                if mod in by_mod and mod != src_mod and (mod, lineno) not in seen:
                    seen.add((mod, lineno))
                    edges.append((rel, by_mod[mod][0], lineno))
    return edges, []


def scan_python(
    root: Path,
    files: list[str],
    read_text: Callable[[Path], str],
) -> tuple[list[tuple[str, str, int]], list[dict[str, Any]]]:
    mod_map: dict[str, str] = {}
    for rel in files:
        pure = PurePosixPath(rel)
        dotted = ".".join(pure.with_suffix("").parts)
        mod_map[dotted] = rel
        if pure.name == "__init__.py" and len(pure.parts) > 1:
            mod_map[".".join(pure.parts[:-1])] = rel
    edges: list[tuple[str, str, int]] = []
    hints: list[dict[str, Any]] = []
    for rel in files:
        tree = ast.parse(read_text(root / rel), filename=rel)
        pkg_parts = list(PurePosixPath(rel).parts[:-1])
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    tgt = mod_map.get(alias.name) or mod_map.get(alias.name.split(".", 1)[0])
                    if tgt and tgt != rel:
                        edges.append((rel, tgt, node.lineno))
            elif isinstance(node, ast.ImportFrom):
                base = pkg_parts[: len(pkg_parts) - (node.level - 1)] if node.level > 0 else []
                stem = ".".join([*base, *(node.module.split(".") if node.module else [])])
                candidates = [stem, *(f"{stem}.{a.name}" if stem else a.name for a in node.names)]
                for cand in candidates:
                    tgt = mod_map.get(cand)
                    if tgt and tgt != rel:
                        edges.append((rel, tgt, node.lineno))
            elif isinstance(node, ast.Call):
                func = node.func
                if isinstance(func, ast.Name) and func.id == "__import__":
                    hints.append({"file": rel, "line": node.lineno, "reason": "dynamic __import__() call"})
                elif isinstance(func, ast.Attribute) and func.attr == "import_module":
                    hints.append({"file": rel, "line": node.lineno, "reason": "dynamic importlib.import_module() call"})
    return edges, hints
