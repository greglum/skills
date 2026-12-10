# Runtime mesh gates, review sheets, and engine exports

Use these bundled tools inside headless Blender 4.x/5.x after static `lint_bpy.py` passes.

## 1. Topology and delivery gates (`scripts/audit_mesh.py`)

`audit_mesh.py` supports two modes:

- **Single-mesh topology (`--object <Name> [--high <Sculpt>]`):** reports quad share, n-gons,
  valence 3/5/6+ poles, non-manifold edges, open boundary loops, loose geometry, duplicate vertices,
  inconsistent winding, self-intersections, edge-length variation, X symmetry, and optional distance
  deviation against a high-poly source.
- **Asset delivery gate (`--deliverable [--profile game|render|print|roblox]`):** checks all mesh
  parts of one asset together (welding UV-seam splits first so glTF imports do not read as holes).
  Pass `--ground 0.0` when multi-part props rest separately on a floor plane; gate separate props
  one by one so smaller props do not flag as floating.

| Profile | Fails (`error`) | Warns (`warn`) |
| --- | --- | --- |
| `game` | No faces, negative/unapplied scale, inside-out, >0.1% inward winding, double faces, z-fighting, floating parts, missing UV under image texture, data map set to sRGB, missing texture file, unweighted deform vertices | Sliver holes, seam folds, small gaps, enclosed parts, non-manifold, loose verts, zero-area, n-gons, missing flat UV, UV out of `[0,1]` / zero-area / >5% overlap, Base Color set Non-Color, >4 bone weights, empty material slot, off-bounds origin |
| `render` | No faces, negative scale, inside-out, z-fighting, floating parts, data map set to sRGB, missing texture file | Unapplied scale, inward winding, double faces, small gaps, loose verts, missing textured UV, Base Color set Non-Color, empty material slot |
| `print` | Same as `game` mesh rules plus open boundaries, any gap between parts, non-manifold edges, loose verts, sliver holes (skips materials/UV/weights) | Unapplied scale, seam folds, z-fighting, enclosed parts, zero-area |
| `roblox` | Same as `game` plus open boundaries, non-manifold, loose verts, n-gons, >20,000 tris/MeshPart, UV outside `[0,1]`, >4 bone weights | Sliver holes, seam folds, small gaps, enclosed parts, flat missing UV, UV zero-area / overlap, Base Color Non-Color, empty material slot, origin |

## 2. Multi-angle Workbench review sheets (`scripts/review_sheet.py`)

Renders `silhouette`, `matcap`, `wire`, `normals`, `random` (per-part color exposure for detached
pieces), and `material` (textured look-dev) passes from orthogonal and perspective angles (`front`,
`back`, `left`, `right`, `top`, `threequarter`, `low`) in a temporary scene, then tiles them into
`review_sheet.png` with `review_sheet_legend.txt`.

- Pass `--culling` to enable `show_backface_culling` over a magenta world background on non-silhouette
  passes: faces pointing inward appear immediately as magenta holes.
- Refuses to overwrite a non-empty `--out` directory unless `--force` is passed.

## 3. Engine export presets and round-trip (`scripts/export_engine.py`)

| Preset | File | Target notes |
| --- | --- | --- |
| `unity` / `unity_skeletal` | `.fbx` | `FBX_SCALE_ALL`, triangulated + tangents; static bakes space transform; skeletal uses deform-only bones |
| `unreal` / `unreal_skeletal` | `.fbx` | `FBX_SCALE_NONE` (open verification vs `FBX_SCALE_UNITS` on root-bone scale: pass `--set apply_scale_options=FBX_SCALE_UNITS` if Unreal imports at 100x); triangulated + tangents |
| `roblox` | `.fbx` | `FBX_SCALE_UNITS`; deform-only armature; animation off by default |
| `godot` / `gltf` | `.glb` | Y-up, modifiers applied, carries armature, actions, shape keys, and PBR maps |
| `web` | `.glb` | WebP textures + `EXT_meshopt_compression` (5.3 KTX2/collection options available via `--set` when RNA probe supports them) |
| `usd` / `usdz` | `.usdc` / `.usdz` | Selected objects; USDZ downscales embedded textures to 2048 |
| `print` | `.stl` | Millimeter scale (`global_scale=1000.0`) |

