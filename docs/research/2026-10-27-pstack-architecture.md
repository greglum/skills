# pstack and gstack architecture comparison

Read-only architecture research, October 27, 2026. No recommendation here authorizes a
migration, new runtime, provider change, installation or expansion of the existing prototype.
No upstream setup, tool, automation, agent, watcher, model checker or test suite was executed.

## Primary sources and pins

- Lauren Tan's pstack is the `pstack/` subtree of `cursor/plugins`, current primary commit
  `164ced10fa576ddf91e1f03b4fa9d1183c8272fe`. Its plugin manifests report version `0.15.34`.
  [Pinned README](https://github.com/cursor/plugins/blob/164ced10fa576ddf91e1f03b4fa9d1183c8272fe/pstack/README.md).
- Its [license](https://github.com/cursor/plugins/blob/164ced10fa576ddf91e1f03b4fa9d1183c8272fe/pstack/LICENSE)
  is MIT, Copyright (c) 2026 Lauren Tan. No mirror was used as authority.
- Garry Tan's gstack comparison uses primary commit
  `d9b0d60082cca70d41522206b4301d790236f451`, version `1.91.267` in package metadata.
  [Pinned package](https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/package.json)
  and [README](https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/README.md).
- The local catalog baseline is `6741ce1`. This note does not reassess or modify the current
  prototype. Earlier harvest candidates are ideas, not approval to build them.

Both source trees were downloaded for inspection. The parent has the cache locations for
original files. Current source was checked against the immutable commit, not an older cached
web rendering or a third-party pstack port. The web-rendered README showed different model prose;
the checked-out primary README and router agree on the current Grok/Opus role split.

## What pstack actually contains

### A router and a library, rather than just a directory of independent skills

The [Cursor manifest](https://github.com/cursor/plugins/blob/164ced10fa576ddf91e1f03b4fa9d1183c8272fe/pstack/.cursor-plugin/plugin.json)
registers `./skills/` and `./agents/`. The top-level
[plugin.json](https://github.com/cursor/plugins/blob/164ced10fa576ddf91e1f03b4fa9d1183c8272fe/pstack/plugin.json)
uses the agent-plugins schema. The inspected primary subtree has 58 direct skill entry points,
23 playbooks, two agent definitions and 11 Markdown guide files. Those counts describe this
revision, not usage or quality.

[poteto-mode](https://github.com/cursor/plugins/blob/164ced10fa576ddf91e1f03b4fa9d1183c8272fe/pstack/skills/poteto-mode/SKILL.md)
is the main dispatcher. It matches a task to a playbook, copies its steps into the host's todo
list and loads focused skills and principle leaves as needed. Many principles are short
separate skills with a condition in the router. This is progressive disclosure, but it is not
an independent scheduler. The host agent executes the procedure.

The router also owns model roles, delegated-agent style, code/prose review triggers, a sticky
mode and broad autonomy defaults. It requires other skills for some steps, including built-in
`create-skill` and `cursor-team-kit`'s control/deslop skills. Thus the whole mode has more
coupling than a leaf skill's small file suggests. Copying one directory without its required
neighbors and host capabilities is not a proven standalone port.

The [Investigation playbook](https://github.com/cursor/plugins/blob/164ced10fa576ddf91e1f03b4fa9d1183c8272fe/pstack/skills/poteto-mode/playbooks/investigation.md)
is explicitly read-only and returns an explanation or recommendation. It does not open a PR
or switch into implementation. This is a good fit for the current architecture assessment.
It is a source observation, not authority to invoke pstack here.

### A delegate adapter, not a second orchestrator agent

[poteto-agent](https://github.com/cursor/plugins/blob/164ced10fa576ddf91e1f03b4fa9d1183c8272fe/pstack/agents/poteto-agent.md)
is a background delegate that reads the router and principle index. The chat receiving the
mode owns the playbook, todos and spawns; the delegate must not become that runner. This
keeps one orchestration owner, although correct operation still depends on the host agent
following those instructions. `comment-sicko.md` is an opinionated comment-review persona,
not a general architecture primitive worth importing by default.

### Real tools exist, but the host owns execution and wake-up

The [Orchestrate playbook](https://github.com/cursor/plugins/blob/164ced10fa576ddf91e1f03b4fa9d1183c8272fe/pstack/skills/poteto-mode/playbooks/orchestrate.md)
separates a coordinator, optional track coordinators, workers and verifiers. It explicitly
says the bookkeeping CLI never spawns, waits or wakes anything. The parent uses the host's
Task facility; unattended repetition uses Cursor's `/loop` or host automation.

There is executable supporting machinery, not merely prose:

| Component | Mechanism observed in source | Boundary |
| --- | --- | --- |
| PR watcher | `watch-pr/watch-pr` loads `cli.ts`; `github.ts` shells out to authenticated `gh`; `policy.ts` derives PR/stack verdicts; CLI supports polling or one status pass | GitHub-specific observation; the playbook separately performs fixes, replies or shipping |
| Orchestration store | `orch/orch.ts` commands a typed local store in `store.ts`; units and ledger TSV, frontier JSON, inbox pointers, gates and standing orders | Bookkeeping, not a daemon, agent executor, wake-up service or independent proof oracle |
| Store writes | `store.ts` has exclusive lock creation, PID checks and temporary-file rename writes | A real shared-state contract and maintenance obligation; not proof that all races are handled |
| Worktree audit and plan check | Shell audit plus TypeScript plan-check tests under poteto-mode scripts | Bounded tools for particular workflow steps |
| Decision logging | `show-me-your-work/scripts/log.sh` supports the decision-trail skill | Records claims/evidence pointers; a log itself does not prove execution |
| Statechart | TypeScript frontends, passes and report/render backends around TLA+/TLC | Separate substantial tool, with first-run Java/TLC provisioning declared by the skill |

Primary implementation pointers:
[watcher entry](https://github.com/cursor/plugins/blob/164ced10fa576ddf91e1f03b4fa9d1183c8272fe/pstack/skills/poteto-mode/scripts/watch-pr/watch-pr),
[watcher CLI](https://github.com/cursor/plugins/blob/164ced10fa576ddf91e1f03b4fa9d1183c8272fe/pstack/skills/poteto-mode/scripts/watch-pr/cli.ts),
[GitHub reader](https://github.com/cursor/plugins/blob/164ced10fa576ddf91e1f03b4fa9d1183c8272fe/pstack/skills/poteto-mode/scripts/watch-pr/github.ts),
[store](https://github.com/cursor/plugins/blob/164ced10fa576ddf91e1f03b4fa9d1183c8272fe/pstack/skills/poteto-mode/scripts/orch/store.ts),
[statechart](https://github.com/cursor/plugins/blob/164ced10fa576ddf91e1f03b4fa9d1183c8272fe/pstack/skills/statechart/SKILL.md).

The tools package depends on Bun and Commander. Its
[bootstrap](https://github.com/cursor/plugins/blob/164ced10fa576ddf91e1f03b4fa9d1183c8272fe/pstack/skills/poteto-mode/scripts/bootstrap.ts)
hashes package.json and bun.lock, checks an install key, and automatically invokes a frozen
Bun install if dependencies are absent or changed. Reading or copying that code is different
from invoking the CLI, even with a seemingly read-only status command. No CLI was invoked.
The [package](https://github.com/cursor/plugins/blob/164ced10fa576ddf91e1f03b4fa9d1183c8272fe/pstack/skills/poteto-mode/scripts/package.json)
has test/typecheck scripts; their presence does not establish a passing result in this review.

## Current portability is broader than Cursor, but not uniform

Calling this snapshot Cursor-only would be stale. The current README documents Claude Code
installation, and the checked-in generated tree has a real marketplace target:

- [Marketplace entry](https://github.com/cursor/plugins/blob/164ced10fa576ddf91e1f03b4fa9d1183c8272fe/.claude-plugin/marketplace.json)
  points pstack to `./harness/pstack/claude-code`.
- The [generator](https://github.com/cursor/plugins/blob/164ced10fa576ddf91e1f03b4fa9d1183c8272fe/scripts/generate-pstack-harness-trees.mjs)
  copies skills, agents, guide Markdown/images, the harness adapter, README, license and
  manifests. It inserts a read-the-adapter pointer into skills using Cursor names, checks
  folder/frontmatter names and adapter coverage, and supports a generated-tree drift check.
  It leaves out the automation pack and assets outside the selected copy set. Links to
  omitted source are rewritten to GitHub main, not silently retained as broken local paths.
- The [Claude Code adapter](https://github.com/cursor/plugins/blob/164ced10fa576ddf91e1f03b4fa9d1183c8272fe/pstack/docs/harness/claude-code.md)
  maps Task to Agent, namespaces plugin names, maps cloud placement to a worktree, and moves
  model rules to Claude's rule folder. It drops unsupported fields and states that
  Cursor-only automation/cloud operations are skipped.
- Non-Claude model slugs map to the parent session in that adapter. A port therefore can
  preserve the workflow intent without preserving model diversity or cloud isolation.
  Worktree isolation is not the same as a fresh VM. No parity test was run here.

The source manifests and adapter prove that packaging support exists, not that every
playbook completes on every harness. This inspected source does not establish a native
Codex package/adapter. A third-party portable port could be useful, but is not Lauren's
primary source or evidence of equivalent behavior.

## State, authority and maintenance are part of the architecture

[setup-pstack](https://github.com/cursor/plugins/blob/164ced10fa576ddf91e1f03b4fa9d1183c8272fe/pstack/skills/setup-pstack/SKILL.md)
writes an always-applied per-role model rule. The current router uses Grok for ordinary code
work and Opus for harder/judgment work by default, with user-configurable role lines and
inherit-parent aliases. Those are product policy choices, not inherent requirements for
planning, verification or parallelism. A future portable catalog should inherit the user's
model/provider choices instead of silently importing those role defaults.

The router says reversible external actions such as team chat or ticket updates may proceed,
while its always-pause list includes irreversible writes. That policy is incompatible with
Greg's explicit external-message and publication boundaries if copied literally. The
[Babysit playbook](https://github.com/cursor/plugins/blob/164ced10fa576ddf91e1f03b4fa9d1183c8272fe/pstack/skills/poteto-mode/playbooks/babysit.md)
more narrowly distinguishes check, thread-only, drive, background and shipping. A source
mode's text cannot grant authority over a user's account or override stronger host rules.

The optional [Benny automation pack](https://github.com/cursor/plugins/blob/164ced10fa576ddf91e1f03b4fa9d1183c8272fe/pstack/automations/benny/README.md)
is explicitly dormant setup material, not registered slash skills. Its source describes
Slack triage and bounded reproduce/fix automations with project-owned configuration and
control adapters. It creates a materially different account/integration/operational burden
from installing a source-reading skill. It is not needed for the curated-library proposal.

## Comparison with gstack and the local catalog

| Axis | gstack at the reviewed pin | pstack at the reviewed pin | Local future-state implication |
| --- | --- | --- | --- |
| Main abstraction | Integrated workflow/tool/runtime distribution, generated host skills and standalone binaries | Router, playbooks, focused skill/principle library, host-driven orchestration and selected tools | Keep the library primary; a router should be optional and capability-aware |
| Host portability | Setup/render pipeline and host detection; model/provider routing and many runtime dependencies | Cursor source plus generated Claude Code tree with a mapping guide and explicit skipped features | Portability requires maintained adapters and honest missing capabilities, not renamed commands |
| Runtime footprint | Bun package with Playwright, browser server, document/rendering tools, SDK and optional tunnel/ML dependencies | Most routing is Markdown; Bun watcher/store and TypeScript model-checking tools are real optional execution paths | Separate procedures from executable tools and persistent services |
| Persistent state | Shared gstack state root for config, analytics, sessions, reviews, learnings and policies | Host store plus specific JSON/TSV orchestration records, model rule and optional automation config | Do not add a second universal state ledger to the catalog |
| Orchestration | Integrated workflows/services plus host and external-review pathways | Host spawns workers and wakes loops; orch CLI only stores/reports facts | Reuse host scheduling; do not infer that a playbook is a durable runtime |
| Maintenance | Generated skills, per-host behavior, builds, third-party dependencies and large policy surfaces | Cross-skill edges, plugin dependencies, model mappings, generated adapter tree and tool dependencies | Small files alone do not mean low lifecycle cost |
| Authority | Skill invocation ties into publication, provider, browser and state features | Mode includes broad external-action defaults and auto-routed PR workflows | Preserve explicit target/action authority and narrower read-only modes |
| Optionality | Whole setup is coherent but heavier than a loose skill bundle | Guide explicitly recommends starting small and says the whole plugin is unnecessary | Keep single-bundle installs and optional workflow recipes |

The local baseline already has independent `skills/<name>/` folders, workflow navigation,
per-bundle references and several bounded tools. This review does not justify replacing that
with either project's runtime. pstack is useful structural inspiration for task routing and
progressive disclosure; gstack is useful evidence of the extra product obligations created
when the same repository owns execution, integrations and shared state.

The inventoried SKILL.md text totals about 222 KB for pstack's 58 direct entrypoints and
2.75 MB across gstack's 68 discovered entrypoints.
Those source-size observations are not a comparison of loaded tokens, cost, correctness or
quality. The scopes and generated/shared material differ. No popularity metric establishes
that either architecture causes better results.

## Read-only future-state recommendation

Retain the curated skills repository and current prototype. Organize any future work around
three explicit boundaries, without creating them in this task:

1. **Portable library:** methods, optional examples, references and small self-contained tools.
   Read/write/publication scope stays visible. Install one bundle without a mandatory mode.
2. **Optional workflow recipes/adapters:** compose existing owners for a task. Discover host
   capabilities and preserve missing evidence. Reuse the host's model, scheduling and account
   choices. Do not silently add sticky global policy or transcript mining.
3. **Runtime or evidence product:** only if a concrete user outcome requires persistent runs,
   scheduling, durable state, authentication or a ledger. Keep that product separate from the
   skill catalog and from unrelated prototype responsibilities. Decide ownership and interfaces
   before building a collector, watcher, receipt service or orchestration store.

No split or new package is needed solely for symmetry with this diagram of responsibilities.
The local workflow map already covers some of the recipe layer. If a future feature genuinely
belongs in the existing prototype, first show how it advances that prototype's stated purpose;
do not use an upstream tool inventory to widen its remit by default.

## Coverage and limits

Full reads: primary pstack manifests/license, poteto-agent, bootstrap, Investigation playbook,
Claude Code adapter and the 188-line host-tree generator. Selected implementation reads:
watcher CLI/GitHub/policy modules; orchestration types, atomic writes and lock acquisition;
Orchestrate/Babysit playbooks; statechart prerequisites/reporting. Selected guide reads:
README, guide index, router guide, overnight and make-it-yours. Remaining skill tree and
playbook paths were inventoried. Images, the full formal-model test corpus and historical
commits were not audited. The source caches retain the originals for parent verification.

This is architecture evidence and a future proposal only. All upstream runtime execution,
installation, model/provider calls, account connections, parity checks, tests and behavioral
comparisons are NOT RUN. Existing code and prototype behavior remain unchanged.
