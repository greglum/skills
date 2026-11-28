#!/usr/bin/env python3
"""Pure-Python mesh gate rules and Blender BMesh/BVH geometry inspection helpers."""

from __future__ import annotations

import math

try:
    import bmesh
    import bpy
    import numpy as np
    from mathutils.bvhtree import BVHTree
    from mathutils.kdtree import KDTree
except ImportError:
    bmesh = None
    bpy = None
    np = None
    BVHTree = None
    KDTree = None

PROFILES = ("game", "render", "print", "roblox")
ROBLOX_MAX_TRIS = 20000
MAX_PARTS = 5000

GATE = {
    "no_faces": ("error", "error", "error", "error"),
    "negative_scale": ("error", "error", "error", "error"),
    "unapplied_scale": ("error", "warn", "warn", "error"),
    "inside_out": ("error", "error", "error", "error"),
    "winding": ("error", "warn", "error", "error"),
    "winding_sliver": ("warn", None, "error", "warn"),
    "fold": ("warn", None, "warn", "warn"),
    "double_faces": ("error", "warn", "error", "error"),
    "z_fighting": ("error", "error", "warn", "error"),
    "back_to_back": ("warn", None, "warn", "warn"),
    "floating": ("error", "error", "error", "error"),
    "gap": ("warn", "warn", "error", "warn"),
    "enclosed": ("warn", None, "warn", "warn"),
    "open_boundary": (None, None, "error", "error"),
    "non_manifold": ("warn", None, "error", "error"),
    "loose": ("warn", "warn", "error", "error"),
    "zero_area": ("warn", None, "warn", "warn"),
    "ngons": ("warn", None, None, "error"),
    "no_uv": ("error", "warn", None, "error"),
    "no_uv_flat": ("warn", None, None, "warn"),
    "material_slots": ("warn", "warn", None, "warn"),
    "tri_budget": (None, None, None, "error"),
    "origin": ("warn", None, None, "warn"),
}


def plural(count: int, noun: str) -> str:
    return f"{count} {noun}" if count == 1 else f"{count} {noun}s"


def verdict(report: dict, deforming: bool = True) -> list[str]:
    """Summarize topology findings from an audit_object() report."""
    problems = []
    if report.get("ngons"):
        problems.append(f"{report['ngons']} n-gons")
    if deforming and report.get("quads_pct", 100.0) < 95:
        problems.append(f"only {report['quads_pct']}% quads")
    if report.get("valence_6plus"):
        problems.append(f"{report['valence_6plus']} vertices with 6+ edges")
    for key in (
        "non_manifold_edges",
        "loose_verts",
        "loose_edges",
        "zero_area_faces",
        "duplicate_verts",
        "flipped_faces",
    ):
        if report.get(key):
            problems.append(f"{report[key]} {key.replace('_', ' ')}")
    if report.get("self_intersections"):
        problems.append(f"{report['self_intersections']} self-intersecting face pairs")
    if report.get("fidelity_max_pct_of_size", 0) > 1.0:
        problems.append(f"max deviation from high poly {report['fidelity_max_pct_of_size']}% of size")
    return problems


def evaluate_gate_record(
    profile: str,
    findings: list[tuple[str, list[str], str]],
    per_object: dict[str, dict] | None = None,
    skipped: list[str] | None = None,
) -> dict:
    """Apply profile severity rules to raw (check, object_names, message) findings."""
    if profile not in PROFILES:
        raise ValueError(f"profile must be one of {PROFILES}")
    col = PROFILES.index(profile)
    out = {
        "profile": profile,
        "pass": True,
        "errors": [],
        "warnings": [],
        "per_object": {k: dict(v) for k, v in (per_object or {}).items()},
        "skipped": list(skipped or []),
    }
    for check, names, message in findings:
        level = GATE[check][col]
        if level is None:
            continue
        bucket = "errors" if level == "error" else "warnings"
        out[bucket].append(message)
        for name in names:
            entry = out["per_object"].setdefault(name, {"tris": 0, "parts": 0, "errors": [], "warnings": []})
            entry[bucket].append(message)
    out["pass"] = not out["errors"]
    return out


def bm_from(obj, evaluated: bool = False):
    bm = bmesh.new()
    if evaluated:
        depsgraph = bpy.context.evaluated_depsgraph_get()
        eval_obj = obj.evaluated_get(depsgraph)
        mesh = eval_obj.to_mesh()
        bm.from_mesh(mesh)
        eval_obj.to_mesh_clear()
    else:
        bm.from_mesh(obj.data)
    bm.transform(obj.matrix_world)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bm.normal_update()
    return bm


def boundary_loops(bm) -> list[int]:
    edges = {e for e in bm.edges if e.is_boundary}
    loops = []
    while edges:
        start = edges.pop()
        count, stack = 1, [start]
        while stack:
            edge = stack.pop()
            for vert in edge.verts:
                for nxt in vert.link_edges:
                    if nxt in edges:
                        edges.remove(nxt)
                        stack.append(nxt)
                        count += 1
        loops.append(count)
    return sorted(loops, reverse=True)


