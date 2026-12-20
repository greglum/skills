---
name: handoff
description: "Compact session state into an OS temp handoff file with verified vs unverified checks, dirty-file ownership, and next steps. Explicit-only (/handoff or $handoff). Not for writing specs (to-spec), resuming a PR or handoff (continue-pr), syncing repo docs (docs-sync), or slicing tickets (to-tickets)."
disable-model-invocation: true
license: MIT
compatibility: "Uses current conversation context and optional read-only Git or file inspection. Requires a writable OS temporary directory ($TMPDIR or /tmp on POSIX, %TEMP% on Windows) unless the user authorizes another local path; otherwise deliver in chat. Makes no repository mutations."
---

# Handoff

Package the current session into a concise, verifiable handoff document so a fresh agent can resume work without guesswork or silent assumptions.

## Invocation and authority guard

Run this workflow ONLY when explicitly invoked via `/handoff` or `$handoff`, or when the user directly names `handoff`. If selected implicitly without explicit invocation, stop without writing files and tell the user how to invoke it explicitly.

If the user passed focus arguments (such as what the next session will tackle, a target area, or an explicit output path), tailor the handoff emphasis and next actions to that focus while still surfacing active blockers, failing checks, and dirty-file boundaries.

A handoff transfers context only and NEVER grants authority to:

- push, merge, deploy, publish, or send external messages;
- clean, reset, stash, or discard dirty worktrees or branches;
- treat unverified handoff claims as current proof without checking live files and git state.

Do not modify, stage, commit, stash, or delete any repository file while creating a handoff.

## Step 1: Collect verified session state

Gather facts from the current conversation and read-only workspace or Git inspection. If a tool or Git metadata is unavailable, record `unverified` with the reason rather than guessing.

1. **Goal, focus, and constraints:** state the original task goal, any user-supplied next-session focus, completed work, explicit non-goals, and active authority boundaries.
2. **Repository and worktree state:** record the repository path, active worktree path (if separate), branch name, base branch/ref, base SHA, and current `HEAD` SHA. Inspect working-tree status and separate every modified, staged, or untracked path into:
   - `task-owned`: files created or changed for this task;
   - `do not overwrite`: pre-existing dirty files, user edits, or sibling worktree/task files that the next session must preserve untouched.
3. **Decisions and open blockers:** capture settled technical or product decisions (with rationale) alongside unresolved questions, missing access, or pending user approvals.
4. **Verified vs unverified checks:** keep verified results strictly separate from unverified checks:
   - **Verified:** list exact commands run, working directory, exit codes, and observed pass/fail outcomes. Mark any run performed before the last edit as `stale`.
   - **Unverified:** list unrun, skipped, filtered/mocked, stale, or unavailable checks (due to missing tools, offline sandbox, or missing credentials) with the reason.
5. **Artifact pointers:** list existing specs, plans, ADRs, commits, diff ranges, PR URLs, logs, and issue keys by exact path, SHA, or URL. Do NOT copy or duplicate their body text; note only why each pointer matters and its current state.
6. **Suggested skills:** separate recommendations into:
   - **Automatic skills:** skills the next agent may select when relevant (for example `continue-pr`, `docs-sync`, `review-source`, `graph-engineering`, `app-verifier`).
   - **Explicit `/skill` recommendations:** explicit-only workflows requiring user confirmation and explicit invocation (for example `/audit-ai-code`, `/global-code-review`, `/to-tickets`, `/reframe`, `/design-interview`, `/harden-skill`, `/create-pr`, `/land-pr`).
   Note that suggestions are advisory; the receiving agent skips any skill not installed in its harness.
7. **Next action:** name one concrete first move for the receiving session (or the exact blocking question to ask the user first), followed by ordered next steps and stop conditions.

## Step 2: Redact secrets and PII

Before writing the handoff file or printing any summary, scrub every path, command, URL, note, and excerpt:

