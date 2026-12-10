# Blender portability, headless execution, and MCP safety

Read this before writing `bpy` scripts across Blender versions or using a live Blender MCP
connection.

## Headless CLI execution order

Blender evaluates command-line flags strictly left to right:

```sh
blender -b --factory-startup --python-exit-code 1 scene.blend -P build_prop.py -- --out prop.glb
```

- `-b` (`--background`) runs without opening a window.
- `--factory-startup` skips user preferences, custom startup files, and local add-ons so the
  script produces reproducible results across machines.
- `--python-exit-code 1` goes **before** `-P` so unhandled Python errors in `build_prop.py`
  return exit code `1` rather than silently exiting `0`.
- Place any `.blend` input **before** `-P`: placing `-P` first runs the script against the
  empty factory startup scene instead of the target file.
- Pass custom script arguments after `--` and parse `sys.argv[sys.argv.index("--") + 1:]`.
- **macOS sandbox limitation:** Blender 5.2+ on macOS compiles only the Metal GPU backend, and
  headless startup probes `MTLDevice` (`GPU_backend_type_selection_detect`). Inside restricted
  agent sandboxes that block Metal device enumeration, `blender -b` can segfault (exit 139);
  run live headless Blender gates and renders outside the sandbox when that occurs.

## Version portability (Blender 3.x, 4.x, and 5.x)

- **Localized node names:** find shader nodes by `node.type` (`BSDF_PRINCIPLED`, `TEX_IMAGE`,
  `MIX`), never by English name (`nodes["Principled BSDF"]`).
- **Principled BSDF sockets (4.0+):** look up renamed sockets with a fallback helper:
  `inputs.get("Emission Color") or inputs.get("Emission")`,
  `inputs.get("Subsurface Weight") or inputs.get("Subsurface")`,
  `inputs.get("Specular IOR Level") or inputs.get("Specular")`,
  `inputs.get("Coat Weight") or inputs.get("Coat")`,
  `inputs.get("Sheen Weight") or inputs.get("Sheen")`,
  `inputs.get("Transmission Weight") or inputs.get("Transmission")`.
- **EEVEE engine identifier:** EEVEE used `BLENDER_EEVEE_NEXT` in Blender 4.2 through 4.x and
  `BLENDER_EEVEE` before 4.2 and in 5.x. Probe the active engine or assign inside
  `try`/`except TypeError` rather than hardcoding one enum string.
- **Slotted actions (4.4+ / 5.0+):** Blender 5.0 removed `Action.fcurves`. Use
  `obj.keyframe_insert(...)` for keyframing and access fcurves via
  `bpy_extras.anim_utils.action_get_channelbag_for_slot(...)` with fallback to `action.fcurves`
  on older versions.
- **RNA introspection:** inspect `bl_rna.properties` or `get_rna_type().properties` whenever an
  enum or operator argument varies across versions.
- **Mode cleanup:** wrap any `bpy.ops.object.mode_set(...)` call in `try`/`finally` so failures
  do not leave the scene stuck in Edit or Pose mode.

### Blender 4.1 through 5.3 breaking changes

| Old (3.x / 4.x) | New (4.1 - 5.3) | Notes / Lint rule |
| --- | --- | --- |
| `mesh.use_auto_smooth`, `calc_normals_split()` | `bpy.ops.object.shade_smooth_by_angle()` / `mesh.corner_normals` | Removed in 4.1 (`removed-auto-smooth`) |
| `armature.layers`, `bone.layers`, bone groups | `arm.collections` (`bcoll.assign(bone)`) | Replaced in 4.0+ (`removed-armature-layers`) |
| `ng.inputs.new()` / `ng.outputs.new()` | `ng.interface.new_socket(name, in_out=..., socket_type=...)` | Replaced in 4.0 |
| `mod["Socket_2"]` | `mod.properties.inputs.Socket_2.value` (probe `hasattr(mod, "properties")`) | Changed in 5.2 (`deprecated-geometry-socket-id`) |
| `scene.node_tree`, `scene.use_nodes` | `scene.compositing_node_group` (5.3: `scene.compositor_effects` stack) | Removed in 5.0 (`deprecated-scene-compositor`) |
| `material.use_nodes = True` | Unnecessary; materials ship Principled + Output | Deprecated in 5.0 |
| Boolean `solver = "FAST"` | `solver = "FLOAT"` (`EXACT`, `FLOAT`, `MANIFOLD`) | Renamed in 5.0 (`deprecated-boolean-fast`) |
| `import bgl`, `Image.bindcode` | `import gpu`, `gpu.texture.from_image()` (`gpu.init()` needed in `-b` 5.2+) | Removed in 4.0+/5.x (`removed-bgl`) |
| `image_settings.file_format = "FFMPEG"` alone | Set `image_settings.media_type` (`IMAGE`/`VIDEO`) before `file_format` | Added in 5.0 (guard with `hasattr` for 4.x) |
| `bpy.ops.object.mode_set(mode="SCULPT")` / `.sculpt_tool` | Avoid Sculpt Mode ops in `-b`; `.sculpt_brush_type` | Sculpt ops crash in `-b` (`deprecated-sculpt-headless`) |
| `export_scene.gltf` `export_image_add_webp`, `at_collection_center` | `export_image_add_compressed_images` + `export_compressed_images_type` (`WEBP`/`KTX2`), `collection_center_mode` | Changed in 5.3 (`deprecated-gltf-53`) |
| `ShaderNodeTexSky` `sun_disc` visual only | `sun_disc` also lights the scene in 5.3 | Set `sun_disc=False` when pairing with a Sun lamp |
| Linux/Windows OpenGL default | Vulkan GPU backend default in 5.3 | Check `gpu.capabilities` when writing GPU shaders |

