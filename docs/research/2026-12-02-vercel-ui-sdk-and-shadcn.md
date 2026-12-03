# Vercel UI SDK, shadcn skills, and @shadcn/lint review

- **Date:** 2026-12-02
- **Watchlist:** [upstream-watchlist.json](upstream-watchlist.json)
- **Registry entries:** [sources.md](sources.md#2026-12-02-vercel-ui-sdk-shadcn-skills-and-shadcnlint) and [developers.md](developers.md#vercel-ui-sdk-and-shadcn-december-2-2026)

## 1. Sources checked

| Repository | Repo HEAD / Subpath Pin | Date | License & Mode | Inspected Surfaces |
| --- | --- | --- | --- | --- |
| `vercel-labs/ui` | Repo `aba5a0ef85cc`; subpath `packages/core/skills/ui-sdk` at `e60608700278` | 2026-12-02 | `Apache-2.0` (`original-synthesis`) | `packages/core/package.json` (`0.1.0-beta.23`), `packages/{angular,core,react,solid,svelte,vue,web}`, `packages/core/skills/ui-sdk/*`, `styles.md` (`@layer ui-sdk`), `build-interface.md` (`data-starting-style`/`data-ending-style` mount-until-exit), `packages/core/src/index.ts` (`createSpans`, `createInlineEdit`, `createTreeReorder`, `createVirtualizer`), `packages/core/src/testing/check-pattern.ts`, `.agents/skills/*`, `.agents/experts/{react,svelte,solid}/*`, `scripts/check-code.mjs`, `scripts/check-comments.mjs`, `size-budget.json` |
| `shadcn-ui/ui` | Repo `c1ead5c92572`; subpath `skills/shadcn` at `4233ed1caded` | 2026-12-02 | `MIT` (`original-synthesis`) | `skills/shadcn/SKILL.md`, `rules/chat.md`, `design-system.md`, `scripts/showcase-coverage.mjs`, commit `4233ed1` (`Trace` and `CodeBlock` across `base`, `radix`, `aria`) |
| `shadcn-ui/lint` | Repo `529de36e1852` | 2026-12-02 | `MIT` (`original-synthesis`) | `README.md` agent-first Tailwind diagnostics, contracts, ESLint and Oxlint integration |

## 2. Adopted refinements (all 7 applied in original prose/code)

1. **`deslop-ui`** (`skills/deslop-ui/scripts/ui-tells.sh`, `scripts/test_ui_tells.py`, `references/catalog.md`, `SKILL.md`): Added `S12` (hand-rolled ARIA widget roles outside `components/ui/` or `primitives/`) and `S13` (hand-rolled chat scroll-follow / `useStickToBottom` hooks) weak tells plus planted-defect and negative tests.
2. **`audit-ai-code`** (`skills/audit-ai-code/SKILL.md`, `references/output-and-sources.md`): Widened `T2` to cover reinvented UI behavior primitives (focus traps, dismiss stacks, roving focus, chat scroll-follow) when the installed UI library already documents and ships that behavior.
3. **`break-ui`** (`skills/break-ui/SKILL.md`, `references/output-and-provenance.md`): Added nested grid/overlay interaction stress checks (arrow/Escape ownership, focus return, zero writes on cancel, real browser requirement over jsdom popover stubs) and a revert-to-prove test check after fixes.
4. **`agent-readiness`** (`skills/agent-readiness/references/reliability.md`, `structure-and-context.md`, `scripts/check_package_docs.py`, `scripts/test_check_package_docs.py`, `SKILL.md`): Added incremental per-domain `decisions.md` ledger guidance (`Last reviewed`, `Settled` with invalidation triggers, `Known and open`) for hot domains, plus a pure-stdlib scanner verifying whether `node_modules` packages shipping `llms.txt` or `skills/` are routed in `AGENTS.md` / `CLAUDE.md`.
5. **`bounded-generative-ui`** (`skills/bounded-generative-ui/SKILL.md`, `references/agent-actions.md`): Added `references/agent-actions.md` covering unique accessible control naming, confirmation/secret/hidden boundaries, timeout non-retry safety, and refuse-then-approve test contracts.
6. **`design-system-craft`** (`skills/design-system-craft/SKILL.md`, `references/checks.md`): Linked optional component-showcase coverage verification (`showcase-coverage.mjs`) and agent-first Tailwind token linting (`@shadcn/lint`) without copying vendor scripts.
7. **`ui-motion` & `web-app-design`** (`skills/ui-motion/references/sources.md`, `skills/web-app-design/references/resource-index.md`): Added dated source row for `data-starting-style` / `data-ending-style` mount-until-exit popup transitions; updated `shadcn/ui` resource row (`4233ed1caded`) and added `UI SDK` (`aba5a0ef85cc`).

## 3. Deferred pilot and rejected candidates

- **Deferred pilot (`prove-widget`):** Building and mutation-testing custom composite WAI-ARIA widgets (e.g., `checkPattern` + a `break_it.py` mutator) belongs in a dedicated product pilot (such as a complex editable time/plan grid) and must validate across a second stack per `docs/maintainers/authoring.md` before catalog promotion.
- **Rejected (6 candidates):**
  - `agent-operable-ui` / `webmcp-readiness`: Premature while `createAgent` binds only `@ui-sdk` parts and WebMCP is not baseline across target hosts; guidance lives in `bounded-generative-ui/references/agent-actions.md`. Recheck when WebMCP stabilizes or two apps adopt `@ui-sdk`.
  - `headless-primitive-craft`, `shadcn-chat`, `design-system-showcase`: Vendor packages/skills already own these APIs and showcase checks.
  - `ui-expert-review`: Pattern folded into `agent-readiness` rather than adding a standalone skill.
  - `unslop` / `check-comments`: Already covered by `audit-ai-code`, `simplify-code`, and `delete-comment`.

## 4. Vendor skill status and process lessons

- Refreshed the global vendor `shadcn` skill from `shadcn-ui/ui` so local `rules/chat.md` includes `Trace` and `CodeBlock`. Kept `ui-sdk` uninstalled globally because `@ui-sdk/*` packages ship version-matched skills and `llms.txt` inside `node_modules`.
- **Process lesson:** Cached excerpts can omit exports present in `packages/core/src/index.ts` (such as `createSpans`) or misstate upstream licenses. Always verify root exports, exact commit trees, and SPDX licenses on GitHub before finalizing watchlist rows or architectural advice.
- **Evaluation gap:** Repository structural validators and planted-defect unit suites run through `scripts/verify.sh` and `local-ci`; live A/B behavioral comparisons (`/harden-skill`) for the updated prose remain unrun.
