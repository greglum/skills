---
name: interactive-3d
description: >-
  Build, optimize, or verify real-time interactive 3D web apps and scroll scenes in Three.js,
  React Three Fiber, WebGL, or WebGPU, including hybrid macOS SwiftUI WKWebView wrappers. Not for
  Blender asset authoring (blender-scene), 2.5D PNG parallax (parallax-story), DOM UI layout
  (web-app-design), or video renders (motion-film, code-film).
compatibility: >-
  scripts/check-webgl-browser.mjs requires Node.js 18.13+ and Playwright with bundled Chromium or
  CHROME_PATH (never installed Google Chrome). Native macOS WKWebView verification requires Xcode
  and Swift on macOS. Report unavailable runtimes explicitly instead of guessing pass states.
---

# Interactive 3D

Build responsive, resource-bounded real-time 3D web experiences and hybrid macOS 3D shells that
deliver smooth interaction without burning idle GPU. Preserve repository dependencies and existing
state owners; installing a runtime or committing requires user authorization.

## 1. Bind deliverable, renderer, and host contract

- Record the target surface (standalone web scene, embedded product hero, scroll 3D world, or
  native macOS SwiftUI + `WKWebView` wrapper), installed 3D stack (Three.js, React Three Fiber, or
  raw WebGL/WebGPU), target devices, and interactive controls. If the environment ships a local
  3D routing skill, consult it when choosing between 3D authoring paths or previewing assets in a
  lightweight local renderer.
- Default to **WebGL2** for cross-browser portability (`WKWebView`, mobile, desktop). Choose
  **WebGPU (`three/webgpu` + TSL)** only when target browsers and a measured feature/performance
  need justify it; initialize asynchronously via `renderer.setAnimationLoop()` and keep a
  WebGL2/static fallback tested separately.
- Separate boundaries cleanly: route Blender prop/rig/look-dev authoring to `blender-scene`
  (accepting Y-up metres `.glb` assets), 2.5D PNG scroll storytelling to `parallax-story`, DOM
  surfaces to `web-app-design` (consult its `tactile-3d` notes for tearing/cloth physics), and
  rendered films to `motion-film` (running `motion-film`'s pre-render scene-contract check before
  final footage encodes whenever camera or subject trajectories hand off to rendered video).
- When hosting the 3D scene inside a native macOS SwiftUI/AppKit app, read
  [macOS WKWebView 3D bridge](references/macos-wkwebview-bridge.md) first and coordinate Swift
  concurrency with `write-swift` and startup latency with `half-bounce-launch`.

Done when renderer choice, host architecture, and target devices are recorded.

## 2. Design the contract and controls before shading

- **Single shared contract first:** write one typed JSON message/event contract (`setState`,
  `select`, `focus`, `setTimeOfDay`, `resize`, `dispose`, `ready`, plus user interaction events)
  separating the 3D engine from the UI layer (or Swift host) so UI and 3D work stay decoupled
  with disjoint file ownership. Keep demo data loadable offline without hardware or backend.
- **One state owner:** keep one owner for camera presets, tour stops, scroll progress, or object
  inspection transitions so controls, keyboard navigation, and hover/click handlers never fight.
- **Visual restraint and readability:** prefer direct inline 3D scene controls and compact
  anchored overlays over wide permanent sidebars. Use smoky edge-finished glass (`solid-glass`
  model) for text-heavy HUD panes; reserve WebGL optical refraction for explicit hero effects with
  an automatic FPS/cost fallback (`>6 ms` capture cost or context loss -> CSS glass).
- For visual polish against a locked concept or Blender look-dev render, hand off to
  `match-visual-target`. For interactive UI/3D tactile audio, hand off to `sound-design`.

Done when the engine/UI contract, state owner, and fallback controls are defined.

## 3. Enforce zero-idle-frame and GPU discipline

Read [runtime budgets and shader checklist](references/runtime-and-budgets.md) before tuning
passes, textures, or post-processing.

