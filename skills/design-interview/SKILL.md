---
name: design-interview
description: "Interview the user through an underspecified idea or design tree before writing a spec or code. Explicit-only (/design-interview or $design-interview); read-only until confirmation. Not for writing a spec without interviewing (to-spec), framing vocabulary (reframe), decomposing specs into tickets (to-tickets), PR/diff review (review-pr), or non-interactive CI/scheduled runs."
disable-model-invocation: true
compatibility: "Requires a live, responsive interactive conversation and read-only access to repository files when verifying codebase facts. Optional read-only subagents can look up repo facts in parallel; otherwise read files directly. Refuses non-interactive CI, scheduled, or headless batch runs without guessing."
---

# Design interview

Run only when the user explicitly invokes `/design-interview`, `$design-interview`, or
`design-interview`. If selected implicitly, stop and ask the user to invoke it by name.

Stay strictly read-only: no file edits, spec writes, or side-effecting calls during the
interview, and none in the turn that confirms the final summary.

## Scope guard

- **Non-interactive contexts:** never run in CI, scheduled tasks, background automation, or
  headless batch loops. If no live user can respond and requirements or design branches remain
  open, halt, report the unresolved questions as a blocker, and exit without guessing.
- **Already-settled asks:** skip the interview if the request is small, self-contained, and
  unambiguous, unless the user explicitly asks to pressure-test their design.

## Look up repository facts yourself

Ask only about product intent, user workflows, priority tradeoffs, risk tolerance, scope, and
architectural choices. Look up everything else (code paths, schemas, defaults, domain terms,
prior decisions) in `GLOSSARY.md`, `docs/adr/`, source, tests, and config first. A pending
lookup holds back only the questions that depend on it.

Use the host's structured question tool when it has one. The formats below then set what each
question must contain.

## Mode A: Clarify underspecified intent (confidence below 70%)

Use when the request lacks who benefits, why now, a concrete outcome, observable success
criteria, or binding constraints, or uses a broad label ("build a dashboard", "make it faster")
where you would otherwise invent assumptions.

1. **Open with an honest read:**

   ```text
   HYPOTHESIS: <one-sentence read of the underlying need>
   CONFIDENCE: <pct>% (missing: <exact unresolved intent gaps>)
   ```

2. **Ask one question per turn, with a guess the user can correct.** Never batch intent
   questions while the framing is still fuzzy:

   ```text
   Q: <one focused question>
   GUESS: <your tentative answer and brief reason, held lightly>
   ```

3. **Probe buzzword answers** ("scalable", "clean", "modern", "standard practice"):

   > *"If you didn't have to justify this to anyone, what behavior or outcome would you actually need?"*

4. **Stopping test.** Update your read and confidence after each reply. Stop once you can predict
   the user's answer to the next three follow-up questions.
5. **Stalled loop.** If 3 or more rounds pass without confidence clearly rising, stop. Say what
   foundational framing is missing and suggest `reframe` (`/reframe`, `$reframe`, or plain name
   if available) or resetting assumptions together.

Then move to Mode B if design choices remain open; otherwise go to the Statement of Intent.

## Mode B: Walk a design decision tree

Use when the user brings a concrete plan, architecture proposal, or tradeoff set (intent
confidence at least 70%), or after Mode A when design branches remain.

1. Map every unsettled decision and which upstream decisions it depends on.
2. Each round, ask the whole unsettled frontier: every decision whose prerequisites are settled
   and whose repository facts are verified. Never ask a downstream question in the same round as
   an unsettled prerequisite.
3. Number each decision (`Q1`, `Q2`, ...) and pair it with a recommendation that a plain `"yes"` adopts:

   ```text
   Q1 - <Decision title>: <Focused question and meaningful options>
   Recommended: <Concrete choice phrased so "yes" accepts it>
   ```

4. Wait for the replies, recompute the frontier, and repeat until zero open branches remain.

## Confirm the 6-line Statement of Intent

Summarize in the user's words using all six lines. `Explicitly out of scope` is mandatory.

```text
Statement of Intent:
- Outcome: <one line describing the concrete behavior or artifact>
- User: <one line naming who uses, operates, or benefits from it>
- Why now: <one line stating what changed or triggered this work>
- Success criteria: <one line defining observable proof that it worked>
- Binding constraints: <one line naming hard technical, cost, policy, or schedule limits>
- Explicitly out of scope: <one line naming what will NOT be built or changed>
```

Ask for explicit confirmation (`yes`, or corrections to any line). Do not treat passive or
delegated replies as approval:

- `"Whatever you think"` or `"up to you"`: present two concrete options for the unresolved trade and ask the user to pick.
- `"Sounds good"` or `"sure, let's go"`: ask a concrete binary check on the riskiest line (usually `Success criteria` or `Explicitly out of scope`) before accepting.
- Silence followed by `"okay, start"`: pause and ask which part felt off or missed their actual goal.

Fold in corrections and re-ask until you receive an explicit `"yes"`.

## Terminal stop rule

After the explicit `"yes"`, deliver the final Statement of Intent with the settled decisions,
then offer next steps without starting any of them:

- a formal implementation spec (`to-spec` if available);
- an intent note (such as `docs/intent/<topic>.md`), only if the user explicitly asks for one;
- tickets, once a spec exists (`/to-tickets`, `$to-tickets`, or plain name if available).

**Stop the turn there.** Do not edit repository files, write documents, run side-effecting
commands, or start implementation.

## Provenance

Adapted in part from `interview-me` in [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills)
(commit `e997ac5b9a74`, MIT, observed 2026-11-27).
