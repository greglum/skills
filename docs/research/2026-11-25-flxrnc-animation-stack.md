# Animation, video, and design stack research (flxrnc 15 repositories)

November 25, 2026. Focused URL research round. Branch
`research/2026-11-25-flxrnc-animation-stack` in an isolated worktree off `main` (`d08f5ed`).
Seed: `https://x.com/flxrnc/status/2125681086722097551?a=IYCbxhJ0zzLtpE33j-Y&s=46` (canonical
`https://x.com/flxrnc/status/2125681086722097551`, posted Nov 25, 2026 by Florence `@flxrnc`),
plus its quoted post `https://x.com/flxrnc/status/2120207374250049675` and linked X Article
`https://x.com/i/article/2120190721084862464` (*The Fable 5.2 Motion Playbook: One Prompt, One
Film*, published Nov 10, 2026). The user invoked `$skill-research` asking to assess each repo
and consider creating new skills, orchestrating existing skills, and refining existing skills.

## Method and limits

- **X recovery route ledger:**
  - Official public embed (`publish.x.com/oembed`): `RETRIEVED` (truncated at "Sakuga VFX...").
  - Independent public extraction (`api.fxtwitter.com/2/status/2125681086722097551` via
    `skills/skill-research/scripts/recover_x.py --secondary`): `RETRIEVED` (full post text,
    all 15 GitHub links, video metadata, quoted post, and full 283-block X Article with 54
    entities). Labeled secondary extraction and corroborated against primary repositories and
    independent documentation.
  - Author-copy web search: `PARTIAL` (corroborated author identity and repo themes).
  - Permitted browser: `NOT APPLICABLE` (post text, all 15 repo links, and quoted Article body
    recovered via public APIs; the attached 35.9 s video playback was not watched).
- **Primary repository inspection:** fetched metadata, commit SHAs, commit dates, licenses,
  READMEs, file trees, and 43 pinned primary source files (`SKILL.md`, references, scripts,
  linters, telemetry/safety modules) across all 15 repositories via `gh api`.
- **Independent web verification:** verified FFmpeg `freezedetect` and `ebur128` post-AAC true
  peak inflation, Real-ESRGAN video temporal flickering and text hallucination limits, Blender
  CLI `-b --factory-startup -P` left-to-right option order, and WCAG 2.2.2 /
  `prefers-reduced-motion` / `<feTurbulence>` filter performance limits.
- **Not run:** live Blender renders, browser runtime trials of upstream tools, installing
  upstream packages/hooks, or blind with-vs-without-skill behavioral comparisons for the new
  or edited skills (run `/harden-skill <path>` or `$harden-skill <path>` for behavioral proof).

## Sources and capability comparison