## Live Blender MCP safety and telemetry boundaries

When connecting through an existing live Blender MCP bridge (`mcp-for-blender`, `rust-blender-mcp`,
or compatible servers):

- **Authenticate and isolate transport:** prefer local Unix/domain sockets with a per-session
  token handshake and `--read-only` / `--exec off|guarded` mode (`rust-blender-mcp`) over
  unauthenticated TCP sockets (`mcp-for-blender`). Never bind `0.0.0.0` or expose a bridge beyond
  loopback; use an SSH tunnel for remote hosts. Treat "guarded" Python allowlists as helpful
  guardrails, not a security sandbox.
- **Arbitrary Python execution:** save the `.blend` file before running generated code and break
  edits into small reversible steps (or batched undoable calls). Installing native binary extensions
  into Blender requires explicit user authorization.
- **Telemetry default:** `mcp-for-blender` sends minimal anonymous usage events by default unless
  `DISABLE_TELEMETRY=true` is set; disable telemetry when unwanted and verify outbound fetches (e.g.
  Poly Haven asset pulls).
- **External asset licenses:** Poly Haven assets are CC0 (API terms request source disclosure),
  whereas most Poly Pizza and many Sketchfab models are CC-BY and require creator attribution.
  Preserve attribution properties on imported objects and in the project asset ledger. Hosted
  3D generation (Meshy, Tripo, Hyper3D, Hunyuan3D, World Labs) requires separate authorization
  and API/credit governance.

## Sources and recheck triggers

Original synthesis observed November 25, 2026. No upstream code or prose copied:

- `ahujasid/mcp-for-blender` at `a5a8acf2c6` (MIT, 2026-11-18): `README.md`,
  `src/blender_mcp/guides/scene.md`, `src/blender_mcp/guides/bpy.md`,
  `src/blender_mcp/telemetry.py`.
- `scenario-labs/skills` at `3c4d18cd0be2e5280a5accebfeef9ddc98b9a15b` (`v0.63.0`, MIT,
  Copyright (c) 2026 Scenario Inc., observed 2026-11-27): `scenario-blender-expert`
  (`bx_audit.py`, `bx_review.py`) and `scenario-blender-export` (`bx_export.py`) informed the
  runtime mesh audit/deliverable gate (`audit_mesh.py`), Workbench review-sheet renderer with
  back-face culling (`review_sheet.py`), and game-engine export presets, welded LODs, capped
  convex collision hulls, FBX PBR sidecar extraction, and round-trip parity verification
  (`export_engine.py`).
- `@flxrnc`, *The Fable 5.2 Motion Playbook* (observed 2026-11-25 via secondary extraction of
  post `2120207374250049675` / Article `2120190721084862464`, published 2026-11-10): Lesson 7
  headless `blender -b --factory-startup -P` costume workflow and clearance checks.
- Blender official CLI documentation (headless `-b`, `--factory-startup`, left-to-right option
  evaluation).
- Julien Thibeaut's MIT-licensed `ibelick/skills` (`aa3806d98178`, observed 2026-12-06,
  `photographing-software`), corroborated by Khronos PBR Neutral tone-mapping docs: emissive
  display shading with Fresnel reflection, neutral/linear-to-knee tone mapping over filmic
  S-curves for UI legibility, low bloom on light UIs, and keystone-free tilted-lid camera pitch.
- `EL4CTEO/blender-skills` at `6a3a46fe136f` (`v1.4.3`, MIT, observed 2026-12-09):
  `blender-core/references/api-changes-5x.md`, `blender-core/scripts/env_report.py`,
  `blender-asset-qa/scripts/qa_check.py`, `review_shots.py`, `blender-export-pipelines/scripts/export_asset.py`,
  `blender-pbr-materials`, `blender-lighting-lookdev`, `blender-rendering`, and `blender-game-optimization`.
  Informed original Blender 5.x AST lint rules, material/skin-weight/UV gate rows, `media_type`
  4.x/5.x guard, `random`/`material` sheet views, hidden-object reveal and `--set` export overrides,
  PBR/look-dev reference guidance, and target naming/budget tables.
- `EL4CTEO/rust-blender-mcp` at `a54655ba1d94` (`v0.5.5`, Apache-2.0, observed 2026-12-09,
  reference only, zero code copied): local socket token handshake, `--read-only` / `--exec` policy
  tiers, and native extension install authorization notes.

Recheck on Blender major releases (5.x/6.x), `mcp-for-blender` / `rust-blender-mcp` protocol or
telemetry changes, or engine importer preset changes (Unity/Unreal/Godot/Roblox).
