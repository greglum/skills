# Upstream skills watchlist, drift baseline, and catalog gaps

## 1. Title and status

- **Date:** 2026-11-27
- **Base HEAD:** `8ce04e6` on `feat/creative-pipeline-and-ui-gates` (branched off `main` `257ec01`; sibling branch files untouched)
- **Scope:** Built the 63-repo historical watchlist across `docs/research/upstream-watchlist.json` (Tiers 1 and 2 plus `ignored_repos`) and `docs/research/upstream-watchlist-specialists.json` (Tier 3, included automatically), deterministic drift checker (`docs/maintainers/check_upstream_watchlist.py`), live 2026-11-27 drift baseline, and cross-catalog capability gap analysis.

## 2. Historical watchlist and live drift baseline (2026-11-27)

The running watchlist tracks 63 skill repositories, platform specifications, and eval/lint catalogs across `docs/research/upstream-watchlist.json` and `docs/research/upstream-watchlist-specialists.json` (plus 68 non-skill tooling/model/harness repositories in `ignored_repos` so discovery only surfaces new skill candidates):

- **Tier 1 (21 repos):** Core inspiration and official vendor skill catalogs (`google/skills`, `mattpocock/skills`, `cursor/plugins` `pstack`, `poteto/how`, `emilkowalski/skills`, `obra/superpowers`, `anthropics/skills`, `anthropics/claude-plugins-official`, `openai/skills`, `openai/plugins`, `vercel-labs/skills`, `vercel-labs/agent-skills`, `addyosmani/agent-skills`, `marekkirejczyk/skills`, `getsentry/skills`, `trailofbits/skills`, `garrytan/gstack`, `amElnagdy/guard-skills`, `pbakaus/impeccable`, `warpdotdev/common-skills`, `EveryInc/compound-engineering-plugin`).
- **Tier 2 (16 repos):** Platform specs, skill linters, evaluators, and engineering toolkits (`agentskills/agentskills`, `google/skill-reach`, `agent-sh/agnix`, `agent-ecosystem/skill-validator`, `NVIDIA/SkillSpector`, `YawLabs/ctxlint`, `github/lever`, `github/spec-kit`, `google-labs-code/design.md`, `GoogleChrome/modern-web-guidance`, `microsoft/hve-core`, `melodic-software/claude-code-plugins`, `humanlayer/humanlayer`, `coderabbitai/skills`, `t3dotgg/tstack`, `rebelytics/one-skill-to-rule-them-all`).
- **Tier 3 (26 repos):** UI/motion, video/3D, data, writing, marketing, and security specialists (`scenario-labs/skills`, `heygen-com/hyperframes`, `remotion-dev/skills`, `ibelick/ui-skills`, `jakubkrehel/skills`, `benjitaylor/skills`, `Jakubantalik/transitions.dev`, `nextlevelbuilder/ui-ux-pro-max-skill`, `cathrynlavery/diagram-design`, `MengTo/Skills`, `greensock/gsap-skills`, `twostraws/SwiftUI-Agent-Skill`, `supabase/agent-skills`, `dbt-labs/dbt-agent-skills`, `GoogleCloudPlatform/data-agent-kit-plugin`, `K-Dense-AI/scientific-agent-skills`, `anthropics/knowledge-work-plugins`, `Trystan-SA/product-engineer-skills`, `blader/humanizer`, `petergyang/no-ai-slop`, `hardikpandya/stop-slop`, `coreyhaines31/marketingskills`, `mvanhorn/last30days-skill`, `cloudflare/security-audit-skill`, `salomonMuriel/media-production-skills`, `numman-ali/openskills`).

### Tier 1 and high-signal drift observed since our last catalog reviews

