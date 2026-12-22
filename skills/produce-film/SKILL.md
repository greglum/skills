---
name: produce-film
description: >-
  Coordinate end-to-end film production across direction, custom 3D/SVG/SFX/music assets,
  code-film or motion-film builds, grades, overlays, cutdowns, and covers. Explicit only
  (/produce-film or $produce-film). Never auto-invokes distribution-draft. Arguments: scope
  (full, assets-and-film, film-only, repurpose, plan-only), max-workers=N.
disable-model-invocation: true
compatibility: >-
  Requires motion-film. Optional stages use creative-direction, blender-scene, svg-illustration,
  sound-design, music-production, code-film, video-color-grade, text-overlay,
  repurpose-long-video, and thumbnail-production when installed. Uninstalled companions stay
  unavailable or blocked; never installs, commits, publishes, or authorizes paid takes.
---

# Produce film

Invocation guard: run only when the user explicitly names `/produce-film`, `$produce-film`, or `produce-film` (Antigravity and GitHub Copilot included).
If selected implicitly, stop without taking action and ask the user to invoke it by name.

Explicit-only orchestrator (`/produce-film` in Claude Code, `$produce-film` in Codex) for
end-to-end film production. You are the director and integrator: you bind the brief, freeze the
shared clock (`timing.json` or cue sheet), dispatch isolated asset and film stages, keep the
blind reviewer separate from the builder, and deliver one reconciled package. This skill owns
no render or asset evidence itself; each child skill produces and verifies its own artifacts.

## Arguments and authority

- `scope`: `full` (default), `assets-and-film`, `film-only`, `repurpose`, or `plan-only`.
- `max-workers=N`: positive integer capping concurrent local build or render processes (default
  `2`). Never spawn unbounded parallel renders.

| Scope | Phases run | Skipped phases (recorded `skipped` or `not run`) |
| --- | --- | --- |
| `full` | 1, optional 2, 3, optional 4, optional 5, 6 | Any unrequested optional stage |
| `assets-and-film` | 1, 2, 3, 6 | Phases 4 and 5 |
| `film-only` | 1, 3, 6 | Phases 2, 4, and 5 |
| `repurpose` | 1 (bind existing approved master cut and rights), 4, optional 5, 6 | Phases 2 and 3 |
| `plan-only` | 1 (brief, clock plan, companion check), 6 | Phases 2 through 5 (`not run`) |

Stop with a clear error before starting if `scope` is unrecognized or `max-workers` is not a
positive integer. Preserve existing project work and action authority: this orchestrator leaves
changes uncommitted and never authorizes installs, paid voice/video generation, or publishing.

## Run state

Keep resumable state outside version control at `<git-dir>/produce-film/<run-id>/state.md`
(where `<git-dir>` comes from `git rev-parse --git-dir`, or a task-specific scratchpad without
Git). Use a unique run ID and never overwrite an existing run's state. Record the base
revision, brief path, frozen clock path, companion availability, asset ledger, stage statuses
(`pending`, `running`, `passed`, `failed`, `blocked`, `unavailable`, `not run`, `skipped`),
exact check receipts, and open user decisions.

## Before each stage

Check that the stage's child skill is installed before invoking it. If a required child is
missing:

1. Name the missing skill and the stage it blocks.
2. Tell the user to install it with `python3 -B -I scripts/install.py --only <name>` (or
   `--pack film-and-content`).
3. Mark that stage `unavailable`, mark dependent stages `blocked`, and continue any independent
   stage that can finish honestly.

Pass and check stage artifacts using [the handoff contract](references/handoff.md).

## Phases

1. **Bind the brief and master clock.**
   - Read repository instructions, existing film briefs, brand tokens, and cleared asset
     records. Record thesis, audience, delivery formats, fps, dimensions, duration budget,
     audio/caption scope, and numeric process cap (`max-workers`). When visual direction is still
     open before committing scenes, run optional pre-production via `creative-direction` (lock one
     lighting world and palette direction before freezing the brief).
   - Write or freeze the shared cue sheet or `timing.json` (seconds and derived frame indices)
     before dispatching asset or scene stages so picture, 3D/SVG elements, and sound share one
     clock.
   - In `plan-only`, stop after recording the brief, clock plan, and companion inventory, and
     jump to Phase 6 (Report) with build and render stages marked `not run`.

2. **Prepare custom assets (optional; skipped for `film-only`, `repurpose`, `plan-only`).**
   - **3D props, costumes, or scenes:** when the brief needs custom Blender assets, invoke
     `blender-scene` (`#1-bind-target-units-and-safety-boundary` through `#6-gate-export-and-hand-off`,
     including `#3-write-version-portable-bpy-scripts-and-lint-them` and
     `#4-import-ground-and-license-external-assets`) with units, pivot rules, clearance
     constraints, and target format (consult a local 3D routing skill if the environment provides
     one for alternate authoring paths or a lightweight local renderer). Keep 3D asset handoffs
     for local film renderers as validated uncompressed core glTF (Y-up metres `.glb`, `0`
     validation errors) because compressed extensions (`EXT_meshopt_compression`,
     `KHR_mesh_quantization`) fail lightweight scene loaders; never overwrite approved
     uncompressed source exports if separate compressed copies are made for another target.
   - **Hand-drawn or animated SVG scenes:** when the brief needs original vector art or living
     line-art components, invoke `svg-illustration` (`#1-pin-the-look-and-scope` through
     `#6-hand-off`, including `#3-enforce-the-svg-file-contract`,
     `#4-add-seekable-motion-animated-components-only`, and
     `#5-run-static-lint-and-zoomed-inspection`) with `viewBox`, palette, `id` prefix, and
     deterministic clock contract.
   - **Custom SFX and UI/motion audio kits:** when the film needs standalone synthesized or
     cleared foley/cue stems (`kit.lock.json` SHA-256 and `onset_ms`/`peak_ms`/`end_ms` metadata),
     invoke `sound-design` (`synth_foley.py` and `audit_audio.py`) before mixing in Phase 3.
   - **Background music beds and stems:** search the portable music library first (or generate,
     audit, and register a cleared bed) via `music-production`, passing an exported clip and
     license provenance receipt into Phase 3.
   - Run disjoint 3D, SVG, and audio asset tasks in parallel up to `max-workers`, each with its own
     distinct folder and brief. Record every asset path, license, attribution, and lint receipt
     in the state file before Phase 3.

