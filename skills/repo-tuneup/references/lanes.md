# Lanes

Each lane is one prompt for one thread, with rules that go into the same brief. Copy both. Skills named
under "Helps" are optional, so mention only the ones that are installed.

Adapt the prompt and the rules before sending in these two cases. Then read the result once as if you were the
thread, and remove anything that still contradicts itself.

**Pull requests need approval first.** Keep the editing. Change "open a pull request" to "commit in your
worktree, then ask me before you push".

**`report-only`.** The thread measures today and proposes the rest:

- Change building, editing, tuning and opening pull requests to proposing.
- Ask for measured numbers from today, and an estimate, marked as one, of the time or money saved.
- `evals`: it may build and run cases in a temporary folder outside the checkout. It stops after confirming that
  they fail, and proposes the fixes. Keep only the rules about synthetic cases, sandboxes and paid calls.
- `tests`: drop the rule about breaking the code, and the sentence about CI time that didn't drop.
- `cost`: build nothing. Keep the step that tries to prove each idea wrong.
- `runtime`: build nothing and make no worktrees. Drop the rule about building ideas. Stop when two rounds in a
  row find no new idea with a measured baseline.
- End the prompt with "Report only. Don't change repository files or open pull requests. Keep notes and
  temporary files outside the checkout."

| Lane | Output | Order | Skip when |
| --- | --- | --- | --- |
| [history](#history) | Report and a command to approve | First | Every installed agent is confirmed to keep six months |
| [instructions](#instructions) | PR and a proposed diff | Early | No agent instruction files |
| [backlog](#backlog) | List, then approved closures | Early | Fewer than about five items older than a week |
| [angles](#angles) | Report | Early | Never |
| [slop](#slop) | Report | Middle | No source or test files |
| [compute](#compute) | PRs | Middle | Neither agent history nor check logs exist for this repository |
| [tool-calls](#tool-calls) | PRs | Middle | No agent history for this repository |
| [evals](#evals) | Eval set and PRs | Middle | Neither agent history nor written records of failures exist |
| [cost](#cost) | PRs | Middle | No deployed service, cloud bill, paid API or shared backend |
| [ci](#ci) | PRs | Last three | No automated checks |
| [tests](#tests) | One PR | Last three | No tests |
| [runtime](#runtime) | PRs | Last three | Nothing that runs, such as a docs-only repository |

## history

> Find the history settings for every coding agent I use, on every machine I use. I want each one to keep at
> least six months. Tell me what each one keeps today, how fast it grows, and whether my disk can hold six
> months. Then give me the exact change for each one, and wait for my yes before you edit any settings.

Rules:

- Find every settings folder, since one agent can have several accounts. Check the current docs or source for
  each default, and check whether project settings override it.
- Some agents never delete history, and some have a fixed limit with no setting. Say so plainly.
- Look for cleanup jobs that also delete history. Report them, and don't change them.
- After approval, back up each file, keep its other settings, and read the new value back.
- List machines you can't reach, with a command to run there.

## instructions

> Read every file that tells agents how to work here: the agent instruction files and everything they
> point to. Find rules that contradict each other, are out of date, are repeated, or can't be followed.
> For each one, quote the lines, say what an agent would get wrong, and say which line should win. Fix
> what is simply out of date. Where two rules truly conflict, leave both and ask me. Then make the files
> shorter and clearer without changing what the rules mean.

Rules:

- Check named owners, paths and commands against what exists.
- Read a file's history before you cut or restore text. An earlier edit may have dropped a condition by mistake,
  or removed a rule on purpose.
- Check unmerged branches as well as open pull requests for edits to the same files.
- Don't weaken safety, approval, privacy or cost rules to save words. Raise those as questions.
- Never edit instructions that apply to the whole machine. Propose a diff.

Helps: `prune-agent-context`, `agent-readiness`.

## backlog

> Review every open issue and pull request here against the current code, recent commits and closed items.
> Recommend closing anything that is fixed, a duplicate, stale, out of scope or too small to matter. Leave
> alone anything a maintainer touched in the last seven days. Before you close anything, show me the totals,
> the ones you're least sure about, and sample comments. After I approve, check each one again for new
> activity, close it with a short reason, and say it can be reopened. Finish with the open items I should
> look at first.

Rules:

- Closing and commenting need my approval, for issues and pull requests alike.
- Start with two lists: finished, replaced or cancelled on record, and old but still wanted. Recommend closing
  from the first. Rank the second by value.
- Check the repository's own records, such as plans, retros and infrastructure notes, for work that was
  cancelled or finished. Issue activity alone misses it.
- When one pull request replaces several bot updates, close those only after it merges.
- List items that wait only on an owner's decision separately, as least sure.
- With fewer than about 50 items, show the full list and work without subagents. Fetch in batches, and check the
  API limit first.

Helps: `repository-cleanup`.

## angles

> Tell me what I may not be seeing. Which directions would be really valuable to this project that I
> haven't considered? Form your own view first, then check it with strong models from other providers if I
> have allowed any. Rank the ideas. For each one, give the evidence, what would prove it wrong, and the
> smallest test. Say where the models disagreed. Report only. Don't change repository files or open pull
> requests.

Rules:

- Read the plans, open issues and rejected ideas first. Look at the live product as well as the docs.
- Use only the providers this brief allows. If there is only one, say that no outside check ran.
- Send the other models your list for one round of objections, and correct what they prove wrong.

Helps: `jedi-council`, `find-feature-opportunities`.

## slop

> Do a deep audit for low-value code. First, build a list of the junk that AI tools tend to add: tests that
> can't fail, wrappers that do nothing, comments that repeat the code, support for old versions nobody
> uses, handling for cases that can't happen, and the same logic written several times. Read every
> source and test file against that list. Then have a second agent try to prove that each finding is
> needed, checking config, entry points, build scripts, dynamic loading and outside users as well as
> imports. Count each line once. Don't change any code. Report the types, places, line counts and risk,
> and any real bugs you found.

Rules:

- Record which files were read, so a stopped run can continue and the coverage claim is true.
- Leave out generated, vendored and media files, and list what you left out.
- Bulk reading can go to a cheaper model this brief allows. Keep the judgment in this thread.

Helps: `audit-ai-code`, `delete-first`.

## compute

> Go through my agent history and check logs for this repository. Find where work was held up by CPU, memory
> or a queue for the machine. Work out how the code and our workflows could use less. Open pull requests for
> the wins, and rank them by size and by risk (high, medium or low). Start each description with "COMPUTE
> WIN".

Rules:

- Separate waiting for the machine from waiting for a person or a sleeping laptop.
- Never quote private transcript text in a commit or pull request.

Helps: `analyze-agent-history`, `harness-health`.

## tool-calls

> Go through my agent history for this repository and find the tool calls that were slow. How much time
> goes to waiting? What could be ten times faster? Open pull requests for the wins, and rank them by size
> and by risk (high, medium or low). Start each description with "TOOL CALL WIN".

Rules:

- Leave permission prompts and sleep out of the totals.
- Pass CI ideas to `ci`, and CPU, memory and queue ideas to `compute`.
- Never quote private transcript text in a commit or pull request.

Helps: `retro-agent-friction`.

## evals

> Go through my agent history and find the failures that keep happening. Turn about five frequent, costly ones
> into an eval that recreates each with the real skills, tools and instructions, in a setup that's easy to
> edit. Confirm that each case still fails the way it did in real use. Then improve this repository's
> instructions, skills and tools until the score stops rising for two rounds, or you reach the limit in this
> brief.

Rules:

- Keep some cases out of the tuning and run them only at the end. Otherwise the instructions may just learn
  this eval.
- Write synthetic cases. Transcripts are private and may hold secrets.
- Run cases in throwaway sandboxes that can't push, message or deploy.
- Use my subscription only. Paid model calls need my yes.
- For skills, tools and instructions that apply to the whole machine, test on copies and propose a diff.
- Keep one account and one model within each comparison.
- If another thread owns a file you want to change, send that thread the change and the case that proves it.

Helps: `agent-evals`.

## cost

> Find everything here that costs money or makes users wait: repeated database trips, queries that fetch
> too much, missing caches, large payloads, noisy logs, and jobs that run when nobody needs them. Check
> the real bills where you can, and ask me early if you can't see them. Before building anything, have a
> separate agent try to prove each idea wrong. Build only what survives. Open one small pull request per
> win, with numbers from before and after. Then ask a fresh agent what else could be trimmed, and stop when
> two rounds in a row find nothing worth shipping.

Rules:

- Changes to billing, auth, migrations or data deletion wait for my yes before you build them.
- Read bills only through access the repository documents. Some billing APIs charge per call, so ask first.
  Keep account numbers and billing exports out of commits and pull requests.
- Check for a migration in progress before you optimize something that's about to go away.
- Stay within the limit in this brief, even if the last round still found something. List what is left.

Helps: `cloud-ops-audit`, `postgres-investigate`.

## ci

> Our checks are too slow. Make them at least twice as fast, and aim for four times. Look for work to split,
> run in parallel, reuse or skip. Open a pull request for each win. Start each description with "CI WIN" and
> give the time before and after, the time and money saved over 30 days, and the risk (high, medium or low).
> Rank them for me, with big, low-risk wins first.

Rules:

- First find out where checks really run. On a shared machine, the cause may be load and not the checks.
- Never drop or weaken a required check to get a faster number.
- For paid runners, compare published prices and speeds only. Signing up is my decision.

Helps: `diagnose-ci-failures`.

## tests

> The tests here are slow, flaky and full of junk. Get a baseline first: total time, CI time, and how often
> checks fail for no good reason. Run the full suite up to ten times to find the flaky ones. Look through the
> last 30 days of failures for tests that caught real mistakes, and protect those. Mark every other test keep,
> trim or delete. Delete tests that can't fail, repeat what the types prove, test the framework, or check that
> a removed feature is still gone. Open one pull request with numbers from before and after. If CI time didn't
> drop, find out why.

Rules:

- Run passes one at a time and record the load with each. Stop after about an hour of passes, and report how
  many ran.
- Don't set a deletion target. When unsure, keep the test.
- Keep tests for security, privacy, data loss, public contracts and past regressions.
- Break the code on purpose in a few places to prove the remaining tests still catch it.

Helps: `tune-tests`.

## runtime

> Find the biggest performance win in this app. Treat a tenfold improvement as a hypothesis to test, not a
> fact. Look everywhere: startup, rendering, network, database, memory and background work. Question how it
> is built as well as how it is written. Measure what happens today before you propose anything. Give each
> promising idea its own agent and worktree to build it. Test bad conditions too: very large accounts, slow
> networks, old devices and dropped connections. Open pull requests for the wins, with measurements from before
> and after, and rank them by size and by risk (high, medium or low). When the easy ideas run out, look again
> from a different starting point. Stop when two rounds in a row find no new measured win.

Rules:

- Build up to three ideas at once, or fewer if this brief allows fewer subagents. Benchmark one at a time at a
  similar load.
- Stay within the limit in this brief, even if the last round still found something. List what is left.
- On a busy machine, prefer measures that load can't distort: bytes, requests, queries and renders.

Helps: `performance-prs`, `loop-engineering`.

For the coordinator, not the brief: some versions of this prompt invent a friend or an expert who already found
the win. An agent that can read the coordinator's thread can find out, and the invented claim can leak into
reports. This lane gives the real goal instead.
