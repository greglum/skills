# CI and GitHub Actions workflow exploitation review

Use this reference when auditing `.github/workflows/*.yml`, composite actions (`action.yml`),
local `.github/actions/`, and config files consumed during CI (`CLAUDE.md`, `AGENTS.md`,
`Makefile`, helper scripts).

## External attacker threat model

Focus on vulnerabilities reachable by an unprivileged external actor (opening fork pull requests,
filing issues, posting comments, or choosing branch/PR titles) without repository write access.

Exclude behaviors requiring existing repository write permissions (such as `workflow_dispatch`
inputs, expression usage in `push`-only workflows on protected branches, or internal-only
`workflow_call` triggers) unless an external path reaches them.

## Core exploit classes

1. **Privileged fork checkout (`pull_request_target`):** triggering on `pull_request_target`
   and checking out the PR head ref (`ref: ${{ github.event.pull_request.head.sha }}` or
   `head.ref`), loading local composite actions from the fork, or running build scripts/tests
   from the untrusted checkout.
2. **Expression injection:** interpolating attacker-controlled fields (`pr.title`,
   `pr.body`, `head_ref`, `comment.body`, `issue.title`) via `${{ ... }}` directly inside
   `run:` shell blocks (rather than binding them through step `env:` variables) or inside action
   `with:` inputs that the action evaluates as code, templates, or shell commands (such as
   `actions/github-script`'s `script:`).
3. **Unauthorized comment commands:** `issue_comment` triggers that execute privileged logic
   without verifying `author_association` (or equivalent collaborator authorization) and without
   quarantining comment payloads.
4. **PR config/instruction poisoning:** workflows that run build tools or coding agents on
   checked-out fork files such as `Makefile`, shell hooks, `CLAUDE.md`, or `AGENTS.md`.
5. **Credential blast radius and third-party supply chain:** long-lived PATs, deploy keys,
   OIDC write roles, or release/signing permissions exposed to untrusted jobs, or unpinned
   third-party actions (not pinned to full commit SHAs) running inside jobs that hold secrets,
   write tokens, package publishing, or signing authority.

## Non-findings (safe patterns to filter out)

- `pull_request` (without `_target`) running in fork context with read-only permissions and no
  secrets.
- `pull_request_target` that never checks out fork code or executes untrusted PR files.
- `${{ ... }}` evaluated inside `if:`, job/step `env:` definitions, or `with:` inputs that the
  action treats strictly as data (not inputs evaluated as scripts, templates, or shell commands
  such as `actions/github-script`'s `script:`), or numeric IDs (`pull_request.number`) and
  owner-controlled repo names (`github.repository`).
- First-party `actions/*` or `github/*` references using version tags, or unprivileged
  read-only CI jobs with no secrets, OIDC, or write scope.

## Confirmation bar

Report HIGH findings only after reading the complete workflow YAML, checking `if:` gates,
permissions blocks, and existing mitigations, and supplying all five elements: entry point,
payload, execution mechanism, concrete impact, and a concise PoC sketch. Mark partially traced
paths as needing validation rather than asserting exploitation.

## Provenance

Adapted from [`getsentry/skills` `gha-security-review`](https://github.com/getsentry/skills/blob/a582c51ee29d0f35e6ac321340796f77d43da733/skills/gha-security-review/SKILL.md),
Apache-2.0, pinned commit `a582c51ee29d0f35e6ac321340796f77d43da733` (2026-11-14, observed
November 25, 2026). Original synthesis only; no upstream text copied.
