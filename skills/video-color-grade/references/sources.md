# Sources and adaptation

Observed November 27, 2026.

- `scenario-labs/skills` at `3c4d18cd0be2e5280a5accebfeef9ddc98b9a15b` (`v0.63.0`, MIT License,
  Copyright (c) 2026 Scenario Inc.): `scenario-video-color-grade` (`grade.py`, `match.py`,
  `render_looks.py`, `showreel.py`, `assets/looks_library.json`) informed the Rec.709 grading
  math, S-Log3 transform, CIE Lab Reinhard reference color transfer, `.cube` LUT baking, finishing
  filters, and wipe showreel pipeline.

Local departures:

- Implemented the entire LUT engine, reference matcher, grader, and wipe showreel in pure Python
  3.10+ stdlib plus installed `ffmpeg`/`ffprobe`, removing `numpy`, `scipy`, and `Pillow`
  runtime dependencies and omitting Scenario MCP preset look calls.
- Added automated BT.709 tagging (`setparams=colorspace=bt709:...`) and post-encode frame-count
  parity checks against source video streams.

Recheck when FFmpeg `lut3d`, `xfade`, or `loudnorm` filter syntax changes.
