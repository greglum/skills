# Adaptation sources

Reviewed December 8, 2026. Adapted from Google Gemini's Apache-2.0
[`nano-banana-parallax`](https://github.com/google-gemini/demolab/tree/482f4ef68d6faf4daca4443aca7a63d073f8f21d/skills/nano-banana-parallax)
skill, prompt recipes, `layer_pipeline.mjs`, and `qa_capture.mjs` in `google-gemini/demolab`
(commit `482f4ef68d6faf4daca4443aca7a63d073f8f21d`, Copyright 2026 Google LLC; Apache License 2.0:
https://www.apache.org/licenses/LICENSE-2.0).

`SKILL.md` workflow prose is original synthesis. The reference guide `references/stage-and-prompts.md`
adapts `skills/nano-banana-parallax/references/prompt-recipes.md`, and the bundled scripts
`scripts/rgba_layers.mjs`, `scripts/qa_parallax.mjs`, `scripts/qa_browser.mjs`, and `scripts/pixel_contrast.mjs` are
Apache-2.0 zero-dependency Node.js 18.11+ standard library adaptations of upstream's RGBA cleanup,
alpha inspection, contrast sampling, and capture runner, paired with an original pure-stdlib
`scripts/png_codec.mjs` module. Each adapted file retains Google LLC's copyright notice and summarizes local modifications (`UPSTREAM_NOTICE` in the scripts and an adaptation notice in `references/stage-and-prompts.md`), and the full Apache License 2.0 text ships inside this skill bundle at `scripts/LICENSE-APACHE-2.0.txt`. No upstream npm packages (`@google/genai`, `sharp`) are copied or bundled.

## Local departures and hardening

- **Provider and asset neutrality:** Removes `@google/genai`, `gemini-nano-banana-3`, and `sharp`
  requirements; prioritizes authentic photography, `blender-scene` renders, `svg-illustration`,
  and user-supplied layers, keeping image generation strictly optional and user-authorized.
- **Zero-dependency PNG codec and WCAG 2.1 exactness:** Implements pure-stdlib PNG encoding/decoding
  (`png_codec.mjs`: IHDR-first chunk validation, critical-chunk and length checks, `maxOutputLength`
  inflate ceiling, 8-bit `tRNS` masking, all 5 scanline filters, CRC32 check, color types 0/2/3/4/6,
  with `ffmpeg` fallback for non-PNG, packed, 16-bit, or interlaced inputs) and applies IEC 61966-2-1 /
  WCAG 2.1 `0.04045` sRGB linearization (upstream used `0.03928`).
- **Background-only and fail-closed contrast:** `qa_parallax.mjs` captures a glyph-hidden `*_bg.png`
  frame (`--bg-image`) for each audited chapter with visible text. Transition and reduced-motion
  captures and runs with `--skip-contrast` omit it. The checker samples 100% of background
  pixels without discarding foreground-matching stripes (`INCONCLUSIVE` fail-closed guard when
  `--bg-image` is omitted and masking changes an aggregate failure into a pass), and audits `1440x900`, `1366x768`, and
  `390x844`.
- **Contiguous solid bands and WebP probe:** `rgba_layers.mjs inspect-alpha` returns contiguous
  `solidXBands` / `solidYBands` runs rather than spanning transparent gaps; `clean-rgba --webp-out`
  probes `cwebp -version` (`-exact` under lossy `-q 88`, retaining approximate `alpha=0` edge-bleed
  RGB rather than bit-exact PNG bytes) and `ffmpeg -hide_banner -encoders` (`libwebp`) before
  writing any output files, staging inputs privately and blocking duplicate canonical paths.
- **Safety and portability guards:** Preflights every planned PNG, background PNG, box JSON, and
  `qa_report.json` path (rejecting symlinks via `lstatSync`, preventing overwrites without `--force`,
  and writing exclusively/atomically), ignores `window.__QA_TEXT_BOXES__` unless `--trust-page-boxes`
  is passed (stripping threshold/busy overrides), sanitizes ANSI escapes before logging, enforces
  local-only network isolation (deny proxy, context routing, blocked service workers) without
  `--allow-remote`, and strictly refuses installed Google Chrome on macOS (`CHROME_PATH` /
  `--executable`, avoiding Chromium keychain issue 577651758).

## Recheck trigger

Recheck when `google-gemini/demolab` changes `skills/nano-banana-parallax/` past
`482f4ef68d6faf4daca4443aca7a63d073f8f21d`, or when browser sticky/decoding behavior changes.
