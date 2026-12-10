#!/usr/bin/env python3
"""Static Blender Python (bpy) portability and safety linter.

Checks AST patterns that break across Blender 3.x/4.x/5.x, localized UIs, or headless runs.
Exit 0: PASS, 1: FAIL, 2: invalid invocation or syntax error.
"""

from __future__ import annotations

import argparse
import ast
import json
import os
from pathlib import Path
import re
import sys

LOCALIZED_NODE_NAMES = {
    "Principled BSDF",
    "Material Output",
    "Image Texture",
    "Mix Shader",
    "Mix RGB",
    "Background",
    "World Output",
    "Bump",
    "Normal Map",
}

RENAMED_BSDF_SOCKETS = {
    "Subsurface": "Subsurface Weight",
    "Specular": "Specular IOR Level",
    "Emission": "Emission Color",
    "Coat": "Coat Weight",
    "Sheen": "Sheen Weight",
    "Transmission": "Transmission Weight",
}

EEVEE_ENUMS = {"BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"}
DEPRECATED_GLTF_53_KWARGS = {
    "export_image_add_webp": "export_image_add_compressed_images / export_compressed_images_type",
    "export_image_webp_fallback": "export_compressed_images_fallback",
    "at_collection_center": "collection_center_mode",
}
SCENE_COMPOSITOR_ATTRS = {"node_tree", "use_nodes"}
SCENE_OWNERS = {"scene", "sc"}
ARMATURE_LAYER_OWNERS = {"arm", "armature", "bone", "pose_bone", "edit_bone"}
SOCKET_ID_RE = re.compile(r"^Socket_\d+$")
BIND_FUNCS = {
    "bind",
    "serve",
    "listen",
    "start_server",
    "create_server",
    "TCPServer",
    "ThreadingTCPServer",
    "HTTPServer",
    "run",
}


def str_const(node: ast.AST) -> str | None:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def attr_chain(node: ast.AST) -> list[str]:
    parts: list[str] = []
    cur = node
    while isinstance(cur, ast.Attribute):
        parts.append(cur.attr)
        cur = cur.value
    if isinstance(cur, ast.Name):
        parts.append(cur.id)
    parts.reverse()
    return parts


def handler_catches(node: ast.Try, names: set[str]) -> bool:
    for handler in node.handlers:
        if handler.type is None:
            continue
        if isinstance(handler.type, ast.Name) and handler.type.id in names:
            return True
        if isinstance(handler.type, ast.Tuple):
            for elt in handler.type.elts:
                if isinstance(elt, ast.Name) and elt.id in names:
                    return True
    return False


def restores_object_mode(stmts: list[ast.stmt]) -> bool:
    for stmt in stmts:
        for sub in ast.walk(stmt):
            if isinstance(sub, ast.Call) and attr_chain(sub.func)[-2:] == ["object", "mode_set"]:
                for kw in sub.keywords:
                    if kw.arg == "mode" and str_const(kw.value) == "OBJECT":
                        return True
    return False


def is_hasattr_guard(test: ast.expr, attr_names: set[str]) -> bool:
    for sub in ast.walk(test):
        if isinstance(sub, ast.Call):
            chain = attr_chain(sub.func)
            if chain == ["hasattr"] and len(sub.args) >= 2 and str_const(sub.args[1]) in attr_names:
                return True
    return False


def is_hasattr_fcurves_guard(test: ast.expr) -> bool:
    return is_hasattr_guard(test, {"fcurves"})


def contains_wildcard_literal(node: ast.AST) -> bool:
    if str_const(node) == "0.0.0.0":
        return True
    if isinstance(node, (ast.Tuple, ast.List, ast.Set)):
        return any(contains_wildcard_literal(elt) for elt in node.elts)
    if isinstance(node, ast.Dict):
        return any(v is not None and contains_wildcard_literal(v) for v in node.values)
    return False


