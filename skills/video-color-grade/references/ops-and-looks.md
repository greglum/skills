# Color operations and look schema

Every entry in `looks.json` is keyed by its output stem (keys starting with `_` are notes) and
holds `name`, `settings`, `ops` (baked into the 33x33 `.cube` LUT), and optional spatial finishing
filters (`halation`, `vignette`, `grain`).

## Per-pixel operations (`ops`)

| Op | Parameters | Behavior |
| --- | --- | --- |
| `decode_log` | `curve="slog3"`, `exposure=0.0`, `knee=0.8` | Converts S-Log3 / S-Gamut3.Cine to display Rec.709; place first for log footage |
| `white_balance` | `temp=0.0`, `tint=0.0` | Linear-light warm/cool and green/magenta balance |
| `exposure` | `stops=0.0` | Linear-light exposure scaling (`2 ** stops`) |
| `cdl` | `slope`, `offset`, `power` | ASC CDL RGB triplets `(out = clamp(in * slope + offset) ** power)` |
| `contrast` | `amount=0.0`, `pivot=0.45` | S-curve contrast around `pivot` |
| `levels` | `black=0.0`, `white=1.0` | Remaps black/white points (`black > 0` lifts blacks) |
| `saturation` | `amount=1.0` | Rec.709 luma saturation scaling |
| `vibrance` | `amount=0.0` | Boosts muted tones more than already-saturated pixels |
| `split_tone` | `shadows`, `highlights`, `balance=0.5` | Tints shadow and highlight RGB offsets |
| `hue_shift` | `center`, `width`, `shift`, `sat`, `val`, `min_sat`, `sat_floor`, `max_val` | Soft HSV range rotation and saturation/value scale |
| `mono` | `weights`, `tint` | Weighted monochrome conversion with optional midtone tint |
| `duotone` | `shadows`, `highlights`, `mid`, `contrast` | Maps luminance onto a two- or three-stop gradient |
| `match` | `stats`, `strength=1.0` | CIE Lab D65 Reinhard color transfer using `match_reference.py` output |
| `highlight_rolloff` | `knee=0.8` | Smooth `tanh` shoulder compression above `knee` |

## Spatial finishing filters

Applied in FFmpeg after the `.cube` LUT in this order:

1. `halation`: `{ "threshold": 0.72, "color": [1.0, 0.3, 0.1], "sigma": 16, "opacity": 0.6 }`
2. `vignette`: FFmpeg vignette angle expression (e.g. `"PI/5"`)
3. `grain`: luma-only temporal noise strength (e.g. `4`), avoiding colored chroma specks on B&W looks