- **On-demand rendering (0 idle frames):** avoid runaway `requestAnimationFrame` loops when the
  scene is static. Drive renders through `requestRender()` invalidated by pointer/keyboard input,
  active tweens, simulation steps, or host messages; immediately pause `rAF` and timers on
  `document.hidden`, occluded `IntersectionObserver`, and macOS window resignation.
- **Separate CSS pixels from framebuffer pixels:** cap `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))`
  (or adaptive tier `1`/`1.5`/`2`), size shadow maps and half-res passes intentionally, and profile
  1x vs 2x cost from the same camera pose rather than judging vertex count alone.
- **Color space, shadows, and accumulation:** keep renderer output and albedo/color textures in
  `SRGBColorSpace` and normal/roughness/metalness/AO maps linear (`NoColorSpace`). Tune
  `shadow.bias`/`normalBias` and tight shadow frustums; isolate dynamic moving actors or cap
  temporal history around moving bounding rects so shadows do not trail.
- **Explicit disposal & fallback:** dispose every geometry, material, texture, render target, and
  renderer on unmount; handle `webglcontextlost`/`webglcontextrestored`; keep keyboard, touch, and
  `prefers-reduced-motion` alternatives usable.

Done when idle rendering stops at rest, resources clean up, and reduced-motion works.

## 4. Verify in a real browser (and separately on native WebKit)

Run the bundled Playwright WebGL/idle-frame verifier (never pointing `CHROME_PATH` at installed
Google Chrome):

```sh
node <interactive-3d>/scripts/check-webgl-browser.mjs /path/to/playwright/index.mjs http://127.0.0.1:4173 ./evidence --idle-ms=600 --max-idle-frames=0
```

- Confirm zero `pageerror` / console errors, active WebGL/WebGPU context creation, non-blank
  rendered `<canvas>` pixels, and idle frame count within `--max-idle-frames` once settled.
- Test forward, reverse, direct seek, resize, context loss, and reduced motion for camera/scroll
  scenes; verify per-pass cost via single-pass ablation when debugging heavy shaders.
- **Strict surface separation:** Chromium or SwiftShader verification never proves Apple Silicon
  frame pacing or native macOS `WKWebView` / WebKit GPU behavior. Mark WebGPU or native WebKit
  verification separately (and report `UNAVAILABLE` whenever a headless GPU context is missing).

Done when required source checks and browser/host probes pass or unverified limits are recorded.

## GLB handoff contract

- **Y-up metres and zero-error validation:** accept `.glb` assets in Y-up metres with applied
  scale and explicit pivot/origin metadata; when a glTF validator (such as optional
  `@gltf-transform/cli`) is installed, require `0` validation errors before wiring an asset into
  the scene.
- **Preserve inspection metrics:** keep geometry, material, and texture inspection metrics (mesh
  count, triangle and GPU upload vertex counts, material count, texture dimensions, and bounding
  extents) attached to the handoff instead of judging runtime cost from file size alone.
- **Compress copies only when decoders are declared:** compress separate copies with `meshopt`,
  `draco`, or `ktx2` only when the target WebGL/WebGPU loader declares and registers the matching
  decoder. Never overwrite approved uncompressed source exports; lightweight local renderers and
  film pipelines often reject compressed glTF extensions and require uncompressed core glTF.
- **Trajectory handoff to rendered footage:** when web Three.js/R3F camera paths, tour stops, or
  subject trajectories hand off to rendered video in `motion-film`, write the `schema: 1` scene
  contract JSON directly from the web scene with `"up": "Y"` (use `blender-scene`'s
  `dump_scene_contract.py` only when the source scene is `.blend`), assign explicit `hero` or
  `title` subject roles and explicit `safe_zones` or `limits` ("no declared limit means no
  verdict": empty `checks` is measurement-only, not a pass), and validate with
  `check_scene_contract.py` before final encodes for framing, `pitch_deg`, `focal_mm`,
  `max_screen_speed`, and behind-camera corners.