def flipped_faces(bm) -> int:
    bad = 0
    for edge in bm.edges:
        if len(edge.link_faces) != 2:
            continue
        f1, f2 = edge.link_faces
        l1 = next(l for l in edge.link_loops if l.face == f1)
        l2 = next(l for l in edge.link_loops if l.face == f2)
        if l1.vert == l2.vert:
            bad += 1
    return bad


def check_winding(bm, step: float):
    mixed, suspects = 0, set()
    for edge in bm.edges:
        if len(edge.link_faces) != 2:
            continue
        l1, l2 = edge.link_loops[0], edge.link_loops[1]
        if l1.vert == l2.vert:
            mixed += 1
            suspects.update(edge.link_faces)
    if not suspects:
        return 0, []
    bm.faces.index_update()
    tree = BVHTree.FromBMesh(bm)
    inward = []
    for face in suspects:
        normal = face.normal
        near = {g.index for v in face.verts for g in v.link_faces}
        origin = face.calc_center_median() + normal * step
        for _ in range(8):
            loc, hit_n, idx, _ = tree.ray_cast(origin, normal)
            if loc is None:
                break
            if idx not in near:
                if hit_n.dot(normal) > 0:
                    inward.append(face)
                break
            origin = loc + normal * step
    return mixed, inward


def self_intersections(bm, limit: int = 200000) -> int | None:
    if len(bm.faces) > limit:
        return None
    tree = BVHTree.FromBMesh(bm)
    faces = bm.faces
    count = 0
    for a, b in tree.overlap(tree):
        if a >= b:
            continue
        va = {v.index for v in faces[a].verts}
        if va & {v.index for v in faces[b].verts}:
            continue
        count += 1
    return count


def symmetry_pct(bm, axis: int = 0, tol: float | None = None) -> float:
    coords = [v.co for v in bm.verts]
    if not coords:
        return 0.0
    size = max((max(c[i] for c in coords) - min(c[i] for c in coords)) for i in range(3)) or 1.0
    tol = tol or size * 1e-3
    kd = KDTree(len(coords))
    for i, c in enumerate(coords):
        kd.insert(c, i)
    kd.balance()
    hit = 0
    for c in coords:
        mirrored = c.copy()
        mirrored[axis] = -mirrored[axis]
        _, _, dist = kd.find(mirrored)
        if dist is not None and dist <= tol:
            hit += 1
    return 100.0 * hit / len(coords)


def count_duplicate_verts(bm, mean_len: float) -> int:
    if not bm.verts:
        return 0
    kd = KDTree(len(bm.verts))
    for vert in bm.verts:
        kd.insert(vert.co, vert.index)
    kd.balance()
    eps = max(mean_len * 1e-3, 1e-6)
    return sum(1 for vert in bm.verts if len(kd.find_range(vert.co, eps)) > 1)


def fidelity(low_bm_or_obj, high) -> dict:
    """Measure surface distance from low-poly vertices to a high-poly object."""
    own = not isinstance(low_bm_or_obj, bmesh.types.BMesh)
    bm = bm_from(low_bm_or_obj) if own else low_bm_or_obj
    hb = bm_from(high, evaluated=True)
    tree = BVHTree.FromBMesh(hb)
    dists = [hit[3] for v in bm.verts if (hit := tree.find_nearest(v.co))[0] is not None]
    hb.free()
    if own:
        bm.free()
    dists.sort()
    if not dists:
        return {"fidelity_mean": None}
    size = max(high.dimensions) or 1.0
    return {
        "fidelity_mean": round(sum(dists) / len(dists), 6),
        "fidelity_p95": round(dists[int(0.95 * (len(dists) - 1))], 6),
        "fidelity_max": round(dists[-1], 6),
        "fidelity_max_pct_of_size": round(100.0 * dists[-1] / size, 3),
    }


def welded_bmesh(obj, evaluated: bool, weld: float):
    bm = bm_from(obj, evaluated)
    faces = len(bm.faces)
    seen, double, b2b = {}, 0, 0
    for face in bm.faces:
        key = frozenset(tuple(round(c / weld) for c in v.co) for v in face.verts)
        if len(key) < 3:
            continue
        if key not in seen:
            seen[key] = face.normal.copy()
        elif face.normal.dot(seen[key]) > 0:
            double += 1
        else:
            b2b += 1
    zero = sum(1 for face in bm.faces if face.calc_area() < weld * weld)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=weld)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bm.normal_update()
    return bm, faces, double, b2b, zero


