# google-gemini/demolab review

- **Date:** 2026-12-08
- **Branch & base SHA:** `research/demolab-skills-audit` off `main` (`e774801`)
- **Window:** Focused URL intake (`https://github.com/google-gemini/demolab`)
- **Lanes run:** Read-only GitHub API inspection of all files at HEAD `482f4ef68d6faf4daca4443aca7a63d073f8f21d` (2026-12-08T16:46:51Z, `Apache-2.0`, Copyright 2026 Google LLC), independent primary-spec verification, capability mapping against `greglum/skills`, Apache-2.0 Node.js 18.11+ stdlib script adaptations (with original `png_codec.mjs` and original skill prose), owner refinements, and catalog/watchlist upkeep.
- **Change authority:** Local edits and new `parallax-story` skill on isolated worktree branch `research/demolab-skills-audit`; no commits, pushes, merges, external `npx skills add` runs, or package installs.

## 1. Method and limits

- Inspected `google-gemini/demolab` read-only via `gh api` at `482f4ef68d6faf4daca4443aca7a63d073f8f21d`. Read `LICENSE`, `README.md`, `plugin.json`, `.claude-plugin/plugin.json`, `skills/deep-research/SKILL.md`, `skills/gemini-frontend-design/SKILL.md`, `skills/nano-banana-parallax/SKILL.md`, `skills/nano-banana-parallax/references/prompt-recipes.md`, `skills/nano-banana-parallax/scripts/package.json`, `skills/nano-banana-parallax/scripts/layer_pipeline.mjs`, and `skills/nano-banana-parallax/scripts/qa_capture.mjs`.
- Zero upstream scripts or installers were executed, and `@google/genai` / `sharp` npm packages were not installed or bundled.
- Not run: blind A/B behavioral comparisons with no-skill controls (`/harden-skill` is explicit-only and requires user invocation) and live Chromium end-to-end execution of `qa_parallax.mjs` against a full 2.5D demo site.

## 2. Independent claim vetting

| Claim and upstream locator | Supporting and contrary evidence | Verdict and limits | Local consequence |
| --- | --- | --- | --- |
| sRGB linearization cutoff `0.03928` (`layer_pipeline.mjs:41`) | IEC 61966-2-1 and WCAG 2.1 relative luminance use `0.04045` (`0.03928` was an earlier WCAG 2.0 draft value) | Minor upstream discrepancy | Use exact `0.04045` in `pixel_contrast.mjs` |
| `position: fixed; inset: 0` over scroll spacer avoids Chromium HiDPI `position: sticky` clip limits (`nano-banana-parallax/SKILL.md:284-287`) | Matches documented compositor/layer clipping pitfalls on long sticky tracks; browser-version dependent | Supported engineering guard | Adopt in `parallax-story` and `ui-motion/references/performance.md` |
| Omit `decoding="async"` on cut-revealed 4K `<img>` tags and gate boot on Beat-0 `complete && naturalWidth > 0` (`nano-banana-parallax/SKILL.md:302-315`) | Omitting `decoding="async"` acts as a browser hint against 1-frame blank flashes when layers unhide; broken images also need `error` + timeout settling | Supported browser hint with error guard | Adopt in `parallax-story`, `ui-motion`, and `motion-film/references/live-browser.md` |
| Alpha-0 pixels keep RGB values that bleed under bilinear scaling unless filled (`layer_pipeline.mjs:294-300`) | Standard premultiplied/bilinear resampling leaks white `rgb(255,255,255)` around alpha fringes unless edge-bleed RGB is normalized | Supported graphics fact | Implement `clean-rgba --bleed` in `rgba_layers.mjs` |
| Median-only contrast misses bright spots, localized corners, `1366x768` bottom-line treeline crossings, and busy edges (`layer_pipeline.mjs:538-589`, `qa_capture.mjs:163-167`) | Distributional checks (worst-15%, `3x2` sub-cells, bottom-30% last line, `bg_std`) catch localized failures invisible to single-point sampling when background pixels are not masked out | Supported QA improvement with `--bg-image` | Implement shared `pixel_contrast.mjs` (`--bg-image` + fail-closed single estimate) + `1366x768` checks |
| Default `chromium.launch({ headless: true })` uses Playwright bundled Chromium (`qa_capture.mjs:262`), while explicit `CHROME_PATH` or `--executable` overrides could target installed Google Chrome | Launching installed Google Chrome on macOS triggers Chromium issue 577651758 keychain stalls blocking `gh` and TLS | Host safety guard on overrides | Enforce `validateExecutablePath` rejecting installed Google Chrome in `qa_parallax.mjs` |
| `gemini-nano-banana-3` + `@google/genai` + `sharp` pipeline (`layer_pipeline.mjs:19-23`) | Couples workflow to one vendor SDK, model name, and native C++ image library | Vendor lock-in | Keep `parallax-story` provider-agnostic, authentic-asset-first, and zero-npm-dependency |

