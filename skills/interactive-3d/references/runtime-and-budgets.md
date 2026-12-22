# Interactive 3D runtime budgets, lighting, and scroll checklist

Read this reference when structuring Three.js / React Three Fiber scenes, lighting, scroll
worlds, or GPU performance governors.

## 1. Frame pacing, quality tiers, and draw-call budgets

- **Measured zero-idle invariant:** verify via DevTools Performance or `check-webgl-browser.mjs
  --max-idle-frames=0` that a settled scene schedules zero `requestAnimationFrame` callbacks and
  wakes immediately with replayed state on input, visibility resume, or host command.
- **Adaptive hardware tiers:** when shipping rich scenes across desktop and laptops, support
  progressive tiers (`low` / `medium` / `high` / `ultra`) gating pixel ratio (`1.0` to `2.0`),
  foliage/instanced density, shadow resolution, glass blur taps, and optional temporal refinement.
  Step down cleanly on sustained frame drops; step up only after sustained headroom while idle.
- **Geometry & instancing:** merge static shared-material parts (`mergeGeometries` or instanced
  meshes) and keep per-asset web prop budgets realistic (`1k-10k` tris props, `10k-30k` hero,
  `1-2` materials per asset, `<= 2048` textures). Remember UV/hard-edge splits multiply GPU
  vertex counts 1.5-3x over Blender triangle counts.
- **Texture residency & loaders:** compress separate copies with `meshopt`/`draco` and
  WebP/`ktx2` textures only when the target WebGL/WebGPU loader declares the matching decoder
  (never overwrite approved uncompressed source `.glb` exports); decode off the main thread when
  needed; preserve geometry, material, and texture inspection metrics and report transfer bytes
  and resident GPU textures/targets separately from vertex count.

## 2. Lighting, tone mapping, shadows, and WebGPU migration

- **Color management:** use `THREE.SRGBColorSpace` on renderer output and albedo/emissive maps;
  use `THREE.NoColorSpace` (linear) on normal, roughness, metalness, AO, and height maps. Match
  Look-dev neutral targets with `THREE.NeutralToneMapping` (`Khronos PBR Neutral`) or
  `THREE.AgXToneMapping` rather than distorting UI hues under aggressive contrast curves.
- **Pooled lighting & room isolation:** on scenes with many lights (>8-12), pool active WebGL
  shadow-casting lights by priority/visibility instead of overflowing shader uniforms; use tight
  shadow camera bounds (`near`/`far`) and tune `shadow.bias` / `shadow.normalBias` per light.
- **Moving actors & temporal accumulation:** if using multi-frame accumulation AA or soft-shadow
  jitter, render fast-moving actors in a post-accumulation overlay pass with dedicated shadow
  decals or cap temporal history length inside projected moving bounding boxes so shadows never
  streak across frames.
- **WebGPU (`three/webgpu`):** avoid mixing legacy `EffectComposer` GLSL passes (`onBeforeCompile`)
  with `WebGPURenderer`; author cross-backend shaders with TSL nodes, replace `EffectComposer`
  with node `RenderPipeline`, and verify both WebGPU and WebGL2 fallback paths.
- **Zero-HDRI procedural look-dev:** when external `.hdr` probes are absent or bloated, build studio
  softbox reflections with `PMREMGenerator.fromScene` (explicitly disposing the temporary scene,
  softbox meshes/materials, and `PMREMGenerator` right after generation), drive `paper`, `concrete`,
  and `brushed` roughness/bump `<canvas>` textures with deterministic seeds marked linear
  (`THREE.NoColorSpace`), batch repeating architectural trim via `InstancedMesh`, project anchored
  2D HUD callouts cleanly with `Vector3.project(camera)`, and dispose every geometry, material,
  texture, render target, and renderer on unmount. Reserve `preserveDrawingBuffer: true` strictly
  for offline frame-capture harnesses; leave it off in live interactive web scenes.

## 3. Scroll worlds, cameras, and optical glass checks

- **Scroll-world invariants:** keep one persistent scene world driven parametrically by native
  scroll position (`[0, 1]`), decoupling scroll smoothing from scene state. Test forward scroll,
  reverse scroll, direct anchor seek, dead-center hero landing, resize, and semantic DOM/text
  fallback when reduced motion or no-WebGL is active.
- **Object inspection & tour stops:** freeze background hover highlights during active pointer
  drag, separate inspection overlay passes cleanly, and restore the exact authored camera/object
  pose, focus, and scroll position on exit or `Escape`.
- **Optical refraction & glass UI:** test refractive/glass shaders diagonally across high-contrast
  bright and dark seams at 1x and 2x DPR; keep readable text and native interactive elements on
  a separate layer with measured WCAG contrast over the fallback pane.
- **Pass ablation debugging:** when lighting/shader quality stalls or costs spike, lock camera and
  exposure, disable one render pass at a time, and measure both frame ms and region color delta.
