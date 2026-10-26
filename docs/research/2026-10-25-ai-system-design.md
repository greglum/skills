# AI system design, context, harnesses and evaluation

October 25, 2026, Pacific/Honolulu. Focused local harvest, chosen by this research session.
Branch `research/ai-system-design`; base `a0c71527b340e548661c7c7200f8f1754d346f32`.
Intake checkout clean. Single integration owner: this session, in an isolated local clone.
Other research branches and worktrees remain untouched. No catalog-wide lanes. Sequential
questions covered the seed, independent evidence and a separate read-only website assessment.
Prior-round behavioral/control and hosted-execution gaps remain unrun, outside this round.

## Verdict and recency

The supplied guide is useful as a syllabus and a source of design questions. It is not a
verified production implementation or a default stack. Its own scope joins architecture,
retrieval, agent loops, security and evaluation. Its strongest reusable contribution here is
making recovery, stopping and verification explicit when turning research into a build spec.

The discourse has expanded around system design rather than establishing its replacement.
Context engineering concerns information available at inference; harness engineering concerns
tools, execution, state, permissions and checks around the model. Loop engineering emphasizes
feedback and improvement. Agent engineering spans this work. These are overlapping working
terms, not an agreed sequence of maturity levels. The October LangChain operating-model framing
adds people and governance; it is vendor framing, not evidence of an industry-wide successor.

Searches included exact guide identity, context/harness/agent engineering, production simplicity,
activity execution guarantees, evaluation variance, and September/October 2026 primary sources.
The freshest inspected discourse source is LangChain's October 15 newsletter. Google provides
September evaluation guidance; older primary articles remain useful for fundamentals. Search
recency alone is not authority. No exhaustive survey or universal consensus is claimed.

## Sources and bounded coverage

All living pages observed October 25, 2026; reuse rights unknown unless stated. Ideas restated;
no upstream code, prose, prompts or media copied. The [seed coverage ledger](ai-system-design-source-coverage.md)
accounts for README destinations and selected chapter dependencies. Full README, selected
chapter sections and license were checked; this is not a review of every chapter or sample.

