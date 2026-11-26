# November 2026 agent-skills ecosystem survey

## 1. Title and status

- **Date:** 2026-11-26
- **Branch and base SHA:** `research/2026-11-26-ecosystem-survey` on `origin/main` `8ecf913a08446fbd20929df6f13017d403f3846c`
- **Window:** November 1 to November 26, 2026
- **Lanes run:** Broad GitHub ecosystem discovery (`topic:agent-skills` and `SKILL.md` pushed after 2026-11-01), known-author and platform refresh across 13 active repositories, and local owner comparison.
- **Decision owner:** Requested by the user as a fresh-perspective November 2026 survey to integrate concrete improvements, record references, and surface gaps.

## 2. Method and limits

- Primary sources were read directly via GitHub REST API (`repos`, `commits`, `contents`, and `git/trees` endpoints) at verified commit SHAs and saved to scratch before summarizing. No upstream scripts, installers, or hooks were executed.
- Recency was verified from actual commit dates and release notes rather than repository `pushed_at` timestamps or star counts.
- **Limits:** Public search coverage reflects GitHub repositories indexed on 2026-11-26; closed or private registries were not queried. Behavioral A/B comparisons with and without the edited skills (`security-audit`, `learn-domain`) were not run; native automatic skill selection was not tested in this round.

## 3. Sources

### Source registry

