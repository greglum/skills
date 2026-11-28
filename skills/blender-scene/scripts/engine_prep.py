#!/usr/bin/env python3
"""Blender mesh preparation helpers for game-engine export (grounding, LODs, collisions, PBR maps)."""

from __future__ import annotations

import os
from pathlib import Path
import struct
import zlib

try:
    import bmesh
    import bpy
    import numpy as np
    from mathutils import Matrix, Vector
except ImportError:
    bmesh = None
    bpy = None
    np = None
    Matrix = None
    Vector = None

MAP_INPUTS = ("Base Color", "Metallic", "Roughness", "Normal", "Emission Color")
IMAGE_EXT = {
    "JPEG": ".jpg",
    "PNG": ".png",
    "TARGA": ".tga",
    "TARGA_RAW": ".tga",
    "TIFF": ".tif",
    "WEBP": ".webp",
    "BMP": ".bmp",
    "OPEN_EXR": ".exr",
    "HDR": ".hdr",
}


def resolve_objects(objects):
    if objects is None:
        return [o for o in bpy.context.scene.objects if o.visible_get()]
    return [bpy.data.objects[o] if isinstance(o, str) else o for o in objects]


def image_nodes(tree, seen):
    for node in tree.nodes:
        if node.type == "TEX_IMAGE" and node.image:
            yield node
        elif node.type == "GROUP" and node.node_tree and node.node_tree not in seen:
            seen.add(node.node_tree)
            yield from image_nodes(node.node_tree, seen)


def fed_by_image(sock) -> bool:
    stack, seen = [lk.from_node for lk in sock.links], set()
    while stack:
        node = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        if node.type == "TEX_IMAGE" and node.image:
            return True
        if node.type == "GROUP" and node.node_tree and next(image_nodes(node.node_tree, set()), None):
            return True
        stack.extend(lk.from_node for i in node.inputs for lk in i.links)
    return False


def principled_node(mat):
    tree = mat.node_tree if mat else None
    return next((n for n in tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if tree else None


def object_maps(obj) -> dict:
    out = {}
    for slot in obj.material_slots:
        bsdf = principled_node(slot.material)
        if bsdf:
            out[slot.material.name] = [k for k in MAP_INPUTS if k in bsdf.inputs and fed_by_image(bsdf.inputs[k])]
    return out


def name_packed_images():
    named = []
    for img in bpy.data.images:
        if img.packed_file is not None and not os.path.splitext(img.filepath or img.name)[1]:
            named.append((img, img.filepath_raw))
            img.filepath_raw = "//textures/" + bpy.path.clean_name(img.name) + IMAGE_EXT.get(img.file_format, ".png")
    return named


def pack_unsaved_images(objs, tmp_dir: str):
    swaps, copies, seen = [], {}, set()
    mats = {s.material for o in objs if o.type == "MESH" for s in o.material_slots if s.material}
    for mat in mats:
        if not mat.node_tree:
            continue
        for node in image_nodes(mat.node_tree, seen):
            img = node.image
            if img.packed_file is not None or not (img.source == "GENERATED" or img.is_dirty):
                continue
            if img not in copies:
                w, h = img.size
                px = [0.0] * (w * h * 4)
                img.pixels.foreach_get(px)
                name = img.name
                img.name = name + ".orig_tmp"
                cp = bpy.data.images.new(name, w, h, alpha=True)
                cp.pixels.foreach_set(px)
                cp.colorspace_settings.name = img.colorspace_settings.name
                cp.alpha_mode = img.alpha_mode
                cp.filepath_raw = os.path.join(tmp_dir, bpy.path.clean_name(name) + ".png")
                cp.file_format = "PNG"
                cp.save()
                cp.pack()
                copies[img] = cp
            swaps.append((node, img))
            node.image = copies[img]
    return swaps, copies


def ground_meshes(objects=None, height: float | None = None, width: float | None = None) -> dict:
    """Bake object transforms and place static meshes with base center at world origin."""
    if height and width:
        raise ValueError("give height or width, not both")
    objs = [o for o in resolve_objects(objects) if o.type == "MESH"]
    if not objs:
        raise ValueError("no mesh objects to ground")
    for obj in objs:
        if obj.parent_type == "ARMATURE" or any(m.type == "ARMATURE" for m in obj.modifiers):
            raise ValueError(f"{obj.name} is skinned: grounding would detach it from its armature")
    bpy.context.view_layer.update()
    worlds = {o: o.matrix_world.copy() for o in objs}
    for obj, world in worlds.items():
        if obj.data.users > 1:
            obj.data = obj.data.copy()
        obj.parent = None
        obj.data.transform(world, shape_keys=True)
        if world.determinant() < 0:
            obj.data.flip_normals()
        obj.matrix_world = Matrix.Identity(4)
    bpy.context.view_layer.update()
    pts = [Vector(c) for obj in objs for c in obj.bound_box]
    lo = Vector([min(p[k] for p in pts) for k in range(3)])
    hi = Vector([max(p[k] for p in pts) for k in range(3)])
    size = hi - lo
    scale = height / size.z if height else (width / max(size.x, size.y) if width else 1.0)
    shift = Matrix.Scale(scale, 4) @ Matrix.Translation(-Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)))
    for obj in objs:
        obj.data.transform(shift, shape_keys=True)
    bpy.context.view_layer.update()
    return {"objects": [o.name for o in objs], "scale": round(scale, 6), "size": [round(v * scale, 4) for v in size]}