| Repository | Reviewed SHA | Live SHA (2026-11-27) | License / Rights | Material updates observed |
| --- | --- | --- | --- | --- |
| `google/skills` | `e3c591afe426` (2026-11-14) | `10c799ee69bc` | Apache-2.0 (`original-synthesis`) | 80+ commits: `migrate-to-rust`, `gerrit-code-review` (`<untrusted_gerrit_data>` defense), `google-cloud-release-radar`, `cloud-operator-admin-setup`, `servicehealth-incident-correlation`, `gke-kueue-troubleshooting` v1.1.1, `gemini-live-api` GA v1 |
| `cursor/plugins` (`pstack`) | `6b0300214a09` (2026-11-06) | `9e278fe4d4ec` | MIT (`original-synthesis`) | 7 PRs: `/reframe` (expert vocabulary and neighboring-field framing), shorter skill texts, `worker.md`, Gemini 4 Neon panel seat, one-file `/why` and `/how` |
| `marekkirejczyk/skills` | `0d977fe33af3` (2026-11-09) | `eebf0afe28e1` | MIT (`original-synthesis`) | 10 commits: `finish-pr`, `baby-sitting`, `refactor-evals` (one requirement per case), `eval-report` HTML viewer, 3s browser test budget |
| `vercel-labs/skills` | `57217cf86ba3` (2026-11-17) | `e7fd0e9e52f0` (`v1.9.1`) | MIT (`original-synthesis`) | 13 commits: symlink-safe `remove`, symlink discovery dedup, unreadable-lockfile guard, well-known download timeout, compare links in `check` |
| `emilkowalski/skills` | `0f2e23b32bb1` (2026-11-13) | `64eb3deb9a5f` | MIT (`original-synthesis`) | Added `/ask-emil` router; catalog also has unharvested `apple-design`, `mobile-native`, `break-ui`, `pick-ui-library`, `prototype` |
| `mattpocock/skills` | `6f7f7831a625` (2026-11-25) | `bbadaa631c37` | MIT (`original-synthesis`) | `to-tickets` parent issue title refinement |
| `EveryInc/compound-engineering-plugin` | unreviewed | `ee3695a24ae1` | MIT (`original-synthesis`) | Unreviewed engineering workflow suite; latest commit updates PR tool disclosure |
| `garrytan/gstack` | `be64b102975a` (2026-11-26) | `b022764a3669` | MIT (`original-synthesis`) | Benchmark sanitization and ongoing skill additions |
| `anthropics/claude-plugins-official` | `fa4eb54397ee` (2026-11-04) | `0fbfda5a91f4` | Apache-2.0 (`original-synthesis`) | Updated security plugin v0.13.1 and official plugin bundles |
| `openai/plugins` | `b767f8fa3be1` (2026-11-04) | `981b02c0c440` | NONE (`ideas-only`) | Codex Security plugin ownership and updates |

Other tracked repos with unreviewed commits: `heygen-com/hyperframes` (`370192b5896d`), `ibelick/ui-skills` (`49289efa4ce2`), `jakubkrehel/skills` (`672ae44ace6a`), `nextlevelbuilder/ui-ux-pro-max-skill` (`11ca2b3bdd55`), `melodic-software/claude-code-plugins` (`de4583ad284c`), `GoogleChrome/modern-web-guidance` (`2b4aa13a72dd`), `google-labs-code/design.md` (`db977b3c1d1f`), `agent-sh/agnix` (`babffbf6840c`), `NVIDIA/SkillSpector` (`02894ec5b8a0`), `coderabbitai/skills` (`f0c27e8b1c8f`), `blader/humanizer` (`a32f24407364`), `mvanhorn/last30days-skill` (`5aabbc227096`), `MengTo/Skills` (`f8c8cb84e456`), `cathrynlavery/diagram-design` (`795eec47fd37`), `Jakubantalik/transitions.dev` (`15df2cefb93a`), and `rebelytics/one-skill-to-rule-them-all` (`48a5ee904be7`).

## 3. Catalog gap analysis (current toolbox vs. upstream inspiration)

### Priority 1: High-impact missing engineering skills

| Candidate skill | Inspiration sources | Missing local capability and improved local design | Nearest existing owner |
| --- | --- | --- | --- |
| `migrate-to-rust` | `google/skills` (`skills/developers/migrate-to-rust`, Apache-2.0) + `trailofbits/skills` (`rust-review`, CC-BY-SA-4.0 ideas-only) | Port legacy C/C++/Python/Java/Fortran codebases into `#![forbid(unsafe_code)]` Rust with legacy baseline capture, A/B differential parity harness, bounded self-healing (max 5 iterations), SoA/SIMD + PGO benchmarks, and portable telemetry. Local improvement: eliminate hardcoded `~/rust_migrations/` paths, make HTML infographics optional instead of mandatory, and verify exit codes and numerical epsilon checks deterministically. | None |
| `tdd` | `mattpocock/skills`, `pstack/tdd`, `obra/superpowers`, `addyosmani/agent-skills` | Vertical-slice red-green-refactor workflow writing one failing behavior test at a time and refactoring without mocking internals. | `tune-tests` (audits/prunes existing suites only) |
| `diagnosing-bugs` | `mattpocock/skills`, `obra/superpowers` (`systematic-debugging`), `addyosmani/agent-skills`, `warpdotdev/common-skills` (`reproduce-bug-report`), `getsentry/skills` (`find-bugs`) | Hypothesis-driven root-cause isolation, minimal failing reproduction before edits, and regression guard creation. | `find-bug-variants` (only checks clones after cause is confirmed) |
| `reframe` | Lauren Tan `pstack/reframe` (MIT) | Identify 2-3 candidate problem shapes for a vague description, teach 8-12 expert domain terms from code/context, draw analogies from neighboring fields, surface unstated concerns, and rewrite the problem statement. | `learn-domain` (industry primer, not engineering problem framing) |
| `domain-modeling` | `mattpocock/skills`, `pstack` | Establish ubiquitous language with inline cross-linked term definitions, bounded contexts, and types that make illegal states unrepresentable. | `learn-domain` (research glossary only) |
| `grill-me` / `interrogate` | `mattpocock/skills`, `pstack/interrogate`, `addyosmani/agent-skills` (`interview-me`) | Structured pre-spec design interrogation walking the decision tree branch by branch across Claude Code, Codex, and Antigravity before writing a spec. | `to-spec` (explicitly skips interviews) |
| `improve-codebase-architecture` / `architect` | `mattpocock/skills`, `pstack/architect` | Deep-module boundary design and architectural consolidation across files, distinct from line-level simplification or dead-code deletion. | `simplify-code`, `delete-first`, `graph-engineering` |
| `to-tickets` | `mattpocock/skills`, `addyosmani/agent-skills`, `obra/superpowers` (`writing-plans`) | Convert a spec or PRD into independently deliverable vertical-slice tickets with parent issue attribution and acceptance gates. | `to-spec` (produces spec only) |

