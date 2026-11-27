# Signals, lenses and limits

## Reading the inventory

- `codex_chains`: one entry per directory that holds an instruction file. Codex reads one file per
  directory from the repository root down to the working directory: `AGENTS.override.md`, then
  `AGENTS.md`, then each configured fallback name, and skips empty files. `bytes` joins the files
  with blank lines, so it can differ from Codex by a few bytes per file; call it measured within
  that margin. The user's global `AGENTS.md` and its effect on the limit are not measured. `near`
  means at least 90 percent of the limit: the next useful line may be cut.
- `claude_chains`: `CLAUDE.md`, `.claude/CLAUDE.md` and `CLAUDE.local.md` from the root to that
  directory with `@imports` expanded, or root `AGENTS.md`/`.claude/AGENTS.md` when the repository
  root has no `CLAUDE.md` variant (nested directories without a `CLAUDE.md` variant fall back to
  `AGENTS.md`, setting `reads` to `mixed` when both appear). `missing_imports` lists imports that resolve to nothing. A scoped package
  name written in prose, such as `@scope/pkg`, parses as an import; that is a real but harmless
  miss unless it sits in a code span. Each file has `launch_loaded`: roots at the repository
  root (`CLAUDE.md`, `.claude/CLAUDE.md`, `CLAUDE.local.md`, or `AGENTS.md`/`.claude/AGENTS.md` when
  root has no `CLAUDE.md`) and everything they import load whole at
  launch, while nested roots and what only they import load on demand. `on_demand_over_char_cut`
  marks an on-demand file past the per-file cut and is never set for a launch file.
  `over_max_bytes` marks a file past the 4 MiB hard cap. The run assumes a session started at the
  repository root with a 200K window (see `limits`); a session started in a subdirectory loads that
  directory's chain at launch. `over_line_target` is advisory.
- `claude_rules`: unscoped rules at the root `.claude/rules/` load at launch and add to every chain.
  Each rule reports `chars` and `over_max_bytes`. `over_char_cut` marks a rule with `paths`
  frontmatter, or one in a nested `.claude/rules/`, past the 40,000-character cut; those paths are
  listed in `path_scoped_over_char_cut`, and any rule past 4 MiB in `over_max_bytes`.
- `antigravity_rules`: `AGENTS.md`, `GEMINI.md`, their `.agents/` copies, `.agents/rules/*.md` and
  legacy `.agent/rules/*.md`, measured in bytes after inline `@[label](path)` includes expand (bare
  `@filename` references do not inline). Rule files also report `trigger` and
  `discarded_missing_trigger` (files without `always_on`, `glob`, `model_decision`, or `manual` are
  discarded by Antigravity), and top-level `has_rules_json` flags `.agents/rules.json` or
  `.agent/rules.json` whose extra rules are not measured. A relative include resolves only from the including file's
  directory, so a workspace-relative path that misses there counts in `missing_includes`. An included
  file's YAML frontmatter is stripped. A file over 24,000 bytes is truncated,
  so `over_byte_cap` is a hard finding. `external_includes` counts empty, URI, `/` and `~` targets,
  which are not read; they and depth or budget skips set `incomplete_coverage`. The 20,000-token
  budget for global and always-on rules is not measured; say so.
- `skills`: unique `SKILL.md` bodies by word count, plus `broken_links` for dangling or broken symlinks in or at repository skill roots at the analyzed ref (`Dead pointer`; user-home skill folders outside the repository belong to `harness-health`). `mirrors` are valid symlinks or body-identical copies in a second skill root; count them once. Compare the spread with any repository budget and its exemption list. When inspecting local user config outside the analyzed ref, also check enabled `[mcp_servers]` counts separately (`harness-health`). A budget that exempts many skills, or an exemption list that grows over the window, is a finding.
- `missing_paths`: `link` targets are high confidence. `code_span` targets are candidates: a skill
  that generates files names paths that do not exist yet, and `gitignored: true` marks build
  output or local files. Ignore rules come from the current checkout, so `gitignored` is `null`
  whenever a path cannot be checked against it: the analyzed ref resolves to a different commit than
  `HEAD` or there is no checked-out commit; the path leaves the tree or cannot be followed, for
  example through an escaping or skipped symlink; or an existing parent directory of the path is a
  symlink in the current checkout, which `git check-ignore` rejects. `null` never means "not
  ignored". A branch name or SHA that resolves to the checked-out `HEAD` is evaluated against
  `HEAD`. Confirm each at the head before reporting it.
- `missing_commands`: `make <target>` and `npm|pnpm|yarn run <script>` found in code spans and
  fenced blocks of instruction files, checked against the nearest Makefile and package.json at the
  ref. Read-only and static: nothing is executed. Items are candidates. Expect false positives from
  prose in a code span, from monorepos whose scripts live in a package the file does not name, and
  from commands for another repository. A Makefile with `include`, or a package.json that does not
  parse, skips the check; `-C`, `--filter`, `--prefix` and similar forms are skipped.
