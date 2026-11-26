# Five anti-slop UI skills (Dionis X post)

November 25, 2026, Pacific time. Focused URL intake and local harvest on isolated worktree
branch `research/2026-11-25-dionis-anti-slop` off `main` (`d08f5edeb3f9e6c259d2836873367c31792a24e4`).
Window: November 20 to November 25, 2026. Seed:
[Dionis's X post](https://x.com/dionisselamii/status/2125608317187682479).
This session owns only the isolated worktree and chose the bounded local changes below. The
canonical checkout had unrelated dirty work and was left untouched. No catalog-wide sweep lanes
ran.

## Method and limits

X recovery followed `skill-research/references/x-recovery.md` before accessing downstream sites:

| Route | Status | Evidence and limits |
| --- | --- | --- |
| Official public embed (`publish.x.com/oembed`) | `RETRIEVED` (`PARTIAL`) | Returned author Dionis (`@Dionisselamii`), date November 25, 2026, all five numbered items with `t.co` links, and one media link (`pic.twitter.com/gWmHooe0og`). |
| Secondary extraction (`api.fxtwitter.com/2/status/2125608317187682479`) | `RETRIEVED` (`PARTIAL`) | Corroborated post ID, author, UTC timestamp (`2026-11-25T15:11:29Z`), and full post text; expanded all five URLs; showed author bio `"Building @tryUizze, UI taste for AI agents"` (`http://uizze.com`); reported attached 18.93s 1080x1080 video (`amplify_video/2125608189383098368`). |
| Author-copy search (`search_web`) | `RETRIEVED` (no full copy) | Surfaced general anti-AI-slop trend summaries; no independent full-text copy of the post. |
| Permitted browser | `NOT APPLICABLE` | Full text and all five outbound URLs were already recovered and inspected directly at each target host. |

Material limits: the attached 18.93s video, post replies, and paid MCP runtime queries were not
played or executed. No upstream script, installer, hook, or MCP server was run or installed.
Author incentive: Dionis builds `@tryUizze` (`uizze.com`) and placed his own paid product at
#2 without disclosing authorship inside the post text.

Recency was established from Git commit timestamps, changelogs, and `/.well-known/skills/`
archives rather than post date or popularity. Every target was inspected on November 25, 2026:

- **ThinkUI**: homepage, `/pricing`, `/.well-known/skills/index.json`, and both unzipped MIT
  skill archives (`thinkui` `sha256:a0667348...`, `thinkui-anti-slop` `sha256:70b7c832...`).
- **UIZZE / Anti UI Slop**: homepage, `/pricing`, `/.well-known/skills/index.json`, hosted
  `anti-ui-slop` v1.4.0 bundle (`SKILL.md`, `LICENSE`, `NOTICE`, `MODIFICATIONS.md`,
  `scripts/count-finish.mjs`, `scripts/verify-visual-evidence.mjs`, `references/uizze-critique.md`,
  `references/uizze-visual-verification.md`, Apache-2.0), plus `github.com/uizze/uizze` at
  `fc401e9e654c` (MIT, 2026-10-31) and `integrations/benchmark/METHODOLOGY.md`.
- **Taste Skill**: `github.com/Leonxlnx/taste-skill` at `d1a2bb41d927` (MIT, 2026-11-24),
  71-commit compare since prior pin `12af471f627f` (2026-10-24), `SKILL.md`, `CHANGELOG.md`
  (v2.5.0 and v2.5.1 `b900a8075fd7`), tree listing, and `scripts/copy-lint.mjs` header/parser.
- **Emil Design Engineering**: `github.com/emilkowalski/skills` at `64eb3deb9a5f` (MIT,
  2026-11-15), 1-commit delta since prior pin `0f2e23b32bb1` (`skills/ask-emil/SKILL.md`).
- **Vercel Web Design Guidelines**: `github.com/vercel-labs/agent-skills` at `5a37a6329fba`
  (2026-11-20), PR #358 diff bundling `vercel-labs/web-interface-guidelines/command.md` at
  `434b7f913646` (MIT), compared line by line against installed `~/.agents/skills/web-design-guidelines`
  (pinned `e3d624ba`, 2026-08-18).

Independent checks beyond the seed links verified Chromium headless `--window-size` narrow-width
clamping against Chrome DevTools Protocol `Emulation.setDeviceMetricsOverride` and Playwright
`newContext({ viewport })` / `setViewportSize` documentation, and searched for independent
controlled benchmarks of ThinkUI, UIZZE, and Taste Skill (none found).

## Sources and capability comparison

| Source | Revision / date | License | Key idea (our words) | Disposition |
| --- | --- | --- | --- | --- |
| [ThinkUI](https://thinkui.xyz) (`thinkui`, `thinkui-anti-slop`) | `sha256:a0667348`, `sha256:70b7c832` (obs. 2026-11-25) | MIT (skill bundles); hosted paid MCP (`$7.99+/mo`, 12 free calls); 428/1,565 screens permissive, rest study-only | Frame MCP reference queries around one product decision in domain vocabulary, treat refusals honestly, separate study-only screens from shippable assets | **Adopt** query & rights refinement in `web-app-design`; **Gap** (G1) for hosted screenshot corpus |
| [UIZZE / Anti UI Slop](https://uizze.com) and [uizze/uizze](https://github.com/uizze/uizze/tree/fc401e9e654c) | Hosted v1.4.0 (obs. 2026-11-25); repo `fc401e9e654c` (2026-10-31) | Apache-2.0 (hosted bundle, adapting Impeccable 4.6.0 `8a0e198d`, platform-design-skills MIT, Appllama `dd5caaec` MIT); MIT (repo root); paid MCP (`$9+/mo`) | Static finish-gate scanner (`count-finish.mjs`), SHA-256 visual receipt verifier (`verify-visual-evidence.mjs`), form recovery cycle, narrow-viewport headless `--window-size` clamp warning, separate-context critique | **Adopt** static checks in `deslop-ui/scripts/ui-tells.sh` (A1), form recovery (A2) and narrow-viewport trap (A4) in `web-app-design`; **Gap** (G1, G3); **Retain** critique loop; **Reject** image-first default and unverified marketing claims |
| [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill/tree/d1a2bb41d927) | `d1a2bb41d927` (2026-11-24; v2.5.1 `b900a8075fd7`) | MIT | Full static marketing-site kit (`starter.html`, layouts, shaders, Wikimedia photo search, real logos), browser layout/collision/font/perf gate (`consistency.mjs`, `perf.mjs`, `gate.mjs` + Claude `Stop` hook), and `copy-lint.mjs` | **Gap** (G2 browser collision/font/empty-area checks, G4 marketing-site asset kit); **Retain** `deslop` copy scanners; **Reject** universal violet ban, forced `Stop` hook, and fixed template |
| [emilkowalski/skills](https://github.com/emilkowalski/skills/tree/64eb3deb9a5f) | `64eb3deb9a5f` (2026-11-15) | MIT | Adds explicit-only `/ask-emil` skill router over existing 19 UI/motion skills | **Retain** local UI/motion owners and `docs/workflows.md`; **Reject** standalone router skill |
| [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills/tree/5a37a6329fba) (`web-design-guidelines`) | `5a37a6329fba` (2026-11-20); rules `434b7f913646` | MIT (`web-interface-guidelines` `LICENSE.txt`) | PR #358 bundles pinned `references/command.md` with SHA-256 instead of live `main` fetch; adds one rule for fine-pointer `overscroll-behavior: none` | **Retain** installed external adaptation (`~/.agents/skills/web-design-guidelines`, outside catalog source); record single upstream rule delta for next authorized refresh |

### Claim vetting

| Claim and locator | Supporting and contrary evidence | Verdict and limits | Local consequence |
| --- | --- | --- | --- |
| These 5 skills "kill AI slop" (Dionis post) | Independent searches found no controlled benchmark establishing visual or usability superiority. UIZZE's own `integrations/benchmark/METHODOLOGY.md` explicitly ships no claimed tool results or screenshots. Dionis builds `@tryUizze` (#2). | **Unsupported** (undisclosed commercial incentive on #2; promotional framing). | Reject superiority claims; adopt only independently supported checks. |
| "3/10 top new iOS apps use Uizze" (`uizze.com/pricing`) | No public methodology, dataset, or independent corroboration found. | **Unverified** vendor marketing claim. | Reject. |
| Headless Chrome `--window-size` below ~500px clamps layout and crops (`anti-ui-slop/SKILL.md` step 5) | Independently confirmed by Chromium headless window-bound behavior and Chrome DevTools Protocol `Emulation.setDeviceMetricsOverride` / Playwright `newContext({ viewport })` / `setViewportSize` docs. Note: Playwright/CDP emulation is preferred over an iframe hack when available. | **Supported** (with cleaner Playwright/CDP fix than iframe workaround). | Adopt narrow-viewport emulation note in `web-app-design/references/rendered-checks.md`. |
| Upstream `web-design-guidelines` no longer fetches mutable rules from `main` (PR #358 `5a37a6329fba`) | Verified in `skills/web-design-guidelines/SKILL.md` and `references/command.md` (`434b7f913646`, SHA-256 recorded). | **Supported**. | Note for external installed skill; no catalog edit. |

### Capability matrix

| User outcome | Source mechanism and evidence | Local owner and runnable entrypoint | Local status | Consequence |
| --- | --- | --- | --- | --- |
| Detect inert controls, missing data-view UI states, and conflicting CTA labels in source | UIZZE `scripts/count-finish.mjs` (source-inspected, not run) | `skills/deslop-ui/scripts/ui-tells.sh` (previously scanned visual/copy tells only; extended in this round with Bash/Perl checks + unit tests) | **Implemented** (this round; previously absent) | **Adopt** (A1) |
| Verify form validation recovery across correction and step revisit | UIZZE `references/uizze-visual-verification.md` (instructions only) | `skills/web-app-design/references/rendered-checks.md` | **Implemented** (procedure refined this round) | **Adopt** (A2) |
| Query an MCP reference library by product decision and respect study-only rights | ThinkUI `thinkui/SKILL.md` & `thinkui-anti-slop/SKILL.md` (instructions + hosted MCP) | `skills/web-app-design/references/design-reference-tool.md` | **Implemented** (procedure refined this round) | **Adopt** (A3) |
| Avoid narrow-viewport `--window-size` layout clamp | UIZZE `SKILL.md` (iframe note); Playwright/CDP docs | `fit-surface/scripts/check-browser.mjs` (already uses Playwright `setViewportSize`); `web-app-design/references/rendered-checks.md` (refined this round) | **Implemented** | **Adopt** (A4) |
| Search 1,500+ to 800,000+ captured production screens over MCP | ThinkUI MCP (`thinkui.xyz/mcp`); UIZZE MCP (`uizze.com`); paid hosted services, not run | `web-app-design/scripts/design_reference.py` (12 offline recipes) + local `design-reference-library` MCP hooks | **Partial** | **Gap** (G1) |
| Browser element-collision, web-font-load, and empty-area checks | Taste Skill 2.5.1 `scripts/consistency.mjs`, `perf.mjs`, `gate.mjs` (source-inspected, not run) | `fit-surface/scripts/collect-surface.mjs` (overflow, clipping, viewport-edge, `<24px` targets; no collision/font/empty-area checks) | **Partial** | **Gap** (G2) |
| Verify SHA-256 visual-evidence receipt integrity locally | UIZZE `scripts/verify-visual-evidence.mjs` (source-inspected, not run) | `web-app-design/scripts/review_variants.py` (screenshot board only; no cross-skill hash receipt validator) | **Absent** | **Gap** (G3) |
| Standalone marketing-site kit (starters, shaders, icons, Wikimedia photo search) | Taste Skill 2.5.1 `assets/*`, `scripts/photos.mjs`, `icons.mjs`, `start.mjs` (source-inspected, not run) | None (catalog adapts to existing project design systems) | **Absent** (deliberate scope boundary) | **Gap** (G4) / **Reject** fixed template |

## Applied changes

1. **A1 (`skills/deslop-ui/scripts/ui-tells.sh`, `skills/deslop-ui/scripts/test_ui_tells.py`, `skills/deslop-ui/references/catalog.md`, `skills/deslop-ui/SKILL.md`)**:
   Added original Bash/Perl checks for `C6` inert or unfinished controls (`href="#"`, empty/null
   `onClick`/`onSubmit`, visible `TODO`/`coming soon`/`not implemented` buttons/links; strong hit),
   `C6` data-driven views missing `loading`/`empty`/`error` markers (weak inspection lead,
   skipping non-UI modules), and `C10` conflicting CTA labels for one intent across scanned files
   (weak inspection lead). Preserves zero-Node compatibility (`bash`, `grep`, `find`, `sed`,
   `perl`). Source: UIZZE `anti-ui-slop` v1.4.0 `count-finish.mjs` (Apache-2.0, observed
   2026-11-25, idea restated in original code). Proof: catalog checker + planted-defect and
   false-positive-guard unit tests; blind no-skill comparison **untested** (run
   `/harden-skill skills/deslop-ui` or `$harden-skill skills/deslop-ui`).
2. **A2 & A4 (`skills/web-app-design/references/rendered-checks.md`)**:
   Added narrow-viewport emulation check (use Playwright/CDP viewport APIs instead of CLI
   `--window-size` alone, confirm `innerWidth`) and form validation recovery cycle (invalid input,
   correction, blur/submit, step leave/revisit verifying visible message, styling, and
   `aria-invalid` clear together). Source: UIZZE `anti-ui-slop` v1.4.0 (Apache-2.0) and
   Chromium/Playwright documentation (observed 2026-11-25). Proof: catalog checker; behavioral
   comparison **untested** (run `/harden-skill skills/web-app-design` or
   `$harden-skill skills/web-app-design`).
3. **A3 (`skills/web-app-design/references/design-reference-tool.md`)**:
   Refined `Design-reference-library MCP` to frame each search around one design decision in the
   product's vocabulary, treat no-match honestly instead of forcing synonyms, and separate
   study-only captures from redistributable assets. Source: ThinkUI `thinkui` / `thinkui-anti-slop`
   (MIT, observed 2026-11-25). Proof: catalog checker; behavioral comparison **untested**.

## Gaps, retained, and rejected

- **G1 (Hosted large captured-screen corpus)**: owner `web-app-design`; next action: continue
  growing local `design-reference-library` MCP or evaluate an authorized external MCP separately.
- **G2 (Browser collision, font-load, and empty-area checks)**: owner `fit-surface`; acceptance:
  detect text/image overlap, failed web-font load, and empty regions on a planted-defect browser
  fixture without false positives on intentional overlays. Next action: scope in a clean
  `fit-surface` branch once existing dirty `fit-surface` work lands.
- **G3 (Local SHA-256 visual-evidence receipt verifier)**: owner `web-app-design` / `deslop-ui`;
  acceptance: reject stale source hashes, non-media placeholders, target-as-render reuse, and
  browser-for-native claims on synthetic fixtures. Next action: build only if multi-skill receipt
  adoption is requested.
- **G4 (Static marketing-site asset/shader/photo kit)**: outside portable existing-system catalog
  scope unless requested as a dedicated marketing-site builder.
- **Retained**: Emil Kowalski UI/motion owners (`animate`, `ui-motion`, `review-animations`,
  `fit-surface`, `web-app-design`, `learn-taste`, `write-swift`), `deslop-ui` fresh-subagent
  critique and keep-best-not-last loop, `deslop` prose/UI copy scanners, and external installed
  `~/.agents/skills/web-design-guidelines`.
- **Rejected**: Unverified superiority and adoption claims, universal aesthetic bans (violet),
  forced Claude `Stop` hooks, forced image-gen-first workflow, standalone `/ask-emil` router skill,
  and unrequested paid MCP subscriptions.

## Validation

Single validation run on isolated worktree `research/2026-11-25-dionis-anti-slop`:

- **PASS** (`exit 0`, single run): `TMPDIR=/tmp sh scripts/verify.sh` (76 skills checked, 0 errors including private-name scan; comment check passed across 170 files; 57 core script tests, 5 maintainer export tests, and all bundled skill Python/Node suites passed, including 10 `skills/deslop-ui/scripts/test_ui_tells.py` tests and 9 `skills/web-app-design/scripts/test_*.py` tests).
- **PASS** (`exit 0`, single run): `bash -n skills/deslop-ui/scripts/ui-tells.sh` and `git diff --check`.
- **NOT RUN**: blind behavioral comparison against a no-skill control, native skill-selection traces, paid MCP trials, and X video playback.

## Process lessons

- A hosted `/.well-known/skills/index.json` bundle can be newer than the maintainer's GitHub
  repository HEAD: `uizze.com/.well-known/skills/anti-ui-slop` v1.4.0 shipped
  `scripts/count-finish.mjs` and `scripts/verify-visual-evidence.mjs` that were absent from
  `github.com/uizze/uizze` at `fc401e9e` (October 31). Checking both the well-known manifest and
  GitHub HEAD prevented missing real shipped machinery.
- Worktree creation hit the Git-metadata sandbox (`refs/heads/...lock: Operation not permitted`),
  repeating the existing `lessons.md` entry (`skill-research/SKILL.md`, step 1). One isolated
  approved worktree command resolved it without touching the dirty canonical checkout.
- Checking `git diff --stat` on the dirty canonical checkout before choosing owners showed
  `skills/fit-surface/references/measuring.md` had unrelated pending edits; routing the
  narrow-viewport note to `web-app-design/references/rendered-checks.md` avoided a merge conflict
  while `fit-surface/scripts/check-browser.mjs` already uses Playwright `setViewportSize`.

## Not done and recheck triggers

- **Blind behavioral trials**: run `/harden-skill skills/deslop-ui` and
  `/harden-skill skills/web-app-design` (explicit-only) to test whether the new checks and
  refinements improve real task runs over a no-skill control.
- **External `web-design-guidelines` refresh**: `~/.agents/skills/web-design-guidelines` is
  outside this repo; when the user authorizes refreshing it from `434b7f913646`, review the single
  new fine-pointer `overscroll-behavior: none` rule.
- **Recheck triggers**: ThinkUI or UIZZE publish independent controlled benchmarks or open-source
  their corpus; `fit-surface` dirty work lands and G2 collision/font checks are prioritized;
  Taste Skill or Emil Kowalski release new non-template capabilities.

## Source registry

| Author or maintainer | Drawn on and rights boundary | Recheck trigger |
| --- | --- | --- |
| Dionis / UIZZE (`@Dionisselamii`, `uizze.com`, `uizze/uizze`) | X post (2026-11-25, rights unestablished, undisclosed self-promotion of `@tryUizze`); hosted `anti-ui-slop` v1.4.0 (Apache-2.0) and repo `fc401e9e654c` (MIT); source-scanner ideas, form recovery cycle, and narrow-viewport lead restated in original code/prose; no upstream code copied | New public scripts, open benchmark results, or license change |
| ThinkUI (`thinkui.xyz`) | Hosted `thinkui` (`sha256:a0667348`) and `thinkui-anti-slop` (`sha256:70b7c832`) MIT bundles; decision-framed MCP query and study-only license boundary restated in original prose; no hosted calls or assets copied | Open benchmark, corpus license change, or MCP schema change |
| Leon Lin (`Leonxlnx/taste-skill`) | MIT pin `d1a2bb41d927` (2026-11-24, v2.5.1 `b900a8075fd7`); capability comparison for browser collision/font/perf gate and copy linter; no code, assets, or hooks copied | Standalone stack-agnostic checker release or license change |
| Emil Kowalski (`emilkowalski/skills`) | MIT pin `64eb3deb9a5f` (2026-11-15); delta (`ask-emil` router) reviewed and rejected; prior owners retained | New non-router skill or behavioral change |
| Vercel Labs (`vercel-labs/agent-skills`, `web-interface-guidelines`) | Pin `5a37a6329fba` (2026-11-20) bundling `command.md` at `434b7f913646` (MIT); verified bundled-rules fix and 1-rule delta against installed `~/.agents/skills/web-design-guidelines` | Authorized refresh of installed `web-design-guidelines` or new upstream rules |
| Chromium / Playwright documentation | Living docs (observed 2026-11-25, rights unestablished) for CDP `Emulation.setDeviceMetricsOverride` and Playwright `viewport` / `setViewportSize`; original synthesis only | Headless Chrome or Playwright viewport API changes |
