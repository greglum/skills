# Method provenance

Observed December 6, 2026. Original local procedure informed by published agent-architecture
guides and open-source continuous-loop repositories. No upstream text, code, or templates
were copied.

## Architectural references (articles and posts, facts only)

- **5-layer agent stack (`Prompt -> Context -> Harness -> Loop -> Graph`):** seeco
  (`https://x.com/seeconvm/status/2120230075496853684`, observed 2026-12-06; post content
  proprietary, concepts only). *Adopted idea:* push routing, state transitions, isolation,
  and stop rules into deterministic harness and graph mechanics while keeping models on
  bounded node reasoning.
- **Anthropic engineering guides** (observed 2026-12-06; proprietary documentation, facts
  only):
  - *Building effective agents* (`https://www.anthropic.com/research/building-effective-agents`)
  - *How we built our multi-agent research system* (`https://www.anthropic.com/research/multi-agent-research-system`)
  - *Effective context engineering for AI agents* (`https://www.anthropic.com/research/effective-context-engineering-for-ai-agents`)
  - *Effective harnesses for long-running agents* (`https://www.anthropic.com/research/effective-harnesses-for-long-running-agents`)
  *Adopted ideas:* evaluator-optimizer loops, parallel orchestrator-worker fan-out with
  disjoint scopes, progressive disclosure against context rot, and durable on-disk
  resumption state across context resets.
- **OpenAI engineering guide** (observed 2026-12-06; proprietary documentation, facts
  only): *Harness engineering* (`https://openai.com/index/harness-engineering/`). *Adopted
  ideas:* repository legibility, progressive disclosure, and mechanical verification gates.

## Open-source loop precedents (pinned revisions)

- `snarktank/ralph` (`https://github.com/snarktank/ralph`, revision
  `6c53cb0b831ebe8739c6a003e22af14902d8b0b5`, MIT, observed 2026-12-06). *Adopted idea:*
  externalizing loop state to disk and Git history for clean context resets. *Local
  departure:* replaces a static pre-written PRD with multi-angle audit scouts, blind
  independent review, and an untracked `<git-common-dir>` state ledger.
- `wjgoarxiv/autoresearch-skill` (`https://github.com/wjgoarxiv/autoresearch-skill`,
  revision `c4c5948994dd9000eb19d69afcb8d62c05bf0112`, MIT, observed 2026-12-06). *Adopted
  idea:* repeatable hypothesis -> edit -> verify -> keep/revert loop with durable logs.
  *Local departure:* generalizes beyond one scalar metric to multi-tier systems/security/UX
  rubrics and adds non-vacuous test verification.
- `donnfelker/loop-skills` (`https://github.com/donnfelker/loop-skills`, revision
  `2369972495df6d9d7c6a7f464fe749d867190d2c`, MIT, observed 2026-12-06) and `affaan-m/ECC`
  (`https://github.com/affaan-m/ECC`, revision `4adeee6732a12d1540f49a4d50a38ce8c97f9a53`,
  MIT, observed 2026-12-06). *Adopted idea:* driving slices across build, CI, and review
  gates. *Local departure:* skill text never grants commit, push, merge, or cross-provider
  spending authority; every mutating or external step inherits explicit user authorization
  and degrades cleanly across harnesses.

## Recheck trigger

Recheck when the catalog's authority or explicit-only rules change, when harness worktree
or subagent isolation semantics change, or when live runs expose loop, merge-gate, or
resumption defects.
