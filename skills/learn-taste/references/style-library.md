# Promote a style pattern into a reference library

Read this when a visual, motion, or diagram pattern appears across reference cards and the
user may want it kept as a confirmed preference. It does not apply to engineering rules or to
a pattern seen on one card.

From `collect-reference` this reference accepts the candidate pattern, the supporting card
IDs, the stance, the target, and the user's own words. Without them, ask for what is missing
instead of inferring it.

## Find the destination

Locate the user's reference library from the task, the repository instructions, or the user.
Read its README and one existing preference file before writing. A library keeps confirmed
decisions in a `preferences/` folder and unconfirmed ideas outside it. If you cannot find a
library, report the candidate in the usual proposal fields and write nothing.

## Test the pattern

A pattern is ready to propose when all of these hold:

- Two or more cards support it, and you can cite each card by ID.
- It has a stance: `prefer` or `avoid`.
- It has a target (`applies`): the kind of work it governs, such as `web`, `film`, `diagram`,
  or a named project scope. Use values the destination library already uses.
- It stops somewhere. Name one case where it should not apply.

A single card, a mood, or your own inference stays an open proposal.

## Ask, then write

Show the user the candidate: the pattern in one sentence, stance, target, the supporting card
IDs, and the stop case. Write nothing to `preferences/` until the user confirms it in this
conversation. Confirmation of one candidate does not cover the others, and a request to save
"the lessons" does not confirm a pattern the user has not seen.

After confirmation, add one preference file in the library's format. Include the cited card
IDs, the stance, the target, the user's own wording when it adds meaning, and the confirmation
date. Then run the library's check command. If it has none, say so.

Keep project rules with the project. Put a preference in a project scope only when the user
names that scope, and take the scope name from the project's own docs instead of guessing it.

Done when the confirmed preference cites at least two existing cards, the library check ran
or is reported as not run, and every unconfirmed pattern is listed as open.
