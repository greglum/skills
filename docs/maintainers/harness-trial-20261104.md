# Harness trial, 2026-11-04

Private record behind "Tested in real harnesses" in `docs/verification.md`. Skills: revision
`73ea2fd69fd8d11528ea8807dae94ef89159fad5`, from a fresh clone, four skills installed with
`scripts/install.py --only`. Sample projects are synthetic; answers stayed outside them.
Full settings per run, reports and graders are in the portfolio readiness assessment.

```sh
# Claude Code 2.1.312, in the sample project, whose .claude/skills links to the installed links
claude -p "/<skill> <request>" --max-turns <20 or 35> --model sonnet --setting-sources project \
  --strict-mcp-config --permission-mode acceptEdits --allowedTools "<short list>" \
  --output-format stream-json --verbose
# Codex 0.165.0, HOME set to the isolated install
codex exec --json --skip-git-repo-check --sandbox workspace-write '$<skill> <request>'
```

Recorded settings: each Claude Code init event names `claude-sonnet-5-5`, `acceptEdits` and
`apiKeySource: none`. Each Codex session log names `gpt-6.1-sol` and `workspace-write` with
`network_access: false`. `codex exec --json` output itself does not carry the model.

What the run record supports: the request text named the skill in each run. Each Claude Code init
event listed the skill, and a marker skill confirmed that a `/name` request expands its body. Every
run's transcript, in both harnesses, has at least one tool call touching that skill's files. The allowlist had 22 entries including
`python3` and `node`. Transcripts stay in the assessment's scratch; `m73/invocation-record.json` in
the assessment evidence is the retained summary.
