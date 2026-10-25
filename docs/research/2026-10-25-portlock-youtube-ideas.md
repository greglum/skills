# Portlock Creative's YouTube Outliers skill

Observed October 25, 2026. Focused URL assessment and local harvest, updated after Greg
supplied the implementation repository. Base: `main`,
`65fd797b34c0e5b9342b985aa3722b61a1d10055`. Window: current public pages and the pinned
September 28 source revision. The parent researcher chose dispositions; no catalog sweep.

The repository supplies useful machinery our catalog lacks: competitor collection,
age-adjusted outlier scoring, view history, relevance selection and repeatable exports.
Its MIT license resolves the earlier unknown repository reuse rights. It remains a lead
for the existing social-research gap, with confirmed reporting and validation limits.
The initial assessment made no skill changes. Greg later authorized an owned marketing
workflow; see the [implementation record](2026-10-25-content-marketing.md). No upstream
bundle was installed.

## Method and coverage

The first pass recovered the signup landing page, privacy notice and terms through the
browser. It could not inspect the delivered skill. This follow-up supersedes that access
limit: Greg supplied a mail link whose encoded destination was the public GitHub repository.
The repository was opened directly; the recipient-specific tracking URL is not retained.

Upstream: [BrandonChin827/youtube-outliers-claude-code][repo], revision
`e353727aa0a6f3083feae1ba986405d22e890af8`, committed September 28, 2026. Skill metadata
says version 1.2.0. Web, shell and browser-archive retrieval failed. The GitHub connector
retrieved the full 43-file tree at the pinned revision into temporary storage.
Every downloaded file matched its Git blob hash.

Read the full skill, README, license, security/setup references, scorer, fetcher, HTTP,
history, notes, report renderers, CLI, environment/tracking modules and installer. Setup
source was read in relevant ranges for secret handling, channel resolution and status.
The test tree, templates and onboarding design were retrieved but not fully audited.
This is selected implementation review, not a security certification.

The authoring/curation guides, workflow map, existing research owners and URL
assessment guidance were checked. Nearest local owners inspected:
reconcile-metric, distribution-draft, motion-film, deslop and skill-research. Direct catalog
search found no bundled competitor collector, view-curve scorer or social-research runtime.
The [content-factory report](2026-10-23-content-factory.md) already records this gap.

The original binding was clean. Concurrent diagram and skill-research work is now dirty;
its files were recorded separately and preserved. This round owns only this report and its
README/source-index/author-registry entries. State and source probes live outside the repo.

## Source ledger and link boundary

