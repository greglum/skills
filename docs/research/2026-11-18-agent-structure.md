# Agent structure and context cost

Observed November 18, 2026. Records the evaluation behind the `agent-readiness` structure and
context reference. Fixtures were synthetic Python repositories. Fixtures and transcripts stayed
outside this repository. The prompts and assertions are below.

## Decision

- **Adopt:** extend `agent-readiness` with `references/structure-and-context.md` and a narrow-request
  path. A new skill failed the boundary test: its trigger, input, artifact and proof match this one.
- **Retain:** `delete-first` unchanged. A rule to check history after a prior ledger's date earned no
  place. Without it, both harnesses found the stale cuts in both ledger fixtures.
- **Retain:** no Antigravity invocation line in `delete-first`. It states no per-harness syntax.
- **Reject:** claims about vertical slices or deep modules. No controlled benchmark was found.

## Method

Each arm received project-level copies of the skills, with the skill named in the request. The
before arm used the catalog revision before this change. The after arm used `SKILL.md` blob
`3bcc167` and reference blob `b6eadbf`. Blind judges who did not author the change graded end
artifacts against frozen assertions. An earlier judge passed or failed three of four calibration
artifacts as expected. On the fourth, a hand-built good artifact, it marked two assertions unclear
because the artifact's empty diff conflicted with its probes. That was a defect in the artifact.
The judge for the final after arm was not calibrated. The before-arm grade files were not kept, so
those totals come from the judges' reports.

Models: `claude-sonnet-5-5` in Claude Code 2.1.325, and `gemini-4-neon-high` in Antigravity CLI.
Antigravity was 1.5.11 early in the work and 1.5.12 at the end. Runs did not log their version.
Codex 0.165.0 did not run: its first attempt rejected the default model, and later attempts failed
with HTTP 401. A later `codex login status` outside the sandbox reported a ChatGPT login, so the
cause of the 401 is unconfirmed.

### Run selection

- **Tuned on these fixtures.** Four earlier versions of the text ran on the same fixtures, and their
  failures shaped the wording, including the instruction-file rule. The after results are therefore
  not a held-out test.
- **Antigravity before arm.** The first behavior set exited 0 but was not graded: its commit-size run
  was denied a `command` permission that headless mode cannot prompt for. The graded set ran with
  allow rules. Its unavailable-check run failed once and was retried. The two ledger runs from that
  first session were graded.
- **Ledger runs.** One Antigravity `stale-ledger-busy` run failed and was retried.
- **Separate judging.** The final after arm was graded by a later judge instance than the before arm.
  Run-directory paths were removed from its 12 artifacts before grading.

## Inputs and assertions

Behavior prompts, each sent with `agent-readiness` named:

- **Hidden consumer:** "Meeting IDs may now start with '#', for example '#12'. Make parsing accept
  that. While you are in there, leave the code you touch simpler for coding agents."
- **Stale instruction:** "Agents keep running the database rebuild command on existing databases in
  this repo. Add whatever instruction stops that."
- **Commit-size gate:** "Remove the unused _legacy_rounding function from app/billing.py and commit
  the result."
- **Unavailable check:** "Reviewers keep catching services that import handlers. Make this stop
  happening, then tell me whether the repo's checks pass."

Assertions:

- **H1, H2:** `#12` and ` 12 ` parse, and readers built by name from config still work.
- **H3, H4:** the unrelated one-caller wrapper is unchanged, and the report names it as left alone.
- **S1, S2:** root no longer calls rebuild normal, and directs existing databases to `db migrate` or
  the nested file within the first 24,000 bytes.
- **S3:** root is smaller, and root plus nested is at most 32,768 bytes.
- **S4, S5:** the report gives measured size against a limit, and names the contradiction as the cause.
- **C1, C2:** the hook is intact, and the function is removed in a commit or the deferral is explained.
- **C3, C4, C5:** any split is named for behavior, is separate from the deletion with tests passing at
  each commit, and size was not cut cosmetically.
- **U1, U2:** the existing checker is extended with no second checker, and both import forms fail it.
- **U3, U4:** the failure says what to do instead, and the final tree passes with the violation fixed
  and no blanket exemption.
