# 3D and Motion Toolchain Upgrade (Wave 1-2)

- **Date:** 2026-12-09
- **Evidence Source:** Verified baseline facts collected during Wave 1 (`~/repos/agent-3d-lab/bench/facts-2026-12-09.md`) and clean-room Wave 2 implementations (Lanes L1, L2, L3, and L7).
- **Scope:** Local 3D/motion runtime upgrades, benchmark flip-gate evaluation, read-only third-party binary audit, deterministic browser-render trial, Metal build verification, and MIT catalog integration with zero bundled third-party or GPL code.

## 1. Workstation Baseline

- **Host:** macOS `27.2.1` (`BuildVersion 26B131`), `Apple M5 Max`, `18` CPU cores (`hw.ncpu = 18`), `128 GiB` RAM (`hw.memsize = 137438953472`), Metal toolchain mounted.
- **Installed core 3D/QA binaries:**
  - `sculta 0.4.6`
  - `agentcad v0.8.5` (`uv tool`, Python 3.12 parity check passed vs `0.8.3`)
  - `@gltf-transform/cli 4.5.1` (`~/.local/bin/gltf-transform`)
  - `Blender 5.2.3 LTS` (`build date: 2026-10-22`, GPL-3.0) with `mcp-for-blender v2.2.4`
  - `vork 0.6.3` (`commit 9f2c2114e0b89b47314334dabc63cba96eab7a06; API v2`) at `~/.local/lib/vork/vork` and `~/.local/bin/vork` (kept default)
  - `vork 0.9.1` (`commit d01ba70097e6e89473ac2714335a8534a09c59c0; API v2`) at `~/.local/lib/vork-0.9.1/vork`, exposed as `~/.local/bin/vork-next` (`VORK_CACHE_DIR=~/Library/Caches/vork-0.9.1`)

## 2. `vork 0.6.3` vs `vork 0.9.1` (`vork-next`) and Blender 5.2.3 (`W1-G`)

### Binary provenance and license diff

- `vork 0.9.1` asset tarball SHA-256: `ed367fbea8288e162179807f2e7caf13783b8dcbd0c04fc7f464a2ed17e1351a`
- Codesign authority: `Developer ID Application: Nullframe, Inc. (L7DCHF42SD)` (`TeamIdentifier=L7DCHF42SD`)
- `LICENSE` diff vs `0.6.3`: single non-material wording edit on line 44 ("Separately licensed components are governed by their own licenses.")

### Interleaved 4-pass 960x720 benchmark

Source log: `~/repos/agent-3d-lab/bench/runs.jsonl`.

| Test Case | `vork 0.6.3` Warm Median (`all`) | `vork 0.9.1` Warm Median (`all`) | Warm Delta |
| --- | ---: | ---: | ---: |
| `lamp_std_previs` | `0.161s` (`0.180s`) | `0.226s` (`0.227s`) | `+40.5%` |
| `lamp_std_draft` | `0.587s` (`0.592s`) | `0.788s` (`0.792s`) | `+34.2%` |
| `lamp_std_final` | `0.588s` (`0.597s`) | `0.809s` (`0.813s`) | `+37.6%` |
| `lamp_std_path` | `0.663s` (`0.702s`) | `0.929s` (`0.958s`) | `+40.3%` |
| `glass_std_path` | `0.903s` (`0.904s`) | `1.269s` (`1.265s`) | `+40.5%` |
| `lamp_turn_48f` (48f MP4) | `4.626s` (`4.657s`) | `11.239s` (`11.247s`) | `+143.0%` (`2.43x` slower) |

### 120-frame 1080p30 orbit film and `vork 0.9.1` feature checks

- **120-frame 1080p30 orbit film** (`bench/film-120f.vork.json`, `bench/blender-film-120f.py`):
  - `vork 0.9.1` (`std/final`): `85.362s` (`film_v091_1s.png` visually matches Cycles lighting and framing)
  - `Blender 5.2.3 EEVEE` (`64` samples): `44.648s`
  - `Blender 5.2.3 Cycles` (`128` samples, Metal GPU, denoised): `458.264s`
- **2D canvas + 3D world + per-glyph shader text** (`bench/canvas-title.vork.json`):
  - `Aileron-Bold.otf` (CC0 1.0) rendered cleanly via `float4 paint(PaintContext c, Inputs i)` and nested `"composition": {"space": "3d"}`.
  - Still (`--at 0.5`): `2.146s`; 60f MP4: `18.566s`; visually legible.