3. **Build, verify motion, grade/overlay, and blind-critique the film (skipped for `repurpose`, `plan-only`).**
   - When deterministic 33x33 `.cube` LUT grading (`video-color-grade`) or HTML/CSS
     lower-third/badge PNGs (`text-overlay`) are requested, prepare or validate those optional
     artifacts and pass them alongside cleared assets.
   - **Code-authored explainer scenes (optional `code-film`):** when the brief calls for a
     pure-code Canvas, DOM, or Three.js explainer rendered in `16:9` and `9:16`, run `code-film`
     (requiring its `check_layout.mjs` dual-aspect layout, safe-zone, and seek-determinism
     receipt and `render_code_film.mjs` output) before final audio mixing and `motion-film` QA.
   - **Audio mixing & timeline mastering (`motion-film`):** run `mix_timeline_audio.py` to place
     verified `kit.lock.json` cues on `peak_ms`, apply `-9` to `-12` dB voice ducking, and execute
     two-pass EBU R128 mastering before muxing and running `check_motion.py` / `probe_export.py`.
   - Invoke `motion-film` (`#1-resolve-the-brief-and-owner` through
     `#6-finish-the-requested-delivery`, including `#2-ground-the-story`,
     `#3-write-the-scene-contract`, `#4-build-seekable-motion`, and
     `#5-review-the-rendered-film`) passing the brief, frozen clock, cleared assets, and
     Phase 2 outputs.
   - **Pre-render scene contract JSON gate (3D, GLB, tactile, and cutaway scenes):** separate from
     `motion-film`'s `#3-write-the-scene-contract` storyboard, after camera staging and blocking
     settle on 3D/GLB/cutaway scenes, extract the numeric `schema: 1` contract
     (`dump_scene_contract.py` for `.blend` scenes or the renderer's contract extractor) with
     explicit `hero`/`title` subject roles and explicit `safe_zones` or `limits` ("no declared
     limit means no verdict": treat empty `checks` as measurement-only, not a pass). Run
     `check_scene_contract.py` before full-resolution renders or final encodes and fix framing
     (`safe_zones`), `pitch_deg`, `focal_mm`, `max_screen_speed`, or behind-camera failures at the
     owning asset or scene stage before final rendering.
   - Enforce reviewer separation: the agent that built the scenes or renders never runs the
     blind critique. Pass only rendered contact sheets, consecutive cut strips, motion-check
     outputs (`check_motion.py`), and encoded probe receipts (`probe_export.py`) to a fresh
     reviewer with the brief and script withheld. If no separate worker is available, record
     the critique as `same-agent` / unverified independent review.
   - Fix confirmed defects at their earliest owning stage (asset, scene, or timing), recapture,
     and keep the best render.

4. **Cut short vertical clips (optional; skipped for `assets-and-film`, `film-only`, `plan-only`).**
   - When the brief requests Shorts, Reels, or highlight cutdowns from a finished long cut,
     invoke `repurpose-long-video` (`#1-bind-the-source-and-rights` through
     `#9-record-and-hand-off`, including `#5-select`, `#6-check-context-and-claims`,
     `#7-reframe-to-the-target-aspect`, and `#8-caption-and-export`) with the approved master
     cut, rights record, and target aspect. Verify exported clips through `motion-film` export
     and caption checks before accepting them.

5. **Produce thumbnail or social cover (optional; skipped for `assets-and-film`, `film-only`, `plan-only`).**
   - When the brief requests a thumbnail or cover image, invoke `thumbnail-production`
     (`#1-research-and-brief`, `#2-select-photos-and-face-references`, `#3-produce-and-inspect`)
     with the approved title/promise, finished cut or script path, opening payoff, cleared
     asset IDs, and target platform sizes. Do not run this before the film's title and opening
     payoff are settled.

6. **Report and explicit social handoff.**
   - Lead with items needing the user: missing companions, failed or unrun checks, asset or
     voice approvals, and any playback/listening checks only a person can confirm.
   - Report the stage table (using the Run state statuses), artifact paths (brief, clock,
     assets, master video, cutdowns, covers, captions), asset licenses, and exact validator
     receipts (`lint_bpy.py`, `lint_svg.py`, `synth_foley.py`, `audit_audio.py`,
     `check_layout.mjs`, `mix_timeline_audio.py`, `check_scene_contract.py`, `check_motion.py`,
     `probe_export.py`) labeled `passed`, `failed`, `blocked`, `unavailable`, `not run`, or
     `skipped`.
   - When social post copy is requested, do not invoke `distribution-draft` automatically;
     supply the handoff packet from [the handoff contract](references/handoff.md) and tell the
     user to invoke `/distribution-draft` (Claude Code) or `$distribution-draft` (Codex).

Finish when all requested in-scope stages pass their checks or every remaining blocker and
missing dimension is reported explicitly without claiming completion.
