# Google Gemini DemoLab (`google-gemini/demolab`)

- **Date:** 2026-12-08
- **Branch & base SHA:** `research/google-gemini-demolab-2026-12-08` off `main` (`7cfccb5`)
- **Pinned upstream revision:** `google-gemini/demolab` `482f4ef` (2026-12-08, `Apache-2.0`)
- **Scope:** Focused URL intake (`url-and-source-intake.md`): live GitHub tree, commits, license, plugin manifests, all 3 skill bundles (`deep-research`, `gemini-frontend-design`, `nano-banana-parallax`), and bundled Node.js pipeline/QA scripts (`layer_pipeline.mjs`, `qa_capture.mjs`, `package.json`).
- **Integration:** Base implementation in `5ed0531`. PR #7 adds the standalone workflow and adjacent motion guidance; its inherited head was `b6e91f0`.

## 1. Upstream inventory and recency

`google-gemini/demolab` holds three Gemini team skills plus multi-harness marketplace and plugin metadata (`plugin.json`, `.agents/plugins/marketplace.json`, `.claude-plugin/`, `.codex-plugin/plugin.json`, `.cursor-plugin/plugin.json`):

| Path | Commit & date | Delivered assets | Notes |
| --- | --- | --- | --- |
| `skills/deep-research` | `6a5e364` (2026-11-27) | `SKILL.md` only | Already adapted locally (`deep-research/references/sources.md`); zero changes since Nov 27 |
| `skills/gemini-frontend-design` | `cd0c1f8` (2026-11-10) | `SKILL.md` only | Unchanged since Nov 10; strong formatting/typo/reflex bans, zero bundled scripts |
| `skills/nano-banana-parallax` | `482f4ef` (2026-12-08) | `SKILL.md`, `references/prompt-recipes.md`, `scripts/layer_pipeline.mjs`, `scripts/qa_capture.mjs`, `scripts/package.json` | Newest skill (merged Dec 8); real Sharp + `@google/genai` + Playwright verification pipeline |

DemoLab's `README.md` reports internal blind evaluation preferences (`> 90%` for `deep-research` with Gemini 4; `67%` vs no skill and `75%` vs popular third-party skills for `gemini-frontend-design`). Those figures are upstream claims and were not independently verified.

## 2. Capability comparison and dispositions

| Upstream capability | Local owner | Local status before round | Disposition |
| --- | --- | --- | --- |
| Rendered WCAG pixel-contrast audit (median, `p15`, `2x2`/`3x2` sub-cells, bottom-30% `p20`, `bg_std`, translucent alpha) and RGBA edge-contact / solid wipe-band inspection | `web-app-design` | `axe-core` checked DOM tokens only; zero pixel-level contrast or transparent-layer bounds checker in Python stdlib | **Adopt** stdlib modules (`web-app-design/scripts/png_decode.py` + `check_pixel_contrast.py`): streaming box-region contrast screening (`--strict-min`, `min_ratio_xy`, explicit `--units px --scale`, `--backdrop`, `--screen-composite` with subcell ambiguity check), bounded zlib inflation, sRGB-only profile enforcement, 100%-opaque wipe bands (`opaque_wipe_*_bands_pct`), and ADR 0012/0028 safe I/O |
| Multi-plane `2.5D` scroll storytelling architecture (3-plane spatial plan, `position: fixed` `16:9` overscan stage, `min(vw, dvh)` scaling, inward edge clamp, omitted `decoding="async"`, `<= 6` 4K textures, dark-bleed RGBA prep, single unbroken wipe band `clip-path`, `?p=`/`?screenshot=1` hooks, CSS Color 4 1x1 `<canvas>` extraction, pre-wipe boundary captures) | `web-app-design`, `rendered-checks.md` | Had `tactile-3d.md` for deformable Three.js meshes, lacked `2.5D` layered scroll parallax engineering and transition-seam QA | **Adopt** (`web-app-design/references/layered-parallax.md` + `rendered-checks.md` + `SKILL.md` routing) |
| Opening-screen discipline (working screens open at scroll zero; break `50/50` split-hero + KPI-strip reflex), starting defaults of `<= 2` fonts (`tabular-nums`) and `<= 3` body size steps, non-button selection controls, benefit-led marketing copy, and catalog tells (`warm-beige/terracotta` reflex, non-interactive chips, `"quietly"`/`"unhurried"`, spec-first headings) | `web-app-design` (`design-synthesis.md`), `deslop-ui` (`catalog.md`) | Covered purple-neon gradients, card cages, and verb slop, but missed warm-beige/terracotta defaults, split-hero KPI strips, button walls, and 3-step body scale defaults | **Adopt** scoped original rules in `design-synthesis.md` and manual review entries in `deslop-ui/references/catalog.md` |
| Rights-safe moodboard intake (summarize third-party inspiration into written Style Anchors; pass image inputs only for self-generated plates or project-owned assets) | `creative-direction` (`SKILL.md`, `sources.md`) | Regulated lighting-world unity and single roles on boards, without explicit text-only distillation guidance | **Adopt** in `creative-direction/SKILL.md` Phase 4 |
| Bounded multi-agent primary-source research workflow (`deep-research`) | `deep-research` | Adapted Nov 28 at `6a5e364` with stronger neutrality and untrusted-data/privacy rules | **Retain** (zero upstream changes past `6a5e364`) |
| Vendor-coupled `@google/genai` Nano Banana 3 image generation vs binary npm `sharp` WebP/dark-bleed processor (`NODE >= 22`) | None (portable zero-dep catalog) | Portable skills avoid vendor image SDKs/keys (`@google/genai`, `GEMINI_API_KEY`) and binary npm deps (`sharp`) | **Gap** (`@google/genai` stays outside portable skills; portable PNG alpha-fringe despeckling without `sharp`/WebP remains an optional stdlib enhancement or user installs `nano-banana-parallax` directly) |
| Native plugin manifests across Antigravity (`plugin.json` for `agy plugin install`), Codex (`.agents/plugins/marketplace.json` + `.codex-plugin/plugin.json`), and Cursor (`.cursor-plugin/plugin.json`), plus `npx ctx7 skills install` doc option | Repo packaging (`.claude-plugin/marketplace.json`, `packs.json`, `harnesses.json`, `scripts/check.py`) | Ships `.claude-plugin/marketplace.json` matching 7 packs and excluding 5 `codex_only` skills; lacks native Antigravity/Codex/Cursor manifests | **Gap** (deferred pending official schema verification for multi-pack selective installs so `codex_only` isolation is preserved across Codex vs Antigravity/Cursor) |

