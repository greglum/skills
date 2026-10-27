# Focused skill boundaries and thumbnail extraction

October 26, 2026. User-authorized local implementation of the thumbnail split, followed by
a thorough catalog boundary review. Base `43e3d53deba51ea600d6dd1bcf26a27a5ae40838`, branch
`research/thumbnail-20261026`; the pre-existing thumbnail harvest is owned by this session.
One integrator, isolated skills and project staging areas. Main and unrelated dirty project
work are preserved by content checks before integration. The initial request was local-only. Greg subsequently authorized scoped review, revisions
and merge on October 26, 2026. New providers and model/account configuration remain outside
scope. The PR delivery receipt records the final-head review, checks and merge outcome.

## Result and scope

Extract `thumbnail-production`, retain `motion-film` and `content-marketing`, and connect
them through the existing approved brief. The [all-skill ledger](skill-modularity-ledger.md)
accounts for every starting skill: 44 full `SKILL.md` bodies plus the new bundle, 45 total.
The most useful next split is documenting an existing design system. Interactive graph
authoring and standalone campaign-results review are conditional follow-ups, not changes
implemented by this round. There are no retirements or existing-name migrations.

This is a source-grounded ownership review. It covers descriptions, invocation policy,
inputs, branches, outputs, stop conditions, handoffs and selected implementation seams.
It does not inspect every line of all references, fixtures and runtime implementations,
run all skills as agents, assess external vendor/plugin skills, or claim universal skill
quality. Existing catalog tests are preservation checks, not 45 behavioral evaluations.

The earlier consolidation was rechecked in
[the final catalog review](2026-10-26-catalog-final-review.md). Its separation of immutable
PR evidence, pending changes, current source, historical attribution and standards lenses
still applies. Java/React format references and comment-only cleanup do not warrant reversing
that consolidation. Earlier film-renderer/interchange gaps are unrelated and remain open.

## Boundary rule and external evidence

A fresh catalog would expose independently useful outcomes and compose them at workflow
handoffs. Related subject matter does not require one skill, and multiple steps do not
require several skills. For each proposed extraction ask:

1. Can a user reasonably request it without the neighboring job?
2. Does it have clear inputs, an artifact and acceptance proof of its own?
3. Would separate discovery avoid irrelevant instructions or ambiguous ownership?
4. Can the procedure and any tools move into one self-contained bundle, without copying
   a neighbor's implementation or weakening permission/evidence gates?
5. Is the extra entry point worth another description and maintenance boundary?

