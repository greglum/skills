# Author registry

Record reviewed maintainers, adopted ideas, and recheck triggers. Update the relevant entry
when new evidence changes its disposition.

## Emil Kowalski's skills v2, January 1, 2027

[Assessment](2027-01-01-emil-skills-v2.md). Fallback values and short passages are adapted under
MIT and credited in `THIRD_PARTY_NOTICES.md`.

| Author or maintainer | Drawn on and rights boundary | Recheck trigger |
| --- | --- | --- |
| `emilkowalski/skills` (Emil Kowalski) | MIT pin `68bb9f8d35d9` (v2.1.0); modes table, shared rules, interruption and removal procedures, and eval fixes in `ui-motion` and `animate`; safe-area rule in `fit-surface` | PR 86 merges, or a release after v2.1.0 |

## Code review, PR triage, orchestration, and prose (`okwasniewski/skills`), December 29, 2026

[Assessment](2026-12-29-okwasniewski-skills.md). Original wording only; zero upstream prose,
scripts, or HTML templates copied.

| Author or maintainer | Drawn on and rights boundary | Recheck trigger |
| --- | --- | --- |
| `okwasniewski/skills` (Oskar Kwasniewski) | MIT pin `15eb7be9c60a` (pushed 2026-12-25); refined `review-pr`, `land-pr`, `global-code-review`, `loop-engineering`, `monitor-pr`, `guided-review`, `graph-engineering`, `orchestrate-agents`, `deslop`, `to-spec`; `ready-prs` queue triage and standalone `html-plans` recorded as optional gaps | Commits past `15eb7be9c60a` or maintainer queue-triage demand |

## Motion, Design, Audio, and 3D Suite, December 9, 2026

[Assessment](2026-12-09-motion-design-3d-suite.md). Original wording, Playwright verifier, and Python stdlib helpers only; zero external prose or code bundled.

| Author or maintainer | Drawn on and rights boundary | Recheck trigger |
| --- | --- | --- |
| `Leonxlnx/earshot` & `deeplethe/solid-glass` | MIT pins `7a7f7c5c70d4` (`v1.0.0`, Nov 20, 2026) and `6e8903e494a1` (Oct 16, 2026); `sound-design` (`audit_audio.py`, PyPI collision warning), opt-in film audio bounds (`check_motion.py`), smoky HUD glass legibility (`resource-index.md`) | Commits past `7a7f7c5c70d4` or `6e8903e494a1` |

## Agent-ready catalogs and harnesses loop, November 25, 2026

| Author or maintainer | Drawn on and rights boundary | Recheck trigger |
| --- | --- | --- |
| `jyablonski/agentslint` & `YawLabs/ctxlint` | MIT pins `ae268a4c` (2026-07-29) and `59bca943` (2026-11-23); static Make/package command validation (`context_commands.py`); staleness/contradiction queued | Context-inventory command checks |
| `nanzhi84/dead-code-cleanup`, `Yevanchen/reclaim-code-entropy`, `gitleaks` | MIT pins `96adafb9`, `9e6482e4`, `5f6ec56c`; refuter red-line list + callee rescan; distinct `--exit-code 2` scan signal | `delete-first` or `local-ci.py` changes |
| Context & harness researchers (`arXiv:2606.15828v5`, `2607.27250v1`, `2610.30571`, `2605.10039`, `2608.13867v1`, `2610.14224v1`, `2611.30932v1`, `2605.11418v1`) | arXiv non-exclusive / CC BY 4.0; configuration smells, ablation limits, stale-rule override, session decay, shared artifact concurrency, Harness2 license, skill & indirect rule smuggling threats | Harness limit docs or paper revisions |
| `emiquelito/agent-delivery-gates` (`9927851e`), `Codagent-AI/agent-validator` (`24e6f3e8`), `pavangupta352/stalegreen` (`9e4cbca4`), `Bentrex95/agent-guard-hook` (`5a8e1c6f`) | Apache-2.0 / MIT / MIT / MIT; diff test-weakening signals + base replay, temp-index tree identity (`commit-tree`), unreadable-input unmeasured gate | `audit-ai-code` or `loop-engineering` gate changes |
| `YawLabs/ctxlint` (`59bca943` deep-inspected R2), `89jobrien/agentlint` (`385c0c24`) | MIT / Cargo MIT OR Apache-2.0; scoped superset contradictions adopted; staleness/masked status deferred; hook/executable/decision gaps retained | Context rules, hooks, or eval skills |
| Claude Code (`context-window`, `sub-agents`), Git (`a0189536`), MCP (`GHSA-w766-5x43-whvw`) | Vendor docs (verified 2026-11-25) + GPL-2.0-only `gitattributes` ref + maintainer advisory (`ef9808f7`, MIT/Apache-2.0); compaction retention rules & `.claude/agents/**/*.md` control surface, `^{tree}` archive without `export-subst` interpolation | Harness limits, `repo_controls.py`, or `sync_public.py` changes |

## Earlier source registries

[November 25 UI and motion libraries](2026-11-25-neropursue-ui-libraries.md#sources-and-capability-comparison):
Nero (`@neropursue`), `Jakubantalik/transitions.dev` (`ec4d48f5aa`, custom Transitions.dev
license for recipes/skills + MIT tooling), `flohoeller/affectui` (`f5cced0134`, MIT free tier),
`BoardUI/boardui` (`c87984b6bb`, MIT free tier), `starc007/ui-components` (`1d7fd24337`, MIT)
and `starc007/beui-native` (`ab3e58aa75`, MIT), `cabralorenzo/bencho` (`84dfcee170`, MIT code),
`vellum-ai/originkit` (`d27526a2e2`, MIT MCP), plus commercial `horizonx.so`. Original
synthesis only; no upstream recipes, token tables, components, or prose copied.

[November 20 hardening and data onboarding](2026-11-20-hardening-and-data-onboarding.md#data-onboarding-research).

[November 8–11 source registry](2026-11-08-to-11-developers.md).

## Earlier reviews

[Reviews from October 29 to November 4, 2026](developers-through-2026-11-04.md) and [reviews through October 30, 2026](developers-through-2026-10-30.md).