## 3. Applied changes

1. **`skills/web-app-design/scripts/png_decode.py`**, **`check_pixel_contrast.py`**, & **`test_check_pixel_contrast.py`**: Independent stdlib non-interlaced 8-bit sRGB PNG decoder (bounded `zlib.decompressobj`, contiguous `IDAT`, empty `IEND`, explicit `tRNS`/non-sRGB `iCCP`/`cICP`/`gAMA`/`cHRM` rejection, `O_NONBLOCK` regular-file read, symlink-safe atomic temp+link/replace writes) + streaming constant-memory WCAG contrast screener (`min_ratio`/`min_ratio_xy`/`below_required_px`/`--strict-min`, explicit `--units px|norm`, `--scale`/`--crop-x`/`--crop-y` plus per-box `scale`/`cropX`/`cropY`, `--screen-composite` with subcell ambiguity propagation, `--backdrop`) and `alpha` 1px edge contact + `alpha == 255` 100%-opaque wipe-band inspector (`opaque_wipe_x_bands_pct`, `opaque_wipe_y_bands_pct`), backed by planted-defect tests.
2. **`skills/web-app-design/references/layered-parallax.md`**, **`SKILL.md`**, **`references/design-synthesis.md`**, and **`references/rendered-checks.md`**: Added multi-plane `2.5D` scroll storytelling guidance (`data-screenshot-ready="1"` hook, 100%-opaque wipe-band `clip-path` guidance, sRGB text-hidden contrast screening + `--units px --scale <dpr>` + CSS Color 4 1x1 `<canvas>` reads), scoped layout/type defaults, non-button selection controls, and provenance.
3. **`skills/deslop-ui/references/catalog.md`**: Updated manual review entries `V1`, `V15`, `S2`, `S6`, and `C2` with clean separated provenance outside `scripts/ui-tells.sh`.
4. **`skills/creative-direction/SKILL.md`** & **`references/sources.md`**: Added rights-safe Style Anchor moodboard intake guidance and linked `web-app-design` among downstream consumers.
5. **Research & watchlist records**: Updated `docs/research/upstream-watchlist.json` (70 -> 71 repos), `docs/maintainers/test_check_upstream_watchlist.py`, `docs/research/sources.md`, `docs/research/developers.md`, and `docs/research/lessons.md`.

## 4. Validation and recheck triggers

- `sh scripts/verify.sh` -> PASS (exit 0; 114 skills checked, 0 errors; 305 files scanned, 0 baseline comments; all maintainer, catalog, Python, and Node test suites passed including `17/17` in `web-app-design`, `13/13` in `deslop-ui`, `6/6` in `creative-direction`, and `10/10` in `docs/maintainers`).
- `gitleaks dir . --no-banner --redact --config .gitleaks.toml` -> PASS (exit 0; ~13.03 MB scanned, no leaks found).
- Behavioral A/B evaluations (`/harden-skill` / `$harden-skill`) on `web-app-design`, `deslop-ui`, and `creative-direction`: NOT RUN (explicit-only skill requires user invocation).
- Recheck when `google-gemini/demolab` commits past `482f4ef`, or when adding native Antigravity/Codex/Cursor plugin manifests with `codex_only` isolation.

## 5. PR #7 reconciliation

The [standalone parallax-story bundle](../../skills/parallax-story/SKILL.md) owns asset preparation,
chapter-based captures, and automated contrast screening. It supports authentic or cleared assets,
with image generation optional. Its Node tooling includes RGBA despeckling, clear-pixel color fill,
border and continuous wipe-band inspection, and optional WebP export. Its Playwright runner captures
chapter stops at desktop, short-laptop, and phone sizes. It adds reduced-motion frames at
1440×900 and pre-wipe frames at that size when you pass `--transitions`. Check those states
manually at narrower sizes. The browser check needs a running story with a screenshot-ready signal.
The [bundle source record](../../skills/parallax-story/references/sources.md) lists the upstream
files and local changes.

`web-app-design` retains its Python checker, including strict minimum contrast checks and HiDPI
coordinate support. The Node contrast helper stays inside the standalone bundle so a pack install
can run its capture workflow with the matching checker. Treat the automated distribution metrics
as screening and review failing regions against actual glyph coverage before signing off.
Clear-pixel RGB fill addresses fringe artifacts observed in some asset pipelines. Check exported
layers over the actual background at rendered scale.

`ui-motion` and `motion-film` add guidance for image readiness, pre-cut inspection, and
ending inactive effects. `animate` and `system-anatomy` point to the dedicated workflow.
`deep-research` records the unchanged upstream recheck. The Python checker and the original
`creative-direction` Style Anchor work remain part of the reconciled catalog.

The repository-level [third-party notice](../../THIRD_PARTY_NOTICES.md) and the standalone license
cover the Apache-2.0 adaptations. The bundle has no vendor image-generation SDK.
