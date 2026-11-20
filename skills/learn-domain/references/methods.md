# Why the method looks like this

The paper references below were pinned by research lane 2026-11-20 and not rechecked. Each
entry restates only the idea this skill relies on. Check the paper before quoting any result.

## Three passes over a new subject

Koesten et al. (2021) describe making sense of unfamiliar data in three activities: inspect,
engage with the content, and place it in context. This skill follows that order. Intake and
the source map inspect what exists. The glossary and primer engage with the content. The
questions place it in the context of the user's decisions and the experts who know the domain.

## Rank sources and separate proof from claim

A source can only prove what it has authority over. A standard or regulator defines terms and
limits. A vendor guide fixes its own product's settings. A practitioner post reports one
experience. Ranking by authority tells the reader which source wins a conflict. Writing what
each source proves and what it only claims stops a confident sentence in a weak source from
becoming a `Checked` fact. Conflicts stay visible as questions with a named answerer, because
a silent choice hides the risk from the person who owns the decision.

## Statuses

Four statuses keep the evidence level next to every claim. `Checked` needs a locator, since
"I read it somewhere in this source" cannot be rechecked. `Analysis` marks the agent's own
inference so a reader can challenge it. `Open` keeps unknowns in the primer instead of
letting the agent fill them from memory.

## Structured expert interviews

Structured interviews give every expert the same basic prompts, so the basics are never
skipped: entity meanings, ID rules, always-on filters, official metrics and newcomer
mistakes. The critical decision method (Klein and Hoffman; Reported: year and venue not
rechecked, so cite the method's original papers before quoting it) adds a second move: walk the
expert back through a real case they handled. Experts often recall in a specific case the
rules they cannot list in the abstract. Step 5 asks for real cases for this reason.

## Why domain knowledge is the hard part for agents

BEAVER (arXiv 2409.02038), BIRD (arXiv 2305.03111) and Spider 2.0 (arXiv 2411.07763) are
benchmarks for agents working on unfamiliar data. Together they point to external
knowledge, join keys and column mappings as the hard part. A glossary with units, a primer
of entities and processes, and explicit questions about IDs and filters target that gap.

## Why skipping experts is costly

Sambasivan et al. (CHI 2021) report that data problems compound downstream, and that
skipping domain experts is one way they start. The ranked question list exists so expert
time goes first to the questions that change decisions.

## What the checker cannot do

The checker enforces structure: every claim has a tag, every `Checked` item a locator, every
question a decision and evidence. It cannot tell whether a locator supports the claim, or
whether a source is honest. Spot-checking the highest-weight `Checked` items stays a manual
step.
