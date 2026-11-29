---
name: design-interview
description: "Interview the user through an underspecified idea or design tree before writing a spec or code. Explicit-only (/design-interview or $design-interview); read-only until confirmation. Not for writing a spec without interviewing (to-spec), framing vocabulary (reframe), decomposing specs into tickets (to-tickets), PR/diff review (review-pr), or non-interactive CI/scheduled runs."
disable-model-invocation: true
compatibility: "Requires a live, responsive interactive conversation and read-only access to repository files when verifying codebase facts. Optional read-only subagents can look up repo facts in parallel; otherwise read files directly. Refuses non-interactive CI, scheduled, or headless batch runs without guessing."
---

# Design interview

Run this workflow only when explicitly invoked via `/design-interview`, `$design-interview`, or `design-interview`. If selected implicitly without an explicit user invocation, stop without taking action and ask the user to invoke `design-interview` by name.

Keep the workspace strictly read-only throughout the interview: make no file edits, spec writes, or side-effecting calls until the user explicitly confirms the final summary, and even then stop the turn before downstream work begins.

## Interactivity and scope guard

This skill requires a live, responsive user who can answer follow-up questions across turns.

- **Non-interactive contexts:** Never run inside CI pipelines, scheduled tasks, background automation, or headless batch loops. If no live user can respond and requirements or design branches remain open, halt immediately, report the unresolved questions as a blocker, and exit without guessing.
- **Already-settled asks:** Skip the interview if the request is small, self-contained, and unambiguous (such as a single mechanical edit or read-only lookup), unless the user explicitly asks to pressure-test their design.

## Look up repository facts yourself

Separate discoverable facts from user decisions. Never ask the user about file locations, existing code paths, schemas, configuration defaults, domain terms, or prior architecture decisions when you can inspect the repository directly.

1. Check `GLOSSARY.md`, `docs/adr/`, relevant source files, schemas, tests, and config using read-only tools before asking questions.
2. When your harness supports read-only helper subagents, dispatch independent lookups in parallel instead of holding the whole session; otherwise read files directly in sequence.
3. Do not stall unrelated branches on a slow lookup: questions whose prerequisites do not depend on that pending lookup can enter the current round, while lookup-dependent questions wait until the facts return.
4. Reserve questions strictly for product intent, user workflows, priority tradeoffs, risk tolerance, scope boundaries, and architectural choices.

## Choose the interview rhythm by entry state

Inspect the user's opening prompt and immediate repo context, then select the matching mode. You may transition from Mode A into Mode B once core intent settles if design branches still need resolution.

### Mode A: Clarify underspecified intent (confidence below 70%)

Use Mode A when the request lacks key intent anchors (who benefits, why now, concrete outcome, observable success criteria, or binding constraints) or uses a broad convention label ("build a dashboard", "make it faster", "clean this up") where you would otherwise invent assumptions.

1. **Open with an honest read:** State your current interpretation in one sentence (`HYPOTHESIS`), give a calibrated `CONFIDENCE` percentage, and when confidence is under 70%, state the specific gap keeping it below 70% on the same line:

   ```text
   HYPOTHESIS: <one-sentence read of the underlying need>
   CONFIDENCE: <pct>% (missing: <exact unresolved intent gaps>)
   ```

2. **Ask one sharp question per turn with a guess:** Never batch multiple intent questions while problem framing is still fuzzy. Pair each single question with your best hypothesis and reasoning so the user can correct a concrete miss fast rather than drafting from blank space:

   ```text
   Q: <one focused question>
   GUESS: <your tentative answer and brief reason, held lightly>
   ```

   Stay visibly willing to be wrong so polite users feel comfortable pushing back instead of nodding along.

3. **Probe convention and buzzword answers:** When a reply relies on generic engineering labels ("scalable", "clean", "modern", "standard practice", "the way most apps work"), do not accept the buzzword at face value. Ask directly:

   > *"If you didn't have to justify this to anyone, what behavior or outcome would you actually need?"*

4. **Check the stopping test after each reply:** Update your read and confidence score after each user turn. Stop clarifying intent once you can truthfully answer **yes** to this check: can you predict the user's answer to the next three follow-up questions?
5. **Catch stalled loops early:** If 3 or more rounds pass without confidence clearly rising toward predictability, stop grinding. Tell the user what foundational framing still feels missing and suggest stepping back to re-examine the problem framing (recommend `reframe` via `/reframe`, `$reframe`, or plain name if available, or reset assumptions together).

