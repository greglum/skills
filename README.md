# Skills

Portable [Agent Skills](https://agentskills.io/) for software engineering, code review, debugging, web design, UI motion, data and telemetry, film, and agent-harness work. Maintained by Greg Lum.

Each skill is a `SKILL.md` plus on-demand references and zero-dependency checks. This repository stays lean: it holds the portable skills, scripts, and tests. Longer walkthroughs, mechanics, examples, and deeper reasoning live on the companion site.

Coding agents now include many general-purpose skills of their own. This catalog is shifting toward the specific workflows I still use. If your agent already does a job well, use its built-in version. Many ideas here came from other people's work, credited in [Inspiration](docs/sources-and-credits.md#inspiration).

## Repo and website

| Where | What you get |
| --- | --- |
| This repo | All 127 skills under `skills/`, installer and checks under `scripts/`, full index in [docs/catalog.md](docs/catalog.md), and guides in the [docs hub](docs/README.md). |
| [greglum.com/learn/skills](https://greglum.com/learn/skills) | Companion skill site: walkthroughs, mechanics, install guides, and a synced web snapshot (check [docs/catalog.md](docs/catalog.md) for the newest skills between site syncs). |
| [Public repo to better skill](https://greglum.com/learn/public-repo-to-better-skill) | How outside research becomes better skills. |
| [greglum.com/learn](https://greglum.com/learn) | Broader AI engineering guides and reasoning. |

## Quick install

Start with one skill for a specific task. The catalog has 127 skills. Full symlink troubleshooting is in the [docs hub](docs/README.md#install-details).

```bash
npx skills add greglum/skills --skill <name>
```

Leave off `--skill` to browse and pick. Works in Claude Code, Codex, Cursor, Antigravity, Copilot, OpenCode, and other Agent Skills hosts.

For a whole pack in Claude Code, check its [members](packs.json) first.

```text
/plugin marketplace add greglum/skills
/plugin install engineering@greglum-skills
```

Plugin packs: `engineering`, `git-and-pr`, `agent-meta`, `design-and-motion`, `film-and-content`, `data`, and `housekeeping`. Codex-only skills are omitted from Claude Code plugins.

From a local clone (Python 3.10+ on macOS or Linux; Node.js 18.13+ for full verification):

```bash
git clone https://github.com/greglum/skills.git
cd skills
python3 scripts/install.py --list-packs
python3 scripts/install.py --dry-run --only fit-surface,guided-review
python3 scripts/install.py --only fit-surface,guided-review
```

`--harness claude`, `--harness codex`, `--harness antigravity`, or `--harness all`. The default, `both`, links Codex and Claude Code. Use `--pack` for a group. Omitting both selection flags installs the full catalog for the selected harnesses.

| Agent | Install | Skill path | Invoke |
| --- | --- | --- | --- |
| Claude Code | `/plugin`, `npx skills`, or `--harness claude` | `~/.claude/skills/` | `/skill-name`, or `/<pack>:<skill-name>` for a plugin |
| OpenAI Codex | `npx skills` or `--harness codex` | `~/.agents/skills/` | `$skill-name` |
| Google Antigravity | `npx skills` or `--harness antigravity` | `~/.gemini/config/skills/` | `/skill-name`, or name the skill |
| Cursor, Copilot, OpenCode, other hosts | `npx skills add greglum/skills` | Host default, or project `.agents/skills/` | Host default, or name the skill |

Automatic skills can be selected from their `description`. Skills you must name use `/skill-name` in Claude Code, `$skill-name` in Codex, or `/skill-name` in Antigravity. A Claude Code plugin uses `/<pack>:<skill-name>`. Codex-only skills are listed in `harnesses.json` and are not linked for the other hosts. Mode for each skill: [invocation modes](docs/invocation-modes.md).

## Repository

| Path | Role |
| --- | --- |
| `skills/<name>/` | One skill: `SKILL.md`, references, and any zero-dependency check scripts |
| `packs.json` | The seven install packs and companion-skill warnings |
| `scripts/` | Symlink installer (`install.py`), catalog check (`check.py`), and `verify.sh` |
| `docs/` | Catalog, workflows, examples, ADRs, and research. Index: [docs hub](docs/README.md) |
| `.claude-plugin/` | Claude Code marketplace manifest, kept in step with `packs.json` |

## Packs

Seven packs. Every skill is in the [catalog](docs/catalog.md). Start from an outcome in the [workflow map](docs/workflows.md). Preview a pack with `python3 scripts/install.py --dry-run --pack <name>` before linking it.

| Pack | Focus |
| --- | --- |
| `engineering` | Architecture, code review, debugging, testing, security, cloud ops, and Swift/Rust workflows |
| `git-and-pr` | PR lifecycle, stacked PR ordering, CI failure triage, merge conflicts, worktrees, and cleanup |
| `agent-meta` | Agent readiness, context pruning, harness health, session retros, orchestration, and skill hardening |
| `design-and-motion` | Web app design, design systems, UI motion, viewport fit checks, prototyping, Blender 3D, and SVG art |
| `film-and-content` | Timeline film production, clip repurposing, color grading, thumbnails, text overlays, and campaigns |
| `data` | Data onboarding, domain primers, metric and migration reconciliation, Postgres, telemetry, and validation |
| `housekeeping` | Architectural convergence, comment and code simplification, test tuning, state-machine audits, and guardrails |

## Read next

- [Docs hub](docs/README.md): catalog, workflows, invocation, verification, examples, ADRs, and research
- [Getting started](docs/examples/getting-started.md): one bounded task after you install
- [Invocation modes](docs/invocation-modes.md): automatic skills versus skills you must name
- [Verification](docs/verification.md): what `sh scripts/verify.sh` covers
- [PR lifecycle](docs/pr-lifecycle.md) and [migrations](docs/migrations.md): pull requests, renamed skills, and moving a clone
- [Sources and credits](docs/sources-and-credits.md) and [third-party notices](THIRD_PARTY_NOTICES.md)
- [Contributing](CONTRIBUTING.md)

A skill supplies a method. The agent runs it with your tools and permissions. Your task and repository instructions govern the work. Installing a skill does not authorize publishing, spending, deleting data, or sending source to another service.

## License

[MIT](LICENSE). Third-party copyright and license notices are in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Linked websites, model weights, media, and services have their own terms.