Different engines, platforms, languages or read/write modes often remain conditional
references within the same job. Keep one canonical workflow and state exactly when another
skill is needed. Apply this rule in [authoring](../authoring.md#choose-the-skill-boundary).
This is judgment backed by source contracts, not a numerical quality score.

Primary living sources checked October 26, 2026, original synthesis only:

| Source and locator | Guidance used | Limits and rights |
| --- | --- | --- |
| [OpenAI Build skills](https://learn.chatgpt.com/docs/build-skills#best-practices), best practices and discovery | Focus one job; clear input/output steps and discriminating descriptions | No copied text/code. Living-page prose rights not assessed; does not prove our selection improved |
| [Agent Skills best practices](https://agentskills.io/skill-creation/best-practices#design-coherent-units), coherent units and progressive disclosure | Balance independently useful work against fragmentation and unnecessary multi-skill loading | No copied text. No universal ideal skill size or catalog count follows |
| [Anthropic authoring](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices#progressive-disclosure-patterns), progressive disclosure | Keep conditional details behind clear pointers | No copied text. A reference does not by itself provide independently discoverable ownership |

## Implemented M0: thumbnail production

Before: `motion-film` included still-image packaging in its description, compatibility and
conditional reference. After: [thumbnail-production](../../skills/thumbnail-production/SKILL.md)
owns thumbnail/cover concepts, selected photo inputs, image production, platform exports and
thumbnail-specific feedback. Its request can finish without a film render or video renderer.

Moved the procedure rather than duplicating it. Removed the original task-owned
`motion-film/references/thumbnails.md`. Film production now passes the approved title,
script/cut, opening payoff, cleared assets and delivery formats. Campaign planning passes the
promise and channel brief. The new skill uses available composition or image-generation tools;
it does not implement an image model, asset importer, server or new studio.

Project-specific image sources are documented only in the consuming repository. The
reusable skill takes supplied or authorized images. Keep originals/private references intact,
inspect derivatives for identifying metadata and visible private details, and keep remote
photo transfer within the authorized image/provider scope. Brief, image output, editable source and actual export checks remain distinct.

Updated the skill descriptions, workflow map, README, research navigation and historical
harvest's ownership note. The website repository's private thumbnail guide, AGENTS pointer
and content strategy now name `thumbnail-production` directly for Codex and Claude Code.
No public application output, content strategy publication or platform upload is part of this.

## Ranked further opportunities

### M1: design-record extraction, strongest next change

Current owner: [web-app-design](../../skills/web-app-design/SKILL.md#1-establish-the-product-and-scope),
its documentation-only early exit, and
[deriving a design record](../../skills/web-app-design/references/design-synthesis.md#deriving-a-design-record).
The description advertises both building a surface and documenting an existing system.
The body correctly stops documentation work before design direction or product edits.

Proposed owner: `design-record`. Input: the existing product, authoritative guidance, tokens,
primitives and inspected rendered examples, or an explicitly limited public reconstruction.
Output: source-backed `DESIGN.md` with intent/implementation/observation distinguished.
Proof: existing decisions preserved, new rules source-linked, documentation gates passed,
and no product restyling. This can be requested repeatedly without building an interface.

Smallest implementation: move that branch and its provenance into a self-contained bundle;
remove documentation creation from web-app-design's trigger, leaving a named handoff. Keep
applying a design contract in the build skill. Update navigation and existing callers.
Validate documentation-only and UI-build requests separately, with an adversarial case where
repeated literals disagree with an accepted design rule. Do not impose a token schema.
Effort: small documentation extraction; main risk is blessing accidental implementation as
intent or creating cross-bundle reference dependencies. Proposed, not implemented in this run.

### M2: interactive graph authoring, conditional

Current owner: [diagram-design](../../skills/diagram-design/SKILL.md),
[interactive graph contract](../../skills/diagram-design/references/interactive-graphs.md),
`scripts/draw-graph.mjs`, `graph-model.mjs`, `graph-svg.mjs`, browser checker, assets and tests.
The inspected entry point builds offline HTML from a strict node/edge model, includes trusted
local controls, and preserves a static no-script figure. Its comparison/export and interaction
proof differ materially from drawing a static Mermaid/SVG figure.

Possible owner: `interactive-graph`. Promote when repeated standalone search/tracing/compare
requests make direct discovery useful. Static diagrams and interactive maps currently share
source grounding and relationship semantics, so both can still be one coherent diagram job.
No evidence here shows that the current conditional routing fails.

Smallest implementation if selected: move the complete renderer, model, examples, assets,
references and tests together. Keep static diagram design in its owner, with a handoff for
interactive work. Preserve inert labels, CSP, offline/no-script fallback, directed-route
semantics, overwrite protection, exact export dimensions and browser proof. A new skill
containing instructions alone would not be the extraction. Effort: medium because packaging
and tool paths move. Acceptance: existing CLI/contracts, standalone install, search/tracing,
comparison, no-route/reset, keyboard, actual SVG/PNG exports and offline checks pass.

### M3: standalone campaign results, conditional capability gap

Current owner: [content-marketing](../../skills/content-marketing/SKILL.md#4-review-the-experiment),
[observation contract](../../skills/content-marketing/references/campaign-input.md#observations-from-authorized-exports),
`scripts/performance.py:analyze` and `scripts/campaign.py:validate/build`.
The analytics function is already a distinct internal owner. The public builder requires
nonempty campaign claims and items and emits planning briefs plus a performance CSV.

Possible owner: `campaign-review` for already-published owned-channel exports, separate from
campaign creation. Promote when actual exports or repeated results-only work exist. There
are no real audience results in this round. A new skill that still requires invented campaign
items would distort the input, so a prose-only split is not sufficient.

Smallest useful change if selected: an observation-only input and CLI using the existing
cohort analysis, with one canonical implementation, plus a report and next experiment. Do not
copy analytics into a second bundle or create a generic tracking service. Decide how the
standalone installation owns the shared analysis before moving it. Preserve first-N-hours
windows, raw definitions, missing versus zero, at least three peers, no causal/pooled audience
claim, and CSV safety. Acceptance: results-only input works without fabricated claims/items;
partial, unavailable and incomparable data remain visible; current planning output stays
compatible. Effort: medium; new public input contract and meaningful regression checks needed.

## Deliberately retained boundaries

The ledger gives an individual reason for all 41 retains. Important rejected split ideas:

- Narration/captions/render export currently share a film's timeline and manifest. Separate
  owners could leave stale audio, timings or captions. Revisit with a concrete standalone
  audio/caption job, not merely a long reference file.
- Query plans, locks and row security are PostgreSQL diagnosis branches with common caller
  and engine semantics. Do not invent generic database skills from a format split.
- Audit/edit modes usually inspect or change the same object under the same evidence contract.
  A read-only result alone does not mean every audit needs another skill. In contrast, a
  source-backed design record has a different final artifact and independent use.
- Test auditing, speed work and approved pruning preserve one regression ledger and approval
  IDs. New names must not loosen removal gates or duplicate test-policy machinery.
- Social outliers and comment listening answer a bounded study of other accounts. Owned
  campaign review and explicit distribution drafting already have separate owners.

## Evidence, checks and limits

Two supplied-text calls used `ollama-workers`, local `gemma4:31b-mlx`, no cloud route or
provider change. Request `aacf4f25e00449c9b6f4ed0806e833d1` extracted branches from the full
web-app-design body. Parent verification accepted the audit/document/build artifact facts;
its boolean labels do not decide architecture. A requestable audit can remain a mode.

Request `02d6fd59eedc4304a6d5e8794b334ad0` classified ten prompts against five skill descriptions.
It chose thumbnail-production for five thumbnail/cover requests and did not choose it for
five neighboring requests. It abstained on a responsive-app request and photo backup; this
limited candidate set omitted fit-surface. This is a single offline description check, not
native harness discovery, an invocation trace, a no-skill control or a behavioral pass rate.
Parent reviewed each returned classification. No model-created architecture change was applied.

Final check results are recorded below after local integration. Paired blind skill/control
execution, full skill behavior, real image production, asset access, native automatic
selection, platform upload and public deployment remain NOT RUN. The round does not invoke
the explicit hardening workflow. For behavior/selection proof, explicitly request
`$harden-skill skills/thumbnail-production` or `/harden-skill skills/thumbnail-production`.

No new tests: the implementation moves procedural ownership and routes existing callers;
there is no new bundled runtime. Existing packaging, installation and script suites cover the
mechanical boundaries. A future observation-only campaign CLI needs its own regression proof.

## Final local validation

| Check | Result |
| --- | --- |
| Catalog checker | PASS: 45 skills, zero errors |
| Required Python suites, including bundled Node contracts | PASS: 124 tests across ten suites, all suite exit codes 0 |
| New skill structural inspector | PASS: zero errors and warnings for canonical bundle and an isolated single-bundle copy |
| Scoped installer | PASS: both scratch harness paths, then canonical Codex and Claude links; 1 skill, 0 conflicts, 0 stale links; no pruning |
| Changed relative links/anchors and 20,000-byte file cap | PASS; checked against final local content |
| Whitespace and Gitleaks current-content scan | PASS |
| Integration identity and project routing | PASS: canonical content matches the candidate; project writes matched recorded hashes; both installed links resolve to canonical source |
| Native automatic selection, paired skill/control and real image production | NOT RUN; offline advisory classification is separate |
| Project app build/browser and external publication | NOT RUN: documentation-only local work; no app source change or publication authority |

The older native quick validator's rejection of the pre-existing supported `compatibility`
key remains a known validator mismatch from the first harvest; it was not rerun or used as
this round's authority. The repository checker and current structural inspector accept it.
Initial inspection commands used an incorrect relative path and then omitted `--format json`;
both attempts were corrected before accepting structural evidence. No failed check is treated
as a pass. Full logs and original content remain in session scratch for continuation.

At the end of the local implementation round, changes were uncommitted. The maintained source,
research records, private project
pointers and scoped installed links are updated. Existing dirty work and unrelated skills,
configuration, accounts and providers are preserved. No image or private photo was uploaded.

## Process lessons, rollout and recheck

The earlier extend-the-owner heuristic missed an independently requestable outcome. The
user's direct correction justifies the concise boundary guidance added to authoring now;
no change to skill-research's execution workflow or blanket split policy is needed.
The recent catalog consolidation is evidence for preserving meaningful contracts, not a
reason to prohibit new skills. Length and reference count were triage signals only.

Source reads were batched too broadly in several calls; relevant clipped ranges were reread
before relying on their content. Keep this execution lesson in the report; global instructions
already own bounded output. The local advisory exposed a genuine early-stop branch but cannot
establish better agent performance. More skill names add discovery metadata even when their
bodies load separately. No token, cost or speed savings are claimed.

Install only thumbnail-production through the existing scoped installer after source checks;
preserve unrelated copies, links and stale entries. Existing motion-film and content-marketing
links already point at the canonical checkout. Roll back by restoring the recorded pre-split
paths and callers together, then remove only the new task-created links when that rollback is
authorized. Never prune unrelated skills. Recheck on actual request patterns, native selection
failures, new tooling contracts, provider/photo scope changes, or contradictory real exports.
