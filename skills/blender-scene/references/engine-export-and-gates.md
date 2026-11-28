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
| `game` | No faces, negative/unapplied scale, inside-out, >0.1% inward winding, double faces, z-fighting, floating parts, missing UV under image texture | Sliver holes, seam folds, small gaps, enclosed parts, non-manifold, loose verts, zero-area, n-gons, missing flat UV, empty material slot, off-bounds origin |
| `render` | No faces, negative scale, inside-out, z-fighting, floating parts | Unapplied scale, inward winding, double faces, small gaps, loose verts, missing textured UV, empty material slot |
| `print` | Same as `game` plus open boundaries, any gap between parts, non-manifold edges, loose verts, sliver holes | Unapplied scale, seam folds, z-fighting, enclosed parts, zero-area |
| `roblox` | Same as `game` plus open boundaries, non-manifold, loose verts, n-gons, >20,000 triangles per mesh | Sliver holes, seam folds, small gaps, enclosed parts, flat missing UV, empty material slot, origin |

## 2. Multi-angle Workbench review sheets (`scripts/review_sheet.py`)

Renders `silhouette`, `matcap`, `wire`, and `normals` passes from orthogonal and perspective
angles (`front`, `back`, `left`, `right`, `top`, `threequarter`, `low`) in a temporary scene, then
tiles them into `review_sheet.png` with `review_sheet_legend.txt`.

- Pass `--culling` to enable `show_backface_culling` over a magenta world background on non-silhouette
  passes: faces pointing inward appear immediately as magenta holes.
- Refuses to overwrite a non-empty `--out` directory unless `--force` is passed.

## 3. Engine export presets and round-trip (`scripts/export_engine.py`)

| Preset | File | Target notes |
| --- | --- | --- |
| `unity` / `unity_skeletal` | `.fbx` | `FBX_SCALE_ALL`; static bakes space transform; skeletal leaves `bake_space_transform` off |
| `unreal` / `unreal_skeletal` | `.fbx` | `FBX_SCALE_NONE`; exports deform bones and actions on skeletal |
| `roblox` | `.fbx` | `FBX_SCALE_UNITS`; deform-only armature; animation off by default |
| `godot` / `gltf` | `.glb` | Y-up, modifiers applied, carries armature, actions, shape keys, and PBR maps |
| `web` | `.glb` | WebP textures + `EXT_meshopt_compression` (skipped safely if Blender < 5.2) |
| `usd` / `usdz` | `.usdc` / `.usdz` | Selected objects; USDZ downscales embedded textures to 2048 |
| `print` | `.stl` | Millimeter scale (`global_scale=1000.0`) |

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
