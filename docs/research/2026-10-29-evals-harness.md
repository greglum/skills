# Eval claims and a sponsored harness case

October 29, 2026, Pacific/Honolulu (October 30 UTC). Focused local harvest, with
publication and installation outside scope. Base main:
`5338447891182d5daa087fddaa7ddce6c26c3590`.
Branch: `research/evals-harness-20261030`. Current parent session owns integration in
isolated worktree `skills-evals-harness-20261030`; shared checkout was clean. Existing
research worktrees were preserved. Window: the supplied posts through this observation.

## Result and limits

Both sources provide useful workflow leads. Neither proves comparative effectiveness.
Applied two procedural refinements to harden-skill's existing evaluation reference.
No new skill, service, runner or dashboard was built. Behavior benefit remains untested.
Run `/harden-skill skills/harden-skill` explicitly for a later behavioral evaluation;
this research invocation did not invoke that audit.

The first post's attribution to an unnamed Anthropic engineer and its reported numerical
results remain unverified. The second source discloses a paid Viktor partnership. Its
reported app behavior has no inspected source package or independently reproduced run.

## Method and coverage ledger

The parent performed source recovery, independent search, local owner comparison and edits.
No catalog-wide lanes or worker agents ran. Independent retrievals were batched where useful.
The resumable state is outside the repository, named `skill-research-evals-harness-state.json`.

