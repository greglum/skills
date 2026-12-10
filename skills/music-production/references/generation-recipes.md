# AI and Programmable Music Generation Recipes

Choose the lightest commercially clear method for the machine and ask before downloading large
model weights or calling paid hosted APIs.

## 1. Apple Silicon local open-weight models

Verified options for unified-memory Macs:

| Engine | License | Strengths | Control & commercial rule |
| --- | --- | --- | --- |
| **ACE-Step 1.5** (MLX / PyTorch) | **MIT** | Best overall local song and instrumental quality, native macOS MLX scripts, stem separation, repaint | Supports `[Instrumental]`, `bpm`, `keyscale`, `timesignature`, `duration` (10 to 600s), and `lm_negative_prompt`. |
| **Stable Audio 3** (`mlx-audio`) | Stability Community License | Fast ambient/lo-fi beds and loop textures up to 380s | Free under $1M annual revenue; requires click-through or model terms acceptance. |
| **MiniMax Music 3** (`mlx-audio`) | MiniMax-Music3 Community | Rich full arrangements up to 360s (`MXFP8`/`8-bit`) | Requires product UI credit ("MiniMax-Music3"); tempo is probabilistic. |
| **Magenta RealTime 2/3** (`magenta-rt[mlx]`) | **CC-BY-4.0** weights, Apache-2.0 code | Real-time accompaniment and live audio-to-audio bass/chords (`mrt3_base`) | Commercially usable with attribution to Google. |
| **MusicGen / YuE2 / DiffRhythm v1.2** | CC-BY-NC-4.0 (or NC encoder) | Strong musical structure | Do **not** tag `commercial_use_cleared: true`; reserve for personal study only unless licensed. |

Never skip post-processing on neural outputs: slice stems with Demucs (`htdemucs`) when balance is
off, apply clean high-pass/low-pass shelving, and pass through EBU R128 loudness QA.

## 2. Offline programmable Python physical modeling (zero external models)

Ideal when deterministic timing, bar-exact looping, zero licensing ambiguity, and individual stems
(`drums`, `bass`, `ukulele`, `keys`, `melody`) matter most.

Execute inside an isolated `uv run --no-project --with numpy --with scipy --with soundfile --with pedalboard` environment:
- **Plucked strings (ukulele / nylon slack-key guitar):** fractional-delay Karplus-Strong waveguide
  loops compensated for damping-filter group delay, pick-position comb filtering (`0.16` to `0.24`
  string position), staggered 4-string strum timings (10 to 18 ms open accent, 5 to 9 ms chop,
  85 to 125 ms chord choke), and parallel body resonance modes (around 240, 470, 820, 1450 Hz).
- **Electric piano (Rhodes style):** 1:1 FM carrier/modulator with velocity-dependent index, bright
  6.5x tine transient, short hammer click, and slow 3.5 to 4.5 Hz stereo tremolo.
- **Island / dub bass:** warm fundamental + 2nd/3rd harmonics with 2x oversampled `tanh` warmth,
  sidechain-ducked 1 to 2 dB under kick hits, mono below 120 Hz.
- **One-drop drums & hand percussion:** pitch-swept kick (`85 -> 52 Hz`), inharmonic damped-mode
  koa cross-stick rimshot (5 ms behind beat-3 kick), soft low snare body, and multi-grain 58%-swung
  brushed shaker 16ths.
- **Lo-fi space:** dotted-eighth band-limited feedback delay (`250 Hz` to `3.5 kHz`), spring
  reverb on rimshot and melody, loop-synced subtle wow (`0.4` Hz, +/-3 cents), and `-36 dBFS` warm
  coastal surf / vinyl air bed.

## 3. Hybrid MIDI + SoundFonts (`FluidSynth` + CC0/Permissive SF2/SFZ)

When acoustic realism beats pure synthesis and `fluidsynth` is approved/installed:
- Write 960 PPQ MIDI stems with `mido` (separate channels per chord string when staggered releases
  matter).
- Render dry stems via `fluidsynth -n -i -R 0 -C 0 -T wav -O float -r 48000` using commercially
  cleared banks such as **GeneralUser GS v2.0.3** (free commercial recording license), **FreePats
  CC0 Ukulele SFZ**, or **Meta Open Sound CC0 Nylon Guitar**. Note that the `jRhodes3c` SF2 pack
  is non-commercial (`NC`) and must not be marked cleared.

## 4. Musical recipe: happy island reggae / Hawaiian lo-fi

Avoid generic "sleepy rain piano" drift by anchoring rhythm, bright major harmony, and explicit
negative constraints:

- **Tempo and key:** 76 to 86 BPM (84 BPM sweet spot for upbeat product demos; 78 BPM for breezy
  chill-hop) in **G, C, D, or F major**.
- **Progression and voicings:** `I6/9 - IVadd9 - vi7 - II7` or `G6/9 - Cadd9 - Em7 - A7 - Am7 - D7 - Gmaj7 - D7sus4/D7`. Use bright `maj7`, `add9`, and `6/9` shapes; avoid stacked dark `m9`/`m11` boom-bap chords.
- **Groove:** One-drop pocket (kick + cross-stick on Beat 3, Beat 1 open except subtle lifts on bar 4/8; 58%-swung shaker 16ths). Offbeat ukulele chop + Rhodes "bubble" answer on `1&` and `3&`. Open-G (`D-G-D-G-B-D`) slack-key fingerpicked hook on right-center leaving space for bass on Beat 1.
- **AI prompt template:**
  - *Caption:* `Happy island reggae lo-fi instrumental, 84 BPM, G major, high-G ukulele offbeat skank chops, open-G slack-key guitar melody, warm Rhodes 6/9 chords, one-drop drums with woody cross-stick on beat three, round dub bass, brushed shaker, spring reverb, faint coastal breeze, sunny, carefree.`
  - *Negative tags:* `rain, thunderstorm, sad, melancholic, minor key, boom bap, trap hi-hats, 808 sub, distorted guitar, vocals, chanting, choir.`
- **Cultural sensitivity:** Keep generated music strictly instrumental and avoid synthetic Hawaiian-language vocals or mimicking living slack-key artists.

## 5. Hosted commercial API safety gate

Only call hosted APIs with explicit user authorization and budget confirmation:
- **Google Lyria 3.5 (Gemini API):** paid tier (~$0.08/song), adds SynthID watermark, blocks artist names.
- **ElevenLabs Music:** Creator tier+ required for streaming/distribution (Free/Starter ban streaming).
- **Suno / Udio:** Suno has no public API and forbids automated scraping in its terms; Udio downloads are restricted/walled.
- **Mubert:** Trial tier prohibits monetized content and distribution.
