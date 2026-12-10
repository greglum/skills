# Material and mechanism shots

Read when a film calls for tactile materials, procedural shaders, deforming geometry,
cutaways, or a 3D product close-up. Keep the existing renderer, scene contract, and export
pipeline. This reference guides shot construction; it supplies no renderer, physics engine,
material library, or proven quality level.

## Choose the shot's job

Write what the viewer should understand before choosing an effect. A material close-up can
establish the identity of a physical product. A cutaway can explain a mechanism. A staged
separation can illustrate a handoff. A decorative finish cannot establish product behavior,
security, speed, or a measured outcome. Keep real UI and data as sourced evidence; label
physical metaphors as illustrative where confusion is likely.

Use a shared visual grammar across a series: scale, lighting direction, camera perspective,
material roles, type, and sound. Vary the meaningful action by film. Metallic foil suits some
subjects; matte paper, glass, or simple diagram geometry may explain others better. Keep
one focal action legible at the intended viewing size. Captions and important UI text should
remain crisp and readable outside highly reflective, moving surfaces.

**Ready:** each proposed 3D shot has a communication purpose and a source or declared metaphor.

## Qualify an imported mesh

For an image-generated or downloaded prop, distinguish geometry, textures, rig and animation.
A successful mesh export establishes only the stages that ran. For image-conditioned
coarse-to-fine refinement, confirm the coarse mesh and reference image depict the same object.
Save each intermediate coarse mesh, reference image and preprocessing. When isolating
refinement, hold those inputs fixed; vary only the refiner or setting being compared.
For end-to-end comparisons, preserve each run's coarse mesh instead of requiring identical
coarse inputs. Check global structure before refinement: structural errors may persist.
For single-image reconstruction, unseen surfaces may be plausible completions. Save the
selected asset and its generator/weight revision and input identity in the existing asset
ledger. Apply the production rights checks (`references/production.md`) before use.

### GLB handoff

- Deliver glTF 2.0 GLB in Y-up metres. Record the source, scale, pivot, required extensions,
  and any external files the asset needs. Check required extensions in the target loader.
- Require zero errors from the project's glTF validator. If installed, `@gltf-transform/cli`
  provides `gltf-transform validate <asset.glb>` and `gltf-transform inspect <asset.glb>`.
  Keep the inspect counts for meshes, uploaded vertices, and materials with the asset record.
  The local `python3 -B -I scripts/inspect_glb.py <asset.glb>` adds an inventory of extensions,
  images, skins, morph primitives, and animations. Its `INSPECTED` status covers metadata only.
- Keep the approved film and render assets in core glTF unless the target loader explicitly
  supports the required decoder. Compress a copy. A tested lightweight local renderer rejected
  `EXT_meshopt_compression` and `KHR_mesh_quantization` together even though validation passed.
  Record the loader and version, then recheck compatibility after changes.
- Keep the project's renderer. Use a local 3D routing skill for binary selection and commands
  when one is present.

Import it into the target scene and check scale, orientation, origin, silhouette, normals,
material and texture bindings, and geometry cost under the shot's actual camera and light.
For image-conditioned assets, check shot-visible views beyond the input image. Record any
normalization and restore the intended scene scale. An extraction-grid label is not a
triangle count or render budget; inspect the exported mesh and measure the moving shot.
For a deforming subject, test the required rig and pose range; a rigid prop needs no rig.
Render the shortest motion that exposes the needed rotation, contact or deformation before
reusing the asset across a series. Keep any repair and the accepted asset with the scene.

**Ready:** the imported asset supports its assigned shot, including required motion and the
existing measured render budget. Geometry generation alone does not establish that result.

## Check framing before rendering

Export or author a schema 1 JSON contract from the intended shot. Run this from the skill
folder and keep the JSON report with the shot. Pass `-` or omit the path to read from stdin.

```sh
python3 -B -I scripts/check_scene_contract.py <contract.json
```

- Set `schema` to `1`, `frame` to `{width, height, fps}`, and `up` to `Y` or `Z`.
- Each `cameras` entry needs a unique `name`, `focal_mm`, `sensor_mm`, `sensor_fit`, and
  `keys` of `{t, position, target}`. Use an unshifted perspective camera with world up.
  Supply `sensor_mm` for the fitted axis: Blender and vork read `sensor_width` for `AUTO` and
  `HORIZONTAL`, and `sensor_height` only for `VERTICAL`. `HORIZONTAL` fits width, `VERTICAL`
  fits height, and `AUTO` fits width in landscape and height in square or portrait frames.
