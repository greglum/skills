# Grok Bot patterns for Codex and Claude Code

Source observations: October 23, 2026. Editorial review: October 24, 2026.
This preserves a prior research record; the 20 repository inspections were not rerun.
Recommendation: use a small, task-sized team on top of
the existing harnesses, skills, repository gates, and task records. Start with one
delivery owner and independent verification of material changes. Add specialists
only for distinct work. Expand coverage across business functions without running
an idle bot for every job title.

The local deliverable is a [manual pilot protocol](2026-10-23-agent-team-pilot.md)
with a task contract, cross-harness handoff, failure cases, measurement, and a
copyable starter prompt. The research introduced no tools, bots, hooks, credentials,
global instructions, automations, or production settings.

## Scope and evidence

The original research read the complete [article](https://x.com/Greshamtrade/status/2112214741103825314)
in the browser after direct web retrieval returned 403. Title: “How to Make Grok Bot
Do 10x More Work Without Upgrading Your Plan (Full Course).” Its visible timestamp
is October 20, 2026. It also reviewed the 20 projects in the companion inventory at
pinned revisions, sampling READMEs, contracts, and implementation files. The linked inventory
names the sampled files. This is source review, not an exhaustive code/security audit or
a runtime evaluation.

The October 23 research also reviewed the four supporting tools at their primary
project pages and checked official xAI, OpenAI, and Anthropic documentation. Mutable docs
describe published capabilities, not verified availability in a particular account. Recheck
when adopting or after a release.

## What survives scrutiny

The article's seven process changes are sensible hypotheses. Its numerical example
assumes 100,000 versus 12,500 tokens per processed assignment and acceptance rates
of 70% versus 87.5%. At a one-million-token budget that yields 7 versus 70 accepted
results: 8 times the throughput multiplied by 1.25 times the acceptance rate.
The arithmetic is correct. The article supplies no underlying run-level dataset
that establishes those assumptions as a measured outcome. Do not treat 10x as a
forecast, token-to-dollar conversion, or claim about subscription quota.

Likewise, template counts measure inventory. They establish neither unique
working bots nor a functioning organization. Catalog entries can overlap; public
share links and open-source implementations are different assets. Licenses vary.
Free source still has model, integration, hosting, maintenance, and review costs.

| Article change | Apply in our workflow | Important limit |
| --- | --- | --- |
| Compact handoffs | Save goal, revision, decisions, artifacts, uncertainty, and next operation in the existing task record | A saved summary does not clear a running chat; a new session must read it |
| Focused source reading | Bound searches and extract relevant passages with exact source locators | Preserve terms, callers, contracts, and context needed for correctness |
| Fewer empty checks | Prefer relevant events or a cadence tied to an actual decision | Unavailable is different from unchanged; an agent-based check still costs usage |
| Reuse completed work | Keep scope, source revision/date, passed checks, and refresh trigger | Refresh affected facts and dependent conclusions; never stamp old facts as newly checked |
| One owner per assignment | Record the accountable owner, inputs, deliverable, checks, and dependencies | Parallel writers need separate worktrees and separately owned mutable resources |
| Bounded failure recovery | Preserve checkpoints, change approach, and cap retries | Inspect uncertain external effects before repeating a write |
| Evidence-based completion | Verify the delivered artifact against original criteria and required gates | A self-reported pass, native task status, or another model's agreement is insufficient |

Most of these rules already exist in the user's instructions. The missing practical
piece is consistent execution across tasks and harnesses, not another always-loaded
ruleset. Reuse the existing skills catalog and repository task records. The pilot
document provides one coordination recipe without changing those owners.

## Use responsibilities on demand

Keep priorities and acceptance with the human owner. Give each deliverable one accountable
agent, and add a specialist only for a distinct question or output. Use existing task records
and review gates. The [workflow map](../workflows.md) identifies current skill owners; the
[pilot](2026-10-23-agent-team-pilot.md) supplies a task and handoff format.

Product, research, engineering, quality, content, and operations can use this same contract.
Those responsibilities do not require permanent agent identities. External communication,
financial actions, publication, deployment, and infrastructure changes retain their existing
authority boundaries. Role names and model agreement establish neither permission nor proof.

## Native platform fit

- [OpenAI subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)
  support bounded delegated work. Parallelism consumes more usage. Local children
  inherit the parent's sandbox and approval controls; a read-only role description
  is not a separate security sandbox. Use delegation only when authorized.
- [OpenAI worktrees](https://learn.chatgpt.com/docs/environments/git-worktrees)
  isolate checkouts for writers. They do not isolate all Git metadata or services.
  Cross-harness work should exchange original requirements and revision-bound
  artifacts through an accessible existing record.
- [Claude Code agent teams](https://code.claude.com/docs/en/agent-teams)
  provide a lead, teammates, messages, and task claiming, but remain experimental
  and disabled by default. They add coordination costs and have resume/status
  limitations. Use only when teammate interaction solves a real problem.
- [Claude Code hooks](https://code.claude.com/docs/en/hooks) can enforce lifecycle
  checks. Add a hook only for a confirmed recurring gap with a cheap deterministic
  check. No hook is needed just to pilot the written protocol.
- [OpenAI schedules](https://learn.chatgpt.com/docs/automations) and
  [Claude Code schedules](https://code.claude.com/docs/en/scheduled-tasks) have
  different execution environments. Local runs need the machine; cloud runs need
  access to their own available files and integrations. Pilot manually first.
- [xAI skills and routines](https://docs.x.ai/grok-bot/skills-routines-and-automations)
  explicitly recommend proving a one-time task before saving and scheduling it.
  Its [security guide](https://docs.x.ai/grok-bot/approvals-security-and-privacy)
  explains why separate bot roles do not provide independent computer isolation.

These are dated documentation observations, not a guarantee about installed versions or
account access. The October 24 review spot-checked the linked subagent, Claude team, and
xAI routine pages. It did not rerun the full platform review or change installed versions.

## Supporting tools from the article

| Tool | What it provides | Decision for this workflow |
| --- | --- | --- |
| [QMD](https://github.com/tobi/qmd) | Local document search | Defer until a measured document-retrieval gap remains after current search tools |
| [Trafilatura](https://github.com/adbar/trafilatura) | Web text and metadata extraction | Consider for repeated HTML extraction; verify against originals, especially tables and browser-loaded terms |
| [jq](https://github.com/jqlang/jq) | JSON filtering | Use when available and useful; a small deterministic projection avoids full API dumps |
| [changedetection.io](https://github.com/dgtlmoon/changedetection.io) | Web change monitoring and notifications | Defer until a concrete monitoring need justifies hosting and trigger integration |

No supporting tool was installed. These are selection decisions, not verified
compatibility or effectiveness in the user's environment.

## First pilot

Default proposal, pending workflow preference: a bounded software change from
request to verified patch. Use five comparable manual tasks, starting with existing
baseline records if available. Capture acceptance, human correction minutes, elapsed
time, review escapes, and available provider usage. Include failed and abandoned
work, coordination, setup, retries, review, and tool costs. Keep cached input,
other input, output, and subscription measures distinct. Do not invent missing usage.

Hold the acceptance criteria and task mix steady. A small sample identifies waste;
it cannot establish a broad savings multiplier. Keep delegation only when total
effort improves without weakening required quality. Then extend the relevant
existing skill if a repeatable gap remains. Schedule only after explicit request.

## Validation and limits

- October 23 record: article reading, 20 selected repository source reviews, supporting-tool
  and platform review, and a proposed pilot protocol. These are historical observations,
  not new runtime or source-validation results from the editorial cleanup.
- A local Ollama worker critiqued a bounded
  draft protocol. Its suggestions repeated existing safeguards; no novel finding
  was accepted and no savings claim follows from the call.
- Not run: imported bot setups, runtime/security audits of these projects,
  cross-harness execution pilot, measured baseline comparison, schedules, or live
  delivery. The failure-case table in the pilot is a proposed exercise, not passed
  runtime evidence.
- No upstream code or setup prompt was executed or copied. The protocol is an
  original synthesis of the cited ideas and the existing local rules. If directly
  adapting HAEGONG profiles later, carry attribution and change notices required
  by [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## All 20 projects: pinned source inventory

The [pinned project inventory](2026-10-23-grok-project-inventory.md) records all
20 source inspections and adoption decisions. It does not certify every file,
template, dependency, external integration, or bot.
