# Critic rubric, capture contract, and plateau rules

## 1. Frozen rubric structure (`rubric.json`)

Freeze one JSON rubric at `lock` time and never edit criteria weights mid-loop:

```json
{
  "criteria": [
    {"id": "composition", "max": 2.0, "anchors": "0=broken framing, 1=partial match, 2=matches target framing"},
    {"id": "lighting", "max": 2.0, "anchors": "0=flat/wrong direction, 1=approximate mood, 2=matches shadow/key balance"},
    {"id": "materials", "max": 2.0, "anchors": "0=plastic/flat, 1=roughness/albedo close, 2=accurate specular/micro-detail"},
    {"id": "geometry_detail", "max": 2.0, "anchors": "0=missing parts/clipping, 1=silhouette close, 2=crisp edges/props"},
    {"id": "typography_ui", "max": 2.0, "anchors": "0=illegible/misplaced, 1=readable drift, 2=clean contrast and alignment"}
  ],
  "scale_to": 10.0,
  "bar": 8.0,
  "step": 0.5,
  "noise": 0.5,
  "stall_rounds": 2,
  "max_rounds": 8
}
```

- **Exact normalization:** `target_loop.py` sums criterion scores from each judge directly and
  scales linearly to `scale_to` (`10.0` by default). Even if you use 3 or 4 criteria instead of 5,
  the normalized score lands accurately on `[0, scale_to]` instead of mis-summing to 6 or 8.
- **No rounding up:** `7.9` against a `bar` of `8.0` does not pass.
- **Two-judge min rule:** when two blind judges score a round, `round_score = min(j1, j2)`.

## 2. Capture contract (`capture_contract.json`)

Every capture across baseline and candidate rounds must match:
- Named view IDs matching locked targets (`hero`, `close`, `side`, `mobile`).
- Fixed viewport width/height (integers `1..16384`), device pixel ratio, theme (`light`/`dark`),
  initial state/preset, and explicit readiness signal (e.g., `document.fonts.ready` + settled
  refinement frames + zero console errors).
- Comparable framing, deterministic seed, and deterministic render flags for 3D or browser
  targets (fixed sample count and denoiser mode for offline 3D, fixed time index and quality tier
  in a lightweight local renderer if a local 3D routing skill provides one, and explicit
  software/hardware WebGL flags in headless browsers) so pixel deltas reflect actual visual
  changes rather than camera jitter, renderer variance, or lazy-loaded state.
- **Declared limits only ("no declared limit means no verdict"):** declare every numeric limit
  and required check up front before comparing target vs candidate. Report measurements without a
  declared limit as observations only, never as pass/fail verdicts.
- **Alpha/silhouette facts vs heuristic guesses:** store objective alpha and silhouette facts
  (alpha coverage, non-empty bounding box, edge clipping) separately from subjective rubric
  scores and never promote an undeclared heuristic guess into a pass/fail gate.

## 3. Blind X/Y pairing and plateau pivots

- Whenever inter-judge spread exceeds `noise` (`max - min > noise`) or a candidate lands within
  `+-noise` of `best_score`, `decide` returns `pair-needed`.
- Run `target_loop.py pair --left best.png --right candidate.png --packet-dir ./pair_pkt --key-out ./pair_key.json`
  (storing `pair_key.json` outside `pair_pkt` so judges inspecting `pair_pkt` cannot read the
  mapping), ask blind judges which image (`X` or `Y`) better matches the locked target, and
  reveal with `target_loop.py unpair`.
- **When `pivot` triggers:** do not repeat parameter tweaks (lighting intensity +-10%). Change the
  underlying approach (e.g., switch procedural primitive -> exported Blender GLB, replace flat noise
  -> real PBR normal/roughness set, rebuild shader pass, or re-architect camera/lighting rig) and
  pass `--pivot-applied` when recording the post-pivot round. If the post-pivot round still stalls,
  `decide` returns `stalled-ask-user`.
