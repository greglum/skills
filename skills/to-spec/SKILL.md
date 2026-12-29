---
name: to-spec
description: Synthesize the current conversation into an implementation spec without another interview, then publish to an authorized tracker or deliver a local draft. Not for auditing repo docs/plans (docs-sync), open-ended requirements interviews (design-interview), or ticket slicing (to-tickets).
license: MIT
compatibility: Uses the current conversation and available repository source. A tracker connector or CLI is optional and used only for an authorized publication. Without one, deliver the complete local draft and identify any missing source or tracker evidence.
---

Reuse the user's explicit authority to publish to the identified tracker; selection or
invocation by another workflow supplies no publication authority.

Synthesize what you already know into a spec; the conversation is the interview. If the
conversation lacks enough context to state the problem and acceptance conditions without
inventing requirements, stop and ask for the missing facts. Never narrow requested behavior
for safety without saying so; record a real conflict in Further Notes as an owner decision.

Resolve the issue tracker and triage labels from the user's request and current repository
instructions or configuration. If the target or publication authority is missing, deliver
the complete local draft (in the reply or at the user's requested spec path) and request only
that missing information. A local-only request finishes with that draft. Do not require a
particular setup skill or invent tracker settings.

## Process

1. Check the current state of the code you will change, if you haven't already. Use the
   project's glossary vocabulary throughout the spec, and respect ADRs in the area.

   When drawing on research, keep observed behavior separate from the proposed change. Carry
   exact source pointers, revisions, and unresolved questions into Further Notes (keeping
   specific file paths out of Implementation Decisions). Recheck facts affected by changed
   source or requirements. For substantial changes, explain system boundaries and contracts
   before code ownership; show only the views needed to settle a decision. Divide
   implementation into independently verifiable outcomes when useful. A phase must not depend
   on the next phase to establish its result. Update resolved sections coherently instead of
   appending conflicting decisions. Existing user authority governs continuation; an
   artifact's age or position never gives it authority over the user or repository
   instructions. [Source and local departures](SOURCE.md).

   For a design involving model calls, retrieval, or agents, read the
   [AI system contract](references/ai-system-contract.md). Record only the decisions
   that apply, in Implementation Decisions and Testing Decisions; keep the existing
   spec as the single artifact.

2. Plan tests. The default is no new tests: existing gates, types, and suites usually cover
   the change. Name a new or extended test only when it catches a likely, harmful failure
   that nothing else catches, deterministically and cheaply, and follow the repository's own
   test policy when it has one. Prefer extending the closest existing suite, table, or
   fixture. "No new tests" with the reason is a complete decision. For pruning or speeding up
   existing suites, use `tune-tests`.

3. Write the spec using the template below. Before handoff or publication of a substantial
   spec, check whether someone who missed the discussion can use it. When an authorized
   reader can review independently, give them the draft and its cited sources without the
   authoring conversation. Ask them to explain the current behavior, the proposed change,
   and how they would verify it before listing unclear points. Compare their explanation
   with the agreed requirements. Clarify any mismatch that affects implementation or
   acceptance, or record the open owner decision in Further Notes. If no independent
   reader is available, check the same points yourself and report it as author review.
   [Source and limits](SOURCE.md#spec-handoff-review).

   If the user explicitly requests an HTML reading copy of the spec, keep the Markdown spec
   authoritative and reuse one authorized derivative path instead of creating versioned
   copies. Keep the HTML self-contained and local by default (no remote font or asset
   requests, and no external upload without separate explicit sharing authority), render
   task states with accessible text or semantics and readable contrast, cite the source
   Markdown with a safe relative path and revision or date, and verify that headings,
   decisions, open questions, task states, and links match the current source.

4. Publish only with user authority for the identified tracker action. Apply the repository's
   configured ready label when every decision is settled. Use its configured triage label
   for open owner decisions and list them in Further Notes. Verify labels exist before
   applying them; missing labels do not authorize creating configuration.

5. Verify the created or updated issue's identity, content, and labels before reporting its
   URL. An uncertain publication result requires checking the identified target before retrying;
   do not create a duplicate or claim success from a transport response alone. Report the
   local draft (and file path if written), verified publication URL, or remaining blocker,
   with **passed**, **failed**, **unavailable**, and **unrun** checks separated.

<spec-template>

## Problem Statement

The problem that the user is facing, from the user's perspective.

## Solution

The solution to the problem, from the user's perspective.

## User Stories

A numbered list of user stories covering the requested behavior, actors, and material states.
For a refactor or boundary change with no new behavior, write "None" and list what must stay
unchanged.
Each user story should be in the format of:

1. As an <actor>, I want a <feature>, so that <benefit>

Cover the feature's acceptance conditions without adding inferred features or repeating stories.

## Implementation Decisions

A list of implementation decisions that were made. This can include:

- The modules that will be built/modified
- The interfaces of those modules that will be modified
- Technical clarifications from the developer
- Architectural decisions
- Schema changes
- API contracts
- Specific interactions

Do NOT include specific file paths or code snippets here (place verified source pointers and revisions in Further Notes).

Exception: if a prototype produced a snippet that encodes a decision more precisely than prose can (state machine, reducer, schema, type shape), inline it within the relevant decision and note briefly that it came from a prototype. Trim to the decision-rich parts.

## Decision Budget

Name material choices left to the implementer and any constraints on them. Routine naming,
internal structure and other implementation details follow repository rules without another
decision. Raise an unresolved product, contract, authority or material risk choice rather
than silently settling it.

## Testing Decisions

The outcome of step 2. Include:

- The existing gates and suites that already cover the change
- Each new or extended test, the failure it uniquely catches, what it would not catch, and the existing suite or table it extends; or "No new tests" with the reason
- Checks that are not unit tests (measurements, accessibility scans, benchmarks) when the change is visual or performance-bound

## Out of Scope

A description of the things that are out of scope for this spec, including what was considered and deliberately not built, each with the reason.

## Further Notes

Place verified source pointers, revisions, open owner decisions, and comprehension-review notes here.

</spec-template>