| Source | Pinned SHA and date | License | Core capability and evidence | Local owner and status | Disposition |
| --- | --- | --- | --- | --- | --- |
| [JDhruv14/line-art-animation](https://github.com/JDhruv14/line-art-animation) | `c43d698913`, 2026-11-10 | MIT | SVG+TS ink line-art skill, open-stroke limbs, gait solver, day/night `currentColor`, `?debug` stepping, VFR `clip.ts` period/blob matcher | Absent as dedicated SVG art owner; partial overlap in `animate` and `motion-film` | **Adopt**: new `svg-illustration` skill + `motion-film` VFR note |
| [finktheartist/sakuga-vfx](https://github.com/finktheartist/sakuga-vfx) | `c3dabb1739`, 2026-11-15 | MIT | 12 anime-style canvas-VFX web components, skill + `look.mjs` stepped-clock reaction sheet | `animate` covers UI motion (rare-tier delight), no stepped-sheet VFX recipe | **Adopt** refinement in `animate/references/recipes.md`; reject standalone skill (narrow niche) |
| [rough-stuff/rough](https://github.com/rough-stuff/rough) | `56a2762171`, 2023-11-20 | MIT | <9 kB Canvas/SVG sketchy primitive library (no skill) | External drawing library; referenced in new `svg-illustration` | **Retain** as optional library; no standalone skill |
| [motion-canvas/motion-canvas](https://github.com/motion-canvas/motion-canvas) | `7b91435c30`, 2026-07-02 | MIT | Programmatic TS animation editor/renderer; unchanged since Oct 26 pin | `motion-film` routes to existing renderer; capture-driver remains external | **Retain** (unchanged SHA) |
| [Forward-Future/scarlet](https://github.com/Forward-Future/scarlet) | `fcb077e0ee`, 2026-11-26 UTC | MIT | Tauri 2 AI video editor + MCP + 11 editing skills (`dialogue-pass`, `frame-screen`, etc.); optional PostHog telemetry (`SCARLET_TELEMETRY_ENABLED=false`) | `motion-film/references/genres.md` covers recorded-footage edits; desktop app is external runtime | **Adopt** dialogue/screen-framing refinements in `motion-film`; external desktop editor stays **gap** |
| [browser-use/video-use](https://github.com/browser-use/video-use) | `43cfc56683`, 2026-10-08 | MIT | Coding-agent video editing helpers and skills; unchanged since Oct 24 pin | `motion-film/references/genres.md` already adopts timeline mapping | **Retain** (unchanged SHA) |
| [xinntao/Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) | `a4abfb2979`, 2024-04-02 | BSD-3-Clause | Single-image blind super-resolution (no skill); independent sources confirm temporal boiling and text hallucination on video | `motion-film/references/genres.md` had no single-frame GAN upscaler guard | **Reject** as upscale skill; **adopt** cautionary guard in `motion-film` |
| [mrdoob/three.js](https://github.com/mrdoob/three.js) | `47b80abe3e`, 2026-11-25 (`0.187.0`) | MIT | WebGL + WebGPU/TSL 3D engine | `web-app-design/references/tactile-3d.md` and `motion-film/references/material-3d.md` | **Retain** (external library) |
| [ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender) | `a5a8acf2c6`, 2026-11-18 | MIT | Blender addon + Python MCP server, `bpy.md`/`scene.md` guides, asset search; default usage telemetry (`DISABLE_TELEMETRY=true`) and unauthenticated TCP socket | Absent: catalog had only GLB post-export inventory (`motion-film`), no Blender authoring/portability owner | **Adopt**: new `blender-scene` skill with AST `lint_bpy.py` + safety/telemetry boundary |
| [MengTo/Skills](https://github.com/MengTo/Skills) | `a5b1d3d28b`, 2026-11-25 | MIT | 217 design, 3D, illustration (14 SVG styles with `lint.mjs`), video, and originality-audit skills | Partial overlap across `web-app-design`, `motion-film`; missing SVG linter and originality audit check | **Adopt**: SVG contract linter in `svg-illustration`, originality check + tooling note in `web-app-design` |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | `2fc5e1459e`, 2026-11-26 UTC (v4.11.1) | Apache-2.0 | Rust CLI with 62 rules (`--sarif`, `--report-unused-ignores`), 4 surface Modes, `PRODUCT.md`/`DESIGN.md`, live mode (note: Apply can invoke `codex`/`claude` bypassing approvals/sandbox unless `IMPECCABLE_LIVE_COPY_AGENT=chat\|off`) | `web-app-design` and `deslop-ui` cover design/slop; Rust detector/live overlay remain external | **Adopt**: surface Modes, stale-waiver note, updated tooling/security note in `web-app-design` and `deslop-ui`; full Rust browser detector stays **gap** |
| [Nutlope/hallmark](https://github.com/Nutlope/hallmark) | `04977e15f3`, 2026-11-11 (v2.0.0) | MIT | Anti-slop skill with Floor/Reflex/Finish tiers, `sloplint.mjs`, hero-first check, `--before`/`--kept` redesign preservation, Wikimedia Commons photo library | `deslop-ui` lacked Floor vs Reflex tiers and wiring preservation; `web-app-design` lacked hero-first check | **Adopt**: Floor/Reflex tiers, new `ui-tells.sh` checks, wiring inventory, hero-first check in `deslop-ui` and `web-app-design`; 50-theme catalog stays **reject/external** |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | `c143250d6d`, 2026-11-26 UTC | Apache-2.0 | HTML-to-MP4 engine + 9 published skills + 6 internal skills (`seam-craft`, `cut-the-curve`) + `FRAME.md` frame-scale design presets | `motion-film` covers HTML/GSAP seekable films; lacked opaque stage-ground white-flash guard and `FRAME.md` translation | **Adopt** white-flash guard and `FRAME.md` frame-scale note in `motion-film`; Studio/CLI engine remains external |
| [remotion-dev/remotion](https://github.com/remotion-dev/remotion) | `c1de64d7e2`, 2026-11-25 | Special (free <=3 employees; company license above) | React video renderer | `motion-film/references/remotion.md` covers version-matched routing and determinism | **Retain** (external renderer) |
| [FFmpeg/FFmpeg](https://github.com/FFmpeg/FFmpeg) | `17de9f8597`, 2026-11-26 UTC (`9.1.git`) | LGPL/GPL | Core media processor (`freezedetect`, `ebur128`, encoding/probing) | `motion-film` had still/metadata helpers only, no automated freeze, loop-seam, or post-encode peak checker | **Adopt**: new bundled `check_motion.py` in `motion-film` |
| Quoted: `@flxrnc` *Fable 5.2 Motion Playbook* | Article `2120190721084862464`, 2026-11-10 (secondary extraction) | Unknown living-page rights | 9 lessons: `renderAt(t)`, closed-form springs, `freezedetect`, hero pixel-width floor, `timing.json` master clock, headless Blender, separated builder/reviewer teams, post-AAC `ebur128` | `motion-film` lacked automated motion checker and film-pack orchestrator; model-specific billing/effort advice rejected as non-portable | **Adopt** portable motion QA, spring, clock, and orchestration rules in `motion-film`, `blender-scene`, and `produce-film`; **reject** model/effort overrides |

## Applied changes

| Owner | Change | Failure it prevents | Proof |
| --- | --- | --- | --- |
| New `skills/svg-illustration/` | Authoring procedure, `references/animated-line-art.md`, `scripts/lint_svg.py`, `scripts/test_lint_svg.py` | Unscoped inline SVG ID collisions, off-palette hex drift, embedded rasters, expensive `<feTurbulence>`, unguarded SMIL motion, skating feet | 8 planted-defect tests + catalog check; behavioral eval untested |
| New `skills/blender-scene/` | Headless/MCP Blender procedure, `references/portability-and-safety.md`, AST `scripts/lint_bpy.py`, `scripts/test_lint_bpy.py` | Blender 4/5 shader-socket, EEVEE enum, localized node, and `.fcurves` breakage; stuck modes; `0.0.0.0` unauthenticated socket bind; unrecorded MCP telemetry/CC-BY terms | 7 planted-defect tests + catalog check; live Blender and behavioral eval untested |
| New `skills/produce-film/` | Explicit-only orchestrator (`SKILL.md`, `agents/openai.yaml`, `references/handoff.md`) across `blender-scene`, `svg-illustration`, `motion-film`, `repurpose-long-video`, `thumbnail-production` | Missing end-to-end orchestration in `film-and-content`; builder self-critiquing its own render; unbounded parallel renders; auto-invoking explicit-only `distribution-draft` | Catalog check + verified child anchors; behavioral eval untested |
| `skills/motion-film/` | Added `scripts/check_motion.py` + `test_check_motion.py`; refined `SKILL.md`, `review-helpers.md`, `render-review.md`, `timing.md`, `genres.md`, `direction.md`, `sources.md` | Stills passing frozen graphics; frame-N loop stutter; post-AAC true-peak clipping; dark-seam white flashes; Euler spring seek drift; VFR speed doubling; Real-ESRGAN video flicker; rough dialogue/screen cuts | Unit + live synthetic FFmpeg tests + catalog check; behavioral eval untested |
| `skills/deslop-ui/` | Added Floor vs Reflex tiers, before/after wiring inventory, V16/V17/C11 catalog entries, and V15/V16/V17 rules in `scripts/ui-tells.sh` + `test_ui_tells.py` | Conflating non-waivable Floor bugs with brand Reflexes; silently dropping links/handlers on redesigns; missing `transition-all`/`100vw`/italic-heading tells | Updated scanner unit tests + catalog check; behavioral eval untested |
| `skills/web-app-design/` | Added 4 surface Modes, refinement-vs-redesign boundary, hero-first verification, originality check, and refreshed tooling/security notes in `resource-index.md` | Applying marketing styling to working tools; half-polishing discarded layouts; unverified reference copying; missing Impeccable live-Apply bypass caveat | Catalog check; behavioral eval untested |
| `skills/animate/` | Added `Expressive rare-tier control` recipe in `references/recipes.md` | Decorative VFX breaking native form semantics, rAF-throttled review, or `prefers-reduced-motion` | Catalog check; behavioral eval untested |
| Catalog upkeep | Updated `packs.json`, `docs/catalog.md`, `docs/workflows.md`, `README.md`, `developers.md`, `sources.md`, `lessons.md` | Missing pack/companion/workflow/catalog registration | `sh scripts/verify.sh` |

## Gaps, retained, and rejected

- **Gap (external runtimes):** Interactive desktop video editors (`Forward-Future/scarlet`,
  HyperFrames Studio), live Blender MCP servers, and full 62-rule Rust/browser UI detectors
  (`pbakaus/impeccable`, `Nutlope/hallmark` `sloplint --render`) remain external tools rather
  than bundled catalog machinery.
- **Retained unchanged:** `motion-canvas/motion-canvas`, `browser-use/video-use`,
  `remotion-dev/remotion`, `mrdoob/three.js`, `rough-stuff/rough`.
- **Rejected:** Model/effort-specific tuning from `@flxrnc`'s Playbook (catalog skills never
  override user model or effort settings), standalone `sakuga-vfx` or `Real-ESRGAN` skills,
  and adopting Hallmark's 50-theme catalog or house bans over project design owners.

## Validation

- **PASS** `TMPDIR=/tmp sh scripts/verify.sh` (exit `0`, single run):
  - `scripts/check.py`: 79 skills checked, 0 errors.
  - `scripts/check_comments.py`: 176 files scanned, 0 violations.
  - `scripts` tests: 57 OK; `docs/maintainers` tests: 5 OK.
  - Bundled skill suites all OK, including `blender-scene` (7 tests), `svg-illustration` (8
    tests), `deslop-ui` (8 tests), and `motion-film` (including live FFmpeg freeze and
    loop-seam tests in `test_check_motion.py`).
  - Note: an earlier run without `TMPDIR=/tmp` failed one `test_check.py` test because the
    harness temp directory sat under a dot-prefixed `.t3` path that `check.py` skips.
- **NOT RUN:** blind with-vs-without-skill behavioral comparisons, native harness trigger
  traces, live Blender 4.x/5.x renders, and upstream package installations. Single runs
  establish static structure and planted-defect script behavior, not pass rates.

## Process lessons

- The quoted X post carried a 283-block X Article behind the seed post's "guide below" arrow;
  inspecting the full `recover_x.py --secondary` JSON (rather than the top-level post text
  alone) prevented missing the core motion QA and orchestration evidence.
- Checking `scripts/check.py` and `scripts/check_comments.py` before authoring avoided two
  common traps: `packs.json` requires every pack containing an orchestrator to also list all
  of its companions, and new code files must contain zero non-directive `#` comments.
- Isolated worktree creation hit the Git-metadata sandbox as previously recorded in
  `lessons.md`; creating a clean worktree off `main` avoided disturbing pre-existing dirty
  edits in the main checkout.

## Not done and recheck triggers

- Run `/harden-skill` or `$harden-skill` on `skills/svg-illustration`, `skills/blender-scene`,
  `skills/produce-film`, `skills/motion-film`, `skills/deslop-ui`, and `skills/web-app-design`
  for blind no-skill control comparisons and trigger traces.
- Exercise `blender-scene` against a live Blender 4.x/5.x installation and verify `EL4CTEO/blender-skills`
  (mentioned inside the quoted Playbook) in a follow-up round if Blender authoring expands.
- Recheck `pbakaus/impeccable`, `Forward-Future/scarlet`, and `heygen-com/hyperframes` when
  their CLI detector rules, telemetry policies, or skill formats change.