## 3. Delivered-capability comparison across `demolab` and `greglum/skills`

| Upstream skill / artifact | Delivered capability | Closest local owner(s) | Local status before round | Disposition |
| --- | --- | --- | --- | --- |
| `skills/deep-research/SKILL.md` | Parallel subagent search decomposition (3-5 angles, 8-12 steps), straggler cancellation, 2-sentence summary + unresolved section | `deep-research/SKILL.md` (already adapted from `6a5e3641`) | Byte-identical upstream (`6a5e3641` == `482f4ef6`) | **Retain**; update `sources.md` recheck date (`2026-12-08`) |
| `skills/gemini-frontend-design/SKILL.md` | Format-matched first screens (no marketing hero on apps/docs/blogs), anti-50/50 split hero + KPI footer bar, anti-beige/terracotta reflex, `tabular-nums` over 3rd monospace font, non-button toggles, anti-decorative chips, below-the-fold true-height captures | `web-app-design`, `deslop-ui`, `design-system-craft`, `fit-surface` | Strong system-preserving rules, lacked explicit split-hero KPI strip, `tabular-nums` 3rd-font guard, decorative chip/button-wall leads, and true-height scrolled checks | **Adopt** non-dogmatic guards into `web-app-design` & `deslop-ui`; **Reject** universal 3-size/1-CTA/no-eyebrow bans where project `DESIGN.md` permits them |
| `skills/nano-banana-parallax/SKILL.md`, `prompt-recipes.md`, `layer_pipeline.mjs`, `qa_capture.mjs` | 5-6 beat 2.5D depth workflow (`z-scene`/`z-mid`/`z-near`), Z-sandwiched cover title, authentic/clean RGBA cutout pipeline (`clean-rgba`, `inspect-alpha`), fixed-stage asymmetric edge clamp, solid-spine `clip-path` wipes, deterministic `?p=&screenshot=&reducedMotion=`, `1440x900`/`1366x768`/`390x844` capture + pixel-contrast QA (`median`, `worst-15%`, `3x2`, bottom-30%, `bg_std`) | No dedicated 2.5D multi-plane scroll storytelling skill (`web-app-design`, `ui-motion`, `motion-film`, `system-anatomy`, `animate`, `creative-direction` each cover adjacent parts) | Pixel-contrast over imagery absent; RGBA edge-bleed & alpha-spine checks absent; 2.5D scroll-stage engineering unowned | **Author net-new skill `parallax-story`** (provider-agnostic, authentic-asset-first, zero npm deps) + share `pixel_contrast.mjs` with `web-app-design` + adopt decoding/culling/boundary guards in `ui-motion` & `motion-film` |

## 4. Applied changes

Skill prose (`SKILL.md`) is original synthesis, while `references/stage-and-prompts.md` and
scripts `pixel_contrast.mjs`, `rgba_layers.mjs`, `qa_parallax.mjs`, and `qa_browser.mjs` are Apache-2.0 adaptations
(`482f4ef68d6f`, Copyright 2026 Google LLC; `UPSTREAM_NOTICE` in each adapted script, adaptation
notice in `stage-and-prompts.md`, `scripts/LICENSE-APACHE-2.0.txt` in both bundles, and full
license text in `THIRD_PARTY_NOTICES.md`), paired with an original zero-dependency `png_codec.mjs` module.

