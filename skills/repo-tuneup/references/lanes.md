# Lanes

Each lane is one prompt for one thread, paired with rules that go into the same brief. Copy both,
plus the shared audit rules below or the shared edit rules in [brief](brief.md). Skills listed under
"Helps" are optional; mention only the ones installed.

Adapt the prompt and rules before sending when needed, then read the result once as the thread and
remove any contradiction:

- **Pull requests need approval first:** keep editing, and change "open a pull request" to "commit
  in your worktree, then ask before pushing".
- **`report-only`:** change editing, tuning and opening pull requests to proposing; ask for
  measured baselines from today plus labeled estimates; drop shared edit rules and any rule that
  mutates the repo, plants faults or builds candidate fixes; end with "Report only. Do not change
  repository files or open pull requests. Keep notes and temporary files outside the checkout."

| Lane | Output | Skip when |
| --- | --- | --- |
| [states](#states) | Report | No meaningful state or lifecycle |
| [races](#races) | Report | No mutable state or repeatable side effects |
| [recovery](#recovery) | Report | No operation crosses independently committed effects |
| [deploy](#deploy) | Report | No versioned data, APIs or independently released consumers |
| [silent-failures](#silent-failures) | Report | No executable user or operator flows |
| [truth](#truth) | Report | No duplicated or independently derived facts |
| [history](#history) | Report + command | Retention is already confirmed across accessible agents |
| [instructions](#instructions) | PR + diff | No agent instruction files |
| [backlog](#backlog) | List + recommendations | Fewer than about five items older than a week |
| [angles](#angles) | Report | Never |
| [slop](#slop) | Report | No source or test files |
| [compute](#compute) | PRs | Neither agent history nor check logs exist for this repo |
| [tool-calls](#tool-calls) | PRs | No agent history for this repo |
| [evals](#evals) | Eval set + PRs | Neither agent history nor written failure records exist |
| [cost](#cost) | PRs | No deployed service, cloud bill, paid API or shared backend |
| [ci](#ci) | PRs | No automated checks |
| [tests](#tests) | One PR | No tests |
| [runtime](#runtime) | PRs | Nothing executable (such as a docs-only repo) |

---

## Reliability audits (read-only)

Include these shared rules in every reliability audit brief:

- Report only. Do not change repository files or open pull requests.
- Audit the pinned revision from the brief.
- Return each candidate finding with `file:line`, the trigger sequence, the harm and the guard you
  checked, so the coordinator can route it to an independent challenger. When running standalone,
  arrange an independent challenge if authorized; never challenge your own findings. An unsuccessful
  reproduction alone cannot disprove a finding; require blocking evidence to mark one disproved. If
  no independent challenger is available, mark findings unresolved and report the review as blocked.
- Use disposable local fixtures or explicitly authorized staging for reproduction. Never trigger
  real payments, messages or destructive operations.
- Distinguish skipped, blocked, unresolved and no findings. Report actual coverage when history or
  evidence is limited.

### states

> Find every implicit state machine in this codebase: status spread across booleans, nullable
> fields, timestamps and strings. Then list the unwritten rules the code assumes are always true
> (for example, "an order has at most one successful payment"). For each, show what was intended,
> what the data model actually allows, and where it is enforced: database, types, app code or
> nowhere. Show the reachable impossible states with the exact path that gets there, and propose
> the smallest change that makes each bad state impossible.

Rules:

- A representable state is not automatically reachable. Prove a real entry point and path past
  existing guards.
- Route duplicated business facts to `truth` and cross-system crash gaps to `recovery`.

Helps: `state-machine-audit`, `domain-modeling`.

### races

> Assume every request, webhook and background job runs twice, and that two copies run at the exact
> same moment. Find every write that would duplicate, overwrite or lose data. Outline the failing
> test for each before proposing a fix. Prefer database or storage constraints over checks in
> application code. Rank findings by damage, not by likelihood.

Rules:

- Include timeouts after a successful write, lost acknowledgements, delayed retries and reordered
  delivery.
- Show the exact interleaving that corrupts or duplicates state.

Helps: `state-machine-audit`, `property-testing`, `postgres-investigate`.

### recovery

> Find every operation that changes more than one system (database, queue, payment provider, email,
> cache, external API). For each gap between steps, assume the process dies right there. Show what
> state is left behind, who notices, and how it recovers. Flag every case where the answer is
> "nobody" or "manually".

Rules:

- A database transaction cannot undo an external side effect. Check what happens when the external
  call succeeds and the process dies before local confirmation.
- Check whether retries are idempotent and whether reconciliation jobs actually exist and run.

Helps: `state-machine-audit`, `review-integration`.

### deploy

> Inspect the last 20 migrations and API changes (or all if fewer). Assume old and new code run
> side by side for an hour, then we roll back. What breaks? Check locks on large tables, dropped or
> renamed columns, queued jobs with old payloads and old clients talking to new servers. List the
> failure patterns that should become a CI check.

Rules:

- Rollback must handle newly written data: check old readers and consumers against records and
  messages written by the new version.
- Report the exact commit range inspected.

Helps: `deprecation-and-migration`, `review-integration`, `postgres-investigate`.

### silent-failures

> Take the 10 most important user or operator flows (or all if fewer). For each, list the ways it
> can fail without an error, alert or log someone would notice. Show how to reproduce each failure
> safely in local or staging and what signal currently fires. If nothing fires, propose the one
> alert that would have caught it.

Rules:

- A log line does not prove detection. Trace whether an actionable signal reaches someone who can
  act; mark unavailable monitoring config as unknown.
- Watch for swallowed exceptions, empty fallbacks, silent partial drops and jobs that stop running
  without alerting.

Helps: `observability-and-instrumentation`, `diagnosing-bugs`.

### truth

> Find every fact stored or calculated in more than one place. For each, name the authoritative
> owner, the copies, how they sync and what happens when they disagree. Show real, observed
> disagreements first and theoretical ones last.

Rules:

- Temporary disagreement may be intentional. Check documented consistency windows, caches,
  snapshots and historical records before reporting drift.
- Propose deleting redundant storage or deriving from one owner before adding sync code.

Helps: `domain-modeling`, `reconcile-metric`.

---

## Improvement and benchmark lanes

### history

> Check the history retention settings for every accessible coding agent I use. Report what each one
> keeps today, how fast it grows and whether disk space supports keeping six months (or the target
> specified in the brief). Give the exact change for each setting and wait for user approval before
> editing any settings file.

Rules:

- Check every accessible settings folder (one agent can have multiple accounts) and check whether
  project settings override defaults.
- State plainly when an agent never deletes history or has a fixed limit with no setting.
- Report cleanup jobs that delete history without changing them.
- After approval, back up each file, preserve other settings and read the new value back.
- List unreachable environments with the command to run there.

### instructions

> Read every file that tells agents how to work here: agent instruction files and everything they
> link to. Find rules that contradict each other, are out of date, are repeated or cannot be
> followed. For each, quote the lines, explain what an agent would get wrong and say which line
> should win. Fix what is clearly out of date. Where two rules truly conflict, leave both and ask
> the user. Then make the files shorter and clearer without changing what the rules mean.

Rules:

- Verify named owners, paths and commands against the current repository.
- Check file history before cutting or restoring text so intentional edits are not undone.
- Check unmerged branches and open PRs for overlapping edits to the same files.
- Never weaken safety, approval, privacy or cost rules to save words; raise them as questions.
- When a rule attributes a decision to the user, verify it in accessible commits, PRs or history;
  if missing or narrower, leave it and ask.
- Update linked files when a rule changes. Get a separate review for permission rules.
- Never edit machine-wide instructions directly; propose a diff.

Helps: `prune-agent-context`, `agent-readiness`.

### backlog

> Review open issues and pull requests against the current code, recent commits and closed items.
> Recommend closing anything that is fixed, a duplicate, stale, out of scope or too small to matter.
> Leave alone anything touched by a maintainer in the last seven days. Show totals, least-sure
> items and sample comments before closing anything. After user approval, recheck each item for new
> activity, close with a short reason and note that it can be reopened. Finish with the open items
> to look at first.

Rules:

- Closing and commenting always need user approval. Age or inactivity alone is not enough to close.
- Split findings into (a) finished, replaced or cancelled on record and (b) old but still wanted,
  ranked by value. Check repo plans, retros and notes, not just issue comments.
- Close superseded bot PRs only after the replacement merges.
- After closing an item, check docs for stale references to its number.
- List items waiting only on an owner decision separately as least sure.

Helps: `repository-cleanup`.

### angles

> Tell the user what they may not be seeing. Which high-value directions for this project have not
> been considered? Form your own view first, then challenge it with strong models from other
> providers if this brief allows any. Rank the ideas. For each, give the evidence, what would prove
> it wrong and the smallest test. Note where models disagreed. Report only. Do not change repository
> files or open pull requests.

Rules:

- Read plans, open issues, rejected ideas and the live product before forming a view.
- Use only providers allowed in this brief; if only one is available, say no outside check ran.
- Run one round of objections with outside models and correct anything they disprove.

Helps: `jedi-council`, `find-feature-opportunities`.

### slop

> Audit the codebase for low-value code: tests that cannot fail, no-op wrappers, comments that
> repeat the code, dead compatibility shims, handling for unreachable cases and duplicated logic.
> Read source and test files against that list. Have a second agent try to prove each finding is
> needed, checking config, entry points, build scripts, dynamic loading and external callers as
> well as imports. Count each line once. Report only: types, locations, line counts, risk and any
> real bugs found.

Rules:

- Record which files were read so coverage claims are true and a stopped run can resume.
- Exclude generated, vendored and media files and list what was excluded.
- Route duplicated business facts to `truth` and allegedly impossible branches to `states`.
- Look for indirect callers such as file globs and documented manual commands. Before combining
  similar code, check whether independent verification or separate loading requires both copies.
- Check that no proposed deletion removes the copy another finding relies on.
- If another model family is allowed and budget permits, have it audit a sample and report what it
  caught that you missed.

Helps: `audit-ai-code`, `delete-first`.

### compute

> Review agent history and check logs for this repository to find where work waited on CPU, memory,
> disk or local queues. Propose or open pull requests for clear wins that reduce resource use,
> ranked by impact and risk (high, medium or low) with before/after measurements.

Rules:

- Separate waiting on the machine from waiting on a person or a sleeping laptop.
- Measure reclaimable VM and cache space. Propose cleanup and wait for user approval. Never clean
  shared caches while checks are running.
- Never quote private transcript text in a commit or pull request.

Helps: `analyze-agent-history`, `harness-health`.

### tool-calls

> Review agent history for this repository to find slow or repetitive tool calls. Measure how much
> time goes to waiting and find the changes that cut it sharply. Open pull requests for clear wins,
> ranked by impact and risk (high, medium or low) with before/after measurements.

Rules:

- Exclude permission prompts and idle sleep from totals.
- Route CI ideas to `ci` and CPU, memory or queue ideas to `compute`.
- Never quote private transcript text in a commit or pull request.

Helps: `retro-agent-friction`.

### evals

> Review agent history and failure records for this repository to find recurring, costly failures.
> Turn the clearest ones into a lightweight, editable eval that recreates each failure with real
> skills, tools and instructions. Confirm each case still fails as it did in real use. Then improve
> this repository's instructions, skills and tools until the score stops rising for two rounds or the
> brief limit is reached.

Rules:

- Split off held-out cases before tuning. Run them once to confirm the failure and grader, then
  freeze the candidate before the final holdout run to check for overfitting. Do not tune against
  held-out cases or write case-specific fix prescriptions for them before recording that score; if
  holdout results drive further changes, use a fresh holdout for the next final score.
- Write synthetic cases; never copy raw private transcripts or secrets.
- Run cases in throwaway sandboxes that cannot push, message or deploy; prove isolation with a
  harmless test first.
- Read traces before trusting a grader, and have another agent review graders before quoting scores.
- Report non-reproducing failures as not reproduced, with no fix.
- When changing a guard or hook, test old vs new on random inputs too and inspect every difference.
- Use existing subscriptions only; paid model calls need approval. Keep one account and model per
  comparison.
- Propose diffs for machine-wide files; hand changes for another lane's surface to that lane.

Helps: `agent-evals`.

### cost

> Find what costs money or wastes resources: work or payloads whose output nobody consumes, repeated
> database trips, over-fetching queries, noisy logs and unneeded scheduled jobs. Check real bills
> where authorized, and ask early if you cannot see them. Before building anything, have a separate
> agent try to prove each idea wrong. Build only what survives. Open one small pull request per win
> with before/after numbers, then do one fresh check for remaining wins and stop when two rounds
> find nothing worth shipping.

Rules:

- Changes to billing, auth, migrations or data deletion wait for user approval before building.
- Read bills only through documented access; ask before calling paid billing APIs. Keep account
  numbers and raw exports out of commits and PRs.
- Remove unused or repeated work and fix slow queries first; add caching only when measurements show
  reuse pays after misses, refreshes and invalidation with correct results.
- Check for active migrations before optimizing code that is about to be replaced.
- Route correctness risks involving caches, jobs or writes to the matching reliability audit.

Helps: `cloud-ops-audit`, `postgres-investigate`.

### ci

> Measure where CI time goes on the critical path. First cut jobs, steps and artifacts nobody
> consumes and hoist setup repeated across jobs; then look for work to skip safely, split, run in
> parallel or cache. Open a pull request for each win with time before and after, estimated 30-day
> savings and risk (high, medium or low), ranked with large, low-risk wins first.

Rules:

- Check where checks actually run; on a shared machine, slowness may be load rather than CI config.
- Never drop or weaken a required check for a faster number.
- Before calling a check redundant, plant a fault it catches and prove another check catches it too.
- Check history for earlier attempts at the same optimization and why they were reverted.
- Compare paid runners using published prices and speeds only; signing up is the user's decision.

Helps: `diagnose-ci-failures`.

### tests

> Audit the test suite for speed, flakiness and low-value tests. Get a baseline first: total time,
> CI time and recent failure history. Run repeated passes to surface flakes, and inspect the last
> 30 days of failures to protect tests that caught real bugs. Mark remaining tests keep, trim or
> delete (removing tests that cannot fail, only repeat type checks, test the framework or check
> already-removed features). Open one pull request with before/after numbers; if CI time did not
> drop, explain why.

Rules:

- Run passes one at a time, record machine load with each, stop after about an hour and report how
  many ran.
- Never set a deletion quota. When unsure, keep the test.
- Before deleting a duplicate, break the code it covers and confirm another test fails.
- Preserve security, privacy, data-loss, public-contract and regression coverage.
- Break the code in a few other places after cleanup to confirm remaining tests still catch faults.
- Check whether tests inherit host state (user config, environment variables or global hooks) and
  isolate unintended inputs in fixtures. Identify which job sets the CI critical path, and do not
  count a local-only saving as a CI saving.

Helps: `tune-tests`.

### runtime

> Measure today's baseline across startup, rendering, network, database, memory and background work
> under real user flows and harsh conditions (large datasets, slow networks, constrained devices and
> dropped connections), testing whether a major speedup (up to tenfold) exists while also reporting
> strong smaller wins. Finding none is a valid result. Do a quick coverage scan, then focus deep
> work on the largest bottlenecks: trace all work on the hot path and who consumes each result
> (including side effects, metrics and external readers). In order: remove work nobody consumes,
> hoist once-only work out of loops, defer work nobody is waiting on, then optimize what remains.
> Question architecture as well as code. Open pull requests for proven wins with before/after
> measurements, ranked by impact, risk (high, medium or low) and user reach.

Rules:

- Isolate competing prototypes and benchmark one at a time at comparable load. Verify equivalent
  outputs. If timings drift, alternate baseline and candidate runs and report the spread.
- No number, no claim. Rank candidates by load-independent counts (bytes, requests, queries,
  renders) first, then time the winners. Treat one optimization round as one hypothesis checked.
- For the top hot paths, estimate a defensible hardware or protocol floor (bandwidth, round trips,
  cores or cycles) or target frame budget, label assumptions clearly, and report before and after
  measurements against the estimate or target. A frame budget is a target, not a physical limit. If
  no defensible estimate exists, say why. Iterate past the first working speedup while gains exceed
  run-to-run variation; stop after two flat rounds, on reaching the practical bound, or at the brief
  limit.
- Send any deferred write to `recovery` for a crash and durability check before shipping.
- Exercise a feature as a real user before optimizing it; it may already be broken.
- Measure production-like builds and first-time user flows, not just warm test fixtures.
- Name the specific user action that got faster; a micro-saving in isolation is not an app win.

Helps: `performance-prs`, `loop-engineering`.