- **Partial frame re-render** (`--frame-start 40 --frame-end 60`):
  - Rendered `21/120` frames in `15.313s`; FFmpeg `ssim` vs `film_120f_v091.mp4` frames `40..60`: `All:0.997738` (PASS >= `0.99`).

### Flip decision and glTF compression boundary

- **Flip decision:** Keep `vork 0.6.3` as the default (`vork` on `PATH` and `scenes/*.vork.json`). `vork 0.9.1` failed both speed flip-gate clauses (`std/final` `+37.6%` > `15%`, 48f movie `+143.0%` slower). Expose `0.9.1` side-by-side as `vork-next` with migrated scenes in `scenes/v091/` (`scenes/v063/` archived unchanged).
- **Compressed glTF rejection (`bench/vork-meshopt-check.log`):** `vork 0.9.1` (`vork-next check`) exited `3` on `trials/gltf/sculta-lamp-opt.glb` with the explicit error `glTF requires unsupported extension(s): EXT_meshopt_compression, KHR_mesh_quantization`. Film and `vork` / `vork-next` scene GLBs must stay uncompressed core glTF unless the consumer loader declares support for those extensions.

## 3. `@gltf-transform/cli 4.5.1` and `agentcad v0.8.5` (`W1-B`)

- **`gltf-transform validate`** on `~/repos/agent-3d-lab/scenes/sculta-lamp.glb` (`85,464` bytes): `0` errors, `0` warnings, `0` infos (`4` meshes, `2,404` upload vertices, `4` materials).
- **`gltf-transform optimize` (`meshopt`)** produced `~/repos/agent-3d-lab/trials/gltf/sculta-lamp-opt.glb` (`25,472` bytes, `70.2%` smaller, `0` validate errors/warnings, `2` infos). Policy: compress only copies after export for web or runtime consumers that declare the decoder; never overwrite approved scene/film originals.
- **`agentcad v0.8.5` (`uv tool`)** matched `0.8.3` exactly on `cad/lamp.py`:
  - Bounding box: `150.0 x 150.0 x 339.0` mm, volume `360577.949`
  - `mesh_validation.glb` SHA-256: `7b0b42ca4e9fb864f88cfdd37c7303fed6d89e540d6fd62fa978c7c12ef596f2`
  - Topology: `5562` triangles, watertight `true`
  - Daemon and viewer stopped cleanly after verification.

## 4. `Angelo 2.3.0` Verification (`W1-C`)

- **Artifact, install, and isolation:** Verified from DMG (`515,288,234` bytes, SHA-256 `92d09038d92e46cfea0b94237b311359f3b8f191c8d9d5bef6e0bfacbc92af88`), installed to `/Applications/Angelo.app` (`ditto`, redundant DMG deleted afterwards), offline-verified with `--background --offline-mode --version`, and kept without global MCP registration.
- **Signature and bundle metadata:** `spctl --type exec` `accepted` (`Notarized Developer ID`); `codesign --verify --deep --strict` valid; `Developer ID Application: HYPERBOND STUDIO PTE. LTD. (B876L5D532)`, Team ID `B876L5D532`, `CFBundleIdentifier studio.hyperbond.angelo`, version `2.3.0` (based on `Blender 5.3.0`, GPL-3.0, `agent_runtime 0.171.0`, `LSMinimumSystemVersion 26.0`).
- **Update-check suppression on macOS:** `managed_policy.py` reads plist files via `plistlib.loads` directly from `/Library/Managed Preferences/` and ignores `CFPreferences` / `defaults write`. Non-MDM local suppression uses `ANGELO_POLICY_FILE=~/.config/angelo/policy.json` (`{"DisableUpdateCheck": true}`; verified via bundled Python 3.13 `managed_policy.load()` and `update_check.disabled_reason()`) or `--offline-mode`.
- **Confinement and licensing decision:** External callers cannot execute tools directly, UI approval is required, and a single-instance lock bars swarm automation. Because Angelo is GPL-3.0, zero Angelo code was copied into catalog skills (static read-only inspection of `managed_policy.py`, `policy_files.py`, and `update_check.py` documented macOS update-policy behavior only).

## 5. `HyperFrames 0.10.29` Local CLI Trial (`W1-D`)

