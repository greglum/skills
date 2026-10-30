# Lever follow-up: build, research and refine capability owners

Observed October 29, 2026, Pacific/Honolulu. Base
`5338447891182d5daa087fddaa7ddce6c26c3590`; branch
`research/lever-capabilities-20261030`. The parent integrates in the isolated Lever worktree.
Workers write only their separate scratch bundles; no shared index or catalog writes.
The user authorized building warranted skills/tools, multiple research/refinement rounds,
then commit, push and merge to `greglum/skills` main. No private histories, accounts,
providers, live automations or protected repository settings are part of this delivery.

## Scope and boundary decisions

| Gap | Owner decision | Complete local slice |
| --- | --- | --- |
| G1, experiment evidence | New compare-experiments, distinct from running the engineering loop | Offline supplied-sample comparison with explicit plan, matching, failures and confirmation evidence |
| G2, PR-set dependencies | New plan-pr-stack, distinct from a single-PR watcher and final readiness | Read-only supplied-snapshot graph, external dependencies, cycles, overlap decisions and waves |
| G3, history ingestion | New analyze-agent-history, distinct from encoding a verified correction | Offline explicit-export parsing and text-free candidate summaries with format/coverage limits |
| G4, hosted automation | No generic scheduler or new wrapper in this change | Existing hosts own scheduling; a selected job, host and deployment contract remain needed |

The tools are original implementations. They do not reproduce every Lever integration.
Collectors, live PR querying, automatic history discovery and scheduler deployment remain
separate capabilities. Runnable offline slices fill the selected local machinery gaps;
procedural routing alone would not do so.

## Research and iteration rounds

Three bounded rounds combined similar-source research, independent mechanism checks and
artifact trials. Each round stopped when its findings were fixed or explicitly retained.

### Round 1: independent similar-source research and initial builds

Three independent workers researched experiment tools, PR-stack tools and history-analysis
tools before building one bundle each. The parent checked automation alternatives and
ownership, preserved the initial loop-engineering refinement, and owns integration.

### Round 2: additional primary sources and independent cross-review

Additional primary sources were NIST confirmation/multiple-comparison sections, GitHub's
REST changed-file endpoint, and RFC 8259 object-member semantics. Independent reviewers
reproduced duplicate-member blocker erasure in the planner and provenance ambiguity in the
history parser. Both parsers now reject duplicate members. History records without stable
Codex timestamps are excluded with partial coverage, preventing ordinal-based replay inflation.
The planner's collection instructions compare file-record counts before rename expansion
against changed_files and account for the endpoint's 3,000-record cap.

The experiment review found that generic pass/fail guards were not content-bound. The frozen
plan and each observation now bind guard_contract; changed preservation criteria invalidate
retained plan/selection evidence. Mixed-sign verdict wording now matches precedence. A final
privacy probe found argparse echoed invalid comparison arguments despite a contrary contract;
a generic error and a sentinel regression close that defect. These are concrete corrections,
not more universal process rules.

### Round 3: integrated routing, source checks and blind forward trials

The parent integrated all three bundles, catalog/workflow/README routes and the PR-lifecycle
handoff. The prior loop-engineering noise/confirmation refinement remains in its existing owner.
A source/license/privacy reviewer checked the integrated scripts and closed its one argument
error finding. The parent independently retrieved pinned source and license files for ghstack,
hyperfine, pyperf, Codex and Copilot, checking the exact measurement/provenance mechanisms.
All new tool tests run through the catalog's existing verify.sh discovery, without a new runner.

Fresh agents received the same synthetic optimization, PR-set and history exports. One used
the supplied skills/tools; the control used only raw inputs and standard-library code. Neither
saw expected results or the other answer. A capacity failure interrupted the control's first
attempt; the user asked to retry, and the same-settings retry succeeded. The final skill arm
was rerun after the argument-error edit. These are explicit loads, not automatic selection.
Independent grading and trial limitations are recorded below.

## Related sources and dispositions

Source identities, inspected sections, reuse boundaries and recheck triggers also live inside
each standalone bundle. No upstream code, prompt, fixture or transcript was adapted.

