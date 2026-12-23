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

## Ground in actual context first

Before naming concepts, read the user's exact wording and any referenced files, types, entry
points, and architecture constraints. Tie every concept you introduce to a specific phrase in
the prompt or an observed symbol or file path.

If the user gives neither workspace context nor enough detail to tell what they want to build
(for example, invoking `reframe` alone), ask one short clarifying question about what system
or behavior they have in mind before running Steps 1 through 4.

## Workflow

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

1. **Exact term**: the canonical word or phrase.
2. **Plain meaning**: one sentence without jargon recursion.
3. **Where it maps**: the clause in the user's ask or the observed file/symbol it names.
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

1. **Unstated concerns**: list the engineering constraints and failure modes the description
   omits that actually threaten this build (for example staleness bounds, duplicate delivery,
   backpressure, ordering, cancellation, partial-failure recovery, authorization boundaries,
   observability).
2. **Rewritten build ask**: restate the original description using the canonical terms from
   Steps 1 through 3 and the critical constraints above. Do not add unrequested features or drop
   stated requirements, and distinguish observed codebase facts from assumptions about intent.

## Next steps

- Outside-industry, regulatory, or business-subject research from primary sources: `learn-domain`.
- Updating project glossaries, ADRs, or domain types in the codebase: `domain-modeling`.
- Interactive multi-turn requirements discovery: `design-interview` (`/design-interview`, `$design-interview`, or plain name).
- Turning the rewritten brief and conversation into an implementation spec: `to-spec`.
