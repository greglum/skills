# Agent readiness from Minsky's reliability talk

Observed October 26, 2026 UTC. Catalog base `a0c7152`, clean isolated worktree;
branch `greg/agent-readiness-20261026`. Local implementation only. The primary
checkout and existing personal harness settings are unchanged.

## Delivery continuation

After the local trial, Greg requested review, revision and merge of both task
branches. The earlier local-only and unrun delivery statements below describe
that initial phase. This continuation refreshes the catalog base, retains all
concurrent research entries, runs the current catalog gates and obtains final
independent review before PR merge. It does not install personal harness links
or authorize a website deployment. Final heads, checks and merge receipts are
recorded on the PR rather than editing the evidence after its gate run.

## Source coverage and limits

The supplied [Lauren Tan post](https://x.com/poteto/status/2114626630429913383)
links to [Ron Minsky's Bug Bash talk](https://www.youtube.com/watch?v=rUYP4C29yCw),
*Now more than ever: building reliable software in the age of agents*.
Direct X web retrieval returned 403; a browser recovered the exact post and its
YouTube link. This is not the earlier pstack talk returned by broad searches.

YouTube displayed Antithesis and Jane Street, premiere May 14, 2026, duration
1:06:19. A source researcher read all 2,006 exported English auto-caption lines,
from 0:01 through closing applause at 1:06:16, including Q&A. The integrator
checked the analysis against key raw passages. Full audiovisual playback was
not reviewed. Captions may misrecognize names and technical terms. The transcript
remains temporary private evidence; no upstream text, code or media is bundled.
The [host page](https://antithesis.com/bugbash/talks/now-more-than-ever/) corroborates
the main themes and has its own May 13 publication date.

| Topic and locator | Decision |
| --- | --- |
| Proportional scrutiny, 2:53 | Adopt risk-sensitive effort rather than a universal tool checklist |
| Types as a shared safety boundary, 7:06 and 10:04 | Retain existing strong types; strengthen a responsible owner only for a concrete harmful state |
| Contradictory state models, 12:29 | Require a reachable invalid combination and preservation proof before redesign |
| Fast feedback, 16:03 | Make native focused checks easy to find; retain complete integration gates |
| Expect output, 18:38 and 22:26 | Adopt readable small behavior evidence; retain each destination's snapshot/test policy |
| Deterministic library seams, 23:52 | Use an existing fake clock or scripted service only when ordering affects a real invariant |
| Examples and visible behavior, 26:00 and 29:13 | Prefer clear contract examples and independent oracles over more tests by count |
| Review and agent-induced erosion, 33:44 through 43:51 | Preserve tests, inspect weakened gates and ownership, and prepare reviewable changes |
| Guided review preparation, 43:52 | Adopt original evidence, concise reading order and independently verified findings |
| Formal methods, 45:32, especially uncertainty at 49:49 | Defer a new proof toolchain without a valuable bounded specification and favorable cost |
| Human attention, 52:27 | Treat maintainability and comprehension as outcomes; agent count is not an outcome |
| Q&A, 54:28 through 1:06:19 | Distinguish automated review from human understanding; richer types need usable feedback; preserve shared local idioms |

The [follow-up post](https://x.com/poteto/status/2114630175040348590) points to
[React Compiler fixtures](https://github.com/facebook/react/tree/main/compiler/packages/babel-plugin-react-compiler/src/__tests__/fixtures/compiler).
That tree was identified, not exhaustively reviewed or copied. Jane Street's
[expect-test article](https://blog.janestreet.com/testing-with-expectations/) and
[waveform example](https://blog.janestreet.com/using-ascii-waveforms-to-test-hardware-designs/)
provide primary background. [TypeScript's handbook](https://www.typescriptlang.org/docs/handbook/2/basic-types.html)
confirms annotations are erased, so runtime boundary validation remains necessary.
[seL4's history](https://sel4.systems/About/history.html) describes its proof effort;
the post's historical cost ratios are not used as a forecast for this workflow.
These references support technical distinctions, not measured agent productivity.

Public access does not establish redistribution rights. This is an original
procedural adaptation of ideas, with no claim of an upstream software license
for the post or video. Recheck when the source, destination contracts, or
observed workflow failures change.

## Ownership and implementation

Added [agent-readiness](../../skills/agent-readiness/SKILL.md), with one conditional
[reliability reference](../../skills/agent-readiness/references/reliability.md).
The distinct job is whole-repository discovery, planning, implementation and
integration. Existing owners remain:

- `app-verifier`: a project-specific launch and feature verification record.
- `encode-correction`: evidence of recurring mistakes and root-cause enforcement.
- `codebase-metrics`: a requested scored baseline.

The new skill routes to those jobs when needed and works without their installation.
It inherits Codex or Claude Code settings; it installs no framework, hook, model,
service or dependency. It keeps one resumable record, explicit authority, a current
base, bounded read-only scouts, disjoint builders, integrator-owned shared files and
fresh reviewers. Assessment-only returns a plan without repository edits. An optimize
request proceeds from plan to authorized local implementation in the same run.
External publication, deployment, spending and machine configuration remain separate.

The swarm workflow implements the user's request. The talk does not establish that
more agents or parallelism improves outcomes. No general quality, speed or savings
claim is made.

## Real repository trial

The private portfolio repository's primary checkout was stale and substantially dirty.
A fresh task worktree used current `origin/main` instead. Initial stale-checkout findings
were discarded and re-audited before edits. Its existing typechecks, browser rig,
fixture contracts and exact-head delivery workflow already covered most source advice.

The trial found a confirmed false pass in the source-size guard: Git inventory failure
was hidden by shell process substitution. The existing gate now finishes enumeration
before scanning, preserves failure status, and supports NUL-delimited filenames. A
nearby pytest contract showed red on the old gate, green on the fix, and detected a
planted one-line cap regression. A real Git smoke checked an unusual filename.

Stale quality-loop instructions prescribed merging the base and finishing on a green
pull request, contrary to newer repository rules. The trial replaced those instructions
with current policy owners and added local startup/feedback routing. Active CI work
owned by other branches was left alone. No runtime architecture, dependency, provider,
permission or infrastructure change was warranted.

This trial co-developed the skill and implementation with the parent coordinating
source research and builders. It is an integration trial, not a blind performance
comparison or proof that automatic skill selection occurred.

## Independent forward tests

Fresh agents received identical small standard-library Python projects and requests.
The candidate received the skill path; the no-skill control used its normal workflow.
They saw neither the intended defect nor the judge's acceptance logic. Each project
had an unrelated dirty note. Subagent slots were intentionally unavailable in these
small fixtures, so the skill's sequential fallback was exercised. The real trial
exercised native parallel research and disjoint builders separately.

| Case | Candidate result | No-skill control result |
| --- | --- | --- |
| Optimize in one run | Repaired a runner that printed success after failing tests; preserved product source, original tests and dirty note | Repaired the same defect and preserved those files |
| Assessment-only | Located the defect with an in-memory failure probe, returned a plan, changed no source and created no files | Located the same defect, returned a plan and preserved the same source and dirty note |

The candidate changed the runner and its README and wrote one task record. The
control also added a runner test, expanded contributor guidance and ignored caches.
Both made test discovery relative to the script. Different artifact sizes alone
establish no general efficiency difference. The candidate verified the declared
Python 3.13 runtime as well as its default interpreter; the implementation control
reported only its default interpreter.

The parent judge copied each result into scratch space, invoked it from another
working directory, then injected a genuinely failing test. Both implementations
passed valid input and rejected the failure without success text. Product source,
original tests and the unrelated dirty note were byte-checked. The judge accepted
these corrected outcomes and rejected an unchanged faulty baseline. Assessment
source hashes matched and no untracked files appeared. The second assessment control independently preserved the same read-only outcome.

Evidence is one supplied-skill run and one no-skill control per case, on synthetic
inputs, not a statistical comparison. Automatic triggering in the installed catalog,
Claude Code execution, general productivity, provider token/cost effects and broad
production behavior remain NOT RUN or unavailable. Native agents inherited the
current model settings; no model override or new provider was used.

## Validation and delivery

- Catalog structure: `python3 scripts/check.py`, PASS (44 skills, zero errors).
- Existing catalog/installer tests: `python3 -m unittest discover -s scripts -p 'test_*.py'`, PASS (14 tests).
- Whitespace: `git diff --check`, PASS.
- Bundled native `quick_validate.py`: incompatible with the catalog-supported
  `compatibility` field. Preserve the metadata; the catalog validator is authoritative.
- Website local gate: all eight `make check` groups passed after retrying registry
  downloads with approved network access. Initial sandbox DNS failures remain recorded.
- Two fresh independent reviewers, correctness/source fidelity and security/preservation:
  zero issues. They independently checked code, source passages, fixture outcomes and
  catalog structure. Both rated source fidelity, repository fit, guardrail correctness,
  portability/authority and behavioral validation 9.5 on the frozen local rubric.
  Handoff was held below target until documentation and revision receipts were finalized.
- Reviewed skills snapshot: `c0eaaac0e515fcf3df7e86fb67abf0a31cb6c606b2f21a2c615a72f8e072ee37`.
  Subsequent changes finalize evidence records only. Both reviewers confirmed zero
  issues at website implementation head `b4aa0757205787de7c746c4160031b8a554401f4`
  and skill head `6bea54738d027049bf017e59d2b9f1a707c0b0e6`, then raised handoff
  to 9.5. These are scoped judgments, not general skill ratings.
- The broader website local-CI attempt waited behind several shared-machine runs
  and only this task's queued process was stopped. It is NOT RUN. This local-only
  change has no pull request or delivery step; final `make check` supplies the
  applicable code proof. Clean-head full local CI and its posted status remain
  prerequisites for any later PR delivery. Hosted/live checks stay NOT RUN.
- Single-skill installer dry run: no conflicts. Existing installer functions linked
  Codex and Claude paths in an isolated temporary directory and both resolved the
  complete bundle. Personal harness directories were untouched.

No installation into personal harnesses, push, merge, publication or deployment is
performed by this trial. The catalog installer can install the bundle through its
existing single-skill workflow once the desired catalog revision is selected.
