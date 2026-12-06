# ibelick/skills review (Julien Thibeaut)

- **Date:** 2026-12-06
- **Branch & base SHA:** `research/ibelick-skills-2026-12-06` off `main` (`1949f15515bca94b0d3394ffc1fd19689d10de66`)
- **Window:** Focused URL round (`https://github.com/ibelick/skills`)
- **Lanes run:** Focused URL intake (`url-and-source-intake.md`): full seed and bundled-code inspection, outbound repo check (`ibelick/ui-skills`), independent web vetting, delivered-capability comparison, bounded owner refinements + machinery, and registry upkeep.
- **Change authority:** Agent-selected bounded local refinements and `check_motion.py` extension inside an isolated worktree on branch `research/ibelick-skills-2026-12-06`; no commits, pushes, PRs, installs, or upstream script runs.

## 1. Method and limits

- Inspected `ibelick/skills` via a blobless clone pinned at `aa3806d9817883d1c9d7a0a31d14d22d2da06571` (`2026-12-04T08:41:04Z`, `MIT`, Copyright 2026 Julien Thibeaut). Read all 14 `SKILL.md` files, `improve-ui/{agents/openai.yaml,references/plan-template.md}`, `extract-taste/{measure.mjs,canvas/canvas.js,canvas/index.html}`, and `session-reels/{reel,parse,redact,review,serve,export,sessions,storyboard}.ts` plus `test/security.mjs`.
- Inspected outbound repository `ibelick/ui-skills` via `gh api` at `c15ee7ffda94afbfc91859487d9a2819d19da111` (`2026-12-05T09:21:37Z`, `MIT`): confirmed its `skills/` directory moved to `ibelick/skills`; `ibelick/ui-skills` now hosts only the web directory, CLI, and MCP server.
- Recency judged from commit timestamps (`2026-12-04` and `2026-12-05`). No upstream scripts, installers, or tests were executed.
- Outbound catalog URLs (`ui-skills.com/skills/ibelick`, `ibelick.com/skills`) classified as distribution navigation (deferred; Git source read directly). Cited external specs (`@google/design.md`, Node 22.18 `stripTypeScriptTypes`, CSS Scoping `@font-face` in Shadow DOM, MDN `overscroll-behavior-x`, Khronos PBR Neutral vs. ACES, Poly Haven CC0 API, Apple 2026 dimensional drawings) were checked via independent web search.
- Not run: blind A/B behavioral comparisons with no-skill controls (`/harden-skill` is explicit-only and requires user invocation).

## 2. Independent claim vetting

| Claim and locator | Supporting and contrary evidence | Verdict and limits | Local consequence |
| --- | --- | --- | --- |
| `@font-face` in Shadow DOM is ignored (`extract-taste/canvas/index.html:7`) | CSS Scoping defines tree-scoped names, but engines fail or diverge on shadow-root `@font-face`; global `<head>` + inherited `font-family` is reliable | Supported browser quirk (2026-12-06) | Adopt in `web-app-design` & `design-system-craft` |
| Node 22.18+ runs `.ts` via `stripTypeScriptTypes` (`session-reels/SKILL.md:11`, `export.ts:12`) | Node docs confirm default type stripping in v22.18.0/v23.6.0+ and `node:module` API; erasable syntax only, ignores `tsconfig.json`, no type check | Supported with `>=22.18` runtime floor | Record floor in `session-reels` gap; keep catalog scripts Python 3.10+/Node 18+ |
| `overscroll-behavior-x: none` blocks Chrome history swipes (`create-canvas/SKILL.md:112-115`) | MDN and WebKit docs confirm horizontal boundary history-swipe suppression without `pushState` traps; needs real trackpad test | Supported CSS standard | Adopt in `web-app-design/references/live-comparison.md` |
| `@google/design.md` `export --format css-tailwind` can exit 0 with missing categories (`create-design-md/SKILL.md:111-151,220-235`) | Official `google-labs-code/design.md` docs confirm `spec`/`lint`/`export` (`css-tailwind`, `json-tailwind`, `dtcg`); checking emitted token families catches silent drops | Supported safeguard; alpha schema subject to drift | Adopt in `web-app-design/references/design-synthesis.md` |
| ACES S-curves wash out light-grey UI on white; neutral/linear-to-knee preserves legibility (`photographing-software/SKILL.md:190-200`) | Khronos PBR Neutral spec confirms ACES shifts/compresses authored base colors, motivating 1:1 linear mapping up to a soft shoulder | Supported graphics fact | Adopt in `blender-scene/SKILL.md` |
| Poly Haven HDRIs/textures are CC0 (`photographing-software/SKILL.md:139-144`) | Poly Haven docs confirm CC0 assets and free API (requesting tool disclosure and custom `User-Agent`) | Supported; already in `blender-scene` | Retain existing note |
| 2026 Apple device dimensions (`iPhone 18 Pro`, `iPhone Duo`, `MacBook Neo`) (`device-frames/SKILL.md:48-165`) | Independent references confirm 2026 Apple Accessory Dimensional Drawings exist (`iPhone 18 Pro` 150.01x71.85 mm, open `iPhone Duo` ~164.6x117.8 mm); point ratios/bezels are approximations | Mixed (mm specs verified; point ratios/bezels inferred) | Keep `device-frames` as gap; require dated reference if built |
| Auto-probing `/Applications/Google Chrome.app` first (`measure.mjs:32`, `export.ts:37`) | Headless automation against installed Google Chrome on macOS triggers Chromium issue 577651758 keychain stalls blocking `gh`/TLS | Contradicted for shared macOS hosts | Do not copy lookup; require `CHROME_PATH` to Playwright Chromium if installing upstream |