Once intent passes the 3-question predictability test, move to Mode B if technical or structural design choices remain open; otherwise proceed straight to the Statement of Intent.

### Mode B: Walk a design decision tree

Use Mode B when the user brings a concrete plan, architecture proposal, or tradeoff set (intent confidence at least 70%), or after Mode A settles when implementation branches remain.

1. **Map open choices as a dependency tree:** Identify every decision that still lacks a settled answer and trace which downstream choices depend on which upstream branches.
2. **Collect only the unsettled frontier:** In each round, gather every decision whose prerequisites are already settled (and whose required repository facts are verified). Never ask a downstream question in the same round as an unsettled prerequisite it depends on.
3. **Present the whole frontier in one round:** Number every frontier decision (`Q1`, `Q2`, ...) and pair it with your recommended option phrased so that a plain `"yes"` adopts that recommendation:

   ```text
   Q1 - <Decision title>: <Focused question and meaningful options>
   Recommended: <Concrete choice phrased so "yes" accepts it>

   Q2 - <Decision title>: <Focused question and meaningful options>
   Recommended: <Concrete choice phrased so "yes" accepts it>
   ```

4. **Wait, recompute, and repeat:** Wait for the user's responses before advancing. Fold the settled choices into the tree, resolve any newly relevant codebase facts, recompute the newly unblocked frontier, and ask the next round until zero open branches remain.

## Confirm the 6-line Statement of Intent

When both core intent and any decision branches have settled with nothing silently assumed, summarize the shared understanding in the user's words using all six lines below. Keeping `Explicitly out of scope` is mandatory so silent scope assumptions cannot survive into planning or code.

```text
Statement of Intent:
- Outcome: <one line describing the concrete behavior or artifact>
- User: <one line naming who uses, operates, or benefits from it>
- Why now: <one line stating what changed or triggered this work>
- Success criteria: <one line defining observable proof that it worked>
- Binding constraints: <one line naming hard technical, cost, policy, or schedule limits>
- Explicitly out of scope: <one line naming what will NOT be built or changed>
```

Ask for explicit confirmation (`yes`, or corrections to any line).

**Reject hollow confirmations:** Do not treat passive, ambiguous, or delegated replies as approval:

- `"Whatever you think"` or `"up to you"`: present two concrete options for the unresolved trade and ask the user to pick.
- `"Sounds good"` or `"sure, let's go"`: ask a concrete binary check on the riskiest line (usually `Success criteria` or `Explicitly out of scope`) before accepting.
- Silence followed by `"okay, start"`: pause and ask which part felt off or missed their actual goal.

Fold every correction into an updated 6-line Statement of Intent and re-ask until you receive an explicit `"yes"`.

## Terminal stop rule

Once the user confirms the Statement of Intent with an explicit `"yes"`:

1. Deliver the final confirmed Statement of Intent (along with the settled decisions from any design-tree rounds).
2. Offer clear optional next steps without starting any of them:
   - turn the confirmed conversation into a formal implementation spec (`to-spec` if available, or draft a spec in a following turn),
   - persist an intent note (such as `docs/intent/<topic>.md` or a scratch note) only if the user explicitly asks to write one,
   - break down a finalized spec into tickets (suggest `to-tickets` via `/to-tickets`, `$to-tickets`, or plain name if available) once a spec exists.
3. **STOP THE TURN IMMEDIATELY.** Do not edit repository files, write intent or spec documents, run side-effecting commands, or start implementation in this turn. Hand control back to the user to choose the next step.

## Provenance

Original synthesis observed November 27, 2026, combining complementary methods from:

- `mattpocock/skills` (`https://github.com/mattpocock/skills`, `grilling` and `grill-me`, commit `bbadaa631c37`, MIT, observed 2026-11-27): dependency-tree frontier batching, `"yes"`-aligned defaults, and separating repo fact-finding from user decisions.
- `addyosmani/agent-skills` (`https://github.com/addyosmani/agent-skills`, `interview-me`, commit `e997ac5b9a74`, MIT, observed 2026-11-27): calibrated hypothesis/confidence opening, single-question guesses, convention/buzzword probing, 3-question predictability stopping check, 6-line Statement of Intent with explicit out-of-scope gate, hollow-yes rejection, and terminal stop rule.
- Recheck when either upstream interview skill updates or handoff targets change.
