# Design skills tier list review (8 repositories)

- **Date:** 2026-12-06
- **Branch & base SHA:** Integrated on `research/ibelick-skills-2026-12-06` off `main` (`1949f15515bca94b0d3394ffc1fd19689d10de66`)
- **Window:** Focused URL/list intake across 8 named repositories (plus `ibelick/skills` relocation target)
- **Lanes run:** Focused URL intake (`url-and-source-intake.md`): live HEAD/tree/commit inspection across all 9 repos, primary-source reading of new/changed capabilities (`emilkowalski/skills` `fix-layout-shift`, `pbakaus/impeccable` README/commands, `Leonxlnx/taste-skill` `gate.mjs`, `google-labs-code/stitch-skills` v2 tree, `nextlevelbuilder/ui-ux-pro-max-skill` tree/commits, `Dammyjay93/interface-design` README/tree), independent LayoutShift API vetting, tier-list verdict, bounded local refinement, and watchlist upkeep.
- **Change authority:** Agent-selected bounded refinement to `fit-surface` and watchlist/registry upkeep, integrated onto `research/ibelick-skills-2026-12-06` alongside the `ibelick/skills` harvest.

## 1. Method and limits

- Inspected every repo at its live GitHub HEAD via `gh api` (commits, trees, licenses, and targeted primary files). No upstream scripts, hooks, or installers were executed.
- Recency judged from commit timestamps on skill files rather than star counts or repo `pushed_at` (for example `anthropics/skills` pushed `2026-12-04` for `claude-api`, while `skills/frontend-design` has been untouched since `2026-09-03`; `Leonxlnx/taste-skill` last shipped functional skill changes `2026-11-07`, followed by sponsor README commits through `2026-11-26`).
- Independent web search verified MDN and web.dev `LayoutShift` API limits (`hadRecentInput` 500 ms discrete-input rule, continuous-scroll inclusion, cross-origin iframe opacity, and compositor `transform` non-layout behavior).
- Not run: blind A/B behavioral comparisons (`/harden-skill` is explicit-only and requires user invocation) and live runtime benchmarks across the 8 suites.

## 2. Tier-list verdict (agree or disagree)

**Overall verdict: partially agree on #1 (`Impeccable`) and B-tier placement of `Stitch Skills` and `Interface Design`; disagree on `UI Skills` (`ibelick`), `Taste Skill`, `Emil's Skills`, and `frontend-design`.** The list ranks mostly by star count and reputation rather than delivered verification machinery, maintenance recency, and harness fit (such as Claude Code's 20,000-character post-compaction `SKILL.md` cap).