| Source | Revision/date, content and rights | Consequence |
| --- | --- | --- |
| Portlock Creative / [landing page](https://portlockcreative.com/youtube-idea-skill/) | Living page, October 25 observation; full visible copy and preview description, not the pictured dataset; publication date unknown | Original discovery, not effectiveness proof |
| Portlock Creative / [Privacy](https://portlockcreative.com/privacy), [Terms](https://portlockcreative.com/terms) | Both updated September 30, 2026; full notices read; website content rights reserved, personal use permitted | Marketing collection and possible service costs disclosed; no guaranteed growth |
| Brandon Chin / [repository][repo], [skill][skill], [license][license] | Pinned SHA above; MIT, copyright 2026 Brandon Chin; full skill and selected implementation read | Reuse is possible with notices; real functional gap, no automatic import |
| ScrapeCreators / [Channel Videos](https://docs.scrapecreators.com/v1/youtube/channel-videos/) | Living official API docs, October 25; pagination, cost and response example | Confirms pagination exists but the source does not use it; date-field mismatch needs a live contract check |
| ScrapeCreators / [Transcript](https://docs.scrapecreators.com/v1/youtube/video/transcript/) | Living official docs, October 25; language, fallback and costs | Current no-caption response is documented as uncharged; source's extra-credit description may overestimate |
| Google/YouTube / [Analytics tips](https://support.google.com/youtube/answer/12942217?hl=en), [CTR FAQ](https://support.google.com/youtube/answer/7628154?hl=en) | Living official docs, October 25; formats, audiences and traffic comparisons | Patterns can inform ideas; views alone do not isolate causes |
| Google/YouTube / [Recommendation performance](https://support.google.com/youtube/answer/16559650?hl=en), [Advanced Mode](https://support.google.com/youtube/answer/16766491?hl=en) | Living official docs, October 25; audience/packaging and measured lifespan comparisons | Support audience fit and matched-age comparison; do not validate Portlock's generic curve |
| Google/YouTube / [Three-minute Shorts](https://support.google.com/youtube/answer/15424877?hl=en) | Living official docs, October 25; length, aspect ratio and upload-date rules | A 60-second cutoff alone cannot certify format exclusion |

The original seed's substantive links were privacy and terms, both inspected. The new
repository links to Claude Code and the ScrapeCreators account portal are product/account
entrypoints; neither was signed into. Provider documentation was followed for data and cost
claims. The Notion-specific Markdown specification referenced in a renderer was deferred:
no connector execution or Notion compatibility claim was needed. Source tests and the design
spec remain available for a later adoption audit. Navigation, profiles and contact links
were excluded. No recursive repository-link crawl, accounts, credentials or paid calls.

Independent searches covered the supplied source, provider APIs, video-age comparisons and
format definitions. No independent evaluation of this particular skill was found. Official
YouTube guidance is independent of Brandon Chin; provider docs establish only provider
contracts. Repository claims and code are one evidence chain, not independent corroboration.
No library/CLI integration recipe was adopted, so no versioned SDK documentation was needed.

## Delivered capability versus local coverage

Implementation evidence below is pinned to the source above. Local descriptions are not
claimed as equivalent machinery. The synthetic checks exercise source behavior only.

| User outcome | Upstream mechanism | Local owner and entrypoint/status | Decision |
| --- | --- | --- | --- |
| Collect competitor videos | `fetch.py` calls ScrapeCreators once per tracked handle; setup resolves handles | No implementation; extract-documents handles supplied corpora, not a live watchlist | Gap |
| Rank unusual performance | `scoring.py` adjusts views by a general curve and compares nearby uploads | reconcile-metric supplies a reconciliation procedure, not this scorer | Gap |
| Preserve history | `history.py` saves timestamps, age, views and method version, upserting one observation per UTC day | No competitor observation store; generic provenance is instructions only | Gap |
| Pick relevant ideas | Agent relevance labels feed `notes.shortlist`; normally three per creator, relaxed if needed to fill five | No reusable ideation/shortlist implementation; distribution-draft starts with owned source content | Gap |
| Analyze hooks | Paid transcript fetch, language fallback and 5,000-word cap; agent writes explanations and titles | motion-film grounds film scripts; no competitor transcript-to-idea pipeline | Gap |
| Produce repeatable artifacts | `publish` renders Markdown, CSV, chat Markdown and Notion Markdown from saved JSON/notes without refetching | No equivalent competitor-report renderer or schemas | Gap |
| Publish optional Notion page | Skill instructs the agent to create/update through a connector and save page ID | No bundled equivalent; source renderer is not proof of connector delivery | Gap; external publication remains separate |
| Disclose limitations and protect authority | Coverage notes, cost prompts, private key setup, untrusted-content rules | Existing source/authority rules and local owners cover the procedure | Retain only those procedures; not feature parity |

The first seven rows describe one coherent missing workflow, not seven proposed skills.
The functional advantage is clear even though growth, recommendation quality and API
reliability remain unmeasured.

## Scoring and claim verdicts

In `scoring.py`, an upload's estimated lifetime views are its observed views divided by a
fixed age-curve share. Its baseline is the median such estimate for up to 15 uploads nearest
in publication date, excluding itself and neighbors younger than three days. The score is
observed views divided by that baseline times the candidate's curve share. This is an
age-adjusted model, not a comparison of actual view counts observed at the same age.

Candidates must be at least 12 hours old, have 1,000 views, fall within the requested window
and have at least three usable neighbors. Scores are rounded to one decimal before the 2x
threshold; 5x marks a breakout. Three or four neighbors yield a sparse label. High confidence
requires eight neighbors and a candidate at least three days old; these are heuristic labels,
not calibrated statistical confidence. Saved history does not yet calibrate the curve.

| Claim | Checked evidence | Verdict and limit |
| --- | --- | --- |
| Fair comparison across upload cadence and age | Local baseline code is implemented. YouTube Advanced Mode supports comparisons over the same measured lifespan. | Partial support: nearby uploads help contextualize, but the hand-set universal curve has no supplied calibration or validation. |
| Reports cover a week through six months at the same scan cost | Fetcher requests only the first latest-upload page, ignoring continuation tokens. CLI records partial coverage. | True as a requested filter over one page, not complete historical coverage. Real returned page size and service billing were not tested. |
| All breakouts and range totals are reported | CLI sorts and truncates to `max_results` before computing `by_range`; default cap is 60. | Qualified: totals count retained candidates, not every qualifying result. Synthetic reproduction below. |
| Top five are diverse and relevant | `notes.shortlist` ranks relevance then score and prefers core channels. | Implemented, with a relaxed creator cap when necessary to fill five. Judgment quality is untested. |
| Report explains why videos worked | Main Markdown marks explanations as inference; chat/Notion tables do not retain that qualifier. No causal experiment. | Hypotheses only; title, hook and thumbnail explanations are not verified causes. |
| Free skill means low/zero operating cost | MIT resource, ScrapeCreators requests, agent usage and optional connector. Transcript docs charge returned captions and say missing language captions are uncharged. | Free source, paid operation; cost estimates are not usage reconciliation. Source's fallback surcharge description may be stale. |

## Confirmed limits and synthetic checks

A temporary parent-written probe used a fixed UTC time, synthetic channels, an injected
fetch function and temporary content/config directories. Socket connections were blocked;
no API key was loaded and no provider or installer was called. Retrieved source hashes
matched the pinned repository before execution. This is not a blind skill/control trial.

1. **Range counts after truncation:** two fixture channels each produced one qualifying
   candidate under the real scorer. With `max_results=1`, the three-month count was one,
   although two qualified before the cap. Responsible code: `outliers.py:135-149`.
2. **Analysis contract not enforced by the renderer:** notes containing only a recommended
   title passed `notes.validate`. `publish` then wrote all four export files with no clusters,
   relevance or breakdowns. It logged a shortlist mismatch but did not fail. Responsible
   code: `notes.py:46-81`, `outliers.py:183-203`. The skill separately tells the agent to check
   completeness; a successful render alone does not establish that check happened.
3. **Date-schema dependency:** a fixture shaped like the provider's documented example,
   with `publishedTime` but no `publishDate`, was dropped. `fetch.py` deliberately requires
   `publishDate`; its comments report a September live observation, whereas current provider
   docs omit that field. This is a confirmed conditional drop, not proof the live API is
   broken. Validate the actual contract before use; do not silently substitute an approximate
   timestamp. Normalization reports no per-record rejection count.
4. **Coverage disclosure works:** a 90-day request with fixture data reaching only 65 days
   emitted coverage notes for both channels.
5. **Format filter is limited:** a 120-second record passed `is_long_form`. That filter knows
   duration and a live flag, not aspect ratio or explicit Shorts type. YouTube permits longer
   Shorts, but whether the upstream channel endpoint includes them was not exercised.

Other source observations: scan/transcript spending consent is a skill instruction;
`run` and `transcript` do not mechanically require a confirmation flag. Optional `collect`
does. HTTP failures and empty results both become an empty list, with a combined coverage
reason. Secret setup writes a private config using restricted modes and atomic replacement;
API requests send the key to ScrapeCreators. YouTube handle checks use public YouTube pages.
Optional Notion delivery transmits reports through the user's connector. Local storage does
not establish a local-only workflow or runtime security.

## Decisions and applied changes

| Candidate | Disposition | Owning text reviewed and consequence |
| --- | --- | --- |
| Complete competitor research pipeline | Gap | Expand the existing social-research gap with this inspectable MIT implementation and acceptance checks below. No current owner ships the necessary machinery. |
| Source-grounded drafts, audience and film story | Retain | distribution-draft steps 1/3, motion-film steps 1-3 and deslop already own those procedures. They do not supply competitor analytics; widening their triggers would confuse ownership. |
| Metric provenance, baseline and sampling checks | Retain | reconcile-metric steps 1-3 already require population, denominator, transformations, time/freshness, precision and completeness. The observed limits fit those checks; adding a YouTube-specific rule would duplicate them. |
| Authority, costs, untrusted input and completion evidence | Retain | skill-research URL/source-intake/capability comparison and curation already cover these boundaries. The initial report needed better evidence, not another execution rule. |
| Generic curve and confidence labels as validated fairness or growth evidence | Reject | No calibration, held-out validation or channel outcome comparison supports that inference. |
| Whole-bundle import as the default harvest | Reject | MIT removes the earlier rights blocker, but does not resolve scoring, schema, validation or portability work. Claude-specific paths/tool grants and Notion recommendations need adaptation. |

Totals: zero skill adoptions, one expanded existing gap, three retained candidates and two
rejected candidates. Updated this assessment, source index and registry to remove the stale
unavailable-skill and unknown-repository-license statements. README already links the report.
No licensed source was copied into the catalog, so no imported-code notice was added.

A fresh implementation would keep collection separate from deterministic scoring/rendering,
with a validated normalized input contract and explicit coverage before ranking. For the
existing social-research gap, the smallest complete first slice is a provider-neutral offline
command over an authorized video export: preserve raw views/dates, compute a declared baseline,
produce ranked JSON/CSV/Markdown and require complete analysis notes before final rendering.
Add a paid collection adapter only for a named provider/data/cost scope.

Extending local drafting/film skills cannot supply that pipeline. Adapting the MIT code is
plausible and cheaper to investigate than inventing everything, but needs maintained schema
fixtures, corrected pre-cap totals, strict note validation, neutral harness paths and a
reviewed baseline policy. Using the external bundle may suit Claude Code users who accept
its service dependency and heuristic model; it is not installed or endorsed here.

The later user-authorized build addresses owned-project marketing, not competitor collection.
Its [implementation record](2026-10-25-content-marketing.md) carries the revised local coverage,
acceptance checks and delivery authority. Competitor collection remains a separate gap.
Acceptance for that gap: malformed or partial input cannot masquerade as a clean empty
scan; totals are computed before display caps; timestamps and exclusions survive exports;
notes cover every candidate exactly once; heuristic estimates remain labeled; and render
retries spend no credits.

## Validation and remaining work

- PASS: all 43 retrieved files matched their pinned Git blob hashes.
- PASS: synthetic scoring, partial-coverage disclosure and local render path executed.
- FAIL against the stated completeness expectation: the cap changes range counts and the
  renderer accepts incomplete analysis. These are upstream findings, not local regressions.
- PASS: `python3 scripts/check.py`, 40 skills, zero errors; bundled unittest discovery,
  78 Python tests across catalog scripts and five skill suites. No JavaScript tests found.
- PASS: `git diff --check`, owned Markdown link targets and unchanged unrelated file hashes.
- NOT RUN: full upstream suite, live API/schema/billing check, installer, hidden key dialog,
  model-driven ideation, Notion publication, automatic selection and blind/control comparison.

No skill behavior changed and no new repository tests were added. Completion of this source
assessment does not mean the upstream tool is production-validated. The research invocation alone authorized no publication. The later review/refine/merge
request authorizes repository delivery; it does not authorize platform posting or paid calls.

## Process lessons and rechecks

The supplied implementation changes the initial assessment materially: procedural overlap
cannot account for its runnable scorer/history/export pipeline. The follow-up compares delivered functions directly; no research-skill change belongs
to this delivery. The earlier access limit was real; it is now resolved, not evidence against the tool.

Direct network and archive recovery wasted effort; the connector supplied exact source with
hash verification. Code comments, skill promises and current provider docs differed in date
fields, fallback billing and hard versus relaxed selection limits; inspect each responsible
layer before carrying a claim forward. These remain dated findings, not new global rules.

Recheck API response fields and billed credits before a live pilot; no secret or provider
access is needed to review the normalized export path. Recheck scoring after channel-specific
history calibration exists. Recheck completeness, cap totals and portability before reuse.
Growth benefits require actual channel outcomes and a matched comparison, beyond source tests.

[repo]: https://github.com/BrandonChin827/youtube-outliers-claude-code/tree/e353727aa0a6f3083feae1ba986405d22e890af8
[skill]: https://github.com/BrandonChin827/youtube-outliers-claude-code/blob/e353727aa0a6f3083feae1ba986405d22e890af8/youtube-outliers/SKILL.md
[license]: https://github.com/BrandonChin827/youtube-outliers-claude-code/blob/e353727aa0a6f3083feae1ba986405d22e890af8/LICENSE