- **Hidden targets & atomic staging:** explicit `--objects` targets hidden in the viewport or
  marked unselectable are temporarily revealed, verified selected in the active view layer, and
  restored after export; missing/unselectable objects raise an error instead of dropping silently.
  Exports stage to a temporary sibling directory and verify `FINISHED` status + non-empty output
  before replacing `--out`, so cancelled or failed runs never clobber or report stale files.
- **Override options (`--set KEY=VALUE`):** validate custom exporter flags against RNA properties
  before export (e.g., `--set collection_center_mode=OBJECT_POSITION`).
- **Engine naming & budgets:** Unreal (`SM_` static / `SK_` skeletal / `SOCKET_` empties / `_LOD#` / Nanite opaque-only), Godot (`-colonly`, `-convcolonly`), Roblox (`<= 20,000` tris/MeshPart, UVs in `[0,1]`, `<= 4` weights, no packed ORM), Web (`1-10k` prop tris / `1-2` mats / `<= 2048` textures; vertex seams multiply GPU vertex count 1.5-3x).

- **Grounding (`--ground-height` / `--ground-width`):** bakes object transforms into mesh data
  (flipping normals on negative scale), scales uniformly, and places base center at `(0, 0, 0)`.
- **LODs (`--lods 0.5,0.25`):** welds UV-seam boundary vertices before Decimate so LODs do not tear.
- **Collision (`--collision unreal:convex` / `godot:convex` / `godot:box` / `godot:mesh`):** builds
  capped 64-vert convex hulls or bounds named `UCX_<Name>_00`, `UBX_<Name>_00`, `<Name>-convcolonly`,
  or `<Name>-colonly`.
- **FBX Metallic/Roughness sidecars (`--extra-maps-dir`):** glTF imports split packed ORM maps
  through Separate Color nodes that FBX drops; exports `<Mat>_MetallicSmoothness.png` (Unity) or
  separate grayscale `<Mat>_Metallic.png` and `<Mat>_Roughness.png` files.
- **Round-trip (`--round-trip`):** re-imports the exported file in a fresh background Blender and
  diffs object presence, sorted bounds, triangle counts, shape keys, PBR maps, bones, root count,
  armature scale, and actions.

## 4. Silhouette hole facts (`scripts/silhouette_holes.py`)

Clean-room MIT implementation with a stdlib PNG reader (`zlib`, `struct`), so it runs in plain
Python 3.10+ without Pillow or Blender.

- **Definition:** a hole is a 4-connected region of transparent pixels that never touches the
  image border. Opaque foreground is 8-connected, so a diagonal gap in an outline does not leak
  and no region counts twice. A pixel is opaque when `alpha / max_alpha >= --alpha-cutoff`
  (default `0.5`, echoed in the report with the connectivity rule).
- **Inputs:** non-interlaced 8- or 16-bit RGBA or gray+alpha, and palette PNGs with `tRNS`. A PNG
  with no alpha, an interlaced PNG, or a corrupt file exits `2`; it never reads as `0` holes.
- **Report:** per image `width`, `height`, `opaque_pixels`, `foreground_components` (detached
  islands), `holes`, `hole_pixels`, `largest_hole_px`, every hole area (`hole_areas_px`,
  descending), and the ten largest holes with pixel boxes `[x0, y0, x1, y1]`.
- **Verdict rule:** no declared limit means no verdict. Without `--max-holes` the report has no
  `pass` key and exits `0`. With `--max-holes N`, each image and the run get `pass`, and the run
  exits `1` when any image exceeds `N`. `N` is an upper bound taken from the brief or the
  consumer, never derived from the measurement. It cannot catch a missing hole: when a design
  needs an exact count (a ring is 1, a solid prop 0), compare `holes` to that count directly.