| List rank & skill | Pinned repo, SHA, date, license | Delivered reality vs. list claim | Verdict & recalibrated tier |
| --- | --- | --- | --- |
| S #1 Impeccable | `pbakaus/impeccable` `2c8eadfe116f` (2026-12-06, `Apache-2.0`) | 24 steering/audit commands, 62-rule Rust deterministic slop detector (no LLM/API key), `PRODUCT.md`/`DESIGN.md`, active daily commits (619 since Nov 25). Caveat: `live`/`Loop` moved to paid Pro; installer writes session hooks | **Agree (S tier)** with Pro-boundary and hook caveats |
| S #2 Taste Skill | `Leonxlnx/taste-skill` `952435f63ace` (2026-11-26; last skill code 2026-11-07 `v2.5.1`, `MIT`) | Real browser/copy/consistency gates (`gate.mjs`, 1 MB `consistency.mjs`, `copy-lint.mjs`, `shoot.mjs`, Stop-hook loop). Caveats: 31 KB `SKILL.md` exceeds Claude Code's 20 KB compaction cap; marketing-page heavy; last 7 commits are sponsor logos | **Disagree -> A tier (marketing only)**; too heavy/oversized and narrow for general app S tier |
| A #3 UI UX Pro Max | `nextlevelbuilder/ui-ux-pro-max-skill` `9b553f6f9ae6` (2026-12-06, `MIT`) | Active daily maintenance; multi-skill Python recommender/previewer/token validator + unit tests + CJK typography + recent dense-dashboard no-blur fix. Caveat: template/CSV recommender excels at greenfield scaffolding, weaker at critiquing existing apps | **Agree (A tier for greenfield)**, B tier for incumbent product polish |
| A #4 `frontend-design` | `anthropics/skills` `c82f95bc9d46` (`frontend-design` `41bbe19d`, 2026-09-03, `Apache-2.0`) | Single 9.4 KB prose `SKILL.md`; zero scripts, zero browser checks, zero memory; unchanged for 3 months | **Disagree -> B tier**; good lightweight baseline prompt, overranked vs. tool-backed suites |
| A #5 Emil's Skills | `emilkowalski/skills` `f2a50de0df80` (2026-12-02, `MIT`) | High-signal craft skills (`animate`, `gestures`, `prototype`, `break-ui`, `review-animations`, `pick-ui-library` now favoring Base UI Drawer) plus brand-new `fix-layout-shift` with runnable Slow-4G cold-cache Playwright + ffmpeg video-diff script (`shifts.cjs`) | **Upgrade -> S tier (product UI & motion)** |
| B #6 Stitch Skills | `google-labs-code/stitch-skills` `7a82e1be1659` (2026-12-05 v2, `Apache-2.0`) | 16 skills across 3 plugins (`stitch-build`, `stitch-design`, `stitch-utilities`) with validation scripts and tests, just migrated to v2. Caveat: tightly coupled to Google's Stitch MCP server | **Agree (B tier)** for general agents; A tier only inside a Stitch MCP workflow |
| B #7 UI Skills (`ibelick`) | `ibelick/ui-skills` `c15ee7ffda94` (2026-12-05) -> **`ibelick/skills`** `aa3806d98178` (2026-12-04, `MIT`) | List links old registry repo and misses that 14 active skills moved to `ibelick/skills`, including zero-dep CDP `extract-taste` + Shadow DOM canvas, `improve-ui` (3-proof falsification), `create-design-md`, canvases, `filming`/`photographing-software`, `device-frames`, and security-tested `session-reels` | **Strongly disagree -> S/A tier** (biggest misranking on the list) |
| B #8 Interface Design | `Dammyjay93/interface-design` `2f9be3206855` (2026-06-20, `MIT`) | Prose-only app-UI skill (29.6 KB `SKILL.md` over Claude's 20 KB cap) + `.interface-design/system.md` memory + 2 Claude slash commands; untouched for 5.5 months; zero verification scripts | **Agree (B/C tier)**; early memory pioneer now superseded by `DESIGN.md` + active tool-backed suites |

## 3. Delivered capability comparison & dispositions (incremental changes)

`ibelick/skills` (`aa3806d98178`) was assessed in full in [2026-12-06-ibelick-skills.md](2026-12-06-ibelick-skills.md). Incremental checks across the other 7 repos:

| Source | New/unreviewed capability | Local owner | Local status | Disposition |
| --- | --- | --- | --- | --- |
| `emilkowalski/skills` `fix-layout-shift` (`f2a50de0df80`) | Cold-cache + Slow 4G mobile/desktop CLS & post-interaction shift hunting (`shifts.cjs` + `CATALOG.md`); fix-cause-not-symptom rule; LayoutShift API blind spots; selector-only reports | `fit-surface` (`references/measuring.md`, `scripts/collect-surface.mjs`) | Partial (had refetch stability + selector-only collector; lacked Slow-4G cold-cache, post-interaction shifts, API blind spots, and video-diff runner) | **Adopt** rules in `fit-surface/references/measuring.md` + **Gap** for throttled CLS video-diff runner |
| `pbakaus/impeccable` (`2c8eadfe116f`) | 62-rule Rust slop engine, `PRODUCT.md`/`DESIGN.md`, Pro `live`/`Loop`, session hooks | `deslop-ui`, `web-app-design`, `design-system-craft` | Partial (shell/Perl `ui-tells.sh`; no Rust binary or Pro live loop) | **Retain** + refresh watchlist pin (hook installs and Pro live loop are out of scope) |
| `Leonxlnx/taste-skill` (`952435f63ace`) | Browser `gate.mjs` + `consistency.mjs` + `copy-lint.mjs` Stop-hook loop | `fit-surface` (`collect-surface.mjs`), `deslop-ui` | Partial (already adopted collision/font/broken-media/empty-region checks Nov 27; no new code since Nov 7) | **Retain** + add to watchlist |
| `nextlevelbuilder/ui-ux-pro-max-skill` (`9b553f6f9ae6`) | Python CSV design-system generator, previewer, CJK typography, dense-dashboard no-blur | `web-app-design` (`design-reference-tool.md`, `design-synthesis.md`) | Partial (different philosophy: repo-owned tokens over preset CSV generators) | **Retain** + refresh watchlist pin |
| `anthropics/skills` `frontend-design` (`41bbe19d`) | Lightweight anti-default prose prompt | Installed vendor `frontend-design` + `web-app-design` | Implemented | **Retain** + refresh observed repo SHA |
| `google-labs-code/stitch-skills` (`7a82e1be1659`) | Stitch MCP v2 design/build/extract-design-md skills | `web-app-design` (portable `DESIGN.md`) | MCP-specific | **Reject** (coupled to Stitch MCP) + add to watchlist |
| `Dammyjay93/interface-design` (`2f9be3206855`) | `.interface-design/system.md` memory + `design-review`/`design-deslop` prose | `web-app-design` (`DESIGN.md`), `deslop-ui` | Implemented | **Retain** (stale since June 2026; 29.6 KB `SKILL.md`) + add to watchlist |