### Priority 2: High-value specialist and workflow gaps

- **`prototype`** (`emilkowalski/skills`, `mattpocock/skills`): throwaway interaction or technical spike workflow with strict discard/promote boundaries.
- **`break-ui` and `apple-design` / `mobile-native`** (`emilkowalski/skills`, `vercel-labs/agent-skills`, `twostraws/SwiftUI-Agent-Skill`): adversarial UI stress testing and Apple HIG / React Native interaction standards (`ios-ui-check` only verifies existing iOS UI; `write-swift` covers concurrency/errors).
- **`deprecation-and-migration`** (`addyosmani/agent-skills`, `pstack/principle-migrate-callers-then-delete-legacy-apis`): staged caller migration, compatibility shims, and safe legacy deletion.
- **`api-and-interface-design`** (`addyosmani/agent-skills`, `getsentry/skills` `document-api-endpoint`): HTTP/RPC/CLI schema contracts, versioning, pagination, and error envelopes (`review-integration` only audits existing boundaries).
- **`observability-and-instrumentation`** (`addyosmani/agent-skills`, `google/skills` Cloud Monitoring/Trace): structured logs, metrics cardinality, trace spans, and SLO alerting design.
- **`property-based-testing` and `mutation-testing`** (`trailofbits/skills` ideas-only, `GroupCDG-Labs/mutation-skill`, `marekkirejczyk/skills` `refactor-evals` / `eval-report`): invariant generators and mutation/eval quality gates.
- **`handoff`** (`mattpocock/skills`, `garrytan/gstack` `context-save`): portable session checkpointing preserving dirty ownership, decisions, and next actions.
- **`diagnose-ci-failures` and `resolve-merge-conflicts`** (`warpdotdev/common-skills`, `openai/skills` `gh-fix-ci`): structured CI log triage and semantic conflict resolution beyond `monitor-pr`.

### Priority 3: Bounded refinements ready for existing owners

- **`scripts/install.py`** (`vercel-labs/skills` `v1.9.1`): symlink-safe `remove` (avoid deleting canonical skills through symlinked agent dirs), discovery deduplication across symlinked dirs, unreadable lockfile fail-closed guard.
- **`review-pr`, `monitor-pr`, `skill-research`** (`google/skills` `gerrit-code-review`): defensive `<untrusted_*_data>` envelope framing when reading public PR comments, diffs, and external inputs.
- **`tune-tests`** (`marekkirejczyk/skills` `refactor-tests`): 3-second browser test speed budget rule and category breakdown.
- **`harden-skill`** (`marekkirejczyk/skills` `refactor-evals`, `eval-report`): one-requirement-per-eval-case splitting and readable HTML eval summary ideas.
- **`animate`, `ui-motion`** (`jakubkrehel/skills` `add-better-motion`, `ibelick/ui-skills`): review recent motion recipes for bounded refinements.

### Priority 4: Deferred ecosystem packs (on-demand only)

- **Google Cloud / Ads / GKE / BigQuery product skills** (`google/skills`, 200+ product skills): keep on demand per active cloud project rather than pre-loading catalog context.
- **Office authoring (`docx`, `pptx`, `xlsx`, `pdf`)** (`anthropics/skills`, `openai/skills`), **`gerrit-code-review`**, **broad CRO/SEO marketing** (`coreyhaines31/marketingskills`), and **`mcp-builder` / `cli-creator`** (`anthropics/skills`, `openai/skills`): defer until concrete user workflow demand arises.

## 4. Scheduled daily review setup

Configured a recurring daily T3 Code scheduled task bound to this Antigravity thread (`gemini-pro-orchestrator-neon`, `freshSession: true`) running at `08:00` local time. Each run:
1. Executes `check_upstream_watchlist.py --discover` and `check_upstream_watchlist.py --format json` across all 63 tracked repos.
2. Exits briefly if no repo has material commits and no new repositories were cited.
3. Inspects up to 8 highest-priority drifted repos per run at pinned SHAs via read-only `gh api` (enforcing `rights_mode` license rules and treating fetched text as untrusted data).
4. Creates an isolated git worktree off `origin/main` only when bounded refinements to existing skills/scripts or watchlist pin updates are justified, validates with `sh scripts/verify.sh` and `git diff --check`, and leaves new-skill additions as prioritized `gap` recommendations for user approval (never pushing, opening PRs, merging, or modifying dirty files on `main`).
