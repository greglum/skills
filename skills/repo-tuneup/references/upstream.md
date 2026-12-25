# Upstream lanes

Use these when the user contributes to a repository that other people maintain. The goal is better
contributions: more that matter, fewer review rounds, and less work for the maintainers.

## What changes from own mode

- **Every upstream lane is report only.** Lanes may read, and may write notes and test cases outside the checkout.
  They never push, open or close pull requests, open issues, comment, reply to reviews or contact maintainers.
- **One contribution at a time goes through `contribute-upstream`**, or the user's own process if there is one.
  These lanes hand it leads and checks. They don't replace its duplicate search, tests or approvals.
- **The project's rules win:** contribution guide, AI policy, limits on open pull requests, and what
  maintainers have asked for in reviews. If the project refuses AI-assisted work, stop and tell the user.
- Fixes to the user's own tools, notes and check scripts are proposals here. To build them, run own mode on the
  repository that holds them.

## Facts for step 1

Skip the bot, age and file counts, and the services and bills. Add these:

- How contributions run today: active threads, drafts, notes on maintainers, check scripts, and any limit the
  user set.
- The user's last 30 to 100 pull requests, or all of them if there are fewer: merged, closed or open, time to
  merge, and why reviewers asked for changes.
- The user's reviews of other people's pull requests. Many merged and almost none reviewed is worth telling them.
- **What limits the user now.** Use what you can observe: drafts that are ready but not opened, build time and
  queue, how often a review asks for changes, and time from opening to merge. Mark anything else unknown. Save
  these numbers with a date, so a later run can compare.

## Choose lanes

Start with the lanes that relieve the limit. More leads don't help when builds or reviews are the limit. They
make the queue longer.