1. **Shared zero-dependency PNG codec and pixel-contrast auditor (`skills/web-app-design/scripts/{png_codec,pixel_contrast}.mjs`, `skills/parallax-story/scripts/{png_codec,pixel_contrast}.mjs`):** Original pure-stdlib PNG codec and output guards (`png_codec.mjs`: IHDR-first ordering, chunk multiplicity/length checks, unknown critical chunk rejection, bounded `zlib.inflateSync` `maxOutputLength`, 8-bit `tRNS` masking, all 5 scanline filters, CRC32 check, color types 0/2/3/4/6, `ffmpeg` fallback via `-protocol_whitelist pipe -pix_fmt rgba` and private temp-file `tiff_pipe` decoding for 16-bit/packed/interlaced/non-PNG inputs, symlink/exclusive temp-link `writeFileSafe`, ANSI loop sanitizer) + Apache-2.0 adapted contrast auditor (`pixel_contrast.mjs`: WCAG 2.1 `0.04045` linearization, CSS Color 4 parsing, `--coords <auto|px|norm>` strict clipped box validation, opaque or `--matte` backing checks, `--bg-image` background-only sampling, fail-closed `INCONCLUSIVE` single-screenshot estimate, `node:test` specs in `test_pixel_contrast.mjs`). Byte-for-byte parity (`png_codec.mjs`, `pixel_contrast.mjs`, `LICENSE-APACHE-2.0.txt`) registered in `scripts/test_shared_copies.py`.
2. **Net-new provider-agnostic skill (`skills/parallax-story/`):**
   - `SKILL.md` and `references/stage-and-prompts.md`: read-only verify mode and build mode guards, split-door continuation, untrusted-data boundary, 5-stage multi-plane 2.5D workflow prioritizing photography/`blender-scene`/`svg-illustration`, asymmetric edge-clamping, solid-spine `clip-path` wipes, `error` + timeout boot settling, `<= 6` active textures, and deterministic `?p=<0..1>&screenshot=1&reducedMotion=1` hooks.
   - `scripts/rgba_layers.mjs`: Apache-2.0 adapted `clean-rgba` (integral-image despeckling, `alpha === 0` bleed fill, `--flip-x`, `--split-left`/`--split-right`, probed `cwebp`/`ffmpeg` `libwebp` export with `UNAVAILABLE` exit 2, duplicate-path and exclusive publish guards) and `inspect-alpha` (anchored outer borders, `--require-anchored`, contiguous `solidXBands`/`solidYBands` runs).
   - `scripts/qa_parallax.mjs` and `scripts/qa_browser.mjs`: Apache-2.0 adapted Playwright multi-viewport (`1440x900`, `1366x768`, `390x844`) + `?reducedMotion=1` + exact transition stop runner capturing background-only `*_bg.png` frames for `checkPixelContrast`, gating `window.__QA_TEXT_BOXES__` behind `--trust-page-boxes`, reading `-webkit-text-fill-color` and per-run `Range` text boxes, sanitizing logs, preflighting every output artifact, rejecting installed Google Chrome on macOS, and enforcing local-only network isolation (deny proxy, context routing, blocked service workers) without `--allow-remote`.
   - `scripts/test_parallax_story.mjs`: Offline unit + CLI tests for `rgba_layers.mjs`, `qa_parallax.mjs`, and `pixel_contrast.mjs`.
   - `references/sources.md`: Apache-2.0 attribution and local departures.
3. **Existing skill refinements:**
   - `skills/web-app-design/` (`SKILL.md`, `references/rendered-checks.md`, `references/design-synthesis.md`): wired `scripts/pixel_contrast.mjs` (`--bg-image`, `--matte`), added `1366x768` + scrolled true-height below-the-fold checks, `?p=<0..1>&screenshot=1` scroll hooks, format-appropriate opening screen guidance, `tabular-nums` discipline, and `parallax-story` boundary routing.
   - `skills/deslop-ui/references/catalog.md`: extended manual/rendered Reflex leads (`V1` beige/terracotta reflex, `V15` decorative chips + `"LIVE"`/`"SCROLL"` cues, `S2` button-wall filters, `S6` mechanical `50/50` split hero + KPI footer strip, `C1`/`C2` spec-first headings and atmospheric filler clichés).
   - `skills/ui-motion/` (`SKILL.md`, `references/{performance,rendered-review}.md`): added `parallax-story` routing, `position: fixed` stage vs Chromium sticky limits with `scroll(root)` / rAF reader, `decoding="async"` hint, `<= 6` active high-res textures, `filter: none` teardown, `?p=&screenshot=` hooks, and `start - 0.001` pre-wipe frame checks.
   - `skills/motion-film/` (`SKILL.md`, `references/{live-browser,sources-craft}.md`), `skills/system-anatomy/SKILL.md`, and `skills/animate/SKILL.md`: added `parallax-story` routing boundaries, cut-revealed plate decode hint with `error`/timeout fallback, conditional `filter: none` reset, and `cutTime - epsilon` pre-cut inspection.
   - `skills/deep-research/references/sources.md`: recorded December 8, 2026 unchanged recheck at `482f4ef68d6f`.
