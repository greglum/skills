---
name: sound-design
description: >-
  Design, synthesize, curate, or verify sound effects, UI earcons, interactive 3D cues, and
  standalone SFX kits using procedural synthesis, cleared stems, or optional Earshot. Not for
  background music or music library lookup (music-production), video encoding or narration pacing
  (motion-film), UI motion (animate, ui-motion), or 3D scenes (interactive-3d).
compatibility: >-
  Python 3.10+ stdlib runs synth_foley.py and WAV audits; ffmpeg/ffprobe are needed for
  compressed files, EBU R128 loudness, silence spans, and spectrogram sheets. Optional
  Leonxlnx/earshot CLI synthesis requires GitHub install approval (never bare pip install earshot).
---

# Sound Design

Create clean, restrained, commercially cleared audio assets and cues for UI interactions,
interactive 3D worlds, and standalone sound kits. Always optimize for listener comfort and
semantic clarity; never assume sounds succeeded because an audio file exists on disk.

## 1. Define cue roles and where silence belongs

- Identify the host runtime (`WebAudio`, HTML `<audio>` fallback pairs, native macOS `AVAudioEngine`,
  or video stem pack) and every discrete cue role (`ui_tap`, `confirm`, `warning`, `error`,
  `whoosh`, `impact`, `room_tone`).
- **Protect silence:** leave passive hovers, scroll ticks, and repetitive micro-events silent unless
  explicitly requested. Sound should mark genuine state transitions, physical feedback, or key
  visual beats.
- Respect user controls and accessibility: honor explicit mute toggles, system sound settings,
  and `prefers-reduced-motion` (avoid startling high-frequency transients or continuous loops when
  reduced motion is active).

Done when the cue table lists role, host target, duration budget, and mute/accessibility policy.

## 2. Select a cleared synthesis or stem source

- **Procedural synthesis (default when zero-dep):** synthesize deterministic 48 kHz mono PCM16
  kits (`tap`, `click`, `confirm`, `whoosh`, `impact`, `room_tone`) plus `kit.lock.json` using the
  bundled stdlib generator, or author custom WebAudio graphs:

  ```sh
  python3 -B -I <skill-dir>/scripts/synth_foley.py kit.json --out build/sfx-kit --seed 42
  ```

  Apply 3 to 10 ms fade-in and fade-out ramps on every cue so waveforms start and end cleanly at
  zero crossing.
- **Cleared stem libraries:** use Freesound CC0, Mixkit, or documented commercial/GDC packs when
  acoustic realism (foley, room tone, footsteps) is needed. Never ship unlicensed captures,
  share-alike/non-commercial derivatives in proprietary builds, or unattributed CC-BY assets. Record
  every external stem in a `CREDITS.md` manifest per [Craft and licensing](references/craft-and-licensing.md).
- **Optional CLI catalog (`Leonxlnx/earshot`):** if already installed or user-approved to install
  via GitHub (`pip install "earshot @ git+https://github.com/Leonxlnx/earshot"`), `earshot sfx`
  and `earshot kit` can render parameterizable cue kits and `kit.lock.json` onset/peak metadata.
  **NEVER run bare `pip install earshot`**: the PyPI package named `earshot` is an unrelated
  project.

Done when every cue has an approved, commercially clear synthesis method or documented stem.

## 3. Engineer envelopes, polyphony, and delivery formats

- Keep UI feedback short and cohesive (roughly 35 to 200 ms for mechanical ticks/clicks, 150 to
  450 ms for tonal confirmations), high-passed above ~80 Hz so laptop/phone speakers stay crisp, and
  rolled off in harsh 2 to 6 kHz vocal formants when dialogue plays underneath.
- Cap active voices and add micro-variation (+/- 3% pitch or gain jitter) on repeated interactions
  or drag detents so overlapping voices never clip or sound machine-gunned.
- Align motion/animation cues to the sound's measured energy center (**`peak_ms` / apex**), not
  byte zero, using a `kit.lock.json` manifest or `--detect-cues` measurements.
- Export `.wav` masters (48 kHz / 16-bit or 24-bit PCM) plus browser delivery pairs (`.webm` Opus +
  `.mp3` or `.m4a` AAC) when targeting web or `WKWebView` hosts.

Done when stems are converted cleanly and cue timings/polyphony rules are wired to the host.

## 4. Audit levels, timing, and visual sheets before sign-off

Run `scripts/audit_audio.py` on generated masters and encoded delivery pairs:

```sh
python3 scripts/audit_audio.py path/to/cue.wav --max-true-peak -1.0 --fail-on-silent --fail-on-edge-pop --detect-cues
```

When `ffmpeg` and `ffprobe` are installed, run the loudness, loudness-range, silence, and visual
inspection pass and inspect the rendered PNG sheet (`waveform` + `spectrogram`):

```sh
python3 scripts/audit_audio.py path/to/mix.mp3 --max-true-peak -1.0 --min-lufs -20 --max-lufs -12 --max-lra 10 --fail-on-silent --sheet /tmp/audio-sheet.png
```

- Check `dc_offset` (near 0), `clipped_samples` (0), `edge_pop_risk` (`false`), true peak
  (`<= -1.0 dBTP`), and expected `cues` onset/peak/end offsets in JSON output.
- If a check returns `UNAVAILABLE` (exit `2`, for example when `ffmpeg` is missing for compressed
  input, LUFS/LRA, or `--sheet`), report the gap honestly rather than assuming pass.
- Hand picture-locked stems and `kit.lock.json` to `motion-film` (`mix_timeline_audio.py`) when
  integrating into a narrated timeline or launch video; route background music search, generation,
  and seamless loops to `music-production`; coordinate interactive WebAudio triggers with `animate`
  or `interactive-3d`.