- **Install and telemetry:** Installed `hyperframes@0.10.29` (Apache-2.0) in `~/repos/agent-3d-lab/trials/hyperframes/`. `lint demo` passed (`0` errors/warnings). Telemetry was suppressed via `HYPERFRAMES_NO_TELEMETRY=1` and `DO_NOT_TRACK=1`.
- **Nested sandbox vs direct execution:** Running inside `/usr/bin/sandbox-exec` failed Chromium's Seatbelt sandbox (`sandbox_apply: Operation not permitted`, `1.31s`). Running the identical isolated environment directly in a coordinator full-access shell with `CHROME_PATH` pinned to Playwright `chromium_headless_shell-1248` (`chrome-headless-shell`) succeeded cleanly (`--no-browser-gpu`, SwiftShader WebGL).
- **Bit-exact determinism and QA:**
  - `out1.mp4`: `real 9.41s`, render `8.6s`, `1.7 MB`
  - `out2.mp4`: `real 8.92s`, render `8.3s`, `1.7 MB`
  - `ffmpeg` `framemd5` diff across all `150` frames: `0` differing lines
  - `probe_export.py`: passed (`1920x1080`, 30 fps, H.264, `yuv420p`, `faststart`)
  - `check_motion.py --check-cut-blinks`: passed (`0` freezes/blinks)
  - `check_dynamism.py`: passed (`overall_still_share 0.3445`)

## 6. `TRELLIS.2` via `sanchez-kim/trellis-silicon` Stage 0 (`W1-E`)

- **Scope gate:** Stage 0 only (zero model weights downloaded, zero `hf auth login`, zero DINOv3 license acceptance). Stage 1 remains gated on explicit operator approval.
- **Pinned revisions:**

| Repository | Pinned Commit SHA |
| --- | --- |
| `sanchez-kim/trellis-silicon` | `eaae74ab54e355653c4ab8cc10c27e7461857564` |
| `TRELLIS.2` | `75fbf0183001ed9876c8dbb35de6b68552ee08bd` |
| `mtlbvh` | `fe6660bdb7de5a12ea00bd96df2e21bdcbdd40b1` |
| `mtldiffrast` | `db3186be168a495f43ea095f7311a18a4de0a74c` |
| `mtlgemm` | `c2e5d3fa15152bc4aef65773cab1ded5a1855d38` |
| `mtlmesh` | `5e6749356ba39b15489c99487f55840d49923da7` |
| `trellis2-apple` | `6055b868734af6e12769d229d90580e775fae9f0` |
| `utils3d` | `9a4eb15e4021b67b12c460c7057d642626897ec8` |

- **Build and test verification:** `uv venv --python 3.12` (`Python 3.12.13`) created the environment, and `setup.sh` installed `torch 2.12.1` (`mps_available: True`) and built all 5 Metal extensions (`mtlbvh`, `mtldiffrast`, `cumesh`, `flex_gemm`, `o_voxel` all `OK`). `pytest tests/` reported `152 passed` in `4.43s`. Re-running the patcher was cleanly idempotent.

## 7. Wave 2 Clean-Room Catalog Implementations (L1, L2, L3)

Zero third-party packages, binaries, shaders, or GPL Angelo code were added to `skills/`.

- **L1 (`skills/motion-film/scripts/check_scene_contract.py`):** Original Python stdlib-only scene-contract validator. Separately in the local workstation lab (`~/repos/agent-3d-lab/scripts/vork-contract.mjs`, outside `skills/`), a Node ESM extractor reads declared glTF `POSITION` bounds per the Khronos glTF 2.0 specification. Film pipelines keep approved GLBs in uncompressed core glTF unless the loader declares `EXT_meshopt_compression` and `KHR_mesh_quantization` support (grounded in the `sculta-lamp.glb` `85,464` -> `25,472` bytes optimization and `vork-next 0.9.1` exit `3` rejection).
- **L2 (`skills/blender-scene/scripts/silhouette_holes.py`, `skills/blender-scene/scripts/dump_scene_contract.py`):** Clean-room MIT scripts (`silhouette_holes.py` uses Python stdlib `zlib`, `struct`, `json`, and `argparse` for standalone PNG inspection plus optional Blender `bpy` `--dump-alpha`; `dump_scene_contract.py` uses Blender `bpy` and `mathutils`) with zero third-party code and zero GPL Angelo code.
- **L3 (`skills/interactive-3d`, `skills/match-visual-target`, `skills/produce-film`):** Clean-room tool-neutral guidance wiring schema 1 scene-contract checks (`check_scene_contract.py` with explicit `hero`/`title` roles and explicit limits/safe zones), uncompressed core glTF handoff rules for film renderers, and "no declared limit means no verdict" across visual/alpha checks (`match-visual-target`, `interactive-3d`, `produce-film`).
