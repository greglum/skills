# Audio craft, alignment, and licensing

## Cue engineering targets

| Use case | Typical duration | Peak / LUFS guide | Arrangement notes |
|---|---|---|---|
| Micro tick / toggle | 30 to 120 ms | -18 to -12 LUFS (when isolated), <= -1.0 dBTP | High-pass around 80 to 120 Hz; 3 to 6 ms fade-in/out; skip hover triggers by default |
| Confirm / state transition | 150 to 450 ms | -18 to -14 LUFS, <= -1.0 dBTP | Warm fundamental + subtle harmonic decay; tame 2 to 5 kHz harshness |
| Motion whoosh / cut transition | 250 to 900 ms | -24 to -16 LUFS under voice, <= -1.0 dBTP | Place visual transition at measured `peak_ms` (apex), not onset `0 ms` |
| Ambient bed / room tone | Loop >= 4 s | -34 to -26 LUFS under narration/UI | Crossfade loop seam (`equal-power` >= 250 ms); avoid narrow tonal drones that fatigue listeners |

## WebAudio and browser playback hygiene

- Unlock `AudioContext` on the first valid user gesture; buffer preloaded cues as decoded
  `AudioBuffer` instances rather than recreating `<audio>` elements on every rapid click.
- Provide both `.webm` (Opus) and `.mp3` (or `.m4a`) when using HTML `<audio>`, or load `.webm`/`.m4a`
  cleanly inside macOS `WKWebView` via custom `WKURLSchemeHandler` responses with matching MIME types.
- Apply a subtle gain compressor or hard voice cap (for example max 3 to 4 concurrent short earcons)
  and stagger minimum retrigger intervals (e.g. >= 35 ms) during fast scrub or drag gestures.

## Visual audio QA via spectrogram and waveform sheets

Because text metrics alone miss aliasing, tonal harshness, abrupt fades, and misaligned hits,
generate a sheet via `scripts/audit_audio.py ... --sheet out.png` and inspect it visually:

- **Top panel (`showwavespic`):** verify smooth exponential/tapered decays, no flat-topped clipped
  plateaus at `+/- 1.0`, symmetric waveforms around `0` (no DC drift), and quiet gaps where expected.
- **Bottom panel (`showspectrumpic`):** check that energy rolls off cleanly without brick-wall low
  sample-rate cutoffs, 50/60 Hz hum bars, unintentional high-frequency screech (above 6 kHz), or
  spectral tearing at edit splices.

## Offline procedural Foley kits (`scripts/synth_foley.py`)

Use `scripts/synth_foley.py` when a UI or film timeline needs deterministic, zero-dependency Foley
stems without external downloads. It requires `schema: 1` input with `cues[]` (`id`, `kind`,
`duration_ms` in `[20, 15000]`, `gain_db` in `[-60, -1]`) across the six built-in kinds (`tap`,
`click`, `confirm`, `whoosh`, `impact`, `room_tone`), stages into a private temporary directory,
refuses existing output directories, and emits mono 48 kHz PCM16 WAVs plus `kit.lock.json`
(`schema: 1`, `seed`, `sample_rate`, `channels`, and per-cue `id`, `kind`, `file`, `sha256`,
`duration_ms`, `onset_ms`, `peak_ms`, `end_ms`, and `peak_dbfs`) measured through `audit_audio.py`.
Pass `kit.lock.json` directly into `motion-film` (`mix_timeline_audio.py`) so transitions land on
each cue's measured `peak_ms` rather than byte zero.

## Commercial clearing and dependency safety

- **Licenses:** prefer original procedural code or verified **CC0** / permissive royalty-free stems.
  If using **CC-BY**, document `asset_name`, `author`, `source_url`, `license`, and `modifications`
  in `CREDITS.md`. Reject **CC-BY-NC** (non-commercial) and **CC-BY-SA** (copyleft uncertainty) for
  commercial products unless explicitly cleared.
- **Optional `Leonxlnx/earshot` workflow:** only run after confirming `earshot` is installed or
  explicitly approved by the user:
  - Pin from GitHub: `pip install "earshot @ git+https://github.com/Leonxlnx/earshot@7a7f7c5c70d4a498f884591b976ca7075c36905b"`.
  - **NEVER run `pip install earshot`** without the Git URL (the PyPI package `earshot` is unrelated).
  - Model-free commands (`earshot make`, `earshot sfx`, `earshot kit`, `earshot measure`) require no
    neural model downloads; `listen` / `critique` extras download >2 GB of weights and belong in
    explicitly approved workflows only.