- Each `subjects` entry needs a unique `name`, an optional `camera` (may be omitted or `null`
  when one camera exists), a `role` (`hero`, `title`,
  or `support`), and `keys` of `{t, bbox_min, bbox_max}`. Use world-space axis-aligned
  bounds that enclose the subject at each key. Bake deformations or non-linear motion to keys.
- Keys use strictly increasing seconds from zero or later. The gate samples output frame
  times from zero through the last key and every authored key. It interpolates linearly
  and holds track endpoints.
- Set only the reviewed `limits` (`pitch_deg` and `focal_mm` as inclusive `[min, max]`,
  `max_screen_speed` as a nonnegative number) and `safe_zones` (`action` for hero and `title`
  for title). Each safe zone is a centered fraction of both dimensions, such as `0.90`.

Read the report for camera pitch and focal length, subject bounds in normalized coordinates
with origin at the top left, and the smallest centered frame fraction containing the projected
corners. Screen speeds are peak corner and center displacement per second in normalized frame
coordinates. A point needs positive depth at both samples to contribute a speed measurement.
`behind_camera` counts corners at or behind the camera plane across samples. Exit `0` is PASS,
`1` is FAIL, and `2` means invalid input. The report gives metric verdicts only for declared
limits and zones with measurements; behind-camera corners fail that role's declared safe zone,
and undeclared limits emit no verdict. Missing measurements use `null`.

**Ready:** the geometry gate passes. Review the rendered shot for occlusion, lighting, text
legibility, and motion between samples.

## Convert interaction into authored time

Replace live pointer input with a recorded or authored path in scene time. Name contact,
load, release, recoil, and settle cues and derive camera, geometry, masks, and sound from
those cues. Trigger a simulated release at an explicit timeline event. Never let a browser
wall clock or the order of render-worker visits decide when the object breaks.

Prefer an analytic deformation or keyed pose when it provides the requested visible behavior.
For history-dependent motion, follow `references/simulations.md`. A deforming mesh's
checkpoint must also preserve its topology, active constraints and break events; positions
alone cannot reconstruct a tear. A texture-only wipe cannot stand in for physical separation.
Keep shadow deformation and cutouts consistent with the beauty pass, and match color management
across composited layers.

For procedural sound, follow `references/narration.md` (Produce and time the audio).
Keep contact, release and settle cues on the same timeline as the encoded audio.

**Ready:** repeated and out-of-order requests produce the same intended shot state and cues;
the encoded audio path is explicit.

## Prove a representative moving shot

Apply the existing production brief and difficult-shot gate. Make a style frame, then render
a short action at the final aspect ratio, fps, and a representative delivery resolution.
Inspect contact, maximum deformation, separation, payoff, and the transition into the next
scene. Check silhouette, occlusion, stable shadows, material response, readable holds, and
whether sound reinforces the picture without masking speech.

Fine glitter, guilloche, dot grids, and thin fibers can shimmer, alias, or disappear after
encoding and platform downscaling. Inspect consecutive frames and the encoded clip at actual
viewing size. Reduce spatial frequency or specular contrast before adding more samples.
Test motion blur and temporal samples with seekable state; they evaluate intermediate times.
Do not make the production export depend on live diagnostic overlays.

Measure final-profile render cost on this shot before committing the series to the effect.
Time one representative frame in each candidate engine first; GPU rasterization and CPU path
tracing can differ by orders of magnitude. Keep the successful clip as a visual reference with its source and settings. If the effect
misses the deadline or readability budget, use a simpler authored version with the same
meaning and check it again. A software-rendered export can behave differently from the
interactive GPU preview; confirm the actual export environment.

**Ready:** the encoded moving shot meets the brief and fits the measured render budget.

## Use near a release

For a series releasing soon, start with one representative shot in the existing project.
Choose the highest-value uncertainty and prove it before spreading the treatment. Reuse the
validated lighting/material setup where it fits; avoid a pipeline migration for an accent.
Keep each film's evidence, story, and UI demonstrations intact. Add a second advanced effect
only when it contributes a distinct idea and the delivery budget supports it.

