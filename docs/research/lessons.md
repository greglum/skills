# Process lessons ledger

One row per process lesson from research rounds. The history lane reads this file so a lesson
repeated in rounds that are not adjacent still counts. When a lesson reaches two rounds,
promote it into `skill-research` or name the owner line that already carries it.

Seeded on November 20, 2026 from a scan of every report's process-lessons section. Citations
are report file and line at that date. "Owner" is where the rule now lives.

| Lesson | Rounds (examples) | Owner |
| --- | --- | --- |
| Broad batched reads clip output; cap each read, save long responses, reread clipped ranges | 2026-10-24-video-use.md:141, about 25 more | `skill-research/references/lanes.md`, Read cheaply |
| Guessed upstream paths return 404; list the pinned tree first | 2026-10-25-twenty-motion-repositories.md:173, 2026-10-29-openfilm.md:132 | `lanes.md`, Read cheaply |
| A sandbox network refusal is a route restriction, not a dead host | 2026-10-24-cinematic-repositories.md:195, 2026-11-04-hyperframes-refresh.md:157 | `lanes.md`, Blocked hosts |
| Worktree creation hits the Git-metadata sandbox; never take over another session's checkout | 2026-10-26-owned-catalog-machinery.md:40, 2026-11-20 | `skill-research/SKILL.md`, step 1 |
| A loosely named destination ("my skills repo") needs resolving before binding | 2026-11-20 | `SKILL.md`, step 1 (mandatory-failure class: wrong or public repository) |
| Rounds split lanes by topic, not the four standard lanes | 2026-10-23-content-factory.md:6, 2026-10-29-ai-video-four-repos.md:28, 2026-11-20 | `lanes.md`, Lane presets |
| A blob or tree hash is not a commit | 2026-10-25-eight-video-repositories.md:157, 2026-10-25-twenty-motion-repositories.md:174 | `lanes.md`, Pin |
| Registry and index files reach the commit size gate | 2026-10-30-teardown-implementation.md:123, 2026-11-04-skill-gaps-cleanup.md:109, 2026-11-20 | `skill-research/references/sweep-and-report.md`, Upkeep |
| Context7 can return issue threads or plans, not docs | 2026-11-04-skill-gaps-cleanup.md:111 | `skill-research/references/url-assessment.md` |
| Promotion rarely ran because URL rounds skipped step 6 | Ledger seed scan, 2026-11-20 | `url-assessment.md` now applies step 6 |
| Comparing a stale or dirty checkout with main misreads base drift as pending edits | 2026-11-04-validated-implementation.md:119, 2026-10-25-ai-system-design.md:125 | `skill-research/SKILL.md`, step 1 |
| Source-only comparison misses installed owners | 2026-11-04-skill-gaps-cleanup.md:107, 2026-10-30-teardown-implementation.md:111, 2026-10-29-x-source-recovery.md:114 | `skill-research/SKILL.md`, step 4 |
| X embed shortlinks can point at the quoted post; reconcile embed and link ledgers | 2026-11-06-seven-web-development-tools.md:101, 2026-11-14-eigen-motion-library.md:82 | `skill-research/references/x-recovery.md`, Follow links |
| Local advisory critiques are mostly wrong; treat as leads | 2026-10-25-ticket-tear-graphics.md:142, 2026-10-27-tobi-video-editor.md:142 | `SKILL.md`, step 3 (lane claims are leads) and the authoring guide's worker rules |
| Research lanes overstate version tags and dates; recheck what you encode | 2026-11-20 (lane missed a Preview label and a new function) | `SKILL.md`, step 3 |
| An orchestrator written before its children named steps that did not exist | 2026-11-20 hardening round | Open; reconcile names before landing |
| Without an API key, eval arms cannot isolate user-level instructions | 2026-11-20 hardening round | `harden-skill` evaluation reference already says to record it |
| Read `check.py` pack-companion and `check_comments.py` zero-new-comment rules before authoring new skills | Earlier round, report removed | One round; kept in report and ledger |
| Inspect repo `LICENSE` and `agent/` docs together for dual licenses and hosted-fix data transfers | 2026-11-25-neropursue-ui-libraries.md | One round; kept in report and ledger |
| Hosted `.well-known/skills/index.json` bundles can be newer than the maintainer's GitHub repo HEAD; inspect both | Earlier round, report removed | Open (one round; stays in report and ledger) |
| Verify root and per-skill licenses before drafting refinements (CC-BY-SA-4.0 requires ideas-only restatement) and test upstream installer fixes against local symlink paths | Earlier round, report removed | Open (one round; stays in report and ledger) |
| Bare `scripts/` command-path checks must scope to bundles that ship `scripts/` to avoid repo-helper false positives; inspect `comment-ratchet.json` before adding scripts | Earlier round, report removed | `skills/harden-skill/scripts/bundle_hygiene.py`, `scripts/check_comments.py` |
| Sandbox `TMPDIR` roots under hidden directories once caused `text_files()` hidden-path skips; Round 1 fixed `text_files()` to inspect paths relative to repo root (`path.relative_to(root).parts`) | Earlier round, report removed | `scripts/check.py` (`text_files`) |
| Markdown link extractors must ignore inline backtick spans as well as fenced blocks so examples like `` `@[label](path)` `` do not fail link checks | Earlier round, report removed | `skills/harden-skill/scripts/inspect_skill.py` (`_iter_markdown_links`) |
| Keep shared validation logic in imported helper modules (`manifests.py`, `codex_policy.py`, `bundle_apply.py`, `antigravity_rules.py`, `context_commands.py`, `skill_frontmatter.py`) and split large test files before reaching the 20,000-byte pre-commit ceiling | Earlier round, report removed | `scripts/check.py`, `harden-skill`, `retro-agent-context` |
| Share one CommonMark fence transition helper across Markdown scanners and mirror shell lexer test vectors across `comment_scanners.py` and `delete-comment/scripts/scanners.py` to avoid parser drift | Earlier round, report removed | `scripts/comment_scanners.py`, `skills/delete-comment/scripts/scanners.py` |
| Validate secrets/lint scanners against candidate-controlled config/ignore overrides (`--ignore-gitleaks-allow`, isolated policy/ignore files) and handle zero budget settings (`project_doc_max_bytes = 0` disabled) explicitly | Earlier round, report removed | `scripts/local-ci.py`, `skills/retro-agent-context/scripts/context_inventory.py` |
| On macOS Python 3.12, check `os.stat` in `os.supports_dir_fd` + `os.supports_follow_symlinks` rather than `os.lstat` in `os.supports_dir_fd`, fail closed when descriptor ops are missing, and keep directory descriptors open through staging/replacement/deletion/rollback | Earlier round, report removed | `scripts/install_links.py`, `skills/harden-skill/scripts/bundle_apply.py`, `docs/maintainers/sync_public.py` |
| Verify exact live-doc include rules (`@[label](path)` inlines toward Antigravity's 24 KB limit while bare `@filename` does not) before encoding cap checks | Earlier round, report removed | `skills/retro-agent-context/scripts/antigravity_rules.py` |
| Archive `<rev>^{tree}` in public snapshot exporters to preserve `export-ignore` without `export-subst` commit-metadata interpolation, and verify frontmatter diffs never drop `Not for` exclusions | Earlier round, report removed | `docs/maintainers/sync_public.py`, `skills/*/SKILL.md` |
| When a tracked watchlist repo empties its `skills/` directory, inspect its `README.md` for a sibling skills repository before assuming deprecation | Earlier round, report removed | One round; stays in report and ledger |
| Audit Chrome binary discovery order in upstream CDP scripts before adopting or running them on macOS (`/Applications/Google Chrome.app` before Playwright Chromium hits Chromium issue 577651758) | `motion-film/references/sources.md` (Nov 27) | `motion-film/scripts/render_loop.mjs`; global rule Shared Mac |
| Check per-path commit history rather than repo `pushed_at` when scoring skill freshness | Earlier round, report removed | One round; stays in report and ledger |
| Pair DOM accessibility scans (`axe-core`) with pixel-level PNG contrast + RGBA border/spine checks (`check_pixel_contrast.py`) and 1x1 `<canvas>` CSS Color 4 extraction for text layered over imagery | Earlier round, report removed | `skills/web-app-design/scripts/check_pixel_contrast.py`, `references/rendered-checks.md` |
| Never write single-pack companions into multi-pack skills (`packs.json` requires every companion in every containing pack), never reference `<other-skill>/scripts/...` in Markdown (`bundle_hygiene.py`), and extend `scripts/test_browser_checks.py` whenever a new skill ships Playwright checks | [2026-12-09-motion-design-3d-suite.md](2026-12-09-motion-design-3d-suite.md) | `scripts/manifests.py`, `skills/harden-skill/scripts/bundle_hygiene.py`, `scripts/test_browser_checks.py` |
| FFmpeg 9 drops legacy `-vsync cfr` and may build without `libwebp_anim`; use `-fps_mode cfr`, explicit BT.709 `setparams`, exact `frames / fps` `apad=whole_dur`, and an `img2webp` animated WebP fallback checked by RIFF `ANIM`/`ANMF` chunk parsing | Earlier round, report removed | `skills/code-film/scripts/render_code_film.mjs` |
| On macOS/APFS, hold a single shared per-UID `0o700` lock root outside `$TMPDIR`/`$HOME`, acquire parent-before-child directory locks continuously across publish and rollback, replace files exclusively with `linkSync`, and unlink staged sources only after verifying both links survive | Earlier round, report removed | `skills/code-film/scripts/publish_lock.mjs`, `skills/code-film/scripts/publish_io.mjs` |
| Replace single-pass `loudnorm` with two-pass measured EBU R128 mastering (`>= 400 ms` timeline floor, applied music-gain telemetry, bounded decoded-sample budget with timeout) and reject case-insensitive filename collisions before synthesizing Foley kits | Earlier round, report removed | `skills/motion-film/scripts/mix_timeline_audio.py`, `skills/sound-design/scripts/synth_foley.py` |
