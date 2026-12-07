# Try one bounded task

[Docs hub](../README.md) · [Catalog](../catalog.md) · [Workflows](../workflows.md) · [greglum.com/learn/skills](https://greglum.com/learn/skills)

Pick a task you can check yourself in a safe repository. Read the skill first, install only what you need (see [Quick install](../../README.md#quick-install) for `npx skills`, Claude `/plugin`, or full `scripts/install.py` options), and begin at the target project's `AGENTS.md`:

```bash
python3 scripts/install.py --dry-run --only guided-review,fit-surface
```

Review the dry run, then rerun without `--dry-run` (add `--harness antigravity` or `--harness all` for Antigravity). Start a new harness session if newly linked skills do not appear.

## Understand a change

In your project repository (Codex shown; in Claude Code use `/guided-review`; in Antigravity use `/guided-review` or name `guided-review` in your prompt):

```text
$guided-review Read AGENTS.md and explain this branch against main.
Describe the behavior change, give me a sensible reading order, and point out
what still needs checking. Do not edit source or publish anything.
```

Verify the reading guide against the actual diff. A reading guide is not a defect verdict.

## Check a web page

Start the app using its documented setup and replace `settings page` with your target route (Claude Code shown; in Codex use `$fit-surface`; in Antigravity use `/fit-surface` or name `fit-surface` in your prompt):

```text
/fit-surface Read AGENTS.md and audit the local settings page at narrow and wide
widths with its longest available fixture content. Inspect overflow, keyboard
focus and accessibility. Report source findings and rendered evidence separately.
Do not change source in this pass.
```

Use local fixtures or approved test identities. If the app or browser cannot start, keep the result as a source assessment and list missing rendered proof (Chromium failed to start under Codex's `workspace-write` sandbox on macOS when [last tested](../verification.md#tested-in-real-harnesses)).

## Produce a standalone diagram

Install `diagram-design` and ask Claude Code, Codex, or Antigravity to map one named subsystem from current source. Start with a small diagram, or request the bundled interactive graph viewer when search or upstream/downstream tracing helps. Verify labels and edges against source before sharing.

For a multi-round assessment, edit, and independent review flow with optional workers, see [the portfolio workflow](portfolio-improvement.md).