def extract_islands(bm, flip: float):
    out, done = [], set()
    for f0 in bm.faces:
        if f0.index in done:
            continue
        done.add(f0.index)
        stack, faces = [f0], []
        while stack:
            face = stack.pop()
            faces.append(face)
            for vert in face.verts:
                for neighbor in vert.link_faces:
                    if neighbor.index not in done:
                        done.add(neighbor.index)
                        stack.append(neighbor)
        local, coords, polys, edges = {}, [], [], set()
        closed, vol, area = True, 0.0, 0.0
        for face in faces:
            ids = []
            for vert in face.verts:
                if vert.index not in local:
                    local[vert.index] = len(coords)
                    coords.append(vert.co.copy())
                ids.append(local[vert.index])
            polys.append(ids)
            edges.update((min(a, b), max(a, b)) for a, b in zip(ids, ids[1:] + ids[:1]))
            closed = closed and all(len(e.link_faces) == 2 for e in face.edges)
            co = [v.co for v in face.verts]
            vol += sum(co[0].dot(co[i].cross(co[i + 1])) for i in range(1, len(co) - 1)) / 6.0
            area += face.calc_area()
        out.append({
            "coords": coords,
            "polys": polys,
            "edges": sorted(edges),
            "closed": closed,
            "volume": vol * flip,
            "area": area,
            "faces": len(faces),
            "centers": [f.calc_center_median() for f in faces],
            "normals": [f.normal.copy() for f in faces],
            "lo": [min(c[k] for c in coords) for k in range(3)],
            "hi": [max(c[k] for c in coords) for k in range(3)],
            "tree": BVHTree.FromPolygons(coords, polys),
        })
    return out


def _clip_segment(p, q, lo, hi):
    t0, t1 = 0.0, 1.0
    for k in range(3):
        d = q[k] - p[k]
        if abs(d) < 1e-12:
            if p[k] < lo[k] or p[k] > hi[k]:
                return None
            continue
        ta, tb = (lo[k] - p[k]) / d, (hi[k] - p[k]) / d
        if ta > tb:
            ta, tb = tb, ta
        t0, t1 = max(t0, ta), min(t1, tb)
        if t0 > t1:
            return None
    return t0, t1


def _edge_samples(part, lo, hi):
    coords = part["coords"]
    for i, j in part["edges"]:
        p, q = coords[i], coords[j]
        if any(min(p[k], q[k]) > hi[k] or max(p[k], q[k]) < lo[k] for k in range(3)):
            continue
        span = _clip_segment(p, q, lo, hi)
        if span is not None:
            for s in (span[0], (span[0] + span[1]) / 2, span[1]):
                yield p.lerp(q, s)


def parts_attached(a, b, tol: float) -> bool:
    if a["tree"].overlap(b["tree"]):
        return True
    for x, y in ((a, b), (b, a)):
        if any(y["tree"].find_nearest(c, tol)[0] is not None for c in x["coords"]):
            return True
    lo = [max(a["lo"][k], b["lo"][k]) - tol for k in range(3)]
    hi = [min(a["hi"][k], b["hi"][k]) + tol for k in range(3)]
    for x, y in ((a, b), (b, a)):
        if any(y["tree"].find_nearest(c, tol)[0] is not None for c in _edge_samples(x, lo, hi)):
            return True
    return False


def _winding_number(part, pts) -> list[float]:
    if "tris" not in part:
        co = np.array([tuple(c) for c in part["coords"]], float)
        part["tris"] = co[np.array([(p[0], p[i], p[i + 1]) for p in part["polys"] for i in range(1, len(p) - 1)], int)]
    out = []
    for c in pts:
        a, b, d = (part["tris"][:, k] - np.array(tuple(c)) for k in range(3))
        la, lb, ld = (np.linalg.norm(x, axis=1) for x in (a, b, d))
        num = np.einsum("ij,ij->i", a, np.cross(b, d))
        den = (
            la * lb * ld
            + np.einsum("ij,ij->i", a, b) * ld
            + np.einsum("ij,ij->i", a, d) * lb
            + np.einsum("ij,ij->i", b, d) * la
        )
        out.append(float(np.arctan2(num, den).sum()) / (2 * math.pi))
    return out


def part_inside(a, b) -> bool:
    if not b["closed"] or b["volume"] <= 0:
        return False
    pts = a["coords"][:: max(1, len(a["coords"]) // 64)]
    for c in pts:
        loc, normal, _, _ = b["tree"].find_nearest(c)
        if loc is None or (c - loc).dot(normal) >= 0:
            return False
    return all(abs(w) > 0.5 for w in _winding_number(b, pts))


def scale_owner(obj):
    def is_unit(ob) -> bool:
        return ob.matrix_basis.determinant() > 0 and all(abs(s - 1.0) <= 1e-3 for s in ob.matrix_basis.to_scale())

    src = obj
    while is_unit(src) and src.parent:
        src = src.parent
    return obj if is_unit(src) else src


def samples_image(tree, seen=None) -> bool:
    seen = seen if seen is not None else set()
    if tree is None or tree.as_pointer() in seen:
        return False
    seen.add(tree.as_pointer())
    return any(
        nd.type == "TEX_IMAGE" or (nd.type == "GROUP" and samples_image(nd.node_tree, seen))
        for nd in tree.nodes
    )
