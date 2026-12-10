#!/usr/bin/env python3
"""Blender topology audit and export-readiness deliverable gate CLI.

Pure-Python profile constants and gate rules live in mesh_checks.py.
Exit 0: PASS, 1: FAIL, 2: invalid invocation or UNAVAILABLE.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import mesh_checks as mc
from mesh_checks import GATE, MAX_PARTS, PROFILES, ROBLOX_MAX_TRIS, evaluate_gate_record, verdict

try:
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
except ImportError:
    bpy = None
    Vector = None
    BVHTree = None

IMPORTERS = {
    "glb": "import_scene.gltf",
    "gltf": "import_scene.gltf",
    "fbx": "import_scene.fbx",
    "obj": "wm.obj_import",
    "stl": "wm.stl_import",
    "ply": "wm.ply_import",
    "usd": "wm.usd_import",
    "usda": "wm.usd_import",
    "usdc": "wm.usd_import",
    "usdz": "wm.usd_import",
}


def audit_object(obj, high=None, evaluated: bool = False, symmetry_axis: int = 0, max_listed: int = 25) -> dict:
    """Audit topology and geometry metrics for a single Blender mesh object."""
    bm = mc.bm_from(obj, evaluated)
    faces = bm.faces
    tris = sum(1 for f in faces if len(f.verts) == 3)
    quads = sum(1 for f in faces if len(f.verts) == 4)
    ngons = [f.index for f in faces if len(f.verts) > 4]
    val: dict[int, int] = {}
    poles3, poles5 = [], []
    for vert in bm.verts:
        if vert.is_boundary or not vert.link_faces:
            continue
        k = len(vert.link_edges)
        val[k] = val.get(k, 0) + 1
        if k == 3:
            poles3.append(vert)
        elif k >= 5:
            poles5.append(vert)
    lengths = [e.calc_length() for e in bm.edges]
    mean_len = sum(lengths) / len(lengths) if lengths else 0.0
    cv = (math.sqrt(sum((l - mean_len) ** 2 for l in lengths) / len(lengths)) / mean_len) if mean_len else 0.0
    report = {
        "object": obj.name,
        "verts": len(bm.verts),
        "edges": len(bm.edges),
        "faces": len(faces),
        "tris_equivalent": sum(len(f.verts) - 2 for f in faces),
        "tris": tris,
        "quads": quads,
        "ngons": len(ngons),
        "quads_pct": round(100.0 * quads / len(faces), 2) if faces else 0.0,
        "valence_hist_interior": dict(sorted(val.items())),
        "poles_e3": len(poles3),
        "poles_e5plus": len(poles5),
        "valence_6plus": sum(c for k, c in val.items() if k >= 6),
        "non_manifold_edges": sum(1 for e in bm.edges if not e.is_manifold and not e.is_boundary),
        "boundary_loops": mc.boundary_loops(bm),
        "loose_verts": sum(1 for v in bm.verts if not v.link_edges),
        "loose_edges": sum(1 for e in bm.edges if not e.link_faces),
        "zero_area_faces": sum(1 for f in faces if f.calc_area() < 1e-12),
        "duplicate_verts": mc.count_duplicate_verts(bm, mean_len),
        "flipped_faces": mc.flipped_faces(bm),
        "self_intersections": mc.self_intersections(bm),
        "edge_len_mean": round(mean_len, 6),
        "edge_len_cv": round(cv, 3),
        "symmetry_pct": round(mc.symmetry_pct(bm, symmetry_axis), 2),
        "dimensions": [round(d, 4) for d in obj.dimensions],
        "ngon_faces_sample": ngons[:max_listed],
        "pole_e5_sample": [[round(c, 4) for c in v.co] for v in poles5[:max_listed]],
        "pole_e3_sample": [[round(c, 4) for c in v.co] for v in poles3[:max_listed]],
    }
    if high is not None:
        report.update(mc.fidelity(bm, high))
    bm.free()
    return report


def deliverable(
    objs,
    profile: str = "game",
    eps: float | None = None,
    tol: float | None = None,
    gap: float | None = None,
    evaluated: bool = True,
    ground: float | None = None,
) -> dict:
    """Gate one asset's mesh objects for export/handoff readiness."""
    if profile not in PROFILES:
        raise ValueError(f"profile must be one of {PROFILES}")
    resolved = [bpy.data.objects[o] if isinstance(o, str) else o for o in objs]
    meshes = [o for o in resolved if o.type == "MESH"]
    if not meshes:
        raise ValueError("no mesh objects to gate")
    bpy.context.view_layer.update()
    box = {o.name: [o.matrix_world @ Vector(c) for c in o.bound_box] for o in meshes}
    every = [c for corners in box.values() for c in corners]
    diag = (
        Vector([max(c[k] for c in every) for k in range(3)])
        - Vector([min(c[k] for c in every) for k in range(3)])
    ).length or 1.0
    eps = eps or diag * 1e-4
    tol = tol or diag * 2e-3
    gap = gap or diag * 1e-2
    weld = diag * 1e-6

    findings: list[tuple[str, list[str], str]] = []
    per_object: dict[str, dict] = {}
    extra_warnings: list[str] = []
    parts, owner = [], []

    for obj in meshes:
        name = obj.name
        per_object[name] = {"tris": 0, "parts": 0, "errors": [], "warnings": []}
        bm, faces, double, b2b, zero = mc.welded_bmesh(obj, evaluated, weld)
        if not faces:
            findings.append(("no_faces", [name], f"{name}: no faces{' after modifiers' if evaluated else ''}; nothing would export"))
            bm.free()
            continue
        det = obj.matrix_world.determinant()
        scale = obj.matrix_world.to_scale()
        src = mc.scale_owner(obj)
        where = "" if src is obj else f" from its parent {src.name}; apply it on {src.name} and its children"
        if det < 0:
            findings.append(("negative_scale", [name], f"{name}: negative scale (mirrored){where or '; apply it'}, then recalculate normals"))
        elif any(abs(s - 1.0) > 1e-3 for s in scale):
            findings.append(("unapplied_scale", [name], f"{name}: unapplied scale {[round(s, 3) for s in scale]}{where}"))
        isl = mc.extract_islands(bm, 1.0 if det >= 0 else -1.0)
        tris = sum(len(f.verts) - 2 for f in bm.faces)
        per_object[name].update(tris=tris, parts=len(isl))
        if double:
            findings.append(("double_faces", [name], f"{name}: {mc.plural(double, 'duplicate face')}"))
        if b2b:
            findings.append(("double_faces", [name], f"{name}: {mc.plural(b2b, 'back-to-back face')} on the same vertices"))
        mixed, inward = mc.check_winding(bm, eps)
        if inward:
            share = sum(f.calc_area() for f in inward) / max(sum(f.calc_area() for f in bm.faces), 1e-12)
            per_object[name]["inward_faces_at"] = [[round(c, 4) for c in f.calc_center_median()] for f in inward[:10]]
            msg = f"{name}: {mc.plural(len(inward), 'face')} pointing into the part ({share:.2%} of its surface)"
            if share >= 1e-3:
                findings.append(("winding", [name], f"{msg}, at edges of opposite winding"))
            else:
                findings.append(("winding_sliver", [name], f"{msg}: engines cull them, leaving sliver holes"))
        elif mixed:
            findings.append(("fold", [name], f"{name}: {mc.plural(mixed, 'edge')} of opposite winding where faces fold over at a seam; check with back-face culling"))
        if not inward:
            inv = sum(1 for p in isl if p["closed"] and p["volume"] < -(diag**3) * 1e-9)
            if inv:
                findings.append(("inside_out", [name], f"{name}: {mc.plural(inv, 'closed part')} with normals pointing inward"))
        holes = mc.boundary_loops(bm)
        if holes:
            findings.append(("open_boundary", [name], f"{name}: {mc.plural(len(holes), 'open border')} ({mc.plural(sum(holes), 'edge')})"))
        nm = sum(1 for e in bm.edges if len(e.link_faces) > 2)
        if nm:
            findings.append(("non_manifold", [name], f"{name}: {mc.plural(nm, 'edge')} shared by 3 or more faces"))
        loose = sum(1 for v in bm.verts if not v.link_edges) + sum(1 for e in bm.edges if not e.link_faces)
        if loose:
            findings.append(("loose", [name], f"{name}: {loose} loose vertices or edges"))
        if zero:
            findings.append(("zero_area", [name], f"{name}: {mc.plural(zero, 'zero-area face')}"))
        ngons = sum(1 for f in bm.faces if len(f.verts) > 4)
        if ngons:
            findings.append(("ngons", [name], f"{name}: {mc.plural(ngons, 'n-gon')}"))
        if profile == "roblox" and tris > ROBLOX_MAX_TRIS:
            findings.append(("tri_budget", [name], f"{name}: {tris} triangles, over the {ROBLOX_MAX_TRIS} per-mesh limit"))
        mats = (
            [s.material for s in obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).material_slots]
            if evaluated
            else [s.material for s in obj.material_slots]
        )
        if not bm.loops.layers.uv:
            if any(m and mc.samples_image(m.node_tree) for m in mats):
                findings.append(("no_uv", [name], f"{name}: no UV map, and a material samples an image texture"))
            else:
                findings.append(("no_uv_flat", [name], f"{name}: no UV map (textures and lightmaps need one)"))
        else:
            findings.extend(mc.uv_quality_issues(name, bm))
        if not mats or None in mats:
            findings.append(("material_slots", [name], f"{name}: no material or an empty material slot"))
        findings.extend(mc.material_texture_issues(obj, mats))
        findings.extend(mc.skin_weight_issues(obj))
        lo = Vector([min(c[k] for c in box[name]) for k in range(3)])
        hi = Vector([max(c[k] for c in box[name]) for k in range(3)])
        pad = (hi - lo).length * 0.05
        org = obj.matrix_world.translation
        if len(meshes) == 1 and any(org[k] < lo[k] - pad or org[k] > hi[k] + pad for k in range(3)):
            findings.append(("origin", [name], f"{name}: origin outside the mesh bounds"))
        bm.free()
        parts += isl
        owner += [name] * len(isl)

    coords, polys, face_part = [], [], []
    for i, part in enumerate(parts):
        polys += [[k + len(coords) for k in poly] for poly in part["polys"]]
        coords += part["coords"]
        face_part += [i] * part["faces"]
    if polys:
        tree = BVHTree.FromPolygons(coords, polys)
        hits: dict[tuple[str, str, bool], int] = {}
        for i, part in enumerate(parts):
            for c, nrm in zip(part["centers"], part["normals"]):
                for loc, hn, idx, _ in tree.find_nearest_range(c, eps):
                    j = face_part[idx]
                    d = nrm.dot(hn)
                    off = c - loc
                    if j != i and abs(d) > 0.999 and (off - off.dot(hn) * hn).length < eps * 0.01:
                        key = (min(owner[i], owner[j]), max(owner[i], owner[j]), d > 0)
                        hits[key] = hits.get(key, 0) + 1
        for (a, b, same), k in sorted(hits.items()):
            where = f"{a}, between its own parts" if a == b else f"{a} <-> {b}"
            if same:
                findings.append(("z_fighting", sorted({a, b}), f"{where}: {mc.plural(k, 'coplanar overlapping face')} (z-fighting)"))
            else:
                findings.append(("back_to_back", sorted({a, b}), f"{where}: {mc.plural(k, 'back-to-back touching face')}"))

    standing = (
        []
        if ground is None
        else [i for i, p in enumerate(parts) if p["lo"][2] <= ground + tol and p["hi"][2] >= ground - tol]
    )
    if ground is not None and parts and not standing:
        extra_warnings.append(f"no part reaches the ground at z = {ground}")
    if len(parts) > MAX_PARTS:
        extra_warnings.append(f"{len(parts)} parts: floating and enclosed checks skipped")
    elif len(parts) > 1:
        root = list(range(len(parts)))

        def find(i: int) -> int:
            while root[i] != i:
                root[i] = root[root[i]]
                i = root[i]
            return i

        enclosed = set()
        order = sorted(range(len(parts)), key=lambda i: parts[i]["lo"][0])
        for idx_i, i in enumerate(order):
            a = parts[i]
            for j in order[idx_i + 1 :]:
                b = parts[j]
                if b["lo"][0] > a["hi"][0] + tol:
                    break
                if any(b["lo"][k] > a["hi"][k] + tol or a["lo"][k] > b["hi"][k] + tol for k in (1, 2)):
                    continue
                if find(i) == find(j):
                    continue
                if mc.parts_attached(a, b, tol):
                    root[find(i)] = find(j)
                elif mc.part_inside(a, b) or mc.part_inside(b, a):
                    enclosed.add(i if mc.part_inside(a, b) else j)
                    root[find(i)] = find(j)
        for i in standing[1:]:
            root[find(i)] = find(standing[0])
        groups: dict[int, list[int]] = {}
        for i in range(len(parts)):
            groups.setdefault(find(i), []).append(i)
        main = (
            groups[find(standing[0])]
            if standing
            else max(groups.values(), key=lambda g: sum(parts[i]["area"] for i in g))
        )
        m_coords, m_polys, poly_part = [], [], []
        for i in main:
            m_polys += [[k + len(m_coords) for k in poly] for poly in parts[i]["polys"]]
            poly_part += [i] * len(parts[i]["polys"])
            m_coords += parts[i]["coords"]
        body = BVHTree.FromPolygons(m_coords, m_polys)
        dist, near = {}, {}
        for group in groups.values():
            if group is main:
                continue
            hit = min(
                (body.find_nearest(c) for i in group for c in parts[i]["coords"][:: max(1, len(parts[i]["coords"]) // 64)]),
                key=lambda h: h[3],
            )
            dist.update((i, hit[3]) for i in group)
            near.update((i, poly_part[hit[2]]) for i in group)
        for name in per_object:
            for check, far in (("floating", True), ("gap", False)):
                mine = [i for i, d in dist.items() if owner[i] == name and (d > gap) == far]
                if not mine:
                    continue
                closest = min(mine, key=dist.get)
                d = dist[closest]
                if len(mine) == owner.count(name):
                    what = "floating" if far else "not touching"
                    findings.append((check, [name], f"{name}: {what}, {d:.3g} from {owner[near[closest]]}"))
                else:
                    pct = 100.0 * sum(parts[i]["faces"] for i in mine) / sum(
                        parts[i]["faces"] for i in range(len(parts)) if owner[i] == name
                    )
                    what = "floating fragment" if far else "detached fragment"
                    findings.append((check, [name], f"{name}: {mc.plural(len(mine), what)} ({pct:.2g}% of its faces), nearest {d:.3g} from the rest"))
        for name in per_object:
            k = sum(1 for i in enclosed if owner[i] == name)
            if k:
                findings.append(("enclosed", [name], f"{name}: {mc.plural(k, 'part')} enclosed inside another part (hidden geometry)"))

    report = evaluate_gate_record(
        profile,
        findings,
        per_object=per_object,
        skipped=[o.name for o in resolved if o.type != "MESH"],
    )
    report["warnings"] = extra_warnings + report["warnings"]
    report["eps"] = round(eps, 6)
    report["tol"] = round(tol, 6)
    report["gap"] = round(gap, 6)
    return report


def _import_asset(path: str) -> None:
    ext = path.lower().rsplit(".", 1)[-1] if "." in path else ""
    if ext not in IMPORTERS:
        raise ValueError(f"unsupported import format: {path}")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    module, op_name = IMPORTERS[ext].split(".")
    getattr(getattr(bpy.ops, module), op_name)(filepath=path)


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--object", help="Audit a single mesh object")
    parser.add_argument("--high", help="Optional high-poly reference object for fidelity measurement")
    parser.add_argument("--deliverable", action="store_true", help="Run the export-readiness delivery gate")
    parser.add_argument("--objects", nargs="+", help="Objects to gate (default: all visible meshes)")
    parser.add_argument("--import", dest="source", help="Import an asset file into an empty scene before gating")
    parser.add_argument("--profile", default="game", choices=PROFILES)
    parser.add_argument("--ground", type=float, default=None, help="Floor Z plane for standing parts")
    parser.add_argument("--json", type=Path, help="Write JSON report to this path")
    parser.add_argument("--force", action="store_true", help="Allow overwriting existing --json file")
    args = parser.parse_args(argv)

    if args.json and args.json.exists() and not args.force:
        print(json.dumps({"status": "UNAVAILABLE", "error": f"refusing to overwrite {args.json} (pass --force)"}))
        return 2
    if bpy is None:
        print(json.dumps({"status": "UNAVAILABLE", "error": "audit_mesh runtime checks require Blender bpy"}))
        return 2
    if not args.deliverable and not args.object:
        parser.error("pass --object NAME or --deliverable")

    try:
        if args.deliverable:
            if args.source:
                _import_asset(str(Path(args.source).resolve(strict=True)))
            objs = args.objects or [o.name for o in bpy.context.scene.objects if o.type == "MESH" and o.visible_get()]
            report = deliverable(objs, profile=args.profile, ground=args.ground)
            code = 0 if report["pass"] else 1
        else:
            if args.object not in bpy.data.objects:
                raise ValueError(f"object not found: {args.object}")
            high_obj = bpy.data.objects[args.high] if args.high else None
            report = audit_object(bpy.data.objects[args.object], high=high_obj)
            report["problems"] = verdict(report)
            report["pass"] = not report["problems"]
            code = 0 if report["pass"] else 1
    except (OSError, ValueError, RuntimeError) as exc:
        print(json.dumps({"status": "UNAVAILABLE", "error": str(exc)}))
        return 2

    payload = json.dumps(report, indent=2)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(payload + "\n", encoding="utf-8")
    print(payload)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
