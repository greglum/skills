# Seven UI and motion libraries review (`@neropursue`)

Date: 2026-11-25
Source post: [Nero (`@neropursue`) status `2125485733066453401`](https://x.com/neropursue/status/2125485733066453401)
Worktree branch: `research/2026-11-25-flxrnc-animation-stack` (base `d08f5edeb3f9e6c259d2836873367c31792a24e4`)

## Source recovery ledger

| Step | Route | Result |
| --- | --- | --- |
| 1 | Public X syndication (`cdn.syndication.twimg.com`) and FxEmbed (`api.fxtwitter.com`) | Recovered full post text ("7 libraries to escape the AI slop era. (Thank me later)"), 1768x1080 showcase video metadata, and all 7 domain names; no quoted post or X Article attached |
| 2 | Direct HTTPS fetch of all 7 homepages | Recovered HTTP 200 HTML for `horizonx.so`, `beui.dev`, `boardui.com`, `originkit.dev`, `bencho.dev`, `transitions.dev`, and `affectui.com` |
| 3 | GitHub API discovery and pinned file inspection | Resolved 7 public GitHub repositories across 6 of the 7 libraries (HorizonX has no public repo), recorded exact HEAD commit SHAs, and read `LICENSE`, `README.md`, and bundled `SKILL.md` files |

## Sources and capability comparison

| Library | Pinned source (observed 2026-11-25) | License and pricing boundary | Distinct capability | Catalog disposition |
| --- | --- | --- | --- | --- |
| `Transitions.dev` | `Jakubantalik/transitions.dev@ec4d48f5aa` (6,520 stars, 2026-11-24) | Dual: custom Transitions.dev License on `transitions/` and `skills/` (free product use, no redistribution as competing pack) + MIT on `agent/`, `cli/`, `refine/`; hosted `fix` Free 10/mo, Business $59/mo | `transitions-polish` usage-based token matching, open/close asymmetry vs. reversible swaps, hover property coverage, full CSS/Tailwind scan scope, and `transitions-agent` motion linter/CI action | Refine `review-animations` and `ui-motion` provenance in original prose; index in `web-app-design`; do not copy recipes/tokens |
| `affectUI` | `flohoeller/affectui@f5cced0134` (974 stars, 2026-11-25) | MIT for 75 free items; Pro commercial one-time from $249 (`AFFECTUI_TOKEN` env var) | Single-file zero-dependency React 19 `.tsx` components for agent runs, traces, tool calls, approvals; explicit waiting-state hierarchy and token-secret guardrails | Refine `web-app-design` (`design-synthesis.md`, `resource-index.md`); no standalone skill |
| `BoardUI` | `BoardUI/boardui@c87984b6bb` (1,278 stars, 2026-11-26 UTC) | MIT for 90 free items; Pro commercial BoardUI License (10 templates + 30 components) | React 19 + Tailwind v4 + React Aria design system for dashboards/agentic chat with 400+ semantic tokens and RTL `DirectionProvider` | Refine `web-app-design` (`design-synthesis.md`, `resource-index.md`); no standalone skill |
| `beUI` | `starc007/ui-components@1d7fd24337` (2,016 stars, 2026-11-23) and `starc007/beui-native@ab3e58aa75` (13 stars, 2026-11-13) | MIT free repos; Pro tier (`pro.beui.dev`) commercial | Animated React/Next.js and React Native blocks via shadcn CLI and public MCP (`mcp.beui.dev`) | Index in `web-app-design/references/resource-index.md`; existing `animate` already owns motion authoring |
| `Bencho` | `cabralorenzo/bencho@84dfcee170` (146 stars, 2026-11-18) | MIT for repo code (brand, goat mark, and site photos excluded; two sounds credit `cuelume`); Pro commercial | 48 interactive React micro-interaction blocks and 24 Web Audio API synthesized interface sounds | Index in `web-app-design/references/resource-index.md`; no standalone skill |
| `OriginKit` | `vellum-ai/originkit@d27526a2e2` (33 stars, 2026-07-31) | MIT MCP wrapper; component fetches require free `cmp_live_...` API key (10/day limit) | 50 free animated React/Framer components via MCP | Index in `web-app-design/references/resource-index.md`; no standalone skill |
| `HorizonX` | `https://horizonx.so/` (no public GitHub repo) | Commercial subscription ($24.99/mo); terms not independently verified beyond pricing header | UI kits, shader backgrounds, textures, Figma kits, and MCP | Index in `web-app-design/references/resource-index.md` as commercial reference only |

## Applied changes

- Refined `skills/review-animations/SKILL.md` and `skills/review-animations/references/standards.md` with original rules for:
  - scanning inline `style`, CSS-in-JS, and Tailwind arbitrary transition utilities alongside stylesheets;
  - flagging unjustified pre-scales below `0.9` on UI chrome as zoom-like;
  - separating open/close asymmetry (faster, quieter, zero-delay, non-bouncing exits) from reversible single-axis symmetric swaps (sliding tabs, accordions, side-by-side pages, icon/text swaps), plus full hover-property coverage and zero hover-out delay;
  - matching motion tokens by usage rather than nearest numeric value.
- Recorded `Jakubantalik/transitions.dev@ec4d48f5aa` provenance, dual license, and hosted-fix boundary in `skills/ui-motion/references/sources.md`.
- Refined `skills/web-app-design/references/design-synthesis.md` with an AI/agent state hierarchy (sub-1s skip, generic waiting vs. inspectable reasoning vs. known-layout skeletons, explicit tool-call and approval UI, single live animated indicator per region, semantic dark tokens, and registry-token secrecy).
- Added the 7 libraries with exact pins, free/Pro splits, and operational limits to `skills/web-app-design/references/resource-index.md`.

## Retained, rejected, and gaps

- **No new standalone skills created:** all 7 links are external component registries or commercial kits rather than missing portable engineering workflows. Wrapping vendor registries as catalog skills would duplicate `web-app-design`, `animate`, and `review-animations`.
- **Rejected upstream copying:** `transitions.dev` carries a custom non-redistribution clause on `transitions/` and `skills/`. Zero recipes, fixed token tables, or upstream prose were copied.
- **Unbuilt tooling gap:** a local offline static CSS/Tailwind motion scanner (analogous to `transitions-agent`'s offline rules without sending code to a hosted worker) remains optional future work; `review-animations` covers those checks manually today.

## Validation and limits

- Catalog checks (`scripts/check.py`, `scripts/check_comments.py`, `scripts/verify.sh`, `gitleaks`) run after all edits in this worktree.
- None of the 7 external CLIs, MCP servers, or hosted services were installed or executed locally.
- Behavioral comparison (`/harden-skill`) remains unrun.

## Process lessons

- Component-library roundups frequently mix MIT free wrappers with commercial Pro tiers, custom non-redistribution licenses on recipe packs (`transitions.dev`), and hosted AI fix endpoints (`api.transitions.dev`). Checking `LICENSE`, `SKILL.md`, and `agent/README.md` together separates reusable principles from restricted code and hosted data transfers.

## Recheck triggers

- Recheck when `Jakubantalik/transitions.dev`, `flohoeller/affectui`, `BoardUI/boardui`, `starc007/ui-components`, `cabralorenzo/bencho`, `vellum-ai/originkit`, or `horizonx.so` change license terms, free/Pro boundaries, or hosted MCP/fix data handling.
