#!/usr/bin/env python3
"""Static cross-file dependency scanner for TS/JS, Rust, and Python layers."""

from __future__ import annotations

import argparse
from collections import defaultdict
import fnmatch
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
from typing import Any

if sys.version_info < (3, 10):
    print(json.dumps({"error": "Python 3.10 or later is required"}))
    sys.exit(2)

try:
    _SCRIPT_DIR = str(Path(__file__).resolve().parent)
except (OSError, RuntimeError):
    _SCRIPT_DIR = str(Path(__file__).parent)
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

from scan_parsers import TS_EXTS, rust_mod_for, scan_python, scan_rust, scan_ts

_MAX_BYTES = 4 * 1024 * 1024
_DEFAULT_EXCLUDES = ("*.test.*", "*.spec.*", "*.d.ts", "test_*.py", "*_test.py")
_IGNORE_DIRS = {".git", "node_modules", "dist", "build", "target", "__pycache__", ".venv", "venv"}
_ALLOWED_TOP_LAYER_KEYS = frozenset({"layers", "exclude"})
_ALLOWED_LAYER_KEYS = frozenset(
    {"id", "name", "fr", "fr_id", "source", "files", "modules", "prefixes", "exclude_files", "exclude_prefixes"}
)
_LAYER_LIST_KEYS = ("files", "modules", "prefixes", "exclude_files", "exclude_prefixes")


class ScanError(Exception):
    """Raised when scanner arguments, layer config, or file I/O are invalid."""


class JsonParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        print(json.dumps({"error": f"invalid arguments: {message}"}))
        sys.exit(2)


def _read_text_safe(path: Path) -> str:
    flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(path, flags)
    except OSError as error:
        raise ScanError(f"{path}: cannot open ({error.strerror or error})")
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise ScanError(f"{path}: must be a regular file")
        if st.st_size > _MAX_BYTES:
            raise ScanError(f"{path}: file size ({st.st_size} bytes) exceeds {_MAX_BYTES} limit")
        with os.fdopen(fd, "r", encoding="utf-8") as handle:
            fd = -1
            return handle.read()
    except UnicodeDecodeError as error:
        raise ScanError(f"{path}: invalid UTF-8 ({error})")
    finally:
        if fd >= 0:
            os.close(fd)


def _write_json_safe(path: Path, payload: dict[str, Any]) -> None:
    flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(path, flags, 0o644)
    except OSError as error:
        raise ScanError(f"{path}: cannot write ({error.strerror or error})")
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise ScanError(f"{path}: output path must be a regular file")
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            fd = -1
            json.dump(payload, handle, indent=2)
            handle.write("\n")
    finally:
        if fd >= 0:
            os.close(fd)


def _tarjan_sccs(nodes: list[str], adj: dict[str, set[str]]) -> list[list[str]]:
    idx = 0
    stack: list[str] = []
    on_stack: set[str] = set()
    indices: dict[str, int] = {}
    lowlink: dict[str, int] = {}
    sccs: list[list[str]] = []

    def visit(node: str) -> None:
        nonlocal idx
        indices[node] = lowlink[node] = idx
        idx += 1
        stack.append(node)
        on_stack.add(node)
        for nbr in sorted(adj.get(node, ())):
            if nbr not in indices:
                visit(nbr)
                lowlink[node] = min(lowlink[node], lowlink[nbr])
            elif nbr in on_stack:
                lowlink[node] = min(lowlink[node], indices[nbr])
        if lowlink[node] == indices[node]:
            comp: list[str] = []
            while True:
                item = stack.pop()
                on_stack.remove(item)
                comp.append(item)
                if item == node:
                    break
            if len(comp) > 1:
                sccs.append(sorted(comp))

    for node in nodes:
        if node not in indices:
            visit(node)
    return sorted(sccs)


def _collect_files(root: Path, exts: tuple[str, ...], extra_excludes: list[str]) -> list[str]:
    files: list[str] = []
    globs = [*_DEFAULT_EXCLUDES, *extra_excludes]
    for cur, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in _IGNORE_DIRS and not (Path(cur) / d).is_symlink())
        for name in sorted(names):
            full = Path(cur) / name
            if full.is_symlink() or not full.is_file():
                continue
            rel = full.relative_to(root).as_posix()
            if not rel.endswith(exts):
                continue
            if any(fnmatch.fnmatch(name, g) or fnmatch.fnmatch(rel, g) for g in globs):
                continue
            files.append(rel)
    return files


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ScanError(f"duplicate JSON object member: {key!r}")
        result[key] = value
    return result


