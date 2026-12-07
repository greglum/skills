# Skills

Portable [Agent Skills](https://agentskills.io/), deterministic verification CLIs, test suites, curated packs, and multi-harness tooling maintained by Greg Lum. Covers software engineering, code review, debugging, web design, UI motion, data and telemetry analysis, film production, and agent-harness maintenance.

This repository is more than prompt files: each skill pairs focused instructions (`SKILL.md`) with on-demand references and zero-dependency Python or Node verification scripts, backed by planted-defect tests, a catalog validator, a Claude Code plugin marketplace, a multi-harness symlink installer, and Architecture Decision Records.

Visit [GregLum.com](https://greglum.com/) for longer explanations and project notes.

## Quick install

Pick the method that fits your AI coding agent. Start with a few skills or one pack rather than installing all 114 globally.

### 1. Universal CLI (`skills.sh` / `npx skills`)

Works across Claude Code, OpenAI Codex, Cursor, Google Antigravity, GitHub Copilot, OpenCode, and other Agent Skills harnesses:

```bash
# Install specific skills
npx skills add greglum/skills --skill fit-surface --skill guided-review

# Browse and select interactively
npx skills add greglum/skills
```

### 2. Claude Code Plugin Marketplace (`/plugin`)

Install any curated pack directly inside Claude Code using `.claude-plugin/marketplace.json`:

```text
/plugin marketplace add greglum/skills
/plugin install engineering@greglum-skills
```

Available plugin packs: `engineering`, `git-and-pr`, `agent-meta`, `design-and-motion`, `film-and-content`, `data`, and `housekeeping`. Codex-only skills are automatically omitted from Claude Code plugins.

### 3. Local clone and multi-harness pack installer (`scripts/install.py`)

Best if you want live symlink updates across Claude Code, Codex, and Antigravity, pack installs, companion-skill warnings, and local verification. Requires Python 3.10+ on macOS or Linux (Node.js 18+ for JS-backed tools and full tests):

```bash
git clone https://github.com/greglum/skills.git
cd skills
python3 scripts/check.py
python3 scripts/install.py --list-packs
python3 scripts/install.py --dry-run --only fit-surface,guided-review
python3 scripts/install.py --only fit-surface,guided-review
```

Add `--harness claude`, `--harness codex`, `--harness antigravity`, or `--harness all` (default: `both`, meaning Codex and Claude Code). Use `--pack` for curated groups and combine with `--only` as needed:

```bash
python3 scripts/install.py --dry-run --pack engineering,data
python3 scripts/install.py --pack engineering,data --only fit-surface
```

## Supported AI coding agents

| Agent / harness | Install method | Local skill path | Explicit invocation | Notes |
| --- | --- | --- | --- | --- |
| **Claude Code** | `/plugin marketplace add greglum/skills`, `npx skills add`, or `--harness claude` | `~/.claude/skills/` (or plugin cache) | `/skill-name` (local/npx) or `/<pack>:<skill-name>` (plugin) | Automatic skills load from `description`; explicit-only skills set `disable-model-invocation: true` |
| **OpenAI Codex** | `npx skills add` or `--harness codex` | `~/.agents/skills/` | `$skill-name` | Respects `agents/openai.yaml` (`allow_implicit_invocation: false`) and includes Codex-only skills |
| **Google Antigravity** | `npx skills add` or `--harness antigravity` | `~/.gemini/config/skills/` | `/skill-name` or name the skill in prompt | Supports `/skill-name` in App and CLI; install curated subsets with `--only` or `--pack` |
| **Cursor, GitHub Copilot, OpenCode, and other Agent Skills harnesses** | `npx skills add greglum/skills` | Harness default (or project `.agents/skills/`) | Harness default or name the skill | Standard `agentskills.io` `skills/<name>/SKILL.md` layout |

## Repository architecture

| Path | Role |
| --- | --- |
| `skills/<name>/` | 114 self-contained Agent Skills (`SKILL.md`, `references/`, `scripts/`, `assets/`, `agents/openai.yaml`) |
| `.claude-plugin/marketplace.json` | Claude Code plugin marketplace manifest synchronized with `packs.json` and `harnesses.json` |
| `packs.json`, `harnesses.json` | Curated install packs, companion-skill dependencies, and Codex-only exclusions |
| `scripts/` | Catalog validator (`check.py`, `check_catalog_rules.py`), comment ratchet (`check_comments.py`), symlink installer (`install.py`), and full test runner (`verify.sh`) |
| `docs/catalog.md`, `docs/workflows.md` | Complete alphabetical skill catalog, invocation modes, and outcome-based workflow map |
| `docs/adr/` | Architecture Decision Records capturing security, privacy, compatibility, and verification invariants |
| `docs/research/` | Upstream ecosystem watchlists, source indexes, and evaluation records |
| `.github/workflows/check.yml` | Hosted CI running `sh scripts/verify.sh` on every push and pull request |

## Curated packs

| Pack | Focus |
| --- | --- |
| `engineering` | Architecture, code review, debugging, testing, security, cloud ops, and Swift/Rust workflows |
| `git-and-pr` | PR lifecycle, stacked PR ordering, CI failure triage, merge conflicts, worktrees, and cleanup |
| `agent-meta` | Agent readiness, context pruning, harness health, session retros, orchestration, and skill hardening |
| `design-and-motion` | Web app design, design systems, UI motion, viewport fit checks, prototyping, Blender 3D, and SVG art |
| `film-and-content` | Timeline film production, clip repurposing, color grading, thumbnails, text overlays, and campaigns |
| `data` | Data onboarding, domain primers, metric and migration reconciliation, Postgres, telemetry, and validation |
| `housekeeping` | Architectural convergence, comment/code simplification, test tuning, state-machine audits, and guardrails |

## Start with a task

| If you want to | Start with | What you get |
| --- | --- | --- |
| Build and calibrate AI agent evals | [agent-evals](skills/agent-evals/SKILL.md) | Binary rubrics, hermetic/time-gated isolation audits, calibrated cross-model judges, pass@k/pass^k, and capability x regression feature maps |
| Compare noisy measurements | [compare-experiments](skills/compare-experiments/SKILL.md) | Paired effects, failed/missing observations and confirmation evidence |
| Order a set of pull requests | [plan-pr-stack](skills/plan-pr-stack/SKILL.md) | Candidate dependency waves and unresolved ordering decisions |
| Audit cloud alerts, spend, and safe IaC teardowns | [cloud-ops-audit](skills/cloud-ops-audit/SKILL.md), [iac-teardown](skills/iac-teardown/SKILL.md) (by name) | Reconciled spend and alarm root causes, plus static IaC trap preflight |
| Prune bloated agent instructions and prove what helps | [prune-agent-context](skills/prune-agent-context/SKILL.md) (by name) | Code-enforced rules and a blinded A/B/C ablation scorecard |
| Review selected agent-history exports | [analyze-agent-history](skills/analyze-agent-history/SKILL.md) | Text-free correction candidates and coverage limits |
| Check a web page across widths and states | [fit-surface](skills/fit-surface/SKILL.md) | A measured layout and accessibility check |
| Fuzz UI action sequences for state bugs | [ui-property-fuzz](skills/ui-property-fuzz/SKILL.md) | Property specs and a 1-minimal failing action trace (`shrink_trace.py`) |
| Measure and speed up macOS app cold launch | [half-bounce-launch](skills/half-bounce-launch/SKILL.md) | LaunchServices/external timings, Mach-O/dyld hygiene checks, and startup PGO steps |
| Understand a large change before reviewing it | [guided-review](skills/guided-review/SKILL.md) | A reading guide tied to the actual diff |
| Investigate a disputed dashboard number | [reconcile-metric](skills/reconcile-metric/SKILL.md) | An independent calculation with the difference explained |
| Plan, rehearse, or audit a data migration | [reconcile-migration](skills/reconcile-migration/SKILL.md) | Reconciled table, column, key-hash, and drop-rule proof |
| Find and check an implicit state machine | [state-machine-audit](skills/state-machine-audit/SKILL.md) | Source-backed transitions, a bounded check, and a statechart |
| Explain a system and explore its relationships | [diagram-design](skills/diagram-design/SKILL.md) | A diagram or standalone graph viewer |
| Explore a system's parts and behavior | [system-anatomy](skills/system-anatomy/SKILL.md) | A source-grounded interactive anatomy or cutaway |
| Check a rendered film | [motion-film](skills/motion-film/SKILL.md), [produce-film](skills/produce-film/SKILL.md) (by name) | Source, freeze/seam, playback, and export checks, or full orchestration |
| Build 3D Blender assets or hand-drawn SVG art | [blender-scene](skills/blender-scene/SKILL.md), [svg-illustration](skills/svg-illustration/SKILL.md) | Linted portable bpy scripts and GLB exports, or animated SVG art |
| Direct concepts, grade video, or overlay text | [creative-direction](skills/creative-direction/SKILL.md), [video-color-grade](skills/video-color-grade/SKILL.md), [text-overlay](skills/text-overlay/SKILL.md) | Wildcard specs, LUTs, PNG overlays |
| Export selected short clips | [repurpose-long-video](skills/repurpose-long-video/SKILL.md) | Local MP4s, caption sidecars and an edit list from supplied timings and crops |
| Reconcile an extracted corpus | [extract-documents](skills/extract-documents/SKILL.md) | Requested-input coverage, file identities and explicit conversion failures |
| Get up to speed on unfamiliar data and a new domain | [onboard-data](skills/onboard-data/SKILL.md) (by name), [learn-domain](skills/learn-domain/SKILL.md), [map-data-source](skills/map-data-source/SKILL.md) | A cited primer and glossary, an evidence-backed data dictionary and ranked questions |
| Check sensor data, find faults or validate time-ordered models | [telemetry-contract](skills/telemetry-contract/SKILL.md), [telemetry-anomalies](skills/telemetry-anomalies/SKILL.md), [temporal-validation](skills/temporal-validation/SKILL.md) | Contract findings, budgeted event-level faults and leakage audits |
| Turn a conversation into buildable work | [to-spec](skills/to-spec/SKILL.md) | A spec with scope, decisions and acceptance conditions |
| Settle agent decisions without pausing to ask | [jedi-council](skills/jedi-council/SKILL.md) | Blinded multi-model Condorcet/Borda consensus, receipt, and direct execution on reversible choices |

Browse the [full catalog](docs/catalog.md) or [workflow map](docs/workflows.md). For copyable first tasks, see [usage examples](docs/examples/getting-started.md).

## Use a skill

In Claude Code (local symlink or `npx skills` install; for a `/plugin` install, prefix with the pack name, such as `/engineering:fit-surface`):

```text
/fit-surface Audit the existing settings page at narrow and wide widths.
Report findings before changing source. Follow this project's AGENTS.md.
```

In Codex:

```text
$guided-review Explain the changes on this branch against main.
Give me a reading order and describe the important behavior changes.
```

In Antigravity, invoke explicitly with `/fit-surface` (App or CLI), name the skill in your prompt, or rely on automatic selection from its `description`.

A skill supplies a method. The agent runs it through your existing tools and permissions. Your task and repository instructions govern the work. Installing a skill does not authorize publishing, spending, deleting data, or sending source to another service.

## Symlink installer details and updates

Read selected skills and inspect `--dry-run` before installing. Some skills declare companions in `packs.json` (for example, `polish-animations` expects `find-animation-opportunities`, `animate`, `review-animations`, and `ui-motion`). Missing companions are reported with the `--only` command that adds them; the installer never adds unrequested skills automatically.

The installer links into your clone (keep it in one place). In `~/.agents/skills`, an identical directory is archived before linking; differing copies, real files in `~/.claude/skills` or `~/.gemini/config/skills`, and links to another clone are reported as conflicts and left untouched. The installer never edits provider settings, permissions, credentials, or Git hooks.

To update symlinked installs:

```bash
git pull
python3 scripts/install.py --dry-run --only fit-surface,guided-review
```

To remove links whose skills left the catalog (preview with `--dry-run` first):

```bash
python3 scripts/install.py --dry-run --prune-only
python3 scripts/install.py --prune-only
```

## Troubleshooting

| What you see | What to do |
| --- | --- |
| `Python 3.10 or later is required` | Put Python 3.10+ first on `PATH` (for example `python3.12 scripts/check.py`). |
| `Node.js 18+ is required` | Install Node.js 18+ for full `scripts/verify.sh` and JS-backed skills. |
| `unknown packs: ...` | Run `python3 scripts/install.py --list-packs` for valid pack names. |
| `unknown skills: ...` | Check spelling against [docs/catalog.md](docs/catalog.md); if stale, prune with `--prune-only`. |
| `conflict: ... differs from the catalog` | Move or copy out your custom directory before rerunning, or omit that name from `--only`. |
| `conflict: ... links to ...` | The skill links to another clone; see [docs/migrations.md](docs/migrations.md). |
| A skill is missing from the agent's list | Start a new session. Codex-only skills do not link to Claude Code or Antigravity. |
| A browser cannot start | Record the error and report rendered checks as unverified; see [docs/verification.md](docs/verification.md#tested-in-real-harnesses). |

## What is checked

`sh scripts/verify.sh` runs the catalog validator (`scripts/check.py`), comment-ban check (`scripts/check_comments.py`), marketplace and manifest checks (`.claude-plugin/marketplace.json`, `packs.json`, `harnesses.json`), and every bundled Python and Node test suite. See [docs/verification.md](docs/verification.md) and [docs/overview.md](docs/overview.md) for coverage and architecture details.

## Sources and credits

See [docs/sources-and-credits.md](docs/sources-and-credits.md) for skill provenance links and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for third-party attributions. To fold lessons from real runs back into portable skills, see [learn-taste](skills/learn-taste/SKILL.md) and [docs/workflow-composition.md](docs/workflow-composition.md#self-improving-skill-loop). Report issues through [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE), with third-party copyright and license notices listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Linked websites, model weights, media, and services have their own terms.
