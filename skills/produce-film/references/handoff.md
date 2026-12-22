# Stage handoff contract

Every stage returns structured paths and receipts rather than prose summaries. The parent
integrator verifies each receipt before starting the next dependent stage.

## 1. Brief and clock -> Asset and film stages

Pass:
- `brief_path`: production brief with thesis, audience, formats, dimensions, fps, duration
  budget, and audio/caption scope
- `clock_path`: frozen cue sheet or `timing.json` (event times in seconds and derived frames)
- `asset_ledger_path`: cleared inputs, origins, rights, and required attributions
- `max_workers`: numeric concurrency cap

## 2. Asset stages (`creative-direction`, `blender-scene`, `svg-illustration`, `sound-design`, `music-production`, `video-color-grade`, `text-overlay`) -> `motion-film`

Each invoked stage returns:
- `artifact_paths`: concept board/spec, exported uncompressed core `.glb` (Y-up metres, `0` glTF
  validation errors when a validator is installed; avoid `EXT_meshopt_compression` and
  `KHR_mesh_quantization` on local film renderer inputs because lightweight scene loaders reject
  them) / `.blend`, `.svg`, `.wav` stems with `kit.lock.json`, deterministic `.cube` LUTs, or
  rendered PNG overlays and preview stills
- `check_receipts`: `lint_bpy.py`, `lint_svg.py`, `synth_foley.py` / `audit_audio.py`, optional glTF validation,
  pre-render `schema: 1` scene contract JSON (for 3D, GLB, tactile, and cutaway scenes:
  `dump_scene_contract.py` or renderer extractor with `hero`/`title` roles and explicit
  `safe_zones`/`limits` -> `check_scene_contract.py` between camera/blocking and final encode), or
  grade/overlay verifier exit code and JSON summary
- `asset_metadata`: units/scale, pivot/origin, geometry/material/texture inspection metrics,
  `viewBox` or bounding box, `id` prefix, cue `onset_ms`/`peak_ms`/`end_ms`, color pipeline tags
  (BT.709), and clock/step interface
- `rights`: asset licenses and required attribution lines
- `unresolved`: any unverified renders or open visual/audio fixes

## 3. `motion-film` -> `repurpose-long-video` and `thumbnail-production`

`motion-film` returns:
- `master_path`: encoded master video path plus container/codec/fps/dimensions/duration
- `source_revision`: repo commit or snapshot ID and editable project path
- `check_receipts`: `check_layout.mjs` (when `code-film` is used), `mix_timeline_audio.py`,
  `check_scene_contract.py`, `probe_export.py`, `check_motion.py`, `contact_sheet.py`, and blind
  critique verdicts (`passed`, `failed`, `unavailable`, `not run`)
- `opening_payoff`: settled title, one-sentence thesis, and opening visual payoff
- `cleared_assets`: asset IDs and stills cleared for covers or cutdowns
- `unresolved`: unrun listening, playback, or platform checks

## 4. `repurpose-long-video` -> `motion-film` and `thumbnail-production`

`repurpose-long-video` returns:
- `edit_list_path`: `edit-list.json` binding every clip to source SHA-256 and in/out times
- `clip_paths` and `caption_paths`: exported short clips and caption sidecars
- `context_verdicts`: pass/extended/dropped status per clip
- `unresolved`: unverified caption, loudness, or visual checks

## 5. Final package -> User handoff for `distribution-draft`

Because `distribution-draft` is explicit-only, `produce-film` never invokes it. Instead,
present this packet so the user can run `/distribution-draft` or `$distribution-draft`:
- Approved thesis, audience, and claims verified against primary records
- Delivered master, cutdown, and cover paths (never claiming they are uploaded)
- Cleared asset attributions and any required AI/synthetic disclosures
- Remaining unverified checks or owner approvals
