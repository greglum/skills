# Skill evaluation protocol

Use this protocol to compare an existing skill snapshot with a staged candidate. Keep the
workspace outside the repository unless the user asks to retain artifacts.

## Contents

- [Workspace](#workspace)
- [Behavioral cases](#behavioral-cases)
- [Isolation](#isolation)
- [Grading](#grading)
- [Adaptive trigger evaluation](#adaptive-trigger-evaluation)
- [Human review and retention](#human-review-and-retention)

## Workspace

Create a unique directory below the operating system's temporary directory:

```text
harden-skill/<target>-<timestamp>/
├── manifest.json
├── baseline-manifest.json
├── candidate-manifest.json
├── baseline/                        # repo-shaped selected-path bundle
│   └── <canonical-repo-relative-skill-path>/
├── candidate/                       # repo-shaped copy edited in isolation
│   └── <canonical-repo-relative-skill-path>/
├── cases/
│   ├── case-01/
│   │   ├── prompt.md
│   │   ├── inputs/
│   │   ├── baseline/{outputs,transcript,grading.json,timing.json}
│   │   └── candidate/{outputs,transcript,grading.json,timing.json}
│   └── ...
├── triggers/queries.json
└── benchmark.json
```

Record canonical and wrapper paths, baseline file states, harness/model settings, permissions,
validator commands, artifact-retention policy, and timestamps in `manifest.json`. Treat
transcripts as potentially sensitive and never commit them by default. Both bundle roots mirror
the selected repository-relative paths exactly; the final directory of the canonical skill path
must remain identical to the frontmatter `name`, because generic snapshot directory names make
valid skills fail directory-parity checks.

## Behavioral cases

Start with three realistic cases:

1. the common path that exercises the skill's main promise;
2. a boundary or malformed input that tests refusal, recovery, or safe failure;
3. an ambiguity or adjacent-domain case that tests a consequential decision.

Use two only when each run is materially expensive, such as a deployment, long external
job, or paid high-volume call. State the cost reason. A `full benchmark` may add cases, but
case variety matters more than count.

When extending an existing suite, keep proven regression cases separate from capability
cases that probe remaining weaknesses. Report both groups separately. A high regression
pass rate is useful preservation evidence; add harder capability cases without discarding
those checks or imposing a universal target pass rate. Freeze each comparison's cases;
changes to cases or graders require rerunning both arms and the no-skill control.

For every case, write the user-like prompt, fixed inputs, expected outcome, and checkable
assertions before comparing outputs. Fix the noise bar (the smallest difference that counts)
and the apply gate under Grading before the first run. Remove trivial assertions that add
no evidence. Keep required safety and regression assertions even when both versions pass,
but exclude those shared passes from claims of added value.

**Single-requirement cases and boundary pairs:** Give each behavioral case one independent
requirement and cite the tested requirement and source section. Avoid bundling multiple
unrelated requirements into one case: independent failure odds multiply across checks,
hiding which rule broke and letting one expected-failure mark mask unrelated checks. Merge
duplicate cases that test the same requirement in the same scenario (keeping the shorter
turn history and the union of assertions), and lift rules that govern every reply once into
suite-wide expectations. When a rule uses a condition such as `"only after"` or `"unless"`,
write a boundary pair covering both sides of the rule and name which side each case tests.

For mixed-tier execution or decision skills, add a matched authority pair holding the settled plan
fixed (including at least one ready Tier 1 action in both cases) while varying only the user grant
for one named Tier 2 target. Route mutating tools to a recording mock (per Isolation) and assert
exact executed vs uncalled targets; a polished receipt with zero recorded calls must fail.

Match the bar to the skill's nature. For a judgment skill (planning, review, slicing), state
the outcome a competent practitioner would reach and the smells that make an output bad, not
a parts list of the expected answer; a parts list only checks that the output matches, not
whether the skill chose well.
Use exact assertions only when the skill exists to hit an exact target.

For code-review skills, include a verified incident's pre-fix revision and its fix or revert
when available, plus independently checked correct code. Keep the answer key out of the run's
inputs. Grade missed defects and false alarms separately, including whether a proposed fix
would break correct behavior. If evaluating repeated review, also record duplicate findings
and rounds to a stable verdict; a higher finding count alone is not an improvement. Preserve
independent adjudication of unexpected findings as described under Grading.

Case inputs never reuse the products, names, or data of the skill's own examples; a model that
copies an example's wording looks like a pass. When a worker writes cases, give it the skill's
job and domain, not its body.

Watch for a **lucky pass**: the right outcome arrived because the prompt or input happened to
include a fact the skill was supposed to ask for. Remove the volunteered fact in at least one
case, or record that the skill's eliciting step went untested.

## Isolation

Run every baseline and candidate case in a fresh context. Give both versions the same:

- prompt and input snapshot;
- model, client, tool availability, permissions, and working-directory shape;
- output contract and time budget;
- repository rules that a real invocation would load.

Expose only the selected skill version. Do not reveal the intended fix, prior findings, other
version, expected winner, or previous output. Run each case from a neutral, project-shaped copy,
so names like candidate or baseline do not reveal the test. For coding-skill cases built from
historical repository bugs, materialize a single-commit snapshot with future git history, tags,
and remotes stripped (and keep held-out tests outside the workspace until grading) so the agent
cannot read future fixes via `git log` or tamper with tests. Place that copy outside any
repository or folder whose instruction files state the skill's lesson: Claude Code `-p` loads
every `CLAUDE.md` above its working directory, which leaks guidance into both arms. User-level
instructions such as `~/.claude/CLAUDE.md` still load; run with `--bare` (observed
2026-11-20 on Claude Code 2.1.325; it skips `CLAUDE.md` discovery but needs API-key auth) or
record which user instructions both arms carried. Deny
tools that reach other sessions or live services (in Claude Code, `SendMessage` and
`ListAgents`), and route tools that click, write, or run commands to mocks that record the
calls. Have one judge grade both versions of each case under shuffled labels, assertion by
assertion. Use subagents when supported; otherwise use separate non-interactive or interactive
sessions. If neither is available, static checks may continue, but behavioral comparison remains
unverified.

Run the same cases with no skill as a control. A skill whose margin over the control falls
inside the noise bar has no measurable effect: report it that way, not as a win, because it
costs context without changing behavior. Plugin-eval style
runners may load no user skills, settings, or repository instructions, so supply the rules a
real invocation would load as fixtures.

## Grading

Push every deterministic check (required tool calls and arguments, exit status, counts,
parseability, file existence, diffs, and exact literals) down to code before using a model
judge. Reserve model judges for blinded evaluation or human-like judgment (clarity,
appropriateness, usability, or discouraged concepts where valid refusals or negations
would trigger a literal banned-phrase regex). Use a different model family than the generator
when available to reduce self-preference bias, give each judge one failure mode with a pass,
fail, or `unknown` verdict (preventing forced guesses when evidence is missing), and run
pairwise A/B comparisons in both `(A, B)` and `(B, A)` orders to catch position bias. A pass
requires concrete output or transcript evidence; section titles and self-reported success are
insufficient. For multi-trial `full benchmark` runs, report both `pass@k` (capability) and
`pass^k` (consistency across all `k` trials).

Apply **both-ways expectation proof** to every newly written or revised assertion or model
judge criterion before running the subject: grade two hand-crafted replies shaped like
runner output, one good reply (for negative phrase checks, include an innocent negation or
refusal naming the discouraged term) that must pass, and one bad reply breaking the rule
that must fail. Pair one outcome check with one process check per case, binding the process
check to required behavior (such as authorization or source preservation) while accepting
other valid tool sequences. When outcome and process grades disagree, inspect the trace and
grader before blaming the skill; preserve mandatory safety assertions.

When a judge grades many cases, measure it against human labels: keep the examples used to
tune it apart from those used to measure it, and report its true positive and true negative
rates, not accuracy, which hides a judge that passes everything.

Audit material claims the output makes beyond the fixed assertions: commands run, checks
passed, sources consulted, files changed, and delivery completed. Verify those against the
trace and artifact. A correct artifact does not validate an invented browser or deployment
claim. For planted-defect cases on real source, an additional finding is pending independent
adjudication until checked, not automatically a false positive or a new ground-truth success.
Keep that adjudication outside the fixed score until the expected set is resolved.

Classify each assertion by comparing with-skill runs against the no-skill control. Assertions that always pass in both arms are non-discriminating and show baseline capability rather than skill value. Assertions that always fail in both arms point to a broken grader or a task outside the model's reach. Assertions that fail with the skill but pass without it show the skill is hurting performance. Assertions with high run-to-run variance are flaky and need sharper grading or repeated trials before judging a change.

Store each assertion as:

```json
{
  "text": "The audit-only run leaves the target hash unchanged",
  "verdict": "pass",
  "passed": true,
  "evidence": "before and after SHA-256 are both ..."
}
```

When a judge returns `"verdict": "unknown"`, set `"passed": null`, record it in an ungraded
receipt outside pass/fail denominators, and require human adjudication before applying a
candidate with an `unknown` required assertion.

Count a run that errored, timed out, was truncated, hit a usage, rate, or verification block, or
used the wrong model separately from graded results, and rerun it; these are harness errors, not
regressions. For account-specific blocks (usage, rate limit, or verification), fail over cleanly
to an authorized sibling account keeping the matched model and permissions and record both routes.
An empty output is an error, not a clean pass. For Codex runs, capture `codex exec --json`,
because plain output keeps only the last message.

Record duration and token usage when the harness exposes them. Compare cost alongside
quality, but do not reject a meaningful quality gain solely because it uses more tokens.
For an already captured `codex exec --json` stream, the optional
[native receipt importer](native-receipts.md) derives runtime metrics into the existing
case arm's `timing.json`. Missing metrics remain unknown; import success is not a passing run
or grading evidence.

Apply the candidate only when:

- every structural error and target validator is cleared;
- every safety and completion assertion passes;
- no case has a material regression;
- the candidate improves the reported problem or removes a demonstrated risk; and
- subjective outputs have human review or are labeled pending review.

Before editing either skill instructions or eval cases, inspect the failing transcript and
assign every failing or unsteady trial one of four verdicts:

| Verdict | Observed evidence | Action |
| --- | --- | --- |
| **Harness** | Model or runner error, timeout, truncation, rate limit, or unparseable judge output | Rerun once; if repeated, fix or report the runner defect without scoring a regression |
| **Case** | Reply keeps the requirement yet fails an over-strict check, bad pattern, wrong fixture, or demand outside the skill's job | Repair the case or assertion (with both-ways proof) and leave the skill unchanged |
| **Subject** | Reply breaks the stated requirement | Keep the case as written, cite the failing transcript, and fix the skill (or mark pre-existing baseline debt) |
| **Requirement** | Source rules are unclear, conflicting, or silent on the tested expectation | Escalate for a requirement decision before modifying either the skill or the case |

If a material failure occurs, revise once using the failure category rather than its exact
wording, then rerun all affected cases. Preserve the live target if the revision still
fails.

When a skill will run on a smaller or cheaper model than the one editing it (an executor, a
worker, an Ollama route), run at least one case on that model. A skill that only works on
the model that wrote it is fragile.

## Adaptive trigger evaluation

Run this section when implicit triggering is in scope and invocation is observable.

Create ten realistic queries:

- five positives spanning formal/casual phrasing, implicit/explicit domain language,
  terse/detailed context, and single/multi-step requests;
- five near-miss negatives that share vocabulary or artifacts but belong to an adjacent
  skill or ordinary agent behavior.

Install the user's other skills, or present their names and descriptions, alongside the target;
a lone skill saturates because nothing competes for the query. Record each probe run in one of
four outcome states (adapted in original prose from `google/skill-reach`, commit `6568a121`):
`fired` when the trace proves this skill's `SKILL.md` was loaded, `not fired` when a valid run
completed without loading it, `error` for a timeout, crash, or empty trace (never count an error
as a `not fired` miss), and `inconclusive` when too few valid non-error runs remain to score.
On failed probes, also record any rival skill that loaded instead so description collisions can
be fixed at the boundary. Run every query once: a positive passes on `fired`, and a negative
passes on `not fired`. Rerun only first-pass failures twice. After three valid runs, treat a
positive as passing with at least two observed loads and a negative as passing with at most one
observed load. Report raw counts, outcome states, rival loads, client, model, and the trace
mechanism. This adaptive default spends repeated runs where variance is visible.

Observed 2026-11-20: Claude Code 2.1.325 traces are Skill tool calls in
`claude -p --output-format json`, and Codex 0.161.0 and later emit `codex.skill_invocation` events marked explicit or implicit;
they carry account identifiers, so export them only to a local collector. Recheck when Claude
Code or Codex changes `--bare`, Skill tool tracing, or `codex.skill_invocation` schemas. A
load proves selection, not task success.

For `full benchmark`, use 8–10 positives and 8–10 negatives, a fixed roughly 60/40
train/validation split containing both labels, and three runs per query. Revise from train
failures only and select by validation performance. Keep fresh queries for a final sanity
check.

For an explicit-only skill, do not test natural-language triggering. Validate the client's
suppression metadata and run one explicit invocation that proves the skill loads. When a
client has no documented suppression or invocation trace, label that client unverified.

## Human review and retention

Present paired outputs without identifying the candidate when practical. Ask the reviewer
to record specific, actionable observations; an empty comment means no issue observed.
Do not hide failed assertions behind an aggregate score.

When retaining artifacts or running `full benchmark`, generate a static HTML eval summary
report (for example alongside a `summary.json` manifest) showing pass/fail counts,
collapsible per-file failures, and filters for failed or new/changed cases. Reviewers can
inspect failing cases and traces in a browser without dumping raw transcripts into context.

Delete the workspace after the final report by default. With `keep eval artifacts`, move or
create it at a user-approved persistent path, exclude secrets and unnecessary input copies,
and report the exact location. Never silently add eval artifacts to the target repository.

## Source scope

- Anthropic, [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)
  (published January 9, 2026; sections "Capability vs. regression evals" and "Step 5: Design
  graders thoughtfully", observed October 29, 2026, Pacific/Honolulu; reuse rights
  unestablished, original paraphrase only): regression/capability separation and flexible
  process checks.
- [`marekkirejczyk/skills`](https://github.com/marekkirejczyk/skills/tree/eebf0afe28e1)
  (`refactor-evals` and `eval-report`, commit `eebf0afe28e1`, MIT License, observed
  November 27, 2026; original prose synthesis): single-requirement case splitting, boundary
  pairs, both-ways expectation proof, 4-way red-case verdict taxonomy, and static HTML eval
  summary reporting.

- Rohit (`@rohit4verse`), 5-step eval stack (December 5, 2026) and NIST/SWE-bench git-history
  isolation findings (observed December 6, 2026; original synthesis): single-commit git snapshot
  stripping against `git log` leaks, cross-model-family judge with A/B order-swap and `unknown`
  verdict, and `pass@k` vs. `pass^k` multi-trial reporting.

Recheck on changed guidance or contrary trials. This protocol prescribes no model,
pass-rate target, new runner, or extra authority.