4. **Catalog, docs, and watchlist sync:** Updated `packs.json`, `.claude-plugin/marketplace.json`, `docs/catalog.md`, `docs/workflows.md`, `README.md`, `docs/README.md`, `THIRD_PARTY_NOTICES.md`, `docs/sources-and-credits.md`, `docs/research/sources.md`, `docs/research/developers.md`, `docs/research/lessons.md`, `docs/research/upstream-watchlist.json`, and `docs/maintainers/test_check_upstream_watchlist.py`.

## 5. Gaps, retained, and rejected

- **Retained:** `deep-research` (already aligned at `6a5e3641`, unchanged upstream).
- **Rejected:** Universal hard caps (`<= 3` font sizes everywhere, `<= 1` CTA everywhere, banning all eyebrows or vertical text unconditionally) that would override repository `DESIGN.md` contracts; `@google/genai` / `gemini-nano-banana-3` vendor coupling; `sharp` native dependency; default installed-Chrome launch on macOS.
- **Recorded capability boundaries:**
  1. Direct AI image generation (`generate` subcommand) is omitted from bundled scripts so the skill stays provider-agnostic and zero-dependency; users supply authentic assets or run their configured authorized image workflow.
  2. Non-PNG inputs to `pixel_contrast.mjs` / `rgba_layers.mjs` and `--webp-out` require local `ffmpeg` or `cwebp` on `PATH` (cleanly marked `UNAVAILABLE` exit 2 when absent).
  3. Live multi-viewport Chromium execution via `qa_parallax.mjs` requires Playwright in the project or via `--playwright`.

## 6. Validation

Single-run local results on branch `research/demolab-skills-audit`:
- `node --test skills/web-app-design/scripts/test_pixel_contrast.mjs` -> PASS (7/7 tests, exit 0)
- `node --test skills/parallax-story/scripts/test_parallax_story.mjs` -> PASS (3/3 tests, exit 0)
- `python3 -B -I scripts/check.py` -> PASS (115 skills checked, 0 errors, exit 0)
- `python3 -B -I scripts/check_comments.py` -> PASS (310 files scanned, 0 baseline comments allowed, exit 0)
- `python3 -B -I docs/maintainers/check_upstream_watchlist.py --validate` -> PASS (71 repos across 2 files, 68 ignored, exit 0)
- `python3 -B -I -m unittest discover -v -s docs/maintainers -p 'test_*.py'` -> PASS (10 tests, exit 0)
- `python3 -B -I -m unittest discover -q -s scripts -p 'test_shared_copies.py'` -> PASS (3 tests, exit 0)
- `python3 -B -I -m unittest discover -q -s scripts -p 'test_check*.py'` -> PASS (59 tests, exit 0)
- `gitleaks dir . --no-banner --redact --config .gitleaks.toml` -> PASS (no leaks found, exit 0)
- Full repository gate `sh scripts/verify.sh` -> executed after final edits; exact receipt reported in round completion summary.
- Blind A/B behavioral comparisons (`/harden-skill`) -> NOT RUN (explicit-only; requires user invocation).

## 7. Process lessons

1. Auditing numeric constants during implementation caught upstream's WCAG 2.0 `0.03928` sRGB linearization cutoff (`layer_pipeline.mjs:41`), corrected to IEC 61966-2-1 / WCAG 2.1 `0.04045` in `pixel_contrast.mjs`.
2. Wave 1 multi-provider review also proved that glyph-color masking on a single screenshot can discard white stripes matching white text and falsely report `PASS`, leading to dual background-only capture (`--bg-image`) and fail-closed `INCONCLUSIVE` gating.
3. Implementing pure-stdlib PNG decoding/encoding (all 5 scanline filters + CRC32) avoided adding a heavy native `sharp` npm build while keeping `png_codec.mjs` and `pixel_contrast.mjs` portable and shared-copy verifiable.

## 8. Not done and recheck triggers

- **Untested behavioral changes:** Run `/harden-skill` or `$harden-skill` (explicit-only, requires user invocation) on `parallax-story`, `web-app-design`, `deslop-ui`, `ui-motion`, and `motion-film`.
- **Recheck triggers:** Upstream commits in `google-gemini/demolab` past `482f4ef68d6faf4daca4443aca7a63d073f8f21d`, or changes to Chromium `position: sticky` / async image decoding behavior.