def is_channelbag_call(node: ast.AST) -> bool:
    if not isinstance(node, ast.Call):
        return False
    chain = attr_chain(node.func)
    return any("channelbag" in part.lower() for part in chain)


class BpyLinter(ast.NodeVisitor):
    def __init__(self) -> None:
        self.findings: list[dict] = []
        self.eevee_guard_depth = 0
        self.fcurves_guard_depth = 0
        self.compositor_guard_depth = 0
        self.socket_guard_depth = 0
        self.gltf_guard_depth = 0
        self.mode_restore_depth = 0
        self.channelbag_vars: set[str] = set()

    def add(self, rule: str, node: ast.AST, message: str) -> None:
        self.findings.append({
            "rule": rule,
            "severity": "FAIL",
            "line": getattr(node, "lineno", 1),
            "message": message,
        })

    def visit_Try(self, node: ast.Try) -> None:
        small_try = len(node.body) <= 5 and not any(
            isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) for s in node.body
        )
        guards_eevee = handler_catches(node, {"TypeError", "ValueError"}) or (
            small_try and handler_catches(node, {"Exception"})
        )
        guards_fcurves = handler_catches(node, {"AttributeError", "ImportError"}) or (
            small_try and handler_catches(node, {"Exception"})
        )
        guards_compat = handler_catches(node, {"AttributeError", "KeyError", "TypeError", "ValueError"}) or (
            small_try and handler_catches(node, {"Exception"})
        )
        restores_mode = restores_object_mode(node.finalbody)
        if guards_eevee:
            self.eevee_guard_depth += 1
        if guards_fcurves:
            self.fcurves_guard_depth += 1
        if guards_compat:
            self.compositor_guard_depth += 1
            self.socket_guard_depth += 1
            self.gltf_guard_depth += 1
        if restores_mode:
            self.mode_restore_depth += 1
        for stmt in node.body:
            self.visit(stmt)
        if restores_mode:
            self.mode_restore_depth -= 1
        for handler in node.handlers:
            self.visit(handler)
        if guards_eevee:
            self.eevee_guard_depth -= 1
        if guards_fcurves:
            self.fcurves_guard_depth -= 1
        if guards_compat:
            self.compositor_guard_depth -= 1
            self.socket_guard_depth -= 1
            self.gltf_guard_depth -= 1
        for stmt in node.orelse:
            self.visit(stmt)
        for stmt in node.finalbody:
            self.visit(stmt)

    def visit_If(self, node: ast.If) -> None:
        self.visit(node.test)
        guarded_fc = is_hasattr_guard(node.test, {"fcurves"})
        guarded_comp = is_hasattr_guard(node.test, {"compositing_node_group", "node_tree", "use_nodes"})
        guarded_sock = is_hasattr_guard(node.test, {"properties"})
        if guarded_fc:
            self.fcurves_guard_depth += 1
        if guarded_comp:
            self.compositor_guard_depth += 1
        if guarded_sock:
            self.socket_guard_depth += 1
        for stmt in node.body:
            self.visit(stmt)
        if guarded_fc:
            self.fcurves_guard_depth -= 1
        if guarded_comp:
            self.compositor_guard_depth -= 1
        if guarded_sock:
            self.socket_guard_depth -= 1
        for stmt in node.orelse:
            self.visit(stmt)

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            if alias.name == "bgl" or alias.name.startswith("bgl."):
                self.add("removed-bgl", node, "bgl module was removed in Blender 4.0+/5.x; use the gpu module")
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        if node.module == "bgl" or (node.module and node.module.startswith("bgl.")):
            self.add("removed-bgl", node, "bgl module was removed in Blender 4.0+/5.x; use the gpu module")
        self.generic_visit(node)

    def visit_Subscript(self, node: ast.Subscript) -> None:
        key = str_const(node.slice)
        chain = attr_chain(node.value)
        if key in LOCALIZED_NODE_NAMES and chain and chain[-1] == "nodes":
            self.add(
                "localized-node-name",
                node,
                f"node lookup nodes[{key!r}] breaks on localized Blender; match by node.type instead",
            )
        if key in RENAMED_BSDF_SOCKETS and chain and chain[-1] == "inputs":
            modern = RENAMED_BSDF_SOCKETS[key]
            self.add(
                "renamed-bsdf-socket",
                node,
                f"direct inputs[{key!r}] fails in Blender 4.0+; use inputs.get({modern!r}) or inputs.get({key!r})",
            )
        if key and SOCKET_ID_RE.match(key) and self.socket_guard_depth == 0:
            self.add(
                "deprecated-geometry-socket-id",
                node,
                f"direct modifier socket subscript [{key!r}] changed in Blender 5.2+; probe hasattr(..., 'properties') or use mod.properties.inputs",
            )
        self.generic_visit(node)

    def visit_Assign(self, node: ast.Assign) -> None:
        if is_channelbag_call(node.value):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    self.channelbag_vars.add(target.id)
        val = str_const(node.value)
        if val in EEVEE_ENUMS and self.eevee_guard_depth == 0:
            for target in node.targets:
                chain = attr_chain(target)
                if chain and chain[-1] == "engine":
                    self.add(
                        "hardcoded-eevee-enum",
                        node,
                        f"unguarded engine = {val!r} breaks between Blender 4.x and 5.x; probe RNA or wrap in try/except",
                    )
        if val == "FAST":
            for target in node.targets:
                chain = attr_chain(target)
                if chain and chain[-1] == "solver":
                    self.add(
                        "deprecated-boolean-fast",
                        node,
                        "Boolean solver 'FAST' was renamed to 'FLOAT' in Blender 5.0+",
                    )
        self.generic_visit(node)

    def visit_Attribute(self, node: ast.Attribute) -> None:
        chain = attr_chain(node.value)
        if node.attr == "fcurves" and self.fcurves_guard_depth == 0:
            is_channelbag = (
                is_channelbag_call(node.value)
                or any("channelbag" in part.lower() for part in chain)
                or (isinstance(node.value, ast.Name) and node.value.id in self.channelbag_vars)
            )
            if not is_channelbag:
                self.add(
                    "deprecated-action-fcurves",
                    node,
                    "direct .fcurves access fails in Blender 5.0+ slotted actions; use action_get_channelbag_for_slot with fallback",
                )
        if node.attr in SCENE_COMPOSITOR_ATTRS and self.compositor_guard_depth == 0:
            if chain and chain[-1].lower() in SCENE_OWNERS:
                self.add(
                    "deprecated-scene-compositor",
                    node,
                    f"scene.{node.attr} was removed in Blender 5.0+; probe hasattr(scene, 'compositing_node_group')",
                )
        if node.attr in {"use_auto_smooth", "calc_normals_split"}:
            self.add(
                "removed-auto-smooth",
                node,
                f".{node.attr} was removed in Blender 4.1+/5.x; use shade_smooth_by_angle or corner_normals",
            )
        if node.attr == "sculpt_tool":
            self.add(
                "deprecated-sculpt-headless",
                node,
                ".sculpt_tool was replaced by .sculpt_brush_type in Blender 5.0+",
            )
        if node.attr == "layers" and chain:
            lowered = {part.lower() for part in chain}
            if lowered & ARMATURE_LAYER_OWNERS and not (lowered & {"loops", "verts", "edges", "faces", "bm", "bmesh"}):
                self.add(
                    "removed-armature-layers",
                    node,
                    "armature/bone .layers was replaced by bone collections (arm.collections) in Blender 4.0+/5.x",
                )
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        chain = attr_chain(node.func)
        if chain[-2:] == ["nodes", "get"] and node.args:
            key = str_const(node.args[0])
            if key in LOCALIZED_NODE_NAMES:
                self.add(
                    "localized-node-name",
                    node,
                    f"node lookup nodes.get({key!r}) breaks on localized Blender; match by node.type instead",
                )
        if chain[-2:] == ["object", "mode_set"]:
            mode_arg = str_const(node.args[0]) if node.args else None
            for kw in node.keywords:
                if kw.arg == "mode":
                    mode_arg = str_const(kw.value)
            if mode_arg == "SCULPT":
                self.add(
                    "deprecated-sculpt-headless",
                    node,
                    "Sculpt Mode operators crash in headless Blender (-b); avoid mode_set(mode='SCULPT') in headless scripts",
                )
            elif self.mode_restore_depth == 0 and mode_arg != "OBJECT":
                self.add(
                    "unguarded-mode-set",
                    node,
                    "bpy.ops.object.mode_set without try/finally restoring OBJECT mode can leave the scene stuck",
                )
        if chain[-2:] == ["export_scene", "gltf"] and self.gltf_guard_depth == 0:
            for kw in node.keywords:
                if kw.arg in DEPRECATED_GLTF_53_KWARGS:
                    replacement = DEPRECATED_GLTF_53_KWARGS[kw.arg]
                    self.add(
                        "deprecated-gltf-53",
                        node,
                        f"glTF export kwarg {kw.arg!r} changed in Blender 5.3; probe RNA or use {replacement}",
                    )
        is_bind_call = bool(chain and chain[-1] in BIND_FUNCS)
        host_kw_wildcard = any(
            kw.arg in {"host", "address", "bind_address"} and contains_wildcard_literal(kw.value)
            for kw in node.keywords
        )
        if host_kw_wildcard or (
            is_bind_call and any(contains_wildcard_literal(arg) for arg in list(node.args) + [kw.value for kw in node.keywords])
        ):
            self.add(
                "wildcard-bind",
                node,
                "binding an unauthenticated Blender socket to 0.0.0.0 exposes arbitrary Python execution on the network",
            )
        self.generic_visit(node)


