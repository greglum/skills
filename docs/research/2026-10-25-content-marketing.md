# Owned content marketing: implementation and pilot

October 25, 2026. Branch `feat/content-marketing`, base `main` at
`65fd797b34c0e5b9342b985aa3722b61a1d10055`. Greg requested review, refinement and merge of the
[Portlock assessment](2026-10-25-portlock-youtube-ideas.md), plus an owned skill if it would
serve marketing greglum.com work and driving traffic to YouTube and LinkedIn. Greg selected
developers and AI builders as the first audience. This request authorizes repository delivery;
it does not authorize marketing publication, site deployment, account changes or paid calls.

Built `content-marketing`: a portable local campaign package and measurement workflow.
Its advantage for this task is an owned-content brief, usable link routes and reproducible
measurement without a paid scraper. No measured traffic advantage or general model-performance
advantage is established. Competitor discovery and transcript collection remain unimplemented.

## Evidence and choice of owner

The original source is Brandon Chin's MIT-licensed
[YouTube Outliers](https://github.com/BrandonChin827/youtube-outliers-claude-code/tree/e353727aa0a6f3083feae1ba986405d22e890af8),
version 1.2.0, revision `e353727aa0a6f3083feae1ba986405d22e890af8`, committed September 28, 2026.
The assessment records selected implementation coverage, rights, 43 matching Git blob hashes,
source/local capability comparison and synthetic reproductions. The source implements useful
scoring/history/exports, but applies a generic view curve, computes range counts after a cap
and permits incomplete analysis through its renderer. These findings justify design departures,
not a claim that its live service is broken.

A fresh design for our stated goal starts with work Greg owns and can demonstrate. It needs
one campaign contract joining public proof, channel briefs, CTA routes and later observations.
`distribution-draft` already owns explicit LinkedIn/X drafting decisions; extending it into
analytics and YouTube planning would distort that scope. `motion-film` owns film production,
and `reconcile-metric` owns investigation of a disputed metric. None ships this campaign loop.
The new owner reuses those boundaries rather than adding posting, media generation or accounts.

Current sources inspected October 25, 2026:

| Source | Relevant observation and consequence |
| --- | --- |
| [YouTube link rules](https://support.google.com/youtube/answer/13748639?hl=en-GB) | Shorts description/comment URLs are not clickable; external long-form links depend on advanced-feature access. Validate actual placement. |
| [YouTube Advanced Mode](https://support.google.com/youtube/answer/16766491?hl=en) | Compare the same measured publication lifespan, not inferred lifetime estimates. |
| [LinkedIn personal post analytics](https://www.linkedin.com/help/linkedin/answer/a6538517) and [Page analytics](https://www.linkedin.com/help/linkedin/answer/a564051) | External-link visits, impressions and broader Page clicks have different meanings. Keep definitions and scopes separate. |
| [Campaign URL parameters](https://support.google.com/analytics/answer/10917952?hl=en) | Tags identify referrals when existing destination analytics captures them; adding a tag does not install or verify capture. |
| [Greg's public workflow](https://greglum.com/how-i-build) | Browser recovered the full page and its shared-rules, skills, isolated-edit and release-check sections. A self-hosted film is present; it is not evidence of a published YouTube video. |

The live page was read through the browser because web fetch failed. The site's local
instructions and public-copy rules were read, but its unrelated dirty source was not used
as proof of deployment or copied into this catalog. No private project/client names, source
identifiers or analytics were put in public material. Living documents carry observation dates;
no SDK integration or mutable API adapter was introduced. Summaries and implementation are
original; no upstream code, prompt text, media or licensed wording was copied.

## Implemented slice

| Outcome | Owning implementation and check | Boundary |
| --- | --- | --- |
| Source-backed campaign planning | `skills/content-marketing/SKILL.md`, input contract, neutral example and `scripts/campaign.py` | Agent verifies factual meaning; script validates fields and claim references. |
| Complete channel briefs | Required title, hook, outline, CTA, claim IDs, metric plan and predeclared decision rule | No missing outline or invalid claim reference passes. Missing real links or unverified sources remain blocked. |
| Referral link preparation | Owned-site host checks and standard URL parsing; consistent platform/campaign/item tags | Only unblocked outbound owned-site links tagged. Internal links and YouTube/LinkedIn destinations stay canonical. |
| Comparable observation review | `scripts/performance.py`: exact account/platform/format/metric/definition/scope/window cohorts | Actual first-N-hours exports, no generic age curve. Partial and unavailable rows remain visible but do not enter peer medians. |
| Honest descriptive baselines | Leave-one-out median with at least three complete peers; zero denominator and insufficient peers yield no ratio | No confidence tier, pooled audience total or claim of causal effect. |
| Replayable artifacts | Input digest, claim sheet, statuses, all observation rows, JSON/Markdown/CSV exports | No ranking cap affects totals; no provider call. Existing output directories are never overwritten. CSV formula-like text is inert. |

CLI:

```bash
python3 skills/content-marketing/scripts/campaign.py campaign-input.json --out campaign-review-01
```

Python standard library only. New skills remain automatically discoverable by default.
No specific model/provider, hook, scheduler, credential store, account connector or analytics
service is selected. The skill points to the separate explicit distribution workflow when
its approval ledger is wanted; it does not invoke that workflow automatically.

## First Greg campaign package

A local pilot was built from the observed public workflow page. Its audience is developers
and AI builders. Promise: show how one agent-generated UI change becomes reviewable through
source tracing, a separate checkout, browser inspection and release checks. This is a proposed
explanation of the documented workflow, not a claim that a new demonstration was executed.

The package contains a LinkedIn workflow-page brief, a YouTube walkthrough brief and a later
LinkedIn-to-video promotion brief. The first has a source-backed destination and tagged link.
The YouTube description route stays blocked until its account link access is checked. The
video-promotion brief has a null destination until Greg supplies the actual video URL. No
video ID, watch count or observed traffic result was invented.

The pilot's first complete seven-day result establishes a baseline. Stop for a misleading
promise or broken route; revise from specific developer feedback. A subsequent comparable
experiment needs an agreed target based on actual baseline and effort. Tagged-site sessions
remain unverified until an existing reporting path captures them. This task does not add
analytics or post the drafts. Pilot inputs and generated files remain in session artifacts,
not committed analytics or a second project instruction file.

## Review and behavioral evaluation

An independent reviewer read all new skill, script, reference, fixture and test files against
the catalog authoring guide and Greg's coding standards. Six public-CLI integration tests
passed. The initial review found no material code or boundary defect. A second review checked
the final decision-rule refinement and schema/document agreement, with no material findings.

A blind paired task gave fresh native agents the same supplied source snapshot and raw
LinkedIn export. One received the skill; the control used normal judgment without the catalog
or its implementation. Both inherited the parent model/settings. Each wrote to separate local
folders, with no browsing, accounts, provider calls or publication. Inputs included a real
seven-day cohort, a partial count, an unavailable count, a lifetime count and unknown YouTube
link access. An independent judge inspected the actual artifacts against task outcomes rather
than a preferred schema; it first classified empty and one-channel-only outcomes as failing
and partial respectively.

Both initial packages passed. Both preserved source claims, kept missing/lifetime/partial
values out of comparable results, and held the Short route for verification. The control used
a valid cohort median of 25; the skill used a valid leave-one-out comparison, with the 80-count
post at 4x its three-peer median of 20. Those definitions are different and do not conflict.
The control provided more concrete decision rules and production detail. This is evidence
against claiming general superiority of the skill's prose.

Refinement: campaign input now requires `decision_rule`, rendered before results; instructions
require choosing practical repeat/revise/stop criteria in advance. A first test may establish
a baseline. A numeric target is a business choice, never statistical significance. The closest
invalid-input suite covers omission. Fresh agents then reran the same original task on the
final skill without earlier outputs or expected findings. Both packages passed independent
outcome review. The skill now carries its concrete rule in input, rendered brief and manifest.
The control retains a fuller collection protocol; the skill supplies explicit claim locators
and consistent machine-readable decisions. No overall superiority was established. This is
a fresh execution pair after refinement on the same inputs, not a held-out evaluation.

This is bounded behavioral evidence, not a pass rate or growth trial. No harness usage/token
savings measurement was requested or inferred. Automatic selection and installed discovery
remain untested. The skill was not installed by this task.

## Dispositions and applied edits

- **Adopt:** new owned-content campaign owner and deterministic validation/link/measurement
  machinery; observed source capabilities informed separation and replayable exports.
- **Adopt:** official link-placement and metric-definition boundaries, and the predeclared
  review rule supported by the independent comparison.
- **Retain:** distribution-draft's explicit decision ledger, motion-film production ownership,
  reconcile-metric's investigative scope, public-copy privacy and ordinary action authority.
- **Gap:** competitor collection/transcripts, raw-export adapters and live campaign outcomes.
  Add a provider adapter only for an actual collection need, agreed schema, access and cost.
- **Reject:** unvalidated universal age curves/confidence claims, growth guarantees, a paid
  scraper prerequisite, algorithm tricks, automatic posting and a new analytics installation.

Added the skill to README and the workflow map, this implementation and the source assessment
to the research index, and reviewed maintainers to the marketing author registry. The earlier
assessment remains evidence of the original review; the later build changes local coverage.
No unrelated diagram or research-skill changes are included.

## Validation and delivery

- PASS: catalog checker, 41 skills, zero errors; 83 bundled Python tests, including six
  meaningful public-CLI integration cases for the new tooling. No bundled JavaScript tests
  are present on this base.
- PASS: original-source blob integrity, synthetic source probes, live public-page read,
  generated Greg pilot, independent code review and final paired behavioral outcome checks.
- PASS: documentation links, whitespace, authored-file size budgets and installer dry run
  for the new skill, with zero conflicts and no installed-state mutation.
- FAIL, compatibility limit: the known older bundled
skill-creator `quick_validate.py` rejects the catalog-supported `compatibility` field; the
owning catalog checker passes it. That helper mismatch is recorded rather than removing
material prerequisites to satisfy an older schema.
- NOT RUN: real campaign publication, traffic/quality outcomes, live provider/API billing,
  automatic harness selection, installation and website analytics capture. No paid calls.

Repository commit hooks passed the checker, bundled tests and staged secret scan. PR CI
and a merge guarded by the reviewed head SHA remain delivery gates. The exact PR/merge
state is reported in the task closeout. Preserve
the original dirty checkout and concurrent work. No external marketing publication is part
of repository delivery.

Recheck live links, account entitlements, analytics definitions and existing capture before
using a real campaign. Measure real traffic before claiming improvement. If behavior later
fails on representative tasks, use an explicitly requested skill-hardening run rather than
adding rules from a single anecdote.