def build_lods(obj, ratios: tuple[float, ...] = (0.5, 0.25)) -> dict:
    """Create welded decimated LOD copies named <Name>_LOD0..N under an empty group."""
    obj = bpy.data.objects[obj] if isinstance(obj, str) else obj
    if obj.parent_type == "ARMATURE" or any(m.type == "ARMATURE" for m in obj.modifiers):
        raise ValueError(f"{obj.name} is skinned: LOD decimation drops skinning")
    name, col = obj.name, obj.users_collection[0]
    bpy.context.view_layer.update()
    world = obj.matrix_world.copy()
    group = bpy.data.objects.new(name + "_LODGroup", None)
    col.objects.link(group)
    group.parent, group.parent_type = obj.parent, obj.parent_type
    if obj.parent_type == "BONE":
        group.parent_bone = obj.parent_bone
    group.matrix_world = world
    bpy.context.view_layer.update()
    obj.name = f"{name}_LOD0"
    obj.parent = group
    obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.matrix_world = world
    group.name = name
    out = {obj.name: sum(len(p.vertices) - 2 for p in obj.data.polygons)}
    welded = obj.data.copy()
    bm = bmesh.new()
    bm.from_mesh(welded)
    diag = (Vector(obj.bound_box[6]) - Vector(obj.bound_box[0])).length or 1.0
    bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if v.is_boundary], dist=diag * 1e-6)
    bm.to_mesh(welded)
    bm.free()
    try:
        for idx, ratio in enumerate(ratios, 1):
            tmp = obj.copy()
            tmp.data = welded
            col.objects.link(tmp)
            try:
                mod = tmp.modifiers.new("lod", "DECIMATE")
                mod.ratio = ratio
                bpy.context.view_layer.update()
                mesh = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            finally:
                bpy.data.objects.remove(tmp)
            lod = bpy.data.objects.new(f"{name}_LOD{idx}", mesh)
            col.objects.link(lod)
            lod.parent, lod.matrix_world = group, world
            out[lod.name] = sum(len(p.vertices) - 2 for p in mesh.polygons)
    finally:
        bpy.data.meshes.remove(welded)
    return {"group": group.name, "tris": out}


def build_collision(obj, engine: str, shape: str = "convex", max_verts: int | None = 64) -> dict | None:
    """Create engine-named collision hull or box (Unreal UCX/UBX, Godot -convcolonly/-colonly)."""
    if max_verts is not None and max_verts < 4:
        raise ValueError("max_verts must be at least 4 or None")
    obj = bpy.data.objects[obj] if isinstance(obj, str) else obj
    names = {
        ("unreal", "convex"): f"UCX_{obj.name}_00",
        ("unreal", "box"): f"UBX_{obj.name}_00",
        ("godot", "convex"): f"{obj.name}-convcolonly",
        ("godot", "box"): f"{obj.name}-convcolonly",
        ("godot", "mesh"): f"{obj.name}-colonly",
    }
    if (engine, shape) not in names:
        return None
    bm = bmesh.new()
    bm.from_object(obj, bpy.context.evaluated_depsgraph_get())
    if shape == "box":
        lo = [min(v.co[k] for v in bm.verts) for k in range(3)]
        hi = [max(v.co[k] for v in bm.verts) for k in range(3)]
        bm.clear()
        bmesh.ops.create_cube(bm, size=1.0)
        for vert in bm.verts:
            vert.co = Vector([(lo[k] + hi[k]) / 2 + vert.co[k] * (hi[k] - lo[k]) for k in range(3)])
    elif shape == "convex":
        pts = [v.co.copy() for v in bm.verts]
        if max_verts is not None and len(pts) > max_verts:
            keep = [max(range(len(pts)), key=lambda i: pts[i].x)]
            dist = [(p - pts[keep[0]]).length for p in pts]
            while len(keep) < max_verts:
                idx = max(range(len(pts)), key=dist.__getitem__)
                keep.append(idx)
                dist = [min(d, (p - pts[idx]).length) for d, p in zip(dist, pts)]
            pts = [pts[idx] for idx in keep]
        bm.clear()
        for pt in pts:
            bm.verts.new(pt)
        hull = bmesh.ops.convex_hull(bm, input=bm.verts[:])
        bmesh.ops.delete(bm, geom=list(set(hull["geom_interior"]) | set(hull["geom_unused"])), context="VERTS")
    mesh = bpy.data.meshes.new(names[(engine, shape)])
    bm.to_mesh(mesh)
    bm.free()
    col_obj = bpy.data.objects.new(mesh.name, mesh)
    obj.users_collection[0].objects.link(col_obj)
    col_obj.matrix_world = obj.matrix_world.copy()
    col_obj.display_type = "WIRE"
    return {"object": col_obj.name, "faces": len(mesh.polygons), "verts": len(mesh.vertices)}


