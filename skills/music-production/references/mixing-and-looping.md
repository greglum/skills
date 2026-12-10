# Guard-Cycle Looping, Mixing, and EBU R128 Targets

## 1. Exact bar math at 48 kHz

Compute cycle frame count from BPM and bar count once, rounding cleanly so stacked repetitions
stay sample-accurate with zero tempo drift:

```text
samples_per_cycle = round((bars * beats_per_bar * 60.0 / bpm) * 48000)
```

For `8 bars` of `4/4` at `84.0 BPM`: `(32 * 60.0 / 84.0) * 48000 = 1,097,142.857 -> 1,097,143 frames`
(`22.857146s`). For `78.0 BPM`: `1,181,538 frames` (`24.615375s`).

## 2. Guard-cycle seamless loop rendering

Reverb tails, dotted-eighth delays, tape wow, and bus compressors carry state across bar 8 back
into bar 1. Naive single-cycle exports either chop off tails on Beat 1 or pop at the wrap point.

1. Place **three identical cycles back to back** (`3 * N` frames) before rendering effects.
2. Process spring reverb, filtered dub delay, saturation, and bus compression continuously across all
   `3 * N` frames, and sync modulation rates (for example `10` wow cycles per loop = `10 / loop_sec` Hz)
   to the exact cycle period.
3. Wrap any late-cycle human timing jitter cleanly inside the timeline buffer.
4. Extract ONLY the middle cycle `audio[N : 2 * N]`, then normalize gain linearly before exporting.
5. Verify wrap continuity using `music_library.py audit --check-loop-seam` plus listening across
   4 concatenated repeats.

## 3. Loudness and dynamic targets

| Delivery target | Integrated LUFS | True Peak ceiling | Notes |
| --- | --- | --- | --- |
| **Curated library master (`.flac`)** | `-15.0` LUFS (accept `-18` to `-14`) | `<= -1.2 dBTP` | Constant linear gain on guarded center cycle; avoid dynamic normalization inside an isolated loop. |
| **Background film bed (no speech)** | `-16.0` to `-14.0` LUFS | `<= -1.0 dBTP` | Roll off extreme sub below `28 Hz` and harsh fizz above `10.5 kHz` so laptop speakers sound warm. |
| **Bed ducked under narration** | `-24.0` to `-28.0` LUFS | `<= -1.0 dBTP` | Apply `-9` to `-12 dB` ducking envelope (`export-clip --duck-db -10`) and gentle `2.5 to 5 kHz` dip if masking speech. |

## 4. Two-pass linear EBU R128 normalization

Use `loudnorm=linear=true` after measuring pass 1 so `ffmpeg` preserves internal musical dynamics
and loop balance rather than pumping across quiet intro bars:

```sh
ffmpeg -v info -nostdin -protocol_whitelist file -i in.wav -af "loudnorm=I=-15:TP=-1.2:LRA=7:print_format=json" -f null -
```