| Source and revision | Coverage and useful lesson | Decision and local difference |
| --- | --- | --- |
| [Lever](https://github.com/github/lever/tree/f859d0aa2be96981157ee0480655c84877e3cd98), GitHub Inc., MIT | Same experiment/planning/miner sources as initial assessment | Build original offline slices; preserve external execution boundaries |
| [hyperfine](https://github.com/sharkdp/hyperfine/tree/c5161524980522320c7d3425e714cc0965a869a5), David Peter and contributors, MIT/Apache-2.0 | README measurement conditions, raw export, preparation and interference | Retain external collector; adopt comparable conditions/raw observations without format import |
| [pyperf](https://github.com/psf/pyperf/tree/00556e18777c36cfd96c91fdf1cd6bf70dd8c276), Victor Stinner and contributors, MIT | Analysis/benchmark process and selected comparison paths | Descriptive matching and stability; no new inferential engine or universal sample size |
| [ghstack](https://github.com/ezyang/ghstack/tree/68d401f6f6e7afef25df79666e787f442a0b41b0), Edward Z. Yang and contributors, MIT | README synthetic base/head/orig branch structure | Explicit dependencies for special stack systems; reject branch-name-only equivalence |
| [Git Town stacked changes](https://www.git-town.com/stacked-changes), living 24.0 guide; [license pin](https://github.com/git-town/git-town/blob/d0cc7951b01e74ba36ba057c0f31fd5eee6e83b8/LICENSE), MIT | Stack independence and keeping descendants current; exact doc blob unavailable | Retain only necessary edges and refresh identity; no install/restack commands adopted |
| [Codex protocol](https://github.com/openai/codex/blob/c9750d7f50052b29f53def02b5cf2160ae49a3d9/codex-rs/protocol/src/protocol.rs), OpenAI contributors, Apache-2.0 | UserMessageEvent, SessionSource, ThreadSource, SessionMeta | Conservative direct user-event parser, excludes internal/delegated/fork context |
| [Copilot SDK events](https://github.com/github/copilot-sdk/blob/e22b95e6ead5e1de7e9a68d3087b8d28dc5f364a/nodejs/src/generated/session-events.ts), GitHub Inc., MIT | StartData/UserMessageData provenance, displayed versus transformed content | Explicit exported events, no private-store discovery; labels remain assertions |
| [Backpass](https://github.com/kunchenguid/backpass/tree/0c864ce29e355590a4ccea6eea79e5c3147b302b), Kun Chen, MIT | Worker inspected README, adapters and interactive classification | Retain correction candidates until context/incident checks; no proposal/model pipeline |
| [claude-code-transcripts](https://github.com/simonw/claude-code-transcripts/tree/316fd093aca3c9c0ad8aa70092711aee3adacc6e), Simon Willison and contributors, Apache-2.0 | Worker inspected README and summary/tool-result extraction | Publishing and raw-text exports remain separate; Claude parsing is unsupported |
| [ccusage](https://github.com/ccusage/ccusage/tree/757b457f91028948f2cef22deeecf70f38fddfd8), ryoppippi and contributors, MIT | Worker inspected supported-source table and app license | Retain dedicated usage tooling; reject cost/token scoring in this history slice |
| [RFC 8259 section 4](https://www.rfc-editor.org/rfc/rfc8259.html#section-4), Tim Bray/editor and IETF, December 2017 | Duplicate-member interoperability limits; IETF Trust/BCP 78 | Reject ambiguous members at both external JSON boundaries; original implementation |
| [GitHub REST files](https://docs.github.com/en/rest/pulls/pulls#list-pull-requests-files), living page | Maximum 3,000 file records, pagination and count checks | Refine complete-snapshot collection; no live collector claimed |
| [NIST confirmation](https://itl.nist.gov/div898/handbook/pri/section4/pri46.htm) and [comparisons](https://www.itl.nist.gov/div898/handbook/prc/section4/prc47.htm), living pages | Fresh confirmation, comparable conditions and repeated-testing limitations | Retain descriptive claims; no universal pair count or automatic causal/statistical verdict |

Living pages were observed October 29 Honolulu/October 30 UTC, except NIST's earlier seed
inspection noted in the first assessment. Living-page reuse rights were not established;
all ideas are restated. Code licenses were inspected at their stated pins. Git Town's separate
doc reuse terms remain unverified; no doc content was copied. Broader upstream/runtime quality
and portability were not tested. Independent research supports mechanisms, not a measured
ranking or recommendation to install these projects.

## Automation research and decision

[GitHub's workflow creation guide](https://docs.github.com/en/copilot/how-tos/github-agentic-workflows/creating-github-agentic-workflows)
was read as a living page. It documents an existing upstream authoring skill, compiler and
Actions execution path. Its dependencies include an enabled host, authentication and a
selected engine. No runtime was installed or workflow generated for this catalog.

[The transparency notice](https://github.github.com/gh-aw/introduction/ai-transparency/)
separates framework checks from workflow correctness and downstream writes from human approval.
[The safe-output reference at v0.93.5](https://github.com/github/gh-aw/blob/v0.93.5/docs/src/content/docs/reference/safe-outputs.md)
was retrieved through Context7 after resolving that exact version. Staging previews the
configured write handlers; it does not establish zero model/tool execution for a workflow.
No compiler API or command is prescribed as locally tested.

[Wang and colleagues' AWI paper, v1](https://arxiv.org/abs/2605.07135v1), abstract only,
provides independent evidence of workflow prompt/script injection surfaces. Its results
were not reproduced and are not a measured defect in the reviewed Lever version. Page
and paper reuse rights were not established; no text, code or payload copied.

A local Ollama critique used gemma4:31b-mlx on a compact supplied boundary summary. The
response was complete but mostly restated the proposal, so it added no independent proof
and did not decide scope. No cloud worker/provider route was used. This is not an efficiency
or quality comparison.

## Validation and delivery

PASS: the catalog checker reports 51 skills and zero errors. PASS: all 23 new public-CLI
tests across the three bundles (7 comparison, 8 planner, 8 history), including concrete
regression probes. Installer dry-run preview for all three new names found zero conflicts and changed nothing.
Snapshot secret scan and diff checks passed. PASS: the full preservation suite, sh scripts/verify.sh, exited 0 before commit.
The final pushed head must separately pass the repository local-ci producer before guarded
merge. Exact-head receipt and merge proof belong in the PR delivery record.
The native quick validator failed because it rejects the repository-supported compatibility
field; no metadata was weakened, and the owning catalog checker is authoritative. This is a
validator-compatibility failure, separate from a catalog or tool failure.

No upstream installation, private-history mining, live
experiment collection or recurring-job deployment is part of these checks. Native automatic
selection and comparative productivity remain separate, unmeasured claims.

## Blind trial result and calibration limits

One synthetic combined case covered a promising optimization plus a timeout, a five-PR set
with an unresolved external dependency, and four selected history exports including a copied
export and a delegated session. The skill arm ran the bundled CLIs; the no-skill control used
only standard-library analysis of the same raw inputs. Fresh native agents inherited the
parent's configured model/effort; the exact returned model ID is not exposed by this harness.
This is a Codex-session trial, not a native automatic-selection or multi-model test.

| Artifact | Independent assertions | Important result |
| --- | --- | --- |
| Final supplied-skill arm | 7 pass, 1 uncertain | Candidate discovery effect 10 seconds, alternative timeout, no fresh confirmation; waves [101,110] then [102,111], PR120 blocked |
| Same-input no-skill control | 7 pass, 1 uncertain | Same bounded optimization and dependency conclusions; broader history-record interpretation |
| Known-good calibration | 7 pass, 1 uncertain | Expected history count is not established by raw corpus alone |
| Empty calibration | 8 fail | Empty artifact satisfies no substantive assertion |

The history assertion assumed two eligible messages in two sessions. The corpus also has a
different model-facing Codex response-item user record, and does not itself establish its
relationship to the canonical native event. The tool deliberately handles two native events;
the control reported three direct user-like records with that caveat. The independent judge
marked this expected-count assertion uncertain for both. Neither interpretation establishes
actual human authorship or distinct recurring incidents. This fixture cannot prove a quality
advantage. There was no forced winner, success-rate estimate or speed/cost comparison.

The final skill artifact used the argument-error-fixed script. Earlier successful arm output
was not used as final proof after that edit. The no-skill control has no dependency on script
source and used the same unchanged inputs. The independent judge authored neither candidate
and saw anonymized artifacts, raw evidence and assertions, not a preferred outcome. Known-good
and empty checks exposed the fixture limit instead of being silently scored as perfect.

## Process lessons and remaining distance

Read-only advice overlap did not close runnable capability gaps; separate outcome owners
made the offline slices useful without importing a platform. A frozen plan must bind its
preservation definition as well as metric labels. Duplicate JSON members and unstable
message identities need explicit boundary handling, not confidence in the happy-path fixture.
Keep the selected local exports separate from model-facing/inherited transcript representations.

A local Ollama critique mostly restated the supplied plan and was not counted as independent
confirmation. Native-agent capacity errors delayed two author turns; their completed artifacts
were preserved and the parent applied the remaining verified fixes. A same-settings retry
recovered the control. No model/provider changes or runtime setup were used to work around it.

Remaining capability distance: no CI-writing collector, live PR snapshot adapter, home-store
history search, SQLite/Claude adapters or scheduler deployment. These are explicit extensions,
not claimed implementations. Revisit them on an identified workload and runtime. Native skill
selection, installation and actual private-history trials are NOT RUN; no broad efficiency
or behavioral superiority is claimed. Recheck format changes, new stacking systems, instrument
changes and contrary real trials before broadening the supported contracts.