| Repository | Pinned SHA | Commit date | License | Key November 2026 change or idea (in our words) | Disposition |
| --- | --- | --- | --- | --- | --- |
| [vercel-labs/skills](https://github.com/vercel-labs/skills) | `57217cf86ba3` (PR #2283 `af860243b8c6`) | 2026-11-17 | MIT | Compute relative symlinks from the resolved real parent directory so links do not dangle when a harness skills folder is itself a symlink | **Adopt** (`scripts/install.py` + regression test) |
| [obra/superpowers](https://github.com/obra/superpowers) | `22f0b463e7a5` (v7.0.2; v7.0.1 `2ce8aa15d05b`) | 2026-11-03 | MIT | Enforce a 20,000-character `SKILL.md` cap because Claude Code truncates longer re-attached skills on compaction; ship `.antigravity-plugin/plugin.json`; require absolute helper paths and exclude pressure-test prompts from installed bundles | **Adopt** (`scripts/check.py` 20k cap + test; `authoring.md` notes) |
| [mattpocock/skills](https://github.com/mattpocock/skills) | `6f7f7831a625` (`2b7ab8c9471f`) | 2026-11-25 | MIT | Bold cross-referenced glossary terms inside definitions to express relationships inline; keep a `SCOPE.md` observed-failure-only curation bar and out-of-scope decision ledger | **Adopt** (`learn-domain/SKILL.md`; `curation.md`) |
| [trailofbits/skills](https://github.com/trailofbits/skills) | `149d7b21f406` | 2026-11-12 | **CC-BY-SA-4.0** (share-alike; **ideas only, zero text copied**) | Audit agentic CI workflows for untrusted PR/issue prompt injection into agents holding write perms or secrets; audit fail-open missing-env/config defaults with an independent refutation pass; README notes Codex reads `.claude-plugin/marketplace.json` and ChatGPT Workspace requires `interface` fields in `agents/openai.yaml` | **Adopt ideas only** (`security-audit/references/coverage.md` + `sources.md`; `authoring.md` platform note) |
| [mvanhorn/last30days-skill](https://github.com/mvanhorn/last30days-skill) | `ed7ec6752b76` (PR #1621 `1ef7d7359722`) | 2026-11-25 | MIT | Front-load the core job in the opening ~60 characters of `description` so hosts that clip long descriptions (such as Hermes) keep trigger identity | **Adopt** (`authoring.md`) |
| [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) | `1164be7d2751` (v2.6.180) | 2026-11-26 | MIT | 52-type standalone HTML+SVG diagram suite; documents Claude Desktop's 200-file ZIP upload cap and explicit `PRIVACY.md` for outbound network calls | **Adopt note** (`authoring.md` 200-file note); **Retain** local `diagram-design` |
| [agentskills/agentskills](https://github.com/agentskills/agentskills) | `83021e2be457` (PR #648) | 2026-11-04 | Apache-2.0 (code/spec), CC-BY-4.0 (docs) | Formal donation of the Agent Skills open specification to Agentic AI Foundation under LF Projects, LLC | **Adopt note** (`authoring.md` governance note) |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | `e997ac5b9a74` (v0.6.18) | 2026-11-24 | MIT | Append-only `evals/skill-impact.md` ledger recording rejected skill/description edits on eval evidence; isolates test fixture repos from inherited Git hooks | **Adopt idea** (`curation.md` rejected-proposal memory); **Gap** for live eval ledger |
| [anthropics/skills](https://github.com/anthropics/skills) | `e4bb5d960d87` (`2c5958ecac7c`) | 2026-11-16 | Mixed (Apache-2.0 for Office skills since Nov 6) | Relicensed `docx`, `pptx`, and `xlsx` skills to Apache-2.0 and hardened `zipfile` unpacking and validation scripts | **Retain** (Office document authoring outside current catalog scope) |
| [affaan-m/ECC](https://github.com/affaan-m/ECC) | `4adeee6732a1` | 2026-11-20 | MIT | Large multi-harness plugin bundle with hook-driven memory, instincts, and provider wrappers | **Reject** (conflicts with catalog's portable, zero-hook, no-provider-management boundary) |
| [garrytan/gstack](https://github.com/garrytan/gstack) | `be64b102975a` | 2026-11-26 | MIT | Bundled browser daemon, `/codex` and `/careful` workflow suite | **Retain** (already assessed 2026-10-27; local skills cover review/QA without shipping a persistent daemon) |
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | `2bf95edb4ebd` | 2026-11-26 | MIT | Broad CRO, SEO, pricing, and lifecycle marketing catalog | **Gap / Defer** (current catalog focuses on engineering, data, UI/motion, and video; `content-marketing` covers owned campaign planning) |
| [morluto/rea](https://github.com/morluto/rea) | `548fc2c811ee` | 2026-11-26 | MIT | Binary reverse-engineering agent toolkit with worker/capture tooling | **Reject / Out of scope** (specialized RE stack with dedicated binary tooling outside catalog goals) |

### Capability comparison (tools and scripts)

| Capability | Upstream implementation | Local catalog status | Gap or action |
| --- | --- | --- | --- |
| Symlink-safe harness mirror install | `vercel-labs/skills` computes relative target from resolved real parent path | Previously hardcoded `../../.agents/skills` and `../../../.agents/skills`, dangling when `~/.claude/skills` or `~/.gemini/config/skills` is itself a symlink | **Built:** fixed `link_mirror` in `scripts/install.py` + planted-defect test in `scripts/test_install.py` |
| Post-compaction `SKILL.md` size gate | `obra/superpowers` `test-skill-size.sh` enforces 20,000-byte ceiling | Previously checked description length only; largest local `SKILL.md` was 12,734 chars | **Built:** added `SKILL_CHAR_LIMIT = 20000` in `scripts/check.py` + planted-defect test in `scripts/test_check.py` |
| Static taint-trace / binary analyzer | `trailofbits/skills` ships native Trailmark analyzer workflow | `security-audit` relies on source tracing and project-owned scanners | **Gap:** no bundled taint-trace engine; procedural coverage added only |
| Multi-harness marketplace manifests | `obra/superpowers` and `trailofbits/skills` ship `.claude-plugin/marketplace.json`, `.antigravity-plugin/plugin.json`, and ChatGPT `interface` metadata | Catalog distributes via `scripts/install.py` symlinks and `packs.json` | **Gap / Deferred:** documented platform requirements in `authoring.md`; manifest generation deferred until marketplace publishing is requested |

## 4. Applied changes

| Owner file | Change | Failure prevented | Source | Proof |
| --- | --- | --- | --- | --- |
| `scripts/install.py`, `scripts/test_install.py` | Compute shared mirror symlinks via `os.path.relpath` from `dest.parent.resolve()` to `(home / ".agents/skills").resolve() / name` and add regression test for symlinked `.claude/skills` and `.gemini/config/skills` dirs | Dangling relative symlinks on machines that manage harness skill folders through a dotfiles symlink at a different directory depth | `vercel-labs/skills` `af860243b8c6` (MIT) | Automated planted-defect regression test in `scripts/test_install.py` |
| `scripts/check.py`, `scripts/test_check.py` | Enforce `SKILL_CHAR_LIMIT = 20000` on every `SKILL.md` and add boundary test (20,000 pass / 20,001 fail) | Silent truncation of stop conditions and completion guards when Claude Code re-attaches `SKILL.md` after context compaction | `obra/superpowers` `2ce8aa15d05b` (MIT) | Automated boundary test in `scripts/test_check.py`; all 81 skills pass |
| `docs/maintainers/authoring.md` | Document ~60-char description front-loading, 20,000-char `SKILL.md` and 200-file ZIP bounds, and dated 2026-11-26 platform packaging notes (AAIF/LF governance, Codex marketplace, ChatGPT `openai.yaml` `interface`, Antigravity plugin manifest) | Lost trigger identity on truncating hosts and stale platform packaging assumptions | `mvanhorn/last30days-skill` `1ef7d7359722`, `obra/superpowers` `22f0b463e7a5`, `cathrynlavery/diagram-design` `1164be7d2751`, `agentskills/agentskills` `83021e2be457`, `trailofbits/skills` `149d7b21f406` | Static doc and link check (`scripts/check.py`) |
| `docs/maintainers/curation.md` | Require observed session failure, verified gap, or concrete contract change before editing skills, and record rejected/out-of-scope decisions | Speculative instruction bloat and repeated re-debating of rejected ideas | `mattpocock/skills` `6f7f7831a625`, `addyosmani/agent-skills` `e997ac5b9a74` (MIT) | Static doc and link check |
| `skills/security-audit/references/coverage.md`, `skills/security-audit/references/sources.md` | Add agentic CI workflow prompt-injection boundary and fail-open missing-env/config default checks (with independent refutation) in original prose, plus dated source note | Missed untrusted-PR prompt injection into CI coding agents and missed fail-open missing-secret defaults | `trailofbits/skills` `149d7b21f406` (CC-BY-SA-4.0; ideas only, zero copied text) | Static bundle check; behavioral eval untested |
| `skills/learn-domain/SKILL.md`, `skills/learn-domain/references/sources.md` | Instruct glossary definitions to bold cross-referenced glossary terms and state their relationship directly; update source pin | Disconnected glossary entries whose relationships remain implicit | `mattpocock/skills` `2b7ab8c9471f` (MIT) | Static bundle check; behavioral eval untested |

## 5. Gaps, retained, and rejected

- **Gaps recorded:** (1) Marketplace manifest generation (`.claude-plugin/marketplace.json`, `.antigravity-plugin/plugin.json`, and ChatGPT `agents/openai.yaml` `interface` fields) if this catalog ever publishes through harness marketplaces; (2) append-only eval-impact ledger for rejected skill edits; (3) dedicated Office document authoring (`docx`/`pptx`/`xlsx`) and broad CRO/SEO marketing packs if user demand arises; (4) static taint-trace analyzer tooling for `security-audit`.
- **Retained as-is:** Local `diagram-design`, `content-marketing`, and review/QA suites already cover the catalog's core scope without adding heavy dependencies or background daemons.
- **Rejected:** `affaan-m/ECC` (hook/memory/provider management violates catalog portability) and `morluto/rea` (binary RE stack outside catalog scope). No prose or code was copied from CC-BY-SA-4.0 `trailofbits/skills`.

## 6. Validation

- `TMPDIR=/tmp sh scripts/verify.sh` (single full verification pass after final edit: `scripts/check.py`, `scripts/check_comments.py`, `scripts/test_install.py`, `scripts/test_check.py`, and all bundled script tests).
- `git diff --check` (whitespace and conflict-marker check).
- Exact-head `TMPDIR=/tmp python3 scripts/local-ci.py` prior to merge.

## 7. Process lessons

- Always inspect root `LICENSE` before drafting any skill refinement from a high-star security or engineering catalog: `trailofbits/skills` uses `CC-BY-SA-4.0`, which prohibits copying text into an MIT public catalog and requires strict ideas-only restatement.
- Checking upstream installer bug fixes (`vercel-labs/skills` PR #2283) directly against local `scripts/install.py` uncovered a real, reproducible symlink-depth defect that static checks had never exercised.
- Existing recurring lessons confirmed again: cap batched API reads and save raw payloads to scratch (`docs/research/lessons.md`), and check file byte sizes before appending to `README.md` or research indices.

## 8. Not done and recheck triggers

- **Not done:** Blind behavioral comparisons with and without `security-audit` and `learn-domain` edits; native harness automatic selection tests; public marketplace manifest packaging.
- **Recheck triggers:** (1) If Claude Code, Codex, or Antigravity changes its `SKILL.md` compaction limit, frontmatter schema, or plugin manifest format; (2) if `greglum/agent-toolkit` adds marketplace distribution (recheck ChatGPT Workspace `openai.yaml` `interface` fields); (3) if a future `security-audit` run encounters agentic CI workflows or fail-open config defaults where the new coverage rows still miss a defect.