def _write_png_raw(path: Path, w: int, h: int, planes, force: bool) -> str:
    if path.exists() and not force:
        raise FileExistsError(f"refusing to overwrite {path} (pass --force)")
    px = np.stack(planes, axis=1).reshape(h, w, len(planes))[::-1]
    px = np.round(np.clip(px, 0.0, 1.0) * 255).astype(np.uint8)
    raw = b"".join(b"\x00" + row.tobytes() for row in px)

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    head = struct.pack(">IIBBBBB", w, h, 8, 0 if len(planes) == 1 else 6, 0, 0, 0)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))
    return str(path)


def _socket_source(sock) -> dict:
    factor = 1.0
    while sock.is_linked:
        lk = sock.links[0]
        node = lk.from_node
        if node.type == "TEX_IMAGE" and node.image:
            return {"kind": "image", "image": node.image, "channel": 3 if lk.from_socket.name == "Alpha" else 0, "factor": factor}
        if node.type == "SEPARATE_COLOR" and node.mode == "RGB" and node.inputs[0].is_linked:
            up = node.inputs[0].links[0].from_node
            if up.type == "TEX_IMAGE" and up.image:
                return {"kind": "image", "image": up.image, "channel": ("Red", "Green", "Blue").index(lk.from_socket.name), "factor": factor}
        if node.type == "MATH" and node.operation == "MULTIPLY" and node.inputs[0].is_linked != node.inputs[1].is_linked:
            sock, const = (node.inputs[0], node.inputs[1]) if node.inputs[0].is_linked else (node.inputs[1], node.inputs[0])
            factor *= const.default_value
            continue
        return {"kind": "node", "type": node.type}
    return {"kind": "const", "value": sock.default_value}


def _sample_plane(src: dict, w: int, h: int):
    if src["kind"] == "const":
        return np.full(w * h, src["value"], np.float32)
    img, tmp = src["image"], None
    if tuple(img.size) != (w, h):
        img = tmp = img.copy()
        img.scale(w, h)
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    if tmp:
        bpy.data.images.remove(tmp)
    return np.clip(px[src["channel"] :: 4] * src["factor"], 0.0, 1.0)


def export_extra_maps(objects, out_dir: str | Path, engine: str = "unity", force: bool = False) -> dict:
    """Export linear Metallic/Roughness PNG sidecars when FBX drops Separate Color channels."""
    dst = Path(out_dir)
    dst.mkdir(parents=True, exist_ok=True)
    out = {"written": {}, "skipped": {}}
    mats = {s.material for o in resolve_objects(objects) if o.type == "MESH" for s in o.material_slots if s.material}
    for mat in sorted(mats, key=lambda m: m.name):
        bsdf = principled_node(mat)
        if bsdf is None:
            out["skipped"][mat.name] = "no Principled BSDF"
            continue
        src = {k: _socket_source(bsdf.inputs[k]) for k in ("Metallic", "Roughness")}
        odd = [f"{k} uses {s['type']}" for k, s in src.items() if s["kind"] == "node"]
        if odd:
            out["skipped"][mat.name] = "; ".join(odd)
            continue
        if all(s["kind"] == "const" for s in src.values()):
            out["skipped"][mat.name] = "constant values only"
            continue
        w, h = max((tuple(s["image"].size) for s in src.values() if s["kind"] == "image"), key=lambda wh: wh[0] * wh[1])
        metal, rough = _sample_plane(src["Metallic"], w, h), _sample_plane(src["Roughness"], w, h)
        stem = dst / bpy.path.clean_name(mat.name)
        if engine == "unity":
            out["written"][mat.name] = [_write_png_raw(Path(f"{stem}_MetallicSmoothness.png"), w, h, (metal, metal, metal, 1.0 - rough), force)]
        else:
            out["written"][mat.name] = [
                _write_png_raw(Path(f"{stem}_Metallic.png"), w, h, (metal,), force),
                _write_png_raw(Path(f"{stem}_Roughness.png"), w, h, (rough,), force),
            ]
    return out