## 3. Sources and delivered capability comparison

All 14 skills live in [`ibelick/skills`](https://github.com/ibelick/skills/tree/aa3806d9817883d1c9d7a0a31d14d22d2da06571) (`aa3806d98178`, 2026-12-04, `MIT`). [`ibelick/ui-skills`](https://github.com/ibelick/ui-skills/tree/c15ee7ffda94afbfc91859487d9a2819d19da111) (`c15ee7ffda94`, 2026-12-05, `MIT`) hosts only the web directory/CLI/MCP.

| Skill | User outcome | Source mechanism (not run) | Local owner & entrypoint | Local status | Disposition |
| --- | --- | --- | --- | --- | --- |
| `extract-taste` | Extract URL/image styles, hover shots, palette, used keyframes into live Shadow DOM canvas + 1:1 linter | `measure.mjs` (625 LOC, Node 18+ CDP) + `canvas/{canvas.js,index.html}` | `web-app-design` (`build_variant_board.py` static screenshots, `design-synthesis.md`) | Partial (no CDP extractor or live taste canvas) | **Adopt** rules in `web-app-design` + **Gap** (tool) |
| `session-reels` | Turn coding-agent JSONL sessions into swipeable local reel feed + MP4 with redaction and review hash | 13 `.ts` files + `test/security.mjs` (454 LOC); Node 22.18+ + Chrome + ffmpeg | `analyze-agent-history`, `motion-film`, `security-audit` (`coverage.md`) | Absent for reel app; partial for security rules | **Adopt** security rules in `security-audit` + **Gap** (app) |
| `filming-software` | Product films with 3D camera moves, hard cuts, offline render, and cut-blink QA | `SKILL.md` (172 LOC); Three.js/Chrome/ffmpeg (`signalstats`, `tblend`) | `motion-film` (`check_motion.py`, `app-films.md`, `render-review.md`) | Partial (lacked cut-blink detector & scroll-capture guards) | **Adopt** `--check-cut-blinks` + refs in `motion-film` |
| `photographing-software` | Photoreal 3D software shots on devices with HDRI, CoC blur, and linear UI legibility | `SKILL.md` (259 LOC); Three.js/headless browser + Poly Haven HDRI | `blender-scene` (`SKILL.md`, `review_sheet.py`), `web-app-design` | Partial (lacked UI-screen tone-map/pitch rules; no WebGL rig) | **Adopt** 3D screen rules in `blender-scene` + **Gap** (WebGL rig) |
| `device-frames` | Composite media/UI into deterministic vector device frames from dimensional drawings | `SKILL.md` (228 LOC); dimensional tables + coordinate math | None dedicated (`web-app-design`, `svg-illustration`) | Absent | **Gap** (owner decision: build vs. install MIT bundle) |
| `create-canvas` | Freeform pan/zoom exploration canvas with source registry and isolated gestures | `SKILL.md` (162 LOC); contract realized in `extract-taste/canvas/canvas.js` | `web-app-design` (`live-comparison.md`), `prototype` (single-slot picker) | Partial (lacked pan/zoom contract & runtime) | **Adopt** contract in `live-comparison.md` + **Gap** (runtime) |
| `component-canvas` | Non-invasive pan/zoom UI component explorer with single-prop comparisons | `SKILL.md` (123 LOC); non-invasive wrapping + single-axis rules | `design-system-craft` (`checks.md`), `web-app-design` | Partial (lacked non-invasive single-axis contract & runtime) | **Adopt** contract in `design-system-craft` + share **Gap** |
| `create-design-md` | Derive/reconstruct `DESIGN.md` with 3-proof URL gate and `@google/design.md` checks | `SKILL.md` (254 LOC); flat keys, mapping typography, export emission check | `web-app-design` (`design-synthesis.md#deriving-a-design-record`) | Partial (Oct 25 pin lacked 3-proof & emission checks) | **Adopt** update + refresh pin to `aa3806d98178` |
| `improve-ui` | Strictly read-only UI audit with 3-proof gate, falsification pass, and `design-plans/` | `SKILL.md` (116 LOC) + `references/plan-template.md` + `openai.yaml` | `deslop-ui` (Audit mode) + `to-spec` | Partial (`deslop-ui` lacked runtime-trace & falsification step) | **Adopt** refinement in `deslop-ui`; **Retain** owners |
| `fixing-metadata` | Audit titles, canonical/`og:url` parity, absolute OG images, staging `noindex`, JSON-LD | `SKILL.md` (112 LOC) | `web-app-design` (`rendered-checks.md`) | Absent in catalog prose | **Adopt** metadata check in `rendered-checks.md` |
| `fixing-motion-performance` | Fix jank: FLIP, Scroll/View Timelines, `blur<=8px`, View Transitions interruption bounds | `SKILL.md` (151 LOC) | `ui-motion` (`performance.md`), `review-animations` | Partial (lacked blur ceiling, timelines, View Transitions) | **Adopt** extension in `ui-motion/references/performance.md` |
| `baseline-ui` | Opinionated Tailwind + `motion/react` + Base UI anti-slop baseline | `SKILL.md` (85 LOC) | `deslop-ui`, `web-app-design`, `ui-motion`, `web-design-guidelines` | Implemented (without stack lock-in) | **Retain** (preserve target repository stack) |
| `fixing-accessibility` | Priority-ordered HTML/ARIA/keyboard/focus audit | `SKILL.md` (136 LOC) | `deslop-ui`, `fit-surface`, `web-app-design`, `web-design-guidelines` | Implemented | **Retain** (covered across existing owners) |
| `ui-skills-root` | Route UI tasks via `npx ui-skills` CLI | `SKILL.md` (59 LOC) | `docs/workflows.md`, `packs.json`, skill descriptions | Implemented natively | **Reject** (vendor CLI router) |

## 4. Applied changes

All edits are original prose or pure-Python stdlib code; zero upstream prose or code copied.

1. **`motion-film`** (`scripts/check_motion.py`, `scripts/test_check_motion.py`, `references/{app-films,render-review,review-helpers,sources}.md`): added `--check-cut-blinks` (`ffmpeg signalstats YAVG` 1-2 frame transient dip/flash detector passing clean hard cuts) with unit + live `ffmpeg` tests, plus pre-scroll capture settling, <30% viewport sticky-bar filtering, deterministic recording-texture seeking, and glide-through-cuts guidance. Source: `filming-software` (`aa3806d98178`, MIT). Proof: `test_check_motion.py` (8/8 PASS) + `verify.sh`; behavioral A/B untested.
2. **`web-app-design`** (`references/{design-synthesis,rendered-checks,live-comparison}.md`): refreshed `Deriving a design record` with 3-proof URL gate, flat token keys, mapping typography, `@google/design.md spec`/category-emission check, and pin `aa3806d98178`; added used-vs-unused `@keyframes`, canvas/video/iframe DOM-extraction limits, proportional layout rules, Application test element, and gitignored `source.*` slot; added public metadata/share-card checks; added pan/zoom canvas isolation, `overscroll-behavior-x: none`, global `<head>` `@font-face` for Shadow DOM, and bounded camera persistence. Source: `create-design-md`, `extract-taste`, `fixing-metadata`, `create-canvas`, `component-canvas` (`aa3806d98178`, MIT). Proof: `verify.sh`; behavioral A/B untested.
3. **`design-system-craft`** (`references/checks.md`): added non-invasive showcase wrapping, single-axis prop comparison, and global `<head>` `@font-face` Shadow DOM note. Source: `component-canvas`, `extract-taste` (`aa3806d98178`, MIT). Proof: `verify.sh`; behavioral A/B untested.
4. **`deslop-ui`** (`SKILL.md`, `references/catalog.md`): added runtime-path tracing and pre-report owner falsification before reporting defects. Source: `improve-ui` (`aa3806d98178`, MIT). Proof: `verify.sh`; behavioral A/B untested.
5. **`ui-motion`** (`references/performance.md`): added `blur() <= 8px`/large `backdrop-filter` bounds, Scroll/View Timelines + `IntersectionObserver` over `scroll` polling, and View Transitions interruption limits. Source: `fixing-motion-performance` (`aa3806d98178`, MIT). Proof: `verify.sh`; behavioral A/B untested.
6. **`blender-scene`** (`SKILL.md`, `references/portability-and-safety.md`): added 3D UI-screen rendering rules (emissive + Fresnel reflection, Khronos PBR Neutral / linear-to-knee tone mapping, near-zero bloom on light UI, `atan(tan(tilt) * cos(yaw))` pitch). Source: `photographing-software` (`aa3806d98178`, MIT) + Khronos PBR Neutral. Proof: `verify.sh`; behavioral A/B untested.
7. **`security-audit`** (`references/{coverage,sources}.md`): added private localhost UI server checks (`Host: 127.0.0.1:<port>`, `Sec-Fetch-Site` + custom header on mutations, one-time CLI launch ticket), pre-truncation redaction after ReDoS bounds, and content-addressed review gates for unredacted media. Source: `session-reels` (`serve.ts`, `redact.ts`, `review.ts`, `test/security.mjs`, `aa3806d98178`, MIT). Proof: `verify.sh`; behavioral A/B untested.

## 5. Gaps, retained, and rejected

- **Actionable functional gaps (4, owner decisions needed):**
  1. **Taste-extraction CDP CLI & Shadow DOM canvas (`extract-taste`):** Owner `web-app-design` or new skill. Acceptance: Playwright-Chromium CDP (never `/Applications/Google Chrome.app` on macOS) style/hover/palette/grid extractor + offline Shadow DOM canvas + 1:1 linter. Next action: decide build vs. install upstream MIT with `CHROME_PATH` pinned.
  2. **Multi-harness session-reel generator (`session-reels`):** Owner new skill sharing `analyze-agent-history` readers. Acceptance: Claude Code/Codex/Antigravity JSONL parsing + pre-truncation redaction + hardened `127.0.0.1` feed + content-addressed export review gate + Playwright Chromium render. Next action: decide multi-harness build vs. upstream MIT (Claude Code only).
  3. **Deterministic vector `device-frames` & WebGL `photographing-software`:** Owner new specialist skill(s) or `blender-scene`/`svg-illustration` references. Acceptance: dated hardware reference + vector coordinate renderer verifying alpha-0 exterior and continuous foldable display bounds. Next action: decide if marketing/App Store staging demand warrants a catalog skill.
  4. **Reusable spatial pan/zoom canvas runtime (`create-canvas`/`component-canvas`):** Owner `prototype` or `design-system-craft`. Acceptance: zero-build wrapper passing nested-scroll, native portal screen-space, and Chrome horizontal-swipe checks. Next action: decide if needed beyond `prototype`'s single-slot picker.
- **Retained:** `baseline-ui`, `fixing-accessibility`, standalone `improve-ui` (`deslop-ui` + `to-spec`).
- **Rejected:** `ui-skills-root`.

## 6. Validation

Single-run local results on branch `research/ibelick-skills-2026-12-06`:
- `python3 -B -I -m unittest discover -v -s skills/motion-film/scripts -p 'test_check_motion.py'` -> PASS (8 tests, exit 0; single run)
- `sh scripts/verify.sh` -> PASS (110 skills, 0 errors; 272 files comment check passed; 122 script tests, 39 maintainer tests, all skill script suites passed, exit 0; single run)
- `gitleaks dir . --no-banner --redact --config .gitleaks.toml` -> PASS (no leaks found, exit 0; single run)
- Blind A/B behavioral comparisons (`/harden-skill`) -> NOT RUN (explicit-only; requires user invocation).

## 7. Process lessons

1. **Repo relocation check:** `ibelick/ui-skills` moved its skills to `ibelick/skills` while keeping the web directory/CLI/MCP in `ibelick/ui-skills`. Check a repo's `README.md` for a sibling repo when `skills/` disappears before assuming deprecation.
2. **macOS Chrome binary precedence:** Both `extract-taste/measure.mjs` and `session-reels/export.ts` probe `/Applications/Google Chrome.app` before Playwright Chromium; always audit binary precedence on macOS against Chromium issue 577651758 (precedent: `motion-film/references/sources.md`, Nov 27 `render_loop.mjs`).
3. **Synthetic cut-blink test spacing:** Placing a blink only 2 frames after a cut turns the 2-frame shot itself into an ambiguous pulse; realistic >=3-frame shot fixtures keep cut-blink detectors honest.
4. **Registry size gate upkeep:** `developers.md` hit 18,733 bytes before this round; moving Oct 29 to Nov 4 entries verbatim into `developers-through-2026-11-04.md` before appending preserves headroom under the 5,000-token pre-commit ceiling (repeat of `lessons.md:19`).

## 8. Not done and recheck triggers

- **Untested behavioral changes:** Run `/harden-skill` or `$harden-skill` on `motion-film`, `web-app-design`, `design-system-craft`, `deslop-ui`, `ui-motion`, `blender-scene`, and `security-audit`.
- **Owner decisions pending:** Build vs. install decisions for the 4 recorded functional gaps above.
- **Recheck triggers:** Commits on `ibelick/skills` past `aa3806d98178` or `ibelick/ui-skills` past `c15ee7ffda94`, `@google/design.md` 1.0, FFmpeg `signalstats` format changes, or Node.js type-stripping changes.
