---
name: reframe
description: >-
  Teach canonical engineering terms and neighboring-field analogies for a vague build
  description, then rewrite the ask with them. Explicit-only (/reframe or $reframe);
  read-only. Not for outside-industry research (learn-domain), codebase glossary edits
  (domain-modeling), multi-turn design Q&A (design-interview), or writing specs (to-spec).
disable-model-invocation: true
compatibility: >-
  Needs read-only workspace access to files and code when grounding in an existing repo;
  works from the prompt description alone when no repo is present. Optional web search or
  fetch runs only to verify public system or paper citations, using public terms only and
  marking unverified or omitted citations explicitly instead of guessing.
---

# Reframe

Invocation guard: run this workflow only when the user explicitly invokes `/reframe` or
`$reframe`, or directly names `reframe`. If selected implicitly, stop without running the
procedure and tell the user how to invoke it.

Read-only contract: make no file edits, artifact writes, repository mutations, or commits.
Run web search or page fetch only when network access is permitted and needed to verify a
public citation, sending public terms only and never private codebase identifiers, paths, or
secrets.

Turn an informal or underspecified build idea into exact computer-science and systems
engineering terminology, cross-domain analogies, surfaced operational constraints, and a crisp
rewritten brief.

## Ground in actual context first

Before naming concepts or analogies, read the user's exact wording alongside any referenced
files, types, entry points, and architecture constraints in the repository. Do not work from a
generic paraphrase of the goal or assume what the codebase already does. Tie every concept
you introduce back to specific phrases in the prompt or observed symbols and file paths in
the workspace.

If the user gives neither workspace context nor enough detail to tell what they want to build
(for example, invoking `reframe` alone), ask one short clarifying question about what system
or behavior they have in mind before running Steps 1 through 4.

## Workflow

Work through these four steps in order. Keep prose concise and direct; omit padding and
generic definitions that would not change what gets built.

### 1. Disambiguate candidate problem shapes

Informal build descriptions often match more than one structural problem (for instance,
"keep two tabs in sync" can mean cache invalidation, collaborative state convergence, or
single-tab broadcast). When the ask admits multiple interpretations:

- Surface 2 to 3 distinct candidate framings before teaching vocabulary.
- Give the canonical technical name for each candidate, how it maps to the prompt or code,
  and one concrete observable sign (in ownership, workload, failure behavior, or data flow)
  that distinguishes it from the others.
- Pick the likeliest framing and state the observed evidence for that choice. If the evidence
  leaves two framings closely tied and choosing wrong would teach the wrong vocabulary, stop
  and ask which distinguishing sign matches the user's intent before continuing to Step 2.

If the prompt and codebase already lock down one clear problem shape, state that framing in
one or two sentences and proceed straight to Step 2.

### 2. Teach 8 to 12 ranked expert terms

Present 8 to 12 canonical terms for the chosen problem shape, ordered strictly from highest
to lowest architectural impact (concepts that alter core state, protocol, or boundaries first;
local mechanisms later). Every entry must include:

1. **Exact term**: the canonical word or phrase used in engineering practice or literature.
2. **Plain meaning**: one clear sentence defining what it means without jargon recursion.
3. **Where it maps**: the exact clause in the user's ask or the observed file/symbol in code
   that this term names.
4. **Verified citation**: one real production system, algorithm, specification, or paper that
   uses the term in that exact sense, with a URL or bibliographic reference when available.
   - Verification rule: when network access is allowed, open or inspect each linked reference
     to confirm it uses the term in that exact sense. If network access is disabled, a page
     fails to load, or the source does not confirm that exact sense, omit the unconfirmed link
     or mark it `[unverified]` with the reason rather than guessing or fabricating a source.
5. **Agent instruction leverage**: one concrete constraint, invariant, or design choice the
   user can now ask a coding agent to implement or enforce using this term.

### 3. Bridge 2 to 3 neighboring fields

Identify 2 to 3 adjacent or unrelated disciplines (such as control theory, relational query
optimization, compiler design, accounting ledgers, manufacturing scheduling, telecom routing,
or operating-system memory management) that solved the same structural problem under different
names. For each field, state:

- **What transfers intact**: the invariant, boundary, or decomposition that maps cleanly to the
  user's build problem.
- **Where the analogy breaks**: the concrete assumptions (scale, failure model, mutability,
  latency, human vs machine actors) that fail to carry over and would mislead design.
- **New terms gained**: the vocabulary from that field that sharpens what to check or ask next.

### 4. Surface unstated concerns and rewrite the brief

1. **Unstated concerns**: list material engineering constraints, edge cases, and failure modes
   omitted from the original description. Check relevant dimensions such as consistency and
   staleness bounds, idempotency and duplicate delivery, backpressure and bounded queues,
   concurrency and ordering, lifecycle and cancellation, partial-failure recovery, security or
   authorization boundaries, and observability. Report only what actually threatens this build.
2. **Rewritten build ask**: restate the user's original description cleanly using the canonical
   terms from Steps 1 through 3 and the critical constraints identified above. Preserve the
   user's real product goals without adding unrequested features or dropping stated requirements,
   and distinguish observed codebase facts from assumptions about unstated intent.

Done when the disambiguation (or tie-breaking question if tied), 8 to 12 ranked terms with
verified or explicitly marked citations, 2 to 3 neighboring-field bridges with break points,
material unstated concerns, and the rewritten brief are delivered without touching workspace
files.

## Boundaries and next steps

- Stay strictly read-only. Do not edit project glossaries, code, specs, or docs during `reframe`.
- Hand off explicitly when the user wants follow-on work:
  - Outside-industry, regulatory, or business-subject research from primary sources: `learn-domain`.
  - Updating project glossaries, ADRs, or domain types in the codebase: `domain-modeling`.
  - Interactive multi-turn requirements discovery: `design-interview` (`/design-interview`, `$design-interview`, or plain name).
  - Turning the rewritten brief and conversation into an implementation spec: `to-spec`.

## Provenance

Adapted from Lauren Tan, `cursor/plugins` (`https://github.com/cursor/plugins`, `pstack/skills/reframe`, commit `9e278fe4d4ec`, MIT
License, observed 2026-11-27); original synthesis preserving read-only behavior and
honest citation verification limits. Recheck when `pstack/skills/reframe` updates.
