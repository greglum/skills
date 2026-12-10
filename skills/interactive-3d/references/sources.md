# Sources and provenance

Original synthesis observed December 9, 2026. Zero external code or prose copied verbatim:

- **Meng To, *How I built Andon, a 3D smart home app for Mac* (`youtu.be/aSYzO2FGMpU` companion PDF, prompt sheet, and `andon-hero` MIT/public demo bundle, observed 2026-12-09):** verified on-demand rendering (`requestRender`, `visibilitychange` and `IntersectionObserver` pause, state replay queue), 35-light pooling + room masking, dual-JPEG HDRI sky bands, 4-tier adaptive FPS governor, temporal accumulation isolation for moving objects, WebGL2 refraction with `>6 ms` CSS glass fallback, and typed host/engine API separation.
- **`MengTo/Skills` (`6f5ed48224e2`, MIT, 2026-12-08):** `agent-skills/mac-development/build-mac-app-with-threejs`, `3d-realism-with-dream-loop`, `3d-retina-resolution`, `3d-high-resolution-textures`, `3d-wood-lighting-scorecard`, `3d-orbit-inspect-demo`, `3d-virtual-tour`, `web-design/build-threejs-scroll-worlds`, `scroll-scrubbed-object-handoff`. Informed `WKURLSchemeHandler` + nonce-guarded `ready` replay, CSS vs DPR pixel discipline, pass-ablation profiling, and single camera/scroll state ownership.
- **Three.js official documentation (`threejs.org`, MIT, observed 2026-12-09):** `WebGPURenderer` async `setAnimationLoop` init, TSL node pipelines, `SRGBColorSpace` vs `NoColorSpace` texture encoding, shadow bias/frustum tuning, and explicit GPU resource disposal.
- **`deeplethe/solid-glass` (`6e8903e494a1`, MIT, 2026-10-16):** smoky edge-finished glass legibility principle for dense AI/control HUD overlays vs refractive hero surfaces.
- **`mesh3d.gallery` & `threeui.com` (`MengTo/threeui` `68802d542807`, observed 2026-12-09):** real-time Three.js visual reference catalogs (treat per-site rights and Pro tier licenses separately).

Recheck when Three.js `WebGPURenderer` / TSL APIs or WebKit `WKWebView` WebGPU support changes materially.