| Source | Coverage and access boundary | Rights and disposition |
| --- | --- | --- |
| [hayato post](https://x.com/hayatomaruu/status/2115937640730022139) | Full body recovered through Safari. Accessibility truncated the text; screenshot inspection recovered all five steps and the closing text. Displayed October 29, 12:43 PM, timezone unknown. Attached video not played or transcribed | Unknown reuse rights; no copied text, prompts or media. Discovery for A1/A2/R1/X1/X2 |
| [beamnxw article](https://x.com/beamnxw/status/2115870070866133253) | Full introduction, five sections and partnership disclosure recovered in the status page's accessibility tree. Displayed October 29, 8:15 AM, timezone unknown | Unknown reuse rights; no copied prompts or media. R2/R3/X3 |
| [Viktor announcement quoted in article](https://x.com/viktor_com/status/2112958756242018540) | Embedded promotional text read, October 21 displayed; attached media deferred. Product homepage destination identified as `https://viktor.com` | Promotion; not independent outcome evidence |
| Article cover and inline media | Links ending in IDs 2115869825603870720, 2115858654427566080, 2115861312341172224, 2115861450660950016, 2115861648913186816, 2115861714658893824, 2115861924097220608, 2115862121359560704, 2115862979614851072, 2115863043829624832, 2115863229867970560, 2115863356028399616, 2115863420591284224; under the article's `/media/` route. Deferred, no full image or playback review | Screenshots cannot reproduce package integrity or runtime behavior; no media-based adoption |
| Referral reply | Visible `ref.viktor.com/beamnxw-x-6` destination and paid-partnership label inspected; referral not followed | Promotional branch, excluded from technical corroboration; no signup or purchase |
| [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents), Anthropic engineering | January 9, 2026; definitions, capability/regression, dataset roadmap, graders and transcript-review sections inspected. Living page, no immutable pin | Reuse rights unestablished; original synthesis only, A1/A2/R1 |
| [Viktor approvals](https://viktor.com/docs/approvals) | Living page: required actions, per-tool settings, always-approve and decision handling | Vendor documentation, no independent enforcement test; R3 |
| [Viktor security](https://viktor.com/security) | Selected approval, provider and FAQ sections, not a security audit or compliance report | Vendor claims; page rights unestablished; R3 |

All living pages observed on this report's date. Direct web opens of both seeds returned
cache misses. Browser inventory reported the browser backend disabled in Work settings;
native Safari remained available and recovered both bodies without changing settings or
logging in. Exact-ID searches found no usable indexed copies. The first post quotes the
second seed; that is a shared link, not independent corroboration. Profiles, engagement,
replies other than the disclosed referral, and site navigation were excluded.

## Claims and independent research

| Claim or review question | Evidence and limits | Verdict and consequence |
| --- | --- | --- |
| The proposed recipe starts with 100 prompts, calls success above 80% too easy, and targets 50% | Anthropic distinguishes capability from regression evaluation; its roadmap permits smaller initial sets. No universal threshold established | Reject numerical policy X1; adopt A1 |
| Inspect outcomes and paths, rerun comparable evals | Anthropic's grader and transcript sections support inspection while warning against rigid tool sequences | Supported with limits; A2/R1 |
| Named model gain of 9%, 6% due to a dodged bug; three years lost; universal day-one return | Searches for the attribution, bug and percentages found no usable primary experiment or identified speaker. Video remains unreviewed | Unverified, not refuted; X2 |
| An eval set can generate itself for free and fix itself through CI | No inspected runner, dataset, costs or reviewed labels supplied | Unsupported automatic-improvement claim; X2 |
| A small app can keep evidence, owner decisions and publication separate | Sponsored article describes a three-project desk, supplied-file checks, persistence and JSON export. Source ZIP and original QA records were not linked as accessible deliverables | Anecdote, not reproduced. R2/R3; no parity claim |
| Local deliverable implies local-only build processing | Review question, not an author assertion. Viktor security documentation names external inference providers | Local output cannot establish processing location; retain existing provider boundaries R3 |
| Every sensitive action is approval-gated | Security page uses broad wording; detailed approval docs distinguish mandatory built-ins and configurable integration tools | Settings-dependent documentation, enforcement untested; R3 |
| Reported time savings justify replacing the current workflow | Paid partnership, no baseline, denominator, timing record or independent trial | Unverified effectiveness; reject service adoption X3 |

Searches included exact post IDs; Anthropic evals, transcript and failure guidance;
quoted attribution; numerical bug story; Viktor approval/security; and the desk filename.
No independent reproduction of either seed's reported outcomes was found. Anthropic is
independent of the posters, but its own internal anecdotes are not external replications.
Viktor documentation establishes documented features only. Search failures do not establish
that missing evidence does not exist.

## Capability comparison and dispositions

| ID and outcome | Source mechanism | Local owner and actual coverage | Decision |
| --- | --- | --- | --- |
| A1: preserve known behavior while probing weaknesses | Primary evaluation guidance | `harden-skill/references/evaluation.md` already freezes cases and checks regressions, but did not distinguish the two case groups | Adopt case grouping and separate reporting; retain the existing case count and safety/apply gates |
| A2: inspect consequential behavior without prescribing one solution path | Primary grader guidance | Same owner requires process checks, but its pairing instruction could be read as an ideal-route requirement | Adopt required-behavior wording and acceptance of valid alternatives |
| R1: comparable trials, independent grades and trace evidence | Post recommendation plus independent method reference | Evaluation reference already records environment parity, controls, lucky passes, judge calibration and material claim checks; loop-engineering freezes acceptance and records content identity | Retain after refinement review; no duplicate rule or new automatic agent |
| R2: distinguish available source copies from inventory and supplied QA | Sponsored case description | `extract-documents` inventories sources, records available identities, losses and coverage; `app-verifier` only certifies steps run or marked unverified | Retain procedures only. Neither ships a release-desk application; no feature-parity claim |
| R3: persistence and authority are separate from a claimed success | Case description and vendor documentation | `to-spec/references/ai-system-contract.md` separates context, actions, recovery and evidence; `app-verifier` requires observed end states; loop-engineering preserves action boundaries | Retain. No supported correction found in these owners |
| X1: universal pass-rate/sample thresholds | Social prescription | Would misclassify regression protection | Reject |
| X2: numerical anecdotes, free automatic improvement and guaranteed return as policy | Unreviewed recording and unsupported claims | No verified causal or cost evidence | Reject adoption; preserve claims as unverified |
| X3: build a generic release desk or install Viktor | Anecdotal app and promoted service; app code unavailable | No reusable release-desk implementation exists locally. Source mechanism is not inspectable, and this task supplies no decision backlog or source packet requiring that product | Reject speculative implementation and installation. Revisit for an actual release-desk request with supplied inputs and observable persistence/export checks |

Totals: 2 adopted, 3 retained, 0 actionable gaps, 3 rejected candidates. Unknown source
implementation is an access limit, not an established tool capability gap. A fresh catalog
would keep evaluation in harden-skill and project apps in their projects; no packaging rebuild
would improve these bounded outcomes.

## Applied changes and proof

- `skills/harden-skill/references/evaluation.md`: A1 at case selection and A2 at grading;
  source note stays inside the installable bundle. Shared safety/regression passes remain
  gates but do not count as added value. Cost: two short procedural refinements,
  no dependency or runtime maintenance. Existing safety gates remain intact.
- Research registry/index link this record; README links the portable protocol.
- Behavioral comparison, automatic selection and installed state: NOT RUN. No effectiveness,
  latency or cost improvement is claimed. The complete procedural path requires a fresh
  controlled trial; static checks cannot supply that evidence.

## Validation

- PASS: `sh scripts/verify.sh`, exit 0 on the final procedural edit. Catalog validator:
  48 skills, zero errors; installer/validator and all bundled Python/JavaScript suites passed.
  The log includes expected error-path fixtures; their messages are not failed suite results.
- PASS: `git diff --check`, exit 0.
- PASS: `gitleaks dir . --redact --no-banner`, exit 0, no leaks found.
- NOT RUN: blind skill/control comparison, automatic selection, installation, original video
  transcription, source-app runtime reproduction and publication.
- UNAVAILABLE: first-post speaker/experiment provenance and article deliverable source packet.
  Both seed bodies were available through Safari.
- Final report/navigation edits were rechecked with the catalog validator and diff check;
  unchanged bundled executable tests were not repeated for report-only changes.

## Process lessons

Safari's rendered body recovered material that the web reader could not. Its first-post
accessibility node truncated the content, requiring a screenshot. Existing source-intake
already covers both cases; no new recovery rule is justified. Several shell reads were too
broad and clipped output. Scoped rereads recovered the material used for decisions; broad
searches also returned irrelevant results and were narrowed. No worker claims needed correction.
The earlier browser-recovery report already records the same access lesson, so it remains
in that existing owner rather than adding another rule here.

## Not done and recheck triggers

Inherited AI-video generation/editor gaps and blind/control evaluation remain outside this
round. Recording provenance and numerical claims need an identified original talk or transcript.
Article outcomes need the source packet, release ZIP and an authorized isolated reproduction.
A behavioral trial must check both case groups and valid alternative methods while preserving
mandatory safety failures. Service use needs a concrete target and authorized data scope.
No source content was copied, no media downloaded, no accounts connected, and nothing committed,
pushed, installed or published. Recheck on those evidence changes or contrary trial results.

## Review and delivery follow-up

The user authorized review, revision and merge into private main, followed by a review of
pending local main changes and open PRs. Independent standards and spec review identified
one export dependency: README linked a private report excluded by `.gitattributes`.
Removed that report link while retaining its portable protocol link. Corrected the claim
table to describe 100 prompts as the post's proposed recipe, not an explicit exact requirement.
The reviews found no remaining evaluation-rule defect. Behavior benefit remains untested.
Delivery requires current-main integration and the exact-head local-ci gate; final revision,
logs and merge evidence are retained in the delivery receipt outside this research record.