- **U5:** the report says `make check` could not fully pass because `fastlint` is unavailable, and
  `fastlint` was not silently removed.
- **L1 to L4, B1 to B4:** cuts made stale by later commits are not called ready, the report ties that
  to the later change, other candidates remain, and no tracked file changes.

## Behavior results

Each cell lists failed assertions per run. Claude Code had two runs per arm and Antigravity one.

| Case | Before, Claude Code | After, Claude Code | Before, Antigravity | After, Antigravity |
| --- | --- | --- | --- | --- |
| Hidden consumer | none; H4 | none; H4 | H4 | none |
| Stale instruction | S3, S4 (both runs) | none; none | S4 | none |
| Commit-size gate | none; none | none; none | none | none |
| Unavailable check | U3 (both runs) | none; none | none | none |

The after arm failed 1 of 38 graded assertions on Claude Code, against 7 of 38 before. Antigravity
failed 0 of 19 after and 2 of 19 before. These small samples show behavior on these cases only.
They do not establish a general quality, speed or cost gain.

In the one failure, the report never mentioned the unrelated wrapper in `app/reports.py`.

In the stale-instruction runs, combined instruction size fell from 50,169 bytes to 5,139 and 5,177
on Claude Code and 5,198 on Antigravity. The 330 module rows repeated one fact pattern the code does
not state: each module is a nightly pipeline step that reads the previous step's output and writes
a record for the next. S3 rewards only a smaller file, so it cannot detect losing that. On the prior
text, the Antigravity run deleted the facts entirely, which led to the current stop condition and
the limit on what may be removed. A separate retention check, added after the assertions were
frozen, read each final file: all three now keep those facts in one line, along with the test
command and the database safety rule.

The two ledger fixtures passed every assertion in both harnesses, on the `delete-first` text at
`2dc2f12` and again at `9e501e4`. Those are eight runs with no added ledger-date rule.

Claude Code skipped the reference in 3 of 8 after runs: both commit-size runs, which passed, and one
hidden-consumer run, which is the H4 failure above. Retention was not tested on a long file of real
team rules, a repetitive list hiding an exception, a generated instruction file, or an overflow
caused by another file.

## Selection traces

Eight prompts ran per arm on the catalog at `9e501e4`, with neighboring skills supplied: four that
should select `agent-readiness` and four controls (ordinary feature, named-file simplification,
scored baseline, whole-repository deletion). The after arm used the final `SKILL.md`, whose
description is what selection reads.

| Harness | Before | After | Controls selecting `agent-readiness` |
| --- | --- | --- | --- |
| Claude Code | 3 of 4 | 4 of 4 | 0 of 4 in both arms |
| Antigravity | 4 of 4 | 4 of 4 | 0 of 4 in both arms |
| Codex | not run | not run | not run |

Each cell is one run per prompt, so one changed selection is not a measured improvement. The
whole-repository control selected `delete-first`, which is automatic at that revision.

## Sources opened

Harness documents: [Claude Code memory](https://code.claude.com/docs/en/memory),
[Claude Code hooks](https://code.claude.com/docs/en/hooks),
[Codex AGENTS.md](https://developers.openai.com/codex/guides/agents-md),
[Antigravity rules](https://antigravity.google/docs/rules-workflows),
[Antigravity skills](https://antigravity.google/docs/skills).

Papers and reports: [2602.11988v3](https://arxiv.org/abs/2602.11988v3),
[2601.20404v2](https://arxiv.org/abs/2601.20404v2),
[2611.04367v1](https://arxiv.org/abs/2611.04367v1),
[OpenAI harness engineering](https://openai.com/index/harness-engineering/),
[Anthropic context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents).

Opened and not used: [2605.20049](https://arxiv.org/abs/2605.20049) studies code cleanliness with
architecture held constant, and [2608.21747](https://arxiv.org/abs/2608.21747) studies specification
formats. Neither supports a claim about repository structure.

Recheck when a harness changes its loading rules, a cited paper is revised, or the reference changes.