def _is_valid_source(val: Any) -> bool:
    if isinstance(val, str):
        return bool(val.strip())
    return isinstance(val, list) and bool(val) and all(isinstance(x, str) and bool(x.strip()) for x in val)


def _load_layers(path: Path) -> tuple[list[dict[str, Any]], list[str]]:
    raw = json.loads(_read_text_safe(path), object_pairs_hook=_reject_duplicate_keys)
    if not isinstance(raw, dict) or not isinstance(raw.get("layers"), list):
        raise ScanError(f"{path}: expected JSON object with 'layers' array")
    bad_top = set(raw) - _ALLOWED_TOP_LAYER_KEYS
    if bad_top:
        raise ScanError(f"{path}: unknown top-level keys {sorted(bad_top)}; allowed: {sorted(_ALLOWED_TOP_LAYER_KEYS)}")
    seen_ids: set[str] = set()
    for idx, layer in enumerate(raw["layers"]):
        if not isinstance(layer, dict) or not isinstance(layer.get("id"), str) or not layer["id"].strip():
            raise ScanError(f"{path}: layers[{idx}] must be an object with nonempty string 'id'")
        lid = layer["id"]
        if lid in seen_ids:
            raise ScanError(f"{path}: duplicate layer id {lid!r}")
        seen_ids.add(lid)
        bad_keys = set(layer) - _ALLOWED_LAYER_KEYS
        if bad_keys:
            raise ScanError(f"{path}: layers[{idx}] unknown keys {sorted(bad_keys)}; allowed: {sorted(_ALLOWED_LAYER_KEYS)}")
        for key in _LAYER_LIST_KEYS:
            val = layer.get(key)
            if val is not None and (not isinstance(val, list) or not all(isinstance(x, str) for x in val)):
                raise ScanError(f"{path}: layers[{idx}].{key} must be a list of strings")
        for key in ("name", "fr", "fr_id"):
            if key in layer and (not isinstance(layer[key], str) or not layer[key].strip()):
                raise ScanError(f"{path}: layers[{idx}].{key} must be a nonempty string")
        if "source" in layer and not _is_valid_source(layer["source"]):
            raise ScanError(f"{path}: layers[{idx}].source must be a nonempty string or list of nonempty strings")
    excludes = raw.get("exclude", [])
    if not isinstance(excludes, list) or not all(isinstance(x, str) for x in excludes):
        raise ScanError(f"{path}: 'exclude' must be a list of strings")
    return raw["layers"], excludes


def _assign_layer(rel: str, lang: str, layers: list[dict[str, Any]] | None) -> str | None:
    if layers is None:
        if lang == "rust":
            return rust_mod_for(rel)
        parts = PurePosixPath(rel).parts
        return parts[0] if len(parts) > 1 else "_root"
    for layer in layers:
        if rel in layer.get("files", []):
            return str(layer["id"])
    mod = rust_mod_for(rel) if lang == "rust" else ""
    for layer in layers:
        if any(fnmatch.fnmatch(rel, pat) for pat in layer.get("exclude_files", [])):
            continue
        if any(rel.startswith(p) for p in layer.get("exclude_prefixes", [])):
            continue
        if mod and mod in layer.get("modules", []):
            return str(layer["id"])
        if any(rel.startswith(p) for p in layer.get("prefixes", [])):
            return str(layer["id"])
    return None


def _build_matrix_skeleton(
    root: Path,
    layer_defs: list[dict[str, Any]] | None,
    layer_order: list[str],
    layer_anchors: dict[str, str],
    edge_map: dict[tuple[str, str], list[str]],
) -> dict[str, Any]:
    by_id = {str(item["id"]): item for item in (layer_defs or [])}
    frs, dps, cells = [], [], []
    for idx, lid in enumerate(layer_order, 1):
        meta = by_id.get(lid, {})
        fr_id = str(meta.get("fr_id") or f"FR{idx}")
        dp_id = str(meta.get("id") or f"DP{idx}") if layer_defs else f"DP{idx}"
        anchor = meta.get("source") or layer_anchors.get(lid, f"{root.name}:1")
        frs.append({"id": fr_id, "name": str(meta.get("fr") or f"Provide capability for {lid}"), "source": anchor})
        dps.append({"id": dp_id, "name": str(meta.get("name") or lid), "source": anchor})
    lid_to_fr = {lid: frs[i]["id"] for i, lid in enumerate(layer_order)}
    lid_to_dp = {lid: dps[i]["id"] for i, lid in enumerate(layer_order)}
    for lid in layer_order:
        ev = layer_anchors.get(lid) or f"{root.name}:1"
        cells.append({"fr": lid_to_fr[lid], "dp": lid_to_dp[lid], "status": "verified", "evidence": ev})
    for (src_l, tgt_l), refs in sorted(edge_map.items()):
        cells.append({"fr": lid_to_fr[src_l], "dp": lid_to_dp[tgt_l], "status": "verified", "evidence": "; ".join(refs[:5])})
    return {"version": 1, "project": root.name, "frs": frs, "dps": dps, "cells": cells}