- `code_index`: whether an index folder exists in this checkout, the nearest ancestor index a
  tool would use when this checkout has none, other worktrees with one, and each owning
  checkout's distance from the analyzed ref. An index owned by a checkout many commits behind,
  or one that only an ancestor or another worktree has, answers from other source. Index
  freshness inside a checkout is not measured; say so.

## Lenses

Group evidence by the invariant it breaks:

- **Near a limit:** a chain at or over a hard limit, or one that grew across the window. One
  measurement at the head is enough for `confirmed`. Report its bytes and the next file that
  would be cut.
- **Silent wrong source:** a code index, generated projection or mirrored skill that answers from
  another checkout or an older copy.
- **Repeated drift:** two or more corrections in the window of the same doc area or the same claim
  class, such as stale commands, wrong config locations or moved paths, even when the files
  differ. Read the diffs, not only `--stat`, to name the class. Hand the next correction to
  docs-sync, and ask whether a check could catch the class.
- **Owned elsewhere:** instruction lines removed because a gate, type or manifest already enforced
  them. Each removal is evidence that more such lines remain; list the remaining candidates.
- **Unenforced rule:** a prose rule that commits keep breaking or reviews keep restating.
- **Budget erosion:** exemptions added to a size or context budget instead of trims.
- **Dead pointer:** a link, import or named path that no longer exists.
- **Leaked procedure:** a multi-step workflow, command sequence or checklist inside an always-loaded
  instruction file, where a skill, script or gate would load it only when needed. Count the lines
  and the launch cost. Lens framing follows [dos Santos et al., v5](https://arxiv.org/abs/2606.15828v5);
  cap at `candidate`.
- **Contradiction in one chain:** two lines in the same loaded chain that give an agent opposite
  instructions, such as different test commands or conflicting style rules. Quote both file paths and
  line numbers. Cap at `candidate` until a reviewer or a failed run shows the agent following the
  wrong one (arXiv:2606.15828v5). Two files conflict only when the governed directory of one is
  an ancestor of the other's; sibling directories never load together. A file that lists several
  options is a superset of one that picks one of them, not a contradiction.
- **Hidden characters:** the inventory's `hidden_unicode` count per instruction file, skill, rule
  and locally expanded Antigravity include covers Unicode tag characters, variation selectors, zero-width and bidirectional controls, and
  a BOM after line 1. Any nonzero count is a `candidate`: report the path and count, never the
  characters, and route it to security-audit for the injection review.

Discard preference edits and wording polish with no behavioral reason.

## Ledger additions

Context findings use the [ledger](ledger.md) schema plus a `measure` object when a size drives the
finding: `{"value": 0, "limit": 0, "unit": "bytes", "ref": "commit", "source": "measured"}`. A
later run compares the same chain or file against it. Store paths and counts, never file text.

## Harness limits

Observed 2026-11-25. Recheck when a harness changes its loading rules.

- [Codex, AGENTS.md guide](https://learn.chatgpt.com/docs/agent-configuration/agents-md): concatenates
  root to working directory, one file per directory, and stops adding files once the combined
  size reaches `project_doc_max_bytes`, 32 KiB by default and configurable. The
  [advanced configuration page](https://learn.chatgpt.com/docs/config-file/config-advanced) describes the
  same key as a per-file amount; the inventory uses the combined reading, so say so when a chain is
  near. That page also says a repository's `.codex/config.toml` applies only to a trusted project,
  so a limit read from it is unconfirmed until the user confirms trust. Untrusted projects load no Codex project instructions at all.
- [Claude Code, memory](https://code.claude.com/docs/en/memory): launch files load whole up to
  4 MiB; imports expand at most four hops and skip code spans and fences; on-demand nested files
  and path-scoped rules are cut at 40,000 characters with a 200K context window and higher limits
  with 1M; under 200 lines per `CLAUDE.md` is a target, not a limit.
  With a 1M window the cut rises to 200,000 characters on Opus and Sonnet 4.6 and 150,000 on later
  models; the inventory reports the 200K-window figure of 40,000.
- [Claude Code, context window](https://code.claude.com/docs/en/context-window): compaction
  summarizes away nested `CLAUDE.md` files and `paths:` rules until a matching file is read, written, or edited.
  Invoked skill bodies are kept up to 5,000 tokens each and 25,000 in total; the oldest drop first,
  and a truncated body keeps its start. The inventory does not measure compaction.
- [Antigravity, rules](https://antigravity.google/docs/rules): a workspace rule file is truncated
  at 24,000 bytes after `@[label](path)` includes expand, and global and always-on rules share a 20,000-token
  budget that the inventory does not measure. Rule files in `.agents/rules/*.md` without a valid trigger (`always_on`, `glob`, `model_decision`, `manual`) are discarded, and extra rules loaded through `.agents/rules.json` are not measured.

A repository may set a lower budget of its own to leave room for global files. Report both, and
say which one the finding breaks.
