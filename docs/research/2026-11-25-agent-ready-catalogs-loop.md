# Agent-ready catalogs, harnesses, and evaluation loop

November 25, 2026 (Pacific). Multi-round web-search, specification, and adversarial audit loop in an isolated worktree (branch `research/2026-11-25-marek-and-peer-skills`, base `c278b905145022fb26bff8be0cc42b77480ec69f`).

## Method and limits

Six models ran read-only web searches and parallel audits across context curation, Agent Skills specs/installers, harness limits, workflows, and hygiene. External repos were inspected read-only via web search and pinned-SHA GitHub fetches; no external code ran. Limits: blind paired skill runs and live harness trigger traces remain `NOT RUN`; Python 3.10 compatibility was checked statically on Python 3.14.

## Newly vetted external sources

| Source and pinned SHA / ID | Date | License | Key mechanism and disposition |
| --- | --- | --- | --- |
| [agentskills/agentskills](https://github.com/agentskills/agentskills/tree/83021e2be457a9b6679148719c1f6074f0ad975e) (`83021e2b`) | 2026-11-04 | Apache-2.0 | AAIF spec & `skills-ref` validator (`name` Unicode/NFKC, scalar/mapping types, nonblank description, `compatibility` 1..500, string `metadata`, `allowed-tools`). **Adopt** in `skill_frontmatter.py`, `inspect_skill.py`, `check.py`. |
| [agent-sh/agnix](https://github.com/agent-sh/agnix/tree/8c680ad48d876821e807ce7e4bec548407c1e345) (`8c680ad4`) | 2026-11-24 | MIT OR Apache-2.0 | `portable.rs`: broader bundled text suffixes for hygiene/leak scans; `AS-013`/`AS-021`/`AS-023` advisory. **Adopt** suffixes in `bundle_hygiene.py`, `check.py`; **Gap** LSP integration. |
| [google/skill-reach](https://github.com/google/skill-reach/tree/6568a12173d4b91c79e3d3844cdfa469f851e5da) (`6568a121`) | 2026-11-20 | Apache-2.0 | Trigger outcomes (`fired`, `not fired`, `error`, `inconclusive`), rival attribution, lexical `reach overlap`. **Adopt** in `harden-skill/SKILL.md`, `references/evaluation.md`; defer overlap CLI. |
| [jyablonski/agentslint](https://github.com/jyablonski/agentslint/tree/ae268a4c2dc9e9e8c198c70741ba7dbe0899cc26) (`ae268a4c`) | 2026-07-29 | MIT | Read-only check of Makefile targets and package scripts in instruction files. **Adopt** `context_commands.py` (`missing_commands`) in `retro-agent-context`; link from `docs-sync`. |
| [YawLabs/ctxlint](https://github.com/YawLabs/ctxlint/tree/59bca943ecf32c44e1fdbf40dd01a71a5ded1f8d) (`59bca943`) | 2026-11-23 | MIT | Git staleness & contradiction checks (README screened; source checked in Round 2). **Gap** / deferred to Round 2. |
| [agent-ecosystem/skill-validator](https://github.com/agent-ecosystem/skill-validator/tree/899dba96e0d0d7d964308ac4df9657c68f581347) (`899dba96`) & [himself65/skill-lint](https://github.com/himself65/skill-lint/tree/eacd56e4fc34262d6d0b480eea6426ea7db0f93a) (`eacd56e4`) | 2026-10-18 / 2026-08-15 | MIT | CommonMark fenced link extraction, absolute link rejection, frontmatter type checks. **Adopt** `extract_markdown_links` and `link-absolute`. |
| [cli/cli (`internal/skills`)](https://github.com/cli/cli/tree/b546819fd547ef8c97da470bb00f2aaad4165c84) (`b546819f`), [vercel-labs/skills](https://github.com/vercel-labs/skills/tree/57217cf86ba38148a57af9e90d14a4c049558330) (`57217cf8`), & [numman-ali/openskills](https://github.com/numman-ali/openskills/tree/57d933a4f0d5c8659bd8b285f50fb9554360f0b3) (`57d933a4`) | 2026-11-24 / 2026-11-17 / 2026-01-18 | MIT / MIT / Apache-2.0 | Source symlink rejection, resolved mirror parent dirs, exact-mode `same_tree`, `skillFolderHash` vs `computedHash` lock semantics. **Adopt** in `install.py`, `check.py`, `authoring.md`. |
| [nanzhi84/dead-code-cleanup](https://github.com/nanzhi84/dead-code-cleanup/tree/96adafb91de313b6b7324baf8203cf5f3c6b6ed0) (`96adafb9`) & [Yevanchen/reclaim-code-entropy](https://github.com/Yevanchen/reclaim-code-entropy/tree/9e6482e45814076b9710b55c8dcbb064ba4b7977) (`9e6482e4`) | 2026-07-14 / 2026-08-21 | MIT | False-positive red lines and callee rescan loop. **Adopt** red lines + rescan in `delete-first`; **Reject** wholesale copy. |
| [gitleaks](https://github.com/gitleaks/gitleaks/blob/5f6ec56cfa6f8c67648d863582c7ae2f206d5c1c/README.md#exit-codes) (`5f6ec56c`) | Living ref | MIT | Exit `2` for findings vs `1` operational error. **Adopt** in `scripts/local-ci.py`. |
| Papers & harness docs: `arXiv:2606.15828v5`, `2607.27250v1`, `2610.30571`, `2605.10039`, `2608.13867v1`, `2610.14224v1` (CC BY 4.0); `antigravity.google/docs/rules`, `code.claude.com/docs/en/memory`, `/skills` | 2026-11-25 | CC BY 4.0 / Vendor docs | Launch-vs-on-demand `@import`, `.claude/rules/` 40k cut & 4 MiB cap, Antigravity 24 KB / 20k tokens, Claude `skillListingBudgetFraction` (1%) & `skillListingMaxDescChars` (1,536), smell lenses, shared-output concurrency boundary. **Adopt** across `retro-agent-context`, `agent-readiness`, `harden-skill`, `loop-engineering`. |

Retained in Round 1 (deferred to Round 2): `experiments-with-ai/harness-template`, `alexei-led/architect`, `umitkrkmz/ai-context-mapping`, `denfry/codebase-index`, `Rothschildiuk/context-pack`, `Asixa/codemap-skill`, `Codagent-AI/agent-validator`, `Taiizor/agents-md-cookbook`, `0xmariowu/agentlint`, `DeadHead04/skillEd`, `ahnafyy/skills-evals`, `olaservo/skilljack-evals`, `nordsym/skillsync`, `ctxlint`, `skill-testing`, `skills-eval-sdk`, `89jobrien/agentlint`.

## Key Round 1 changes

- **Context & controls:** Launch vs on-demand `@import`, 4 MiB cap, `.claude/rules/` 40k cut, `.codex/config.toml` fallbacks, `antigravity_rules.py`, `context_commands.py`, wider `SKILL_ROOT`, `repo_controls.py` (`3` copies), `SKILL.md`, `signals.md`.
- **Validation & CI:** Hardened `skill_frontmatter.py`, `inspect_skill.py`, `bundle_hygiene.py`, atomic `os.replace` (`apply_candidate.py`, `sync_public.py`), `manifests.py`, `check.py`, `install.py`, `local-ci.py`, `comment_scanners.py`, `README.md`, `timing_budget.py`, `score.py`, `authoring.md`.

## Round 2

Deep-inspected queued repos, vetted threat/eval sources, and fixed Round 1 bugs/headroom:

| Source and pinned SHA / ID | Date | License | Key mechanism and disposition |
| --- | --- | --- | --- |
| [YawLabs/ctxlint](https://github.com/YawLabs/ctxlint/tree/59bca943ecf32c44e1fdbf40dd01a71a5ded1f8d) (`59bca943`) | 2026-11-23 | MIT | Ancestor scoping + superset rule. **Adopt** in `signals.md`; **Defer** `stale_docs`/`masked_status`. |
| [emiquelito/agent-delivery-gates](https://github.com/emiquelito/agent-delivery-gates/tree/9927851e7538) (`9927851e`) | 2026-10-13 | Apache-2.0 | Test-diff weakening + base replay (`unmeasured` if unrunnable). **Adopt** in `audit-ai-code/SKILL.md` T5. |
| [Codagent-AI/agent-validator](https://github.com/Codagent-AI/agent-validator/tree/24e6f3e8d5da) (`24e6f3e8`), [stalegreen](https://github.com/pavangupta352/stalegreen/tree/9e4cbca4) (`9e4cbca4`), & [agent-guard-hook](https://github.com/Bentrex95/agent-guard-hook/tree/5a8e1c6f) (`5a8e1c6f`) | 2026-09 / 2026-11 | MIT | Temp-index tree hash, exact identity/scope match. **Adopt** diff identity rules in `loop-engineering/SKILL.md`. |
| [alexei-led/architect](https://github.com/alexei-led/architect/tree/9fdf57fea097) (`9fdf57fe`) & [skills-eval-sdk](https://github.com/GeneralR3d/skills-eval-sdk/tree/87ad5c5e05838) (`87ad5c5e`) | 2026-11-21 / 2026-08-17 | MIT / Apache-2.0 | Non-comparable rejection (`exit 1`) & assertion discrimination. **Adopt** `score.py compare` & `evaluation.md`. |
| [SkillSpector](https://github.com/NVIDIA/SkillSpector/commit/96d91984550262c7cf14a445d181291fa2f35abc) (`96d91984`), [openai/codex](https://github.com/openai/codex/commit/3d86e43b075adeba2193ec5c22ac92f55afd82e6) (`3d86e43b`), & [gitleaks](https://github.com/gitleaks/gitleaks/commit/83d9cd684c87d95d656c1458ef04895a7f1cbd8e) (`83d9cd68`) | 2026-11 / `rust-v0.172.0` / `v8.30.1` | Apache-2.0 / Apache-2.0 / MIT | Tags/`U+2060-2064`/`U+061C`/`U+180E`; `agents_md.rs` (`project_doc_max_bytes=0`) & `openai.yaml`; `--ignore-gitleaks-allow`. **Adopt** in `bundle_hygiene.py`, `context_inventory.py`, `codex_policy.py`, `local-ci.py`. |
| `arXiv:2611.30932v1`, `2605.11418v1`, `learn.chatgpt.com` docs, & Claude monorepo/MCP docs | 2026-11-25 | CC BY 4.0 / Vendor docs | Indirect injection & stdout leaks; `learn.chatgpt.com`; `.claude/AGENTS.md`, `claudeMdExcludes`, `permissions.deny`, `worktree.sparsePaths`, `.instructions.md`, `.mdc`. **Adopt** in `security-audit`, `retro-agent-context`, `agent-readiness`, `repo_controls.py`, ADR 0021. |

Deferred in Round 2: `mjenkinsx9/skill-testing` (`84a1f9a5`, MIT), `89jobrien/agentlint` (`385c0c24`, MIT/Apache-2.0), `dzhng/skills` (`c363ed38`, MIT); long-reference advisory (`26` > 100 lines, `0` unlinked).

- **Fixes (R2):** Split `< 20,000` B (`codex_policy.py`, `bundle_apply.py`, `test_*`); `O_NOFOLLOW`/`0700` rollback; unique JSON keys; `install.py`/`sync_public.py`; linear regexes; shell expansions; `local-ci.py`; `timing_budget.py`; `score.py compare`; 24 skills, `packs.json`, `workflows.md`, ADR 0021.
- **Validation (R2):** **PASS** `verify.sh` (`0`, `75` skills, `182` files, suites `OK`), `inspect_skill.py` `0`, `< 20,000` B, `git diff --check` `0`.

## Rounds 3 to 12

All passed `verify.sh` (`0`, `0` baseline comments), `inspect_skill.py` (`0`), `< 20,000` B, parity, `git diff --check`, and Py3.10 AST (`163`->`169` `.py`) across `75` skills:
- **R3** (`183`; [AgentSkill-scan](https://github.com/Trapa-Eureka/AgentSkill-scan/tree/ca581e1ff0dcac81891c5bdc8add181e0109e435) `ca581e1f`, MIT; SafeDep; `GHSA-5xjx-9qx6-jcrv`): `install_links.py`; `dir_fd` `bundle_apply.py`; `sync_public.py`; `local-ci.py`/`merge-local-ci.py`; `codex_policy.py`; `@[label]`/TOML/non-HEAD; 6 routing fixes.
- **R4** (`185`; Git `a0189536`, `GHSA-w766-5x43-whvw`): `rmdir` & `<rev>^{tree}`; `flock`; `locate()`, unborn `HEAD`, scalars & `_strip_inline_code`; `.claude/agents/**/*.md` + `.agent/rules/` (`repo_controls.py` x3); `polish-animations`; ADR 0021.
- **R5** (`185`; Codex `3d86e43b`, Claude `v2.1.238`): staged-inode journal, `removed_dir` & `O_NONBLOCK`; HTML comments & YAML 1.1; `policy.products`/`oauth`; root-first `AGENTS.md` (`context_inventory.py`, ADR 0021); `trigger`/`.agents/*.json`/`~/.agents/skills`.
- **R6** (`186`, `AST 163`): `check_leaks.py`; `O_NOFOLLOW`; `harnesses.json` lock; HTML comments; metadata colons; flow/`oauth`; `.agents?/*.json`; `trigger`; `coverage.md`/`signals.md`/`structure-and-context.md`.
- **R7** (`186`): O(n) HTML/backticks; colons; pinned `importlib` (`check.py`); symlink root check; link identity; `os.link`; `-m` merges; `Fraction` (`score.py`); `_md_cell`; `agent-readiness` & URLs.
- **R8** (`187`, `AST 164`): `python3 -I` (`verify.sh`), source helper & symlinked `catalog.md`/`workflows.md`; `--diff-merges=separate --text`; `no_clobber` & `executable`; `\<!--`/tag/para; `:(?:[ \t]+|$)`; `commonpath`/ratchet; `--no-show-signature` (`git_evidence.py` x3); blob caps; `exact_float`; `github-script`/docs.
- **R9** (`187`): `no_clobber` `deleted_file`/`on_published`; `INTERRUPT_RE`/`LIST_ITEM_RE`/HTML 1,6,7; dash indent; LF `import_codex_receipt.py`; symlink guards; pinned `dir_fd`; ratchet `..`; resolved `head`; local origin (`retro_state.py` x4); `index_state`; `InvalidOperation`; skill docs.
- **R10** (`188`, `AST 165`): `markdown_comments.py` & GFM tables; `\r\n`/`\r`; `before_replace`; JSON keys; symlinks; `ls-files -v`; `O_NOFOLLOW`; `MAX_TOTAL_LINK_BYTES` 1 MiB; POSIX `follow_links` & `null`; `--separate-git-dir`; `score` N/A.
- **R11** (`189`, `AST 166`): `\\|` & nested containers; `bundle_rollback.py`, `before_replace` & `pre_sha256`; `RecursionError`; `clean_worktree`; HTML/CSS/SVG leaks; `ls-files -v`; `tidy_path`, `./` NUL & `gitignored: null`; `core.bare` (`retro_state.py` x4, `repo_discovery.py` x2); `SOURCE.md` & `friction` docs.
- **R12** (`192`, `AST 169`): `TABLE_INTERRUPT_RE` & multiline backticks; `O_NOFOLLOW` snapshot & `S_IMODE`; removal recheck (`sync_public.py`); `verify.sh`, `local-ci.py`, `manifests.py`; `.lower()` & `docs/` hidden dirs; `split_lf_lines` + `--literal-pathspecs`; `core.worktree`.

## Round 13

Added `2026-11-26` brief, 6 skill updates, and `client-parity`, `local-offload`, `harness-health`; audited (`r13-luna`: `0`, `r13-hydrogen`: `1`, `r13-neon`: `3`, `r13-sonnet`: `7`, `r13-sol`: `8`, `r13-opus`: `9`):
- **Fixes:** Shared `markdown_blocks.py` + CommonMark/HTML fixes (`markdown_comments.py`, `skill_frontmatter.py`, `check.py`, `test_bundle_comments.py`); `audit_paths.py` & empty-file fix (`comment_audit.py`, `scanners.py`, `test_comment_paths.py`); `HomeBoundary`, `toml_lite.py`, `git_hook_health.py` (`harness-health`); `local-offload`; `skills.broken_links` (`context_inventory.py`, `test_context_skills.py`, `signals.md`, `SKILL.md`); `friction.md`; `land-pr`; writer docstrings; `test_sync_public_races.py`.
- **Validation (R13):** PASS `verify.sh` (`0`, `78` skills, `201` files), `AST 178`, `inspect_skill.py` `0`, `170` changed `< 20,000` B, parity `True`, `git diff --check` `0`.

## Round 14

Audited Round 13 (`r14-luna`: `0`; `r14-hydrogen`: `0` blockers; `r14-neon`: `3`; `r14-opus`: `6`; `r14-sonnet`: `7`; `r14-sol`: `8`):
- **Fixes:** `harness-health` (`~//` & `ENOTDIR`/`ELOOP` dir symlinks/`from_link` in `harness_fs.py`, `[include]`/dangling `pre-push`/`#` strip in `git_hook_health.py`, TOML 1.0 fixes in `toml_lite.py`, `disabled: null`/FIFO/`@include` parity in `check_harness_health.py`); `client-parity` (`compatibility` + `fit-surface`); `harden-skill` (containers in `markdown_blocks.py`, line-start `<!--` in `markdown_comments.py`, empty-dir delete/rollback in `apply_candidate.py`/`bundle_apply.py`); `sync_public.py` (`core.fsmonitor=false`); `delete-comment` (`target_rel_under_root`, unterminated block clamp, docs); `retro-agent-context` (`antigravity_rules.py`, mirrors/links, `signals.md`); `retro-agent-friction`/`analyze-agent-history` (exit-2 unreadable tracking in `repo_discovery.py` x2, `friction_counts.py`).
- **Validation (R14):** PASS `verify.sh` (`0`, `78`, `201`), `AST 178`, `inspect_skill.py` `0`, `< 20,000` B, `check_harness_health.py --json` (`ok: true`, `0`).

## Round 15

Audited Round 14 (`r15-luna`, `r15-neon`, `r15-hydrogen`: `0` blockers; `r15-sonnet`: `3`; `r15-sol`: `9`; `r15-opus`: `10`):
- **Fixes:** `harness-health` (`~` relative links, one-line/continued `[include]`/`cfg_rel`/`;` strip, Py3.10 datetime pad & dotted-array/table ownership, `.codex/AGENTS.md` FIFO & fenced `@include`); `harden-skill` (tabs in `_dedent_cols`, lazy containers, thematic-break & `all_matched` setext, unused re-exports, retained empty dir & `delete_dirs`); `sync_public.py` (`--no-pager --no-optional-locks`, `_filter_disable_args`); `delete-comment` (`TMPDIR`-free `audit_paths.py`); `retro-agent-friction`/`analyze-agent-history` (`_walk_pattern` exit-2 tracking).
- **Validation (R15):** PASS `verify.sh` (`0`, `78`, `201`), `AST 178`, `inspect_skill.py` `0`, `< 20,000` B, `check_harness_health.py --json` (`ok: true`, `0`).

## Round 16

Audited R15 (`r16-luna`, `r16-neon`: `0`; `r16-hydrogen`: `1`; `r16-sonnet`: `3`; `r16-sol`: `6`; `r16-opus`: `7`):
- **Fixes:** `harden-skill` (`_expand_leading_tabs`, 3-tuple container emptiness, fence+container state, tab block scalars, `create_dirs` & `BaseException` rollback, `LIST_ITEM_RE` removal); `harness-health` (`..` containment & no `normpath`, mixed quotes, `(cfg_rel, inode)`, fail-closed reads); `sync_public.py` & `local-ci.py` (case-preserving `_filter_disable_args`, checkout isolation, split `test_local_ci_worktree.py`); `verify.sh` & test `-B`/`PYTHONDONTWRITEBYTECODE=1`; ADRs `0002`-`0006`, `0019`, `0021`, `0022`.
- **Validation (R16):** PASS `verify.sh` (`78`, `202`), `AST 179`, `inspect_skill.py` `0`, `< 20,000` B, `check_harness_health.py --json` (`ok: true`).

## Round 17

Audited R16 (`r17-luna`, `r17-neon`, `r17-sonnet`: `0`; `r17-hydrogen`: `1`; `r17-opus`: `4`; `r17-sol`: `7`):
- **Fixes:** `comment_audit.py` unused imports; `markdown_blocks.py` tab-expanded markers; `markdown_comments.py` bounded unclosed `<!--`; `skill_frontmatter.py` tab indicators/blank-tabs; `bundle_hygiene.py` lowercase suffixes; `bundle_rollback.py`/`bundle_manifest.py`/`bundle_apply.py` pre-mutation journal & pending reconciliation; `git_hook_health.py` `\"` escapes & UTF-8 BOM strip; `sync_public.py` `160000` submodule guard (`ADR 0002`); `local-ci.py` `GIT_NO_REPLACE_OBJECTS=1`, checkout filters & `clean_tree` (`=`/`\n` reject).
- **Validation (R17):** PASS `verify.sh` (`78`, `202`), `AST 179`, `inspect_skill.py` `0`, `< 20,000` B, `check_harness_health.py --json` (`ok: true`).

## Round 18

Audited R17 (`r18-hydrogen`: `0`; `r18-luna`: `0` real; `r18-neon`: `2`; `r18-sonnet`: `4`; `r18-opus`: `4` + `1` pre-existing; `r18-sol`: `8`): fixes to `.gitattributes` (`test_local_ci_worktree.py`), `markdown_blocks.py`, `markdown_comments.py`, `inspect_skill.py`, `check.py`, `skill_frontmatter.py` (`ADR 0003`), `git_hook_health.py`, `install.py` (`ADR 0005`), `bundle_apply.py`, `comment_audit.py`/`audit_paths.py`, and `local-ci.py` passed all R18 checks and scratch export.

## Round 19

Audited R18 (`r19-luna`, `r19-hydrogen`: `0` blockers; `r19-opus`: `2`; `r19-neon`: `3`; `r19-sonnet`: `4`; `r19-sol`: `7`): fixes to `git_hook_health.py`, `harness-health/SKILL.md`, `test_git_hook_health.py`, `bundle_apply.py`, `bundle_manifest.py`, `skill_frontmatter.py`, `install.py` (`ADR 0005`), `audit_paths.py`, `comment_audit.py`, `preflight_tf.py`, and tests passed all R19 checks (`AST 180`, `SCOPED 186`, scratch export `567` files).

## Round 20

Audited R19 (`r20-luna`, `r20-neon`, `r20-hydrogen`: `0` blockers; `r20-sonnet`: `4`; `r20-sol`: `8`; `r20-opus`: `10` + `1` nit): `local-ci.py` & `sync_public.py` (`ADR 0002`) scrub inherited `GIT_*` (`test_local_ci_worktree.py`, `test_sync_public_races.py`); `bundle_apply.py` (`test_bundle_signals.py`) & `bundle_manifest.py` harden signals & `NFD`; `skill_frontmatter.py` (`test_skill_frontmatter.py`) & `harness-health` (`os.fsdecode`); `install.py` (`ADR 0005`); `audit_paths.py`/`comment_audit.py`; `preflight_tf.py` (`.tofu`/JSON/empty dirs) + `iac-teardown/SKILL.md` passed all R20 gates (`AST 182`, `SCOPED 188`, scratch export `569` files).

## Round 21

Audited R20 (`r21-luna`: `0` real; `r21-hydrogen`: `0` blockers; `r21-neon`: `1`; `r21-sonnet`: `1` blocking + `1` medium; `r21-opus`: `4` + `3`; `r21-sol`: `8`): `local-ci.py` `trusted_blob` mode check (`test_local_ci_worktree.py`); `bundle_apply.py` `check_pending` (`test_bundle_signals.py`, `test_apply_rollback.py` `umask 077`); `bundle_manifest.py` & `sync_public.py` (`ADR 0002`, `test_sync_public_races.py`) `NFD(casefold(NFD))`; `skill_frontmatter.py` (`test_skill_frontmatter.py`); `install.py` (`ADR 0005`, `test_install_recovery.py`); `preflight_tf.py`; `find_escapes.py` (`ADR 0023`, `test_find_escapes.py`) & `antigravity_records.py` x2 passed all R21 repo gates (`VERIFY 0`, `umask 077`, `trap '' INT`, export `570`).

## Round 22

Audited R21 (`r22-hydrogen`: `0` blockers; `r22-neon`: `0`; `r22-luna`: incomplete; `r22-opus`: `2` + `1` note; `r22-sonnet`: `3`; `r22-sol`: `5`):
- **Fixes:** Split `install.py` (`install_links.py`, `ADR 0005`, `test_install_recovery.py`) to stage same-volume before cross-FS copy & pin `link_agents` to `parent_fd`; `preflight_tf.py` (`test_preflight_tf.py`) reads regular files only (no FIFO hang), decodes Unicode/escaped HCL labels, & propagates `stat()` errors under `chmod 400`; split `frontmatter_blocks.py` (`skill_frontmatter.py`, `test_skill_frontmatter.py`) & fixed `_check_nested_tabs`/`deferred[0]` (`bundle_apply.py`); `probe_export.py`, `contact_sheet.py`, `pair_event_frames.py`, & `check_manifest.py` catch `RuntimeError` (`ADR 0004`); `ADR 0002` `:363`.