## 4. Applied changes

1. **`fit-surface`** (`skills/fit-surface/references/measuring.md`, `references/sources.md`):
   - **Change:** Expanded `Stability` to require cold-cache + Slow 4G mobile/desktop layout-shift checks, post-interaction shift checks (validation messages, `"Copied!"` button resizes, growing counters, late banners), fixing the underlying geometry rather than hiding/fading moving elements, pairing Layout Instability API measurements with playback review for API blind spots (`transform`, cross-origin iframes, `hadRecentInput`), and selector-only locators in agent-read shift reports.
   - **Source:** `emilkowalski/skills` `fix-layout-shift` (`f2a50de0df80`, MIT), corroborated by MDN/web.dev `LayoutShift` docs.
   - **Proof:** `scripts/verify.sh`; behavioral A/B untested.
2. **Watchlist & registry upkeep:** Updated `upstream-watchlist.json`, `upstream-watchlist-specialists.json`, `test_check_upstream_watchlist.py` (66 -> 70 repos), `sources.md`, `developers.md` (archived Oct 29 to Nov 4 entries verbatim to `developers-through-2026-11-04.md`), `lessons.md`, and `README.md`.

## 5. Gaps, retained, and rejected

- **Actionable gap:** Throttled cold-cache CLS + before/after video-diff runner (`emilkowalski/skills` `shifts.cjs` equivalent) using Playwright bundled Chromium (never installed Google Chrome on macOS). Owner candidate: `fit-surface`. Next action: decide whether to add a portable Playwright/ffmpeg CLS diff script to `fit-surface` or install upstream MIT `fix-layout-shift` with `CHROME_PATH` pinned.
- **Retained:** `pbakaus/impeccable`, `Leonxlnx/taste-skill`, `nextlevelbuilder/ui-ux-pro-max-skill`, `anthropics/skills` (`frontend-design`), `Dammyjay93/interface-design`.
- **Rejected:** `google-labs-code/stitch-skills` (Stitch MCP lock-in).

## 6. Validation

Single-run local results on branch `research/ibelick-skills-2026-12-06`:
- `sh scripts/verify.sh` -> PASS (110 skills checked, 0 errors; 272 files comment check passed; 122 script tests, 39 maintainer tests, all skill suites passed, exit 0; single run)
- `gitleaks dir . --no-banner --redact --config .gitleaks.toml` -> PASS (no leaks found, exit 0; single run)
- Blind A/B behavioral comparisons (`/harden-skill`) -> NOT RUN (explicit-only).

## 7. Process lessons

1. **Repo `pushed_at` vs. skill-path recency:** `anthropics/skills` pushed `2026-12-04` and `Leonxlnx/taste-skill` pushed `2026-12-04`, yet `frontend-design` has been unchanged since `2026-09-03` and `taste-skill`'s last non-sponsor code commit was `2026-11-07`. Always inspect per-path commit logs before crediting a repo with recent skill progress.
2. **Verify tree contents beyond README claims:** Initial impressions can under-count bundled tooling (`taste-skill` ships 11 `.mjs` gate scripts including a 1 MB consistency checker, while `ibelick/ui-skills` emptied its `skills/` directory because the 14 skills moved to `ibelick/skills`). Listing the pinned tree resolves both immediately (`lessons.md:13`).

## 8. Not done and recheck triggers

- **Untested behavioral edit:** Run `/harden-skill` or `$harden-skill` on `fit-surface`.
- **Recheck triggers:** New commits past pinned SHAs across the 8 tracked repos or a decision to build the throttled CLS video-diff runner in `fit-surface`.
