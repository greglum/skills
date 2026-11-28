# Sources and Adaptation Notes

## Upstream provenance (November 27, 2026)

- Adapted from MIT-licensed `scenario-labs/skills` (`v0.63.0`, commit `3c4d18cd0be2e5280a5accebfeef9ddc98b9a15b`, checked 2026-11-27):
  - `skills/scenario-text-overlay/SKILL.md`, `references/payloads.md`, `scripts/overlay.py`, `scripts/html_render.py`, and `scripts/templating.py`
  - `skills/scenario-formats/SKILL.md` and `references/placement-specs.md`
- **Local adaptation choices:**
  - Replaced external `chevron` and `Pillow` dependencies with a pure Python standard-library strict Mustache engine (`scripts/template_strict.py`) and native PNG `tEXt` chunk embedding (`embed_payload` / `extract_payload` in `scripts/render_overlay.py`).
  - Removed `/Applications/Google Chrome.app` and `google-chrome` lookup and added explicit macOS Chrome rejection to prevent Chromium issue 577651758 keychain hangs; defaults to Playwright `chrome-headless-shell` or Chromium.
  - Added `--html-only`, `--inspect`, `--no-google-fonts`, `--force` non-overwrite guards, and local `ffmpeg` compositing (`scripts/composite_overlay.py`) with 1:1 dimension parity enforcement and BT.709 color tagging.

## Recheck trigger

- Re-check placement table pixel dimensions and 9:16 safe-zone percentages when targeting new platform UI updates or storefront guidelines.
