# Docs

Entry map for the guides in this repository. Skills live in [`skills/`](../skills). This repo holds the portable skills, scripts, and tests. [greglum.com/learn/skills](https://greglum.com/learn/skills) is the companion site for longer walkthroughs, examples, mechanics, and deeper reasoning.

Install from the root [Quick install](../README.md#quick-install) section, then come back here for the long version.

## Guides

| Guide | Use it to |
| --- | --- |
| [Catalog](catalog.md) | See every skill, in alphabetical order, with its invocation mode. |
| [Workflows](workflows.md) | Pick a skill from the outcome you want. |
| [Workflow composition](workflow-composition.md) | Combine only the steps you need. Includes the [self-improving skill loop](workflow-composition.md#self-improving-skill-loop). |
| [Invocation modes](invocation-modes.md) | Tell automatic skills from skills you must name (`/name`, `$name`). |
| [Verification](verification.md) | See what `sh scripts/verify.sh` proves, including [real harness trials](verification.md#tested-in-real-harnesses). |
| [Overview](overview.md) | Run the bundled diagram renderer without starting an agent. |
| [Getting started](examples/getting-started.md) | Try one bounded task you can check yourself. |
| [Portfolio improvement](examples/portfolio-improvement.md) | Walk a small multi-skill change across three rounds. |
| [Migrations](migrations.md) | Replace renamed skills and move a symlink install to a new clone. |
| [PR lifecycle](pr-lifecycle.md) | Carry a pull request from recovery through review, publish, and merge. |
| [Sources and credits](sources-and-credits.md) | Follow provenance for adapted material. Notices: [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md). |
| [ADRs](adr/README.md) | Read security, privacy, compatibility, and verification decisions in [`adr/`](adr/). |
| [Authoring](maintainers/authoring.md) | Add or change a skill. Maintainer tools are in [`maintainers/`](maintainers/). |
| [Research](research/sources.md) | Read the upstream source index. Dated reviews live in [`research/`](research/). |

## Companion site

- [greglum.com/learn/skills](https://greglum.com/learn/skills): walkthroughs, step-by-step mechanics, install guides, and a synced web snapshot (use [catalog.md](catalog.md) for all 128 current skills between site syncs)
- [Public repo to better skill](https://greglum.com/learn/public-repo-to-better-skill): how outside research becomes better skills
- [greglum.com/learn](https://greglum.com/learn): broader AI engineering guides and reasoning

## Install details

`scripts/install.py` links each skill from your clone into your harness skill folders, so keep the clone in one place. Without `--only` or `--pack`, a normal install selects the entire catalog. Combining these flags installs the union of both selections. Missing companions in [`packs.json`](../packs.json) produce warnings. Narrowing a selection leaves existing links in place. It does not edit provider settings, credentials, or Git hooks. An identical directory in `~/.agents/skills` is archived before linking. Differing copies, real files in `~/.claude/skills` or `~/.gemini/config/skills`, and links to another clone are reported and left untouched.

```bash
python3 scripts/install.py --list-packs
python3 scripts/install.py --dry-run --only fit-surface
python3 scripts/install.py --only fit-surface
```

After `git pull`, repeat the dry run for the skills you linked. To preview removal of links whose skills left the catalog:

```bash
python3 scripts/install.py --dry-run --prune-only
python3 scripts/install.py --prune-only
```

| What you see | What to do |
| --- | --- |
| `Python 3.10 or later is required` | Put Python 3.10+ first on `PATH`. |
| `Node.js 18.13+ is required` | Put Node.js 18.13+ on `PATH` before running `sh scripts/verify.sh`. |
| `unknown packs: ...` | Run `python3 scripts/install.py --list-packs`. |
| `unknown skills: ...` | Check spelling in the [catalog](catalog.md). Prune stale names with `--prune-only`. |
| `conflict: ... differs from the catalog` | Move your custom directory aside, or omit that name from `--only`. |
| `conflict: ... links to ...` | The skill points at another clone. See [migrations](migrations.md). |
| A skill is missing from the agent | Start a new session. Codex-only skills are not linked for Claude Code or Antigravity. |
| A browser cannot start | Record the error and report rendered checks as unverified. See [verification](verification.md#tested-in-real-harnesses). |

`sh scripts/verify.sh` runs the catalog validator, comment check, marketplace manifests, installer/validator/maintainer tests, and bundled Python and JavaScript test suites. Issues: [CONTRIBUTING.md](../CONTRIBUTING.md).