def main(argv: list[str] | None = None) -> int:
    parser = JsonParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Source directory to scan.")
    parser.add_argument("--lang", choices=("auto", "ts", "rust", "python"), default="auto")
    parser.add_argument("--layers", type=Path, default=None)
    parser.add_argument("--emit-matrix", type=Path, default=None)
    parser.add_argument("--exclude", action="append", default=[])
    args = parser.parse_args(argv)
    try:
        root = args.root.resolve()
        if not root.is_dir():
            raise ScanError(f"{args.root}: must be an existing directory")
        layer_defs, layer_excludes = _load_layers(args.layers) if args.layers else (None, [])
        all_excludes = [*layer_excludes, *args.exclude]
        lang = args.lang
        if lang == "auto":
            if _collect_files(root, (".rs",), all_excludes):
                lang = "rust"
            elif _collect_files(root, (".py",), all_excludes):
                lang = "python"
            else:
                lang = "ts"
        exts = {"ts": TS_EXTS, "rust": (".rs",), "python": (".py",)}[lang]
        files = _collect_files(root, exts, all_excludes)
        raw_edges, hints = {"ts": scan_ts, "rust": scan_rust, "python": scan_python}[lang](root, files, _read_text_safe)
        file_adj: dict[str, set[str]] = defaultdict(set)
        for src, dst, _ in raw_edges:
            file_adj[src].add(dst)
        file_sccs = _tarjan_sccs(files, file_adj)

        file_layer: dict[str, str] = {}
        layer_anchors: dict[str, str] = {}
        for rel in files:
            lid = _assign_layer(rel, lang, layer_defs)
            if lid is not None:
                file_layer[rel] = lid
                layer_anchors.setdefault(lid, f"{rel}:1")
        layer_order = [str(item["id"]) for item in layer_defs] if layer_defs else sorted(set(file_layer.values()))
        rank = {lid: idx for idx, lid in enumerate(layer_order)}

        layer_adj: dict[str, set[str]] = defaultdict(set)
        edge_refs: dict[tuple[str, str], list[str]] = defaultdict(list)
        for src, dst, lineno in raw_edges:
            l1, l2 = file_layer.get(src), file_layer.get(dst)
            if l1 and l2 and l1 != l2:
                layer_adj[l1].add(l2)
                ref = f"{src}:{lineno}"
                if ref not in edge_refs[(l1, l2)]:
                    edge_refs[(l1, l2)].append(ref)
        layer_sccs = _tarjan_sccs(layer_order, layer_adj)
        layer_edges = [
            {
                "source_layer": src_l,
                "target_layer": tgt_l,
                "above_diagonal": rank[src_l] < rank[tgt_l],
                "count": len(refs),
                "evidence": refs[:10],
            }
            for (src_l, tgt_l), refs in sorted(edge_refs.items(), key=lambda item: (rank[item[0][0]], rank[item[0][1]]))
        ]
        result = {
            "version": 1,
            "root": str(root),
            "lang": lang,
            "files_scanned": len(files),
            "layers": layer_order,
            "file_sccs": file_sccs,
            "layer_sccs": layer_sccs,
            "layer_edges": layer_edges,
            "uncertain_hints": hints,
        }
        if args.emit_matrix is not None:
            _write_json_safe(args.emit_matrix, _build_matrix_skeleton(root, layer_defs, layer_order, layer_anchors, edge_refs))
    except ScanError as error:
        print(json.dumps({"error": str(error)}))
        return 2
    except Exception as error:
        print(json.dumps({"error": f"{type(error).__name__}: {error}"}))
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
