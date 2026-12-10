# Motion, Design, Audio, and 3D Suite Expansion

- **Date:** 2026-12-09
- **Catalog Base:** `50673b72717f166d50f258f4083afeaf24286c58` (115 skills prior to this expansion -> 118 skills)
- **Council Decision:** 3-family Jedi Council (`gpt-6.2-sol`, `claude-opus-5-5`, `gemini-4-neon`) unanimously converged on **`focused-specialists-no-router`** (Condorcet winner, rejecting an automatic meta-router to avoid cross-harness collisions and `packs.json` companion explosion).

## 1. Inspected sources

| Resource | Revision & license | Scope evaluated | Disposition |
|---|---|---|---|
| Meng To tutorial (`youtu.be/aSYzO2FGMpU`, companion PDF, prompts, `threeui-hero` bundle) | Public walkthrough (observed 2026-12-09) | Native macOS Smart Home 3D shell, settled idle rendering, WebM/MP3 UI earcons | Informed `interactive-3d` (zero-idle-frame & SwiftUI/WKWebView bridge) and `sound-design` restraint rules |
| `MengTo/Skills` | `6f5ed48224e2` (2026-12-08, MIT, 277 skills) | Mac development, 36 3D skills, media/video/workflow packs | Keep full 277-skill repo as external reference library; adapt WKWebView bridge, idle-frame invariant, monotone word retiming (`retime_words.py`), decoded PTS cadence + faststart (`probe_export.py`), 3-state progress captures, and rubric checks |
| `achimala/dream-loop` | `9bddb901f7d0` (2026-09-09, MIT, 13 files) | Target-image visual iteration workflow and helpers | Adapt fixed-capture convergence, fresh blind dual judging, blind X/Y pairs, and plateau detection into portable `match-visual-target`; **reject** unauthenticated localhost `preview-server.py` and auto-spend `fal-batch.mjs` |
| `EL4CTEO/blender-skills` & `EL4CTEO/rust-blender-mcp` | `6a3a46fe136f` (`v1.4.3`, MIT, 198 files, 28 skills) & `a54655ba1d94` (`v0.5.5`, Apache-2.0) | Blender 4.x/5.x API deltas, QA checks, look-dev, exporter, MCP security | Fix 3 local bugs in `blender-scene`; add 8 Blender 4.1-5.3 AST lint rules, 8 material/skin/UV gate checks, export staging/`--set`/triangulation fixes, and `lookdev-and-pbr.md`; keep npm installer and `rust-blender-mcp` outside default toolchain |
| `Leonxlnx/earshot` | `7a7f7c5c70d4` (`v1.0.0`, MIT, 2026-11-20) | CPU sound synthesis, role kits, acoustic/spectrogram QA | Create automatic `sound-design` with stdlib WAV + FFmpeg `audit_audio.py`, role cue timing (`onset`/`peak`/`end`), CC0/CC-BY clearing checklist, and opt-in loudness/LRA/silence checks in `motion-film`; enforce explicit warning against bare `pip install earshot` (PyPI name collision) |
| `deeplethe/solid-glass` | `6e8903e494a1` (2026-10-16, MIT) | Smoky frosted edge-legibility glass tokens | Add to `web-app-design/references/resource-index.md` and cite for HUD overlay contrast vs refractive WebGL optics |
| `mobbin.com`, `mesh3d.gallery`, `threeui.com` (`MengTo/threeui`) | Observed 2026-12-09 (`68802d542807` MIT/Pro) | UI flow connector and Three.js discovery catalogs | Document Mobbin official OAuth MCP (`api.mobbin.com/mcp`, Pro+) and Team+ REST API (omit `/designcode` referral wall); list `mesh3d.gallery` and `ThreeUI` in `resource-index.md` with per-item license warnings |
| `morluto/rea` | `2cf101c41413` (`v7.0.0`, MIT, 2026-12-09) | Binary/CDP reverse-engineering harness | **Reject** from media/3D design catalog: no shader extraction and runs outside standard sandbox boundaries |

## 2. Catalog architecture changes

1. **New automatic specialists (`skills/` + `packs.json` + `.claude-plugin/marketplace.json`):**
   - `interactive-3d` (`design-and-motion`): real-time Three.js, React Three Fiber, WebGL/WebGPU scenes, zero settled idle frames, DPR/GPU budgets, Playwright WebGL verifier (`check-webgl-browser.mjs`, wired into `scripts/test_browser_checks.py`), and conditional `references/macos-wkwebview-bridge.md`.
   - `match-visual-target` (`design-and-motion` + `film-and-content`): locked target-image convergence, fixed capture contract, fresh blind dual judging, blind X/Y tiebreakers, and plateau detection via stdlib `scripts/target_loop.py`.
   - `sound-design` (`design-and-motion` + `film-and-content`): procedural and cleared-stem UI earcons, interactive 3D cues, SFX kits, and stdlib WAV + FFmpeg loudness/spectrogram auditor `scripts/audit_audio.py`.
2. **Owner fixes & upgrades:**
   - `blender-scene`: `media_type` 4.x/5.x `hasattr` guard, `--python-exit-code 1` in commands, atomic staged export + `"FINISHED"`/size check + hidden-object reveal/restore, 8 Blender 5.x AST rules in `lint_bpy.py`, 8 material/weight/UV gates, `random`/`material` review sheet modes, and `references/lookdev-and-pbr.md`. Note: Unreal `FBX_SCALE_NONE` vs `FBX_SCALE_UNITS` remains flagged for a live Unreal import check.
   - `motion-film`: opt-in `--fail-on-silent`, `--min-lufs`/`--max-lufs`, `--max-lra`, and `--check-silence` in `check_motion.py`; opt-in `--check-cadence` and `--require-faststart` in `probe_export.py`; monotone LCS word-anchor retiming (`scripts/retime_words.py`).
   - `produce-film` (explicit-only), `web-app-design`, `write-swift`, `animate`, `loop-engineering`: updated optional stages, `resource-index.md`, 3-state progress captures, and concise cross-skill routing pointers; tightened frontmatter descriptions across the 10 directly affected media/loop skills to deliverable triggers plus domain-family exclusions.

## 3. Verification and open checks

- Verified after edits: unit/runtime tests for `blender-scene` (19 tests including Blender 5.2.3 headless), `interactive-3d` (2 Node + 3 `test_browser_checks.py`), `match-visual-target` (3 tests), `sound-design` (3 tests), `motion-film` (45 Python + 2 Node tests), `scripts/check_comments.py`, `inspect_skill.py`, and full `scripts/verify.sh` + `install.py --dry-run`.
- Remaining manual / behavioral checks outside source verification: live Unreal FBX import scale check (`blender-scene`), real Chromium GPU/WebGPU/WKWebView runtime exercise (`interactive-3d`), and fresh multi-harness prompt routing A/B evals (`/harden-skill`) across all revised descriptions.
