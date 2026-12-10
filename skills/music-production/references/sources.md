# Sources and License Verification Triggers

Last verified: `2026-12-09`. Recheck primary terms before releasing tracks into commercial products
or adopting a newly released model version.

## Local AI music engines

- **ACE-Step 1.5 (MIT code & weights, Apple Silicon MLX scripts):**
  https://github.com/ace-step/ACE-Step-1.5
  (`docs/en/INSTALL.md`, `docs/en/INFERENCE.md`, `docs/en/Tutorial.md`)
- **mlx-audio (MIT wrapper for Stable Audio 3 & MiniMax Music 3 on Apple Silicon):**
  https://github.com/Blaizzy/mlx-audio
- **Stability AI Community License (Stable Audio 3 revenue cap < $1M/yr):**
  https://stability.ai/community-license-agreement
- **MiniMax Music 3 license & card:**
  https://huggingface.co/MiniMaxAI/MiniMax-Music3
- **Google Magenta RealTime (Apache-2.0 code, CC-BY-4.0 weights, native MLX):**
  https://github.com/magenta/magenta-realtime
- **Meta AudioCraft / MusicGen (CC-BY-NC-4.0 non-commercial weights):**
  https://github.com/facebookresearch/audiocraft
- **YuE / YuE2 (CC-BY-NC-4.0 + creator monetization addendum) & DiffRhythm (MuQ-MuLan CC-BY-NC-4.0):**
  https://github.com/multimodal-art-projection/YuE · https://github.com/ASLP-lab/DiffRhythm

## DSP, SoundFonts, and standards

- **Universal Category System (UCS) open audio naming & metadata standard:**
  https://universalcategorysystem.com/
- **GeneralUser GS SoundFont v2.0.3 (commercial music recordings permitted):**
  https://www.schristiancollins.com/generaluser.php
- **FreePats CC0 Ukulele SFZ & Meta Open Sound CC0 Nylon Guitar:**
  https://freepats.zenvoid.org/GuitarFamily/ukulele.html · https://github.com/facebookincubator/Meta-open-sound
- **Karplus-Strong physical modeling (CCRMA / UCSD):**
  https://theory.stanford.edu/~blynn/sound/karplusstrong.html
- **Spotify loudness normalization (-14 LUFS / -1 dBTP) & EBU R128 (`ffmpeg loudnorm`):**
  https://support.spotify.com/us/artists/article/loudness-normalization/ · https://ffmpeg.org/ffmpeg-filters.html#loudnorm
- **Cloudflare R2 (zero egress fees object storage) & rclone sync:**
  https://rclone.org/ · https://developers.cloudflare.com/r2/
- **QMD (local hybrid Markdown search + MCP server):**
  https://github.com/tobi/qmd

## Platform terms & recheck triggers

- **Hosted API terms checked `2026-12-09`:** Google Gemini API Pricing (Lyria 3.5, SynthID),
  ElevenLabs Music Terms (Creator+ tier needed for streaming), Suno Terms (no public API, scraping
  banned), Mubert API (paid plans for monetization).
- **Recheck triggers:** upgrade of local MLX/PyTorch/ffmpeg, adopting any non-MIT model checkpoint,
  or commercial distribution above vendor revenue thresholds.