| Lane | Start when | Skip when |
| --- | --- | --- |
| [angles](#angles) | Always | Never |
| [leads](#leads) | Good leads are the limit | Drafts are already waiting |
| [review-misses](#review-misses) | Reviews often ask for changes | Fewer than about eight reviews that did |
| [maintainers](#maintainers) | Maintainers are slow, ask for changes or close | Current notes already cover it |
| [footprint](#footprint) | Merged work is large, or maintainers ask for clean-ups | Fewer than about ten merged pull requests |
| [pipeline](#pipeline) | Drafts or open pull requests are piling up | None are waiting |
| `compute`, `tool-calls` | Builds or the machine are the limit | No agent history or check logs |

`compute` and `tool-calls` come from [lanes](lanes.md), with its `report-only` changes. Leave out the line that
passes CI ideas on. `history` covers the machine, so it still fits. Skip the other own lanes: those surfaces
belong to the maintainers.

**Owners:** notes on maintainers go to `maintainers`, check scripts to `review-misses`, the user's own tools to
`compute` or `tool-calls`, and drafts and open pull requests to `pipeline`. A thread that already works on one of
these keeps it.

**Order:** run `angles` before `leads`. Run lanes that build or time things one at a time.

Put these rules in the brief of every lane defined below:

- Report only. Don't push, open pull requests or issues, comment, contact maintainers, or change files in a
  shared checkout.
- Read the project's contribution guide first, and our notes on its maintainers if there are any: <paths>.
- Search open and closed pull requests and issues by symbol and file as well as by words. Give the numbers you
  checked.
- Separate what you measured from what you estimate, and say what you couldn't confirm.

## angles

> Which high-value directions are my contributions to this project missing? Read its roadmap, recent releases,
> busiest issues, and the work its most active maintainers merge. Compare that with what I have contributed in
> the last <8> weeks. Form your own view first, then check it with models from other providers if this brief
> allows any. Give me up to five directions, ranked by value to the project's users. For each, give the
> evidence, who already works on it, why a maintainer would want it from me, what would prove it wrong, and
> the smallest first contribution. If my history shows something I should stop doing, name it.

Rules:

- Value means users, data safety, or time saved on common work. The number of pull requests isn't value.
- Say which directions need a maintainer's agreement before any code.
- Give the outside model the evidence before your ranking. Then send it your ranking for one round of objections.
  If only one provider is allowed, say that no outside check ran.

## review-misses

> Read the reviews of my drafts and pull requests that asked for changes. Group them by cause. Find the causes
> that are frequent, costly and possible to catch before review. Turn five to ten of them into cases: the
> exact earlier commit, the defect, and how to tell whether a check finds it. Then write the shortest pre-
> review check that finds them. Test it on cases you kept out while writing it, and on changes that passed
> review, so I can see its false alarms. Compare it with what I use now.

Rules:

- Try the new check on past work before you propose it, and be ready to drop it. A check that sounds right may flag
  good and bad changes alike, or do no better than the current one.
- Look for defects the reader noticed but filed as a note because older code does the same.
- Say how many times each case ran. List every path the build needs, so a missing one doesn't void a run.
- Pin each case to the commit that was reviewed. Hide the review, the fix and later history from the agent
  being tested.
- Export each case to a throwaway folder with no remote and no sign-ins. Use my subscription only. Paid model
  calls need my yes.
- Include clean changes. A check that flags everything finds every bug.
- Report defects found, false alarms, and time for each check. With few cases, give counts, not percentages.
- Prefer a script or an existing check to more instruction text. Propose the change to me, or to the thread in
  this brief that owns my check scripts.

Helps: `agent-evals`, `retro-verification`.

## maintainers

> Read the maintainers' reviews and comments on my last <30> pull requests, and on a few similar ones from
> other people. Tell me what they ask for, what they reject, and what they merge quickly. Compare that with my
> notes and check scripts, or draft first notes if I have none. List the rules that are missing, wrong or out
> of date, each with links and dates.

Rules:

- One comment is an example. Call it a rule only if a maintainer states it as one or it happens repeatedly.
- Write about the work, not the person. Keep the notes to public technical feedback.

## footprint

> Audit the code I have already had merged into this project, starting with the last <30> pull requests. Find
> what I left behind that a maintainer has to carry: repeated logic, tests that can't fail or repeat another
> test, handling for cases that can't happen, comments that repeat the code, and fixes placed beside shared
> code when they belonged in it. Have a second agent try to prove that each finding is needed. Report real
> bugs first, then the few clean-ups worth a maintainer's time.

Rules:

- Look only at lines my pull requests added, and check that they still exist.
- Save which pull requests you have read, so a stopped run can continue.
- Several small clean-up pull requests cost maintainers more than they save. Suggest one, or none.

Helps: `audit-ai-code`.

## leads

> Find correctness bugs and speed problems in this project that real users would hit. Reproduce each one
> through a public entry point on the current default branch. Rank them by harm and by how many users they
> affect. Stop at <5> confirmed leads.

Rules:

- Stop at the number in this brief. Leads go out of date and other people fix them.
- Reproduce in your own scratch copy, never in a shared checkout.
- Report a possible security problem to me only, with a link to the project's private reporting instructions.
  Don't contact anyone about it.
- For a bug in a release candidate, read the release's vote or test thread first. If it is already
  raised there, say so and give me your measured reproduction. Don't post it.
- Drop a lead if an open pull request covers it or maintainers already declined it. Give the link.

Helps: `find-bug-variants`, `performance-prs`.

## pipeline

> Go through every draft, branch and open pull request of mine for this project. For each, say what it waits
> for, how long it has waited, and whether it still applies to the current default branch. Tell me which to
> finish, park or drop, and which single change to the process would remove the most waiting.

Rules:

- If an approved draft is risky and hasn't been opened, consider suggesting one more review by an agent that hasn't
  seen the first.
- Check the active threads in this brief first. A branch that another thread is working on isn't stale.
- Say who can act next: me, a maintainer, a machine or nobody.
- Don't rebase, push or delete anything.

## Close the run

In place of the pull request list in step 6, give the user the ranked directions, confirmed leads, proposed
changes to notes and checks, and drafts to finish or drop. Say where the step 1 numbers are saved. The proof
comes later: compare review rounds, first reviews passed and time to merge over the next 20 or so contributions.