- Never write API keys, access tokens, bearer strings, passwords, session cookies, private keys, `.env` secret values, or authenticated URL credentials.
- Never write personally identifiable information (personal emails, phone numbers, home addresses, private user or account identifiers).
- Strip credentials from Git remote URLs. Replace redacted items with `[REDACTED:<type>]` or name only the secret variable or vault reference (such as `$API_TOKEN` or a secret manager key name without its value).

## Step 3: Write to the OS temp directory and read back

Save the handoff document to the user's OS temporary directory:

- POSIX: `$TMPDIR` when set and non-empty, otherwise `/tmp`.
- Windows: `%TEMP%`.
- Filename: use a descriptive, collision-safe name such as `handoff-<repo-or-topic>-<YYYYMMDD-HHMMSS>.md` (add a numeric suffix if that path already exists).

NEVER save inside the repository workspace unless the user explicitly authorizes a workspace path. If the OS temp directory is missing or unwritable and no authorized alternate path exists, write no repository files; deliver the complete redacted handoff in chat and report the write failure.

After writing the file, read it back via file inspection to verify its exact path, complete required sections, clean formatting, and zero leaked secrets or PII before reporting completion.

## Handoff document format

```markdown
# Session Handoff: <short title>

**Created:** <YYYY-MM-DD HH:MM UTC or local date>
**Next-session focus:** <user focus argument or main continuation goal>

## Goal, Focus, and Authority Boundaries

- **Goal:** <what this work is trying to achieve>
- **Current focus:** <active slice or narrowed scope>
- **Authority boundaries:** Context only; grants no authority to push, merge, deploy, message externally, or clean dirty worktrees. <Note any explicit user approvals or pending gates.>

## Repository and Worktree State

- **Repo path:** `<path or none>`
- **Worktree path:** `<path or same as repo>`
- **Branch:** `<branch>` | **Base:** `<base ref> (<base SHA>)` | **HEAD:** `<head SHA>`
- **Dirty-file ownership:**
  - **Task-owned:** `<path> (<status>), ... or none`
  - **Do not overwrite:** `<path> (<owner/reason>), ... or none`

## Decisions Made and Open Blockers

- **Decisions:** <settled choices and rationale>
- **Open questions / blockers:** <unresolved decisions, missing access, or gates>

## Verified vs Unverified Checks

### Verified (current receipts)

- `<command>` (cwd: `<dir>`, exit `<code>`): <observed outcome> (or `none`)

### Unverified (unrun, stale, or unavailable)

- `<check or gate>`: `<unrun | stale after later edit | unavailable: reason>`

## Artifact Pointers

- `<spec / plan / ADR / commit / PR URL / issue key>`: `<path, SHA, or URL>` (<status or relevance>)

## Suggested Skills

### Automatic skills

- `<skill-name>`: <when to load it> (or `none`)

### Explicit /skill recommendations (user confirmation required)

- `/<skill-name>` (or `$<skill-name>`): <why to ask the user before invoking> (or `none`)

## Next Action

1. <First concrete action or blocking user question>
2. <Follow-on step and stop condition>
```

## Completion report

Report concisely to the user after readback verification:

- Exact path of the written handoff file (or chat fallback reason)
- Readback and redaction verification result
- Key state summary: branch and `HEAD` SHA, any `do not overwrite` dirty files, verified vs unverified check summary, immediate `Next action`, and any explicit `/skill` command for the user to confirm

## Provenance

Conceptual workflow adapted from `mattpocock/skills` (`https://github.com/mattpocock/skills`, `handoff`, commit `bbadaa631c37`, MIT License, observed `2026-11-27`). Recheck when upstream `handoff` guidance updates. This is an original portable synthesis adding explicit-only invocation guards, non-authority boundaries, dirty-file ownership tracking, verified-vs-unverified check separation, automatic-vs-explicit skill recommendations, and readback verification.