def lint_source(source: str) -> dict:
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return {"status": "ERROR", "error": f"Python syntax error at line {exc.lineno}: {exc.msg}", "findings": []}
    linter = BpyLinter()
    linter.visit(tree)
    status = "FAIL" if linter.findings else "PASS"
    return {"status": status, "findings": linter.findings}


EXIT_CODES = {"PASS": 0, "FAIL": 1, "ERROR": 2}


def lint_file(target: Path) -> dict:
    try:
        report = lint_source(target.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as exc:
        report = {"status": "ERROR", "error": str(exc), "findings": []}
    report["file"] = str(target)
    return report


def _raise_walk_error(exc: OSError) -> None:
    raise exc


def _collect_python_files(root: Path) -> list[Path]:
    found: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root, onerror=_raise_walk_error):
        dirnames[:] = sorted(name for name in dirnames if name != "__pycache__")
        base = Path(dirpath)
        for name in sorted(filenames):
            if name.endswith(".py"):
                found.append(base / name)
    return sorted(found)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", type=Path, help="Blender Python (.py) script, or a directory linted recursively")
    args = parser.parse_args(argv)
    try:
        target = args.script.resolve(strict=True)
        if target.is_file():
            report = lint_file(target)
            print(json.dumps(report, indent=2))
            return EXIT_CODES[report["status"]]
        files = _collect_python_files(target)
    except OSError as exc:
        print(json.dumps({"status": "ERROR", "error": str(exc)}, indent=2))
        return 2
    if not files:
        print(json.dumps({"status": "ERROR", "error": f"no .py files under {target}"}, indent=2))
        return 2
    reports = [lint_file(path) for path in files]
    status = max((r["status"] for r in reports), key=EXIT_CODES.__getitem__)
    print(json.dumps({"status": status, "directory": str(target), "files": reports}, indent=2))
    return EXIT_CODES[status]


if __name__ == "__main__":
    raise SystemExit(main())