Deliver the source, reference frames, encoded test, measured cost, and the fallback with the
normal film handoff. Professional acceptance comes from coherent art direction, truthful
content, clean joins, readable type, stable encoding, and checked sound. An engine name,
shader count, or unreviewed still cannot establish that outcome.

## Sources and refresh

Original synthesis prompted by the supplied ticket brief and the user's near-term film-series
request, October 25, 2026. No source prompt, shader, rig, or media copied. The specific planned
film briefs and runtime remain uninspected until identified.

- [Remotion flickering](https://www.remotion.dev/docs/flickering), Multi-threading issue and
  Why Remotion works this way; [random](https://www.remotion.dev/docs/random), deterministic
  seed and multi-thread discussion. Living docs observed October 25, 2026; reuse rights
  not established. These corroborate frame-order independence, not a mandatory renderer.
- [OfflineAudioContext](https://developer.mozilla.org/en-US/docs/Web/API/OfflineAudioContext),
  MDN contributors, definition and startRendering; living page observed October 25, 2026.
  Documents offline buffer generation; it does not supply a film encoder or timeline mixer.
- [XPBD](https://matthias-research.github.io/pages/publications/XPBD.pdf), Macklin, Müller,
  Chentanez, 2016, Introduction and §2, supports fixed simulation assumptions. Baking,
  checkpoint contents, and shot gating above are our engineering synthesis.
- Three.js [shadow materials](https://threejs.org/docs/pages/Object3D.html) and
  [color management](https://threejs.org/manual/pages/color-management.html), living pages
  observed October 25, 2026. Check the installed version before implementation.

Recheck when the destination's renderer, sampling, solver, aspect ratio, codec, or delivery
platform changes. No film render, listening pass, or paired skill evaluation was run here.

## Imported-asset evidence

The offline inventory was added November 2, 2026, after inspecting Scenario Inc.'s MIT
[export toolkit](https://github.com/scenario-labs/skills/blob/7f4b801c7248d51b093ec365aceb114bd06139e6/skills/dcc/blender/scenario-blender-export/scripts/bx_export.py),
`glb_summary`. The local implementation is original, dependency-free and read-only. Its
container parsing follows [glTF 2.0, section 4](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#glb-file-format-specification);
the [Khronos validator](https://github.com/KhronosGroup/glTF-Validator) documents the broader
validation it does not replace. Living references observed that date, reuse rights not
assessed; no copied code or media. Synthetic CLI checks ran; Blender/engine import and
blind/control evaluation did not. Recheck on format, loader or inventory changes.

The imported-mesh checks are original synthesis, observed October 27, 2026. No upstream
code, prompt, mesh or media is copied. Hunyuan3D-2's
[minimal example](https://github.com/Tencent-Hunyuan/Hunyuan3D-2/blob/f8db63096c8282cb27354314d896feba5ba6ff8a/minimal_demo.py)
creates shape, then texture, then exports GLB; it does not demonstrate a rig or an animated
shot. Its custom Tencent community license and individual file notices need review for the
selected use. The independent Khronos
[glTF schema](https://raw.githubusercontent.com/KhronosGroup/glTF/main/specification/2.0/schema/glTF.schema.json)
separates meshes, materials, skins and animations. It corroborates those distinct components,
not the quality of a generated asset. Living schema, redistribution rights not assessed.
Recheck on generator, format, importer or shot changes. No mesh generation, scene import or
paired skill/control evaluation was run for this refinement.

Hi3D v1.0 supplies the coarse-refinement example behind this clarification:
[pipeline](https://github.com/hi3d-official/Hi3Dv1.0/blob/13657ad09afaa92e350b461a1cd66399e44a59c4/docs/pipeline.md),
[reproduction](https://github.com/hi3d-official/Hi3Dv1.0/blob/13657ad09afaa92e350b461a1cd66399e44a59c4/docs/reproduction.md),
and [scope](https://github.com/hi3d-official/Hi3Dv1.0/blob/13657ad09afaa92e350b461a1cd66399e44a59c4/README.md#scope-and-reproducibility).
Observed October 27, 2026. Geometry only; its custom Hi3D license covers specified code and
weights, excludes sample media, and treats standalone outputs separately. No code or assets
are reused. Independent [glTF sections 3.4 and 3.7](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html)
define scene units and mesh primitives separately. The portable checks above are original
synthesis, not a requirement to use Hi3D or its hardware. Recheck on input, generator, terms,
format or scene changes; generation and paired behavioral proof remain unrun.
