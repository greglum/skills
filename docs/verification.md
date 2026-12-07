# Verification and limitations

[Docs hub](README.md) · [Catalog](catalog.md) · [Workflows](workflows.md) · [greglum.com/learn/skills](https://greglum.com/learn/skills)

## Run the checks

From the clone's root:

```bash
sh scripts/verify.sh
```

Runs the catalog validator, comment check, marketplace manifest checks, installer and validator tests, maintainer tests under `docs/maintainers/`, and every bundled Python and JavaScript test suite (matching the GitHub Actions `Check` workflow). Requires Python 3.10+ and Node.js 18+ on `PATH`; diagram tools use Node and media helpers use FFmpeg/ffprobe when run against real media. `verify.sh` uses local fixtures and mocked boundaries with no provider calls or dependency installs; optional tools are listed in each skill.

The optional pre-commit hook adds a staged Gitleaks secret scan. Preserve any existing global hook policy and integrate through the hook owner rather than overwriting it. Manual secret scans:

```bash
gitleaks dir . --redact --no-banner    # working tree snapshot
gitleaks git . --redact --no-banner    # existing Git history
```

A clean Gitleaks scan does not prove the absence of private names or all sensitive data. When configured, the validator also reads a local private-name list kept outside the clone and reports when that check is skipped.

## What the checks establish

| Evidence | Supports | Does not establish |
| --- | --- | --- |
| Catalog validator | Bundle structure, invocation metadata, portability rules, relative links, the catalog's skill table agreeing with skill folders | Native automatic skill selection or successful execution |
| Installer tests | Link, archive and conflict behavior on temporary directories | Every operating system or an existing user's installation |
| Bundled tool tests | The cases asserted by each suite | Every input, optional integration or real-media result |
| Supplied-skill trial | Behavior on its recorded task, model and environment | General superiority over a no-skill control |
| Source or license note | The recorded source and its stated reuse boundary | Current service terms or a license for linked assets |

Catalog checks do not measure general productivity, model quality, or production readiness. Rely on the target project's source, runtime, and human checks.

## Tested in real harnesses

Tested November 4, 2026 on macOS against the 52-skill snapshot (the tested `fit-surface` already included the sandbox note described below; later edits and skills are unverified here until rerun). Each run invoked one installed skill (`/name` or `$name`) on a synthetic sample project, scored afterward against answers kept outside the project.

- **Claude Code 2.1.312:** `--model sonnet` (`claude-sonnet-5-5`), `acceptEdits`, 22-entry allowlist including `python3` and `node`.
- **Codex 0.165.0:** `codex exec --sandbox workspace-write` (session logs name `gpt-6.1-sol`).
- **Browser fixture:** `fit-surface` used preconfigured `puppeteer-core` and `CHROME_PATH`, which the skill does not supply.

| Skill and task | Claude Code | Codex |
| --- | --- | --- |
| `guided-review`: explain a sample branch, covering every changed path | Passed | Passed |
| `reconcile-metric`: find why a dashboard total disagrees with a closed figure | Passed | Passed |
| `compare-experiments`: pick from noisy runs without counting failed ones | Passed | Passed |
| `fit-surface`: fix overflow on a sample page and measure it | Passed, measured in a browser | Page fix passed; rendered fit unverified because the browser did not start |

Recorded limits:

- **Codex sandbox browser limit:** under `workspace-write` on macOS, headless Chromium exited before loading a page. Codex reported rendered fit unverified; the scoring script measured the page afterward. Treat rendered measurement in that sandbox as unproven; other sandboxes and Linux were not tested.
- **Trigger selection:** `/name` and `$name` both ran the installed skill. In one trial each, both selected `guided-review` from its description and skipped `docs-sync` (explicit-only in that snapshot) when unnamed. One trial does not establish selection reliability.
- **Skill discovery paths:** Codex read from isolated `~/.agents/skills`. Claude Code could not log in under a temporary macOS home, so it loaded links via the sample project's `.claude/skills` without user settings. A separate real-home session (pointing at another checkout at an unpinned revision) listed linked skills and omitted a Codex-only skill.
- **Allowlist path bounds:** with `Bash(cat:*)`, Claude Code ran `cat` inside the project and through intra-project links, and blocked links resolving outside the project (naming allowed working directories); its file-read tool read that path during task runs.
- **Scope:** the other 48 skills were not run this way, and there was no no-skill control, so these runs do not show improvement over an unassisted agent.

`sh scripts/verify.sh` passed on that snapshot with Python 3.10.22 and Node.js 18.20.8 (the stated minimums).

## New local evidence tools

- **Clip exporter:** includes synthetic NTSC and variable-frame-rate checks; encoding and timestamp proof stay separate from context, crop safety, listening, and normal playback.
- **Extraction checker:** reconciles declared inputs, outputs, and hashes; does not certify content fidelity or locator accuracy.
- **Codex receipt importer:** preserves reported runtime state and usage; does not run a model or produce grading, control, or invocation evidence.

See each bundle's guide for its input contract and unverified dimensions.