| Source | Identity, date and depth | Use |
| --- | --- | --- |
| [Guide](https://github.com/ombharatiya/ai-system-design-guide/tree/ed955b27d94201b663a741284767a1136dc83e5e) | Om Bharatiya, pin ed955b27; MIT license read; GitHub reports last push October 8; README and selected chapters have October claims | Syllabus and qualified design-contract input |
| [Building effective agents](https://www.anthropic.com/research/building-effective-agents) | Anthropic, December 19, 2024; workflow/agent distinction and simplicity sections; page now warns tooling changed | Counterweight to default agent/framework adoption |
| [Context engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) | Anthropic, September 29, 2025; context definition, retrieval, tools and finite-resource discussion | Context contract |
| [Agent evals](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) | Anthropic, January 9, 2026; evaluation structure, trials, traces and actual outcome | Completion and evidence contract |
| [Infrastructure noise](https://www.anthropic.com/research/infrastructure-noise) | Anthropic, February 5, 2026; experiment setup and recommendations | Control environment variables, no numerical benefit adopted |
| [Harness engineering](https://openai.com/index/harness-engineering/) | Ryan Lopopolo, February 11, 2026; repository knowledge and enforcement sections | Retain local maps and gates; no output/time multiplier adopted |
| [Harness design](https://www.anthropic.com/research/harness-design-long-running-apps) | Prithvi Rajasekaran, March 24, 2026; evaluator limitations and one-at-a-time simplification | Counterweight to permanent elaborate scaffolding |
| [Loop engineering](https://www.langchain.com/blog/the-art-of-loop-engineering) | Sydney Runkle, June 16, 2026; four loops and oversight sections | Terminology and limits; same evidence chain as seed citation |
| [Behavioral evals](https://developers.googleblog.com/the-anatomy-of-harness-engineering-how-to-evaluate-iterate-and-guard-ai-coding-agents/) | Taylor Mullen, Christian Gunderman, September 9, 2026; behavioral suite and complementary end-to-end sections | Contract behavior plus outcomes, not rigid trajectories |
| [October newsletter](https://www.langchain.com/blog/october-2026-langchain-newsletter) | LangChain team, October 15, 2026; operating-model and trace sections | Current discourse only, product superiority unverified |
| [Idempotency tutorial](https://learn.temporal.io/tutorials/python/standalone-activities/) | Nikolay Advolodkin, updated June 15, 2026; Module 2 | Qualify exactly-once claims |
| [SDK sandbox semantics](https://github.com/temporalio/sdk-python/blob/1.34.0/temporalio/contrib/strands/README.md) | Temporal SDK 1.34.0, exact version resolved in Context7; sandbox execution paragraph returned; direct web reader unavailable | Versioned at-least-once corroboration, no SDK code or license reuse |

Vendor sources independently establish their documented approaches, not comparative superiority.
Temporal is a separate implementation authority for delivery semantics. Google independently
supports complementing end-to-end outcomes with behavioral checks. Anthropic sources share one
organization and are not counted as separate replications. LangChain and the seed's loop chapter
are one citation chain. No external SDK or downloaded source was executed.

## Claim verdicts

| Claim or extrapolation and locator | Evidence and limits | Verdict and local consequence |
| --- | --- | --- |
| Agent design needs termination and budget contracts; loop chapter | Primary agent and harness articles distinguish model capability from surrounding control; exact seed defaults lack task-specific evidence | Supported mechanism; adopt explicit owner/acceptance, reject universal thresholds |
| Durable execution gives exactly-once external effects; durable chapter model and interview answer | Same chapter later qualifies managed runtimes; Temporal explicitly says activities can repeat after an unrecorded effect | Overbroad as stated; receiving-system deduplication or reconciliation is required |
| More context or persistent memory is always better; fundamentals/anti-pattern extrapolation | Anthropic describes curation and finite context; task need determines memory | Reject universal memory; specify scope and lifecycle only when needed |
| Model benchmark rank decides system quality; README picker extrapolation | Agent evals inspect final state; Google adds behaviors; environment study shows confounding | Reject default model choice; define local task and fixed relevant conditions |
| Every production system needs multiple providers; anti-pattern section | Source names outage and retirement risks, not a task-specific cost/quality comparison | Unsupported as universal; fail-closed or static fallback may fit; no provider layer added |
| Context/harness/loop engineering supersede system design | Primary articles describe architecture work around models; latest newsletter adds operating concerns | No evidence of replacement; retain system design as the umbrella |
| A three-agent harness is generally optimal; harness article extrapolation | Source reports its own evaluator failures and removes scaffolding as models change | Reject blanket architecture; re-evaluate components against task evidence |

Model names, prices, rankings, protocol revisions, incident figures and jurisdictional claims
in the guide were not independently verified and are not recommended or adopted. No legal,
financial, healthcare or regulatory conclusion is drawn from case-study titles.

## Capability comparison and dispositions

| User outcome | Upstream mechanism | Local owner and delivered status | Disposition |
| --- | --- | --- | --- |
| A broad AI architecture curriculum | Markdown chapters, questions and case studies | Catalog is workflow guidance, not a curriculum or production runtime | Gap: website Learn owner can deliver a bounded series; private plan defines first slice and acceptance |
| A spec that exposes model/system boundaries | Seed recovery/loop questions and primary context/evaluation methods | `to-spec` already owns source-grounded contracts; conditional reference now adds AI-specific decisions | Adopt: one coherent owner refinement |
| Current-state map and independently verifiable implementation slices | Harness repository-knowledge method | `to-spec` process step 1 and workflow-map evidence handoff already cover this | Retain after refinement inspection; no separate architecture skill |
| Static and interactive system explanation | Seed diagrams and worked examples, not executable services | `diagram-design` ships graph generation, tracing and export machinery; project diagrams have their own owner | Retain at explanation scope; no parity claim for curriculum breadth |
| A hosted durable AI application or automated optimization engine | Guide describes patterns and examples; inspected scope supplies no deployable complete app | Procedural reference does not implement a runtime; project runtime must be assessed separately | Reject importing a framework/engine without an evidenced product need |
| Universal thresholds, provider failover, persistent memory, model ranking or a replacement-discipline claim | Opinionated examples, evolving facts and extrapolations | Existing project constraints and acceptance decide | Reject this bundle of universal prescriptions |

Totals: one adoption, one actionable curriculum gap, two retains, two rejects. Claim rows
explain evidence questions rather than adding duplicate candidates to those totals.

## Applied owner change

`to-spec/SKILL.md` conditionally routes model/retrieval/agent designs to
`references/ai-system-contract.md`. The reference keeps outcome, context, action authorization,
termination, recovery and evidence decisions in the existing spec. It prevents equating a model
answer with success, a checkpoint with safe replay, or a benchmark score with measured product
quality. `SOURCE.md` records identity, rights limits and local departures. README, registry and
source index link this round. No description, invocation policy, installation or provider changed.

A fresh catalog would use this same spec owner and a conditional reference. The table is
a procedure only. It does not ship guards, recovery or evaluation services. Maintenance
cost is one short reference and its source links. The mandatory failure boundaries justify the
added decisions; improved agent behavior remains unmeasured until a paired trial.

## Website assessment boundary

The website received a read-only, revision-bound assessment and a private implementation plan
plus first-lesson draft outside this public catalog. The old dirty checkout was not a reliable
view of Learn, so the assessment used an archived cached-main revision instead. The observed
Learn implementation already compiles Markdown, supplies local navigation, and participates in
prerender, route-registry and UX gates. Existing runtime source also contains recovery and
uncertain-outcome handling. Neither feature is treated as missing merely because the seed names it.
No website edits, live configuration inspection, paid inference, browser run or deployment occurred.
A public HTTP fallback recovered the deployed Learn hub and release metadata; the relevant
cached source files have no diff against that reported live revision. HTTP is not interaction proof.

## Validation

PASS: catalog checker (43 skills, zero errors), all 9 bundled Python suites (115 tests),
native quick_validate.py for to-spec, whitespace check, Gitleaks directory scan (no leaks),
and final self-review. No Node files match the CI test_*.mjs pattern. No new tests for prose. Behavioral blind/no-skill
comparison, automatic selection, installed state, website rendering and live performance are
NOT RUN. Explicitly invoke `/harden-skill skills/to-spec` in Claude Code or
`$harden-skill skills/to-spec` in Codex to evaluate the procedural change before claiming benefit.

## Process lessons

The cached website checkout and cached main describe different products. Check revision and
route ownership before diagnosing absent features. Large combined output caused clipping;
relevant adopted-source and owner sections were recovered with smaller reads. Repository paths
were discovered after two incorrect path assumptions, rather than continuing to guess.
A failed shell archive pipeline initially returned the consumer's success; it was rerun with
pipefail and a corrected file list. No resulting empty archive was used as evidence.
These are round notes; no repeated, general research-process defect justifies changing
skill-research. Existing source-intake and integration rules already cover the needed boundaries.

## Not done and recheck

The initial harvest stopped uncommitted. Greg subsequently authorized review, refinement and
merge of this catalog change. Website implementation, installation and production writes remain
outside this delivery. The curriculum gap needs website implementation
and its exact-copy and runtime gates; draft preparation does not close it. Recheck cached-main
against current remote before implementing. The web reader could not read live `/learn`; curl recovered full hub HTML and version metadata.
Those HTTP checks PASS; rendered behavior, accessibility, performance and backend state remain
NOT RUN or UNAVAILABLE. New lesson route metadata and hosting are NOT RUN.
The first guessed infrastructure-noise URL failed; the canonical research URL was recovered.
Model/pricing/protocol claims remain unverified; recheck official versioned sources only if needed.
Deferred seed chapters and linked papers require a new bounded question, not a full crawl by default.

## Delivery review

The follow-up review preserved the original source bounds and unrun behavioral evaluation.
It clarified that the AI contract reference is a procedure, not executable machinery, and
updated the delivery authority without implying website publication. The isolated branch
was refreshed to main at `516049d66c611e004ac425d15c325567c44fec78`, preserving the newer
Moran report and source-index edits. The final PR records its exact head, checks and merge.
A separate private Claude Code prompt carries the website plan, source refresh, copy approval
and local/browser gates; it does not treat this catalog merge as authority to deploy the site.