- **Blender mode (`--dump-alpha DIR`):** renders the scene camera (or `--camera`) with Workbench
  flat shading, transparent film, and anti-aliasing off, at `--frames` (default current frame) and
  optional `--resolution W H`. `--objects` hides other renderable objects for the run. It writes
  `alpha_<frame>.png`, refuses to overwrite unless `--force`, restores every changed setting and
  visibility flag, and adds a `render` block (camera, frames, resolution, Blender version). On
  macOS it needs non-sandboxed Metal like any Blender render.

## 5. Scene contract dump (`scripts/dump_scene_contract.py`)

Writes the frozen `schema: 1` contract that shot checks read. It samples by `scene.frame_set`
and evaluated world matrices, so parenting, constraints, drivers, and slotted actions resolve
without reading F-curves. It records facts only.

```text
{schema: 1, frame: {width, height, fps}, up: "Z", [safe_zones: {action, title}],
 [limits: {pitch_deg: [min, max], focal_mm: [min, max], max_screen_speed}], cameras: [{name, focal_mm, sensor_mm, sensor_fit,
 keys: [{t, position, target}]}], subjects: [{name, role, camera, keys: [{t, bbox_min, bbox_max}]}]}
```

- **`frame`:** delivered size after `resolution_percentage` (Blender integer scaling) and
  `fps / fps_base` (for example `29.97003`).
- **Space and time:** Blender world space, Z-up, scene units (keep unit scale `1.0` so units are
  metres). `t` is seconds from `frame_start`. Sampling is every `--step N` frames (default `1`,
  always including `frame_end`) or an explicit `--frames 1,24,48`. Numbers round to 6 places.
- **Optional keys:** `safe_zones` appears only when `--action-safe` or `--title-safe` is passed
  (centered fractions of frame width and height); `limits` appears only with the declared
  `--pitch-deg MIN MAX`, `--focal-mm MIN MAX`, or `--max-screen-speed N` values.
- **`cameras`:** every scene camera unless `--cameras` names them. Perspective only; orthographic
  or panoramic cameras exit `2`, and so does an animated focal length, since schema 1 holds one
  `focal_mm`. `sensor_mm` is `sensor_height` when `sensor_fit` is `VERTICAL`, else `sensor_width`;
  `sensor_fit` is the Blender enum (`AUTO`, `HORIZONTAL`, `VERTICAL`). `target` lies on the
  optical axis at the distance of the first full-influence track constraint target, else the
  depth-of-field focus object, else `dof.focus_distance`.
- **`subjects`:** `--subject NAME[:ROLE[:CAMERA]]`. `ROLE` is `hero` (checked against action
  safe), `title` (title safe), or `support` (default); camera defaults to the scene camera at
  the first sampled frame. Without `--subject`, every renderable root object with geometry is
  listed as `support`. `--frames` before `frame_start` exits `2`, since `t` must be `>= 0`. `bbox_min`/`bbox_max` are the world-space bounds of the evaluated object
  and its renderable geometry descendants.
- Refuses to overwrite `--out` unless `--force`, and writes atomically.

## 6. GLB handoff contract

Applies to every downstream consumer (film renderer, web viewer, game engine):

1. Export Y-up metres. The scene contract above stays in Blender Z-up world space; convert only
   when a consumer compares the two.
2. Inspect the exported GLB and keep its node, mesh, material, and triangle counts with the
   handoff so the consumer can confirm it loaded the same asset.
3. Validate the GLB with a glTF validator at `0` errors.
4. Keep the raw core GLB uncompressed. Local film renderers reject `EXT_meshopt_compression` and
   `KHR_mesh_quantization`.
5. Compress copies only, and only when the consuming loader declares the decoder. The `web`
   preset's meshopt output counts as such a copy; never hand it to a film renderer or overwrite
   the approved raw export with it.
