# Video review loop: post, article and eleven resources

Observed October 26, 2026, Pacific/Honolulu. Local harvest, complete within the coverage below.
Branch: `research/video-review-loop-20261026`; base `cc63e26579301ef13a33ae2ffe4950ddda5fa17b`.
The user selected the post. This session chose the dispositions and owns only its isolated
worktree. No catalog sweep, installation, upstream execution or publication was authorized.

The useful addition is reference-versus-draft comparison machinery. The existing film skill
already owns source-backed data, story, deterministic timing, review and export. This round
adds a local event-pair extractor and makes reference conformance explicit. A loop alone
does not establish truthful data, faithful timing or a correct export.

## Source recovery and coverage

Recovered the [exact post](https://x.com/francescoinweb3/status/2114600805579763971) from
Francesco's public profile. Read its complete body and confirmed its quoted
[production-studio article](https://x.com/francescoinweb3/status/2108882188624121896).
The post displays October 25, 2026, 8:11 PM; the article displays October 10, 1:27 AM.
The browser's display timezone is unknown. The post's player reports unavailable media;
its depicted first-fail/second-pass sequence and audio are **UNAVAILABLE**, not verified.
Article text was read from its introduction through all eight parts and availability/end.
Embedded article videos were not played. The article includes an unfilled image placeholder.

All eleven substantive GitHub destinations in Part 5 were resolved, their complete source
trees inventoried without truncation, and selected implementation paths inspected at pinned
revisions. Fifty-three source files were retrieved; retrieval does not mean every line was
reviewed. The [resource ledger](2026-10-26-video-review-resources.md) records each revision,
rights, inspected path, functional result and limit. This goes beyond the prior
[README-level assessment](2026-10-25-claude-production-studio.md).

The named `spec.md`, `data.json`, `story.md`, `Scene.tsx`, `timing.ts` and `final.mp4` are
workflow artifacts, not linked downloads. No source bundle for this exact film was exposed.
Claude Code is the harness; Remotion is a renderer, not an autonomous reference reviewer.
Reference media and the claimed figure queries were not supplied. Profile, social reactions,
Telegram and course promotions are excluded. Downstream template catalogs, examples,
dependencies and linked media were not recursively audited. Followed evidence dependencies
are listed below; this is not a dependency-security audit of eleven projects.

Read authoring, curation, workflow navigation, registry/index, newest delivery report and
checker. Its unrelated PR/tooling work does not expand this film round. The prior studio
report's missing pinned revisions/licenses/helpers formed this round's first queue. Embedded
media and behavior/control evidence remain open. Existing dirty source-index and public
catalog audit/disposition files were excluded; other research worktrees were left intact.
The resumable state and full retrieved sources stay outside the repository. Shared integration
is pending with this branch's uncommitted patch; no other checkout was changed.

## Claim checks and independent evidence

Searches included distinctive exact post wording, `spec.md story.md Remotion reference`,
the author plus loop/video, Remotion determinism/licensing, and agent-evaluation limitations.
Exact wording searches initially found only related reposts. Those were discovery leads,
not corroboration. The author's own profile supplied the exact primary post. No usable
controlled comparison established that this loop improves video quality or catches all errors.

| Claim and locator | Checked supporting or limiting evidence | Verdict and local consequence |
| --- | --- | --- |
| Post: file checkpoints make the loop inspectable | Article Part 6 and inspected upstream plans, timeline/render/QA tools | Supported as a workflow pattern. A filename is not a validator; reuse project records |
| Post/article: editable code supports exact repairs | Remotion `use-current-frame.ts`, GSAP `seek`, howseen comparison/render source; [Remotion flickering guide](https://www.remotion.dev/docs/flickering), frame-order and readiness sections | Conditional. A one-line source change can affect many scenes and still needs new rendered evidence |
| Post: stills catch a title landing a beat late | Paired-image tools expose appearance, while the reference event and sound occur over time | Incomplete evidence. Check consecutive frames, agreed cue times and audio; do not infer pacing from matching endpoints |
| Article Parts 2/6: query visibility means the number is checked | [Anthropic announcement](https://claude.com/resources/articles/dashboards-and-motion), October 8, documents queries and refresh timestamps, not correctness | Unsupported inference. Retain existing metric-definition, checked-snapshot and reconciliation rules |
| Article Parts 1/6: nothing downstream becomes stale | [Motion guide](https://support.claude.com/en/articles/17454997-get-started-with-claude-motion), editing/export sections, documents separate MP4 download | No automatic exported-file refresh established. Existing revision/export checks remain necessary |
| Article: available native studio features | Same official announcement and guide describe Motion beta on Team/Enterprise and separate Dashboards/Docs/Slides/Design | Supported as documented availability, not this account's entitlement or a required film stack |
| Article Part 5: an open-source/free stack, plus Mort1d as an index | Pinned licenses and actual template/tool sources in the resource ledger | Overbroad. Remotion has special terms; GSAP is not MIT; Remotion-skills reuse rights unresolved; Mort1d ships a toolkit |
| Post: a loop makes video trustworthy; article: a taste/pipeline pair supplies most quality | [Anthropic evaluation guide](https://www.anthropic.com/research/demystifying-evals-for-ai-agents), January 9, task/trial/grader definitions and grader limitations; no matched film trial found | Unverified comparative or comprehensive guarantee. Named checks and actual review matter, not iteration count or a score |

The primary manuals and source code establish mechanisms, not comparative effectiveness.
Anthropic is separate from the post's author but has its own product incentives. Its evaluation
guide is not an independent video-quality benchmark. Context7 resolved Remotion to
`/remotion-dev/remotion/v4.0.537`; that version's frame-order guidance was read separately
from the newer pinned repository. No newer example was silently treated as the same version.
FFmpeg's web filter manual timed out; installed 8.1.1 filter help and real decoding supplied
the relevant implementation proof. GSAP's linked license page redirected to an offline page;
no missing terms were inferred. Source reuse rights do not cover third-party clips or brands.

## Capability comparison and decisions

Candidate totals: **2 adopt, 5 retain, 3 gap, 4 reject**. Each candidate has one disposition.
Per-resource implementation observations and the source/local matrix are in the linked ledger.

| ID | Disposition | Decision and owner |
| --- | --- | --- |
| C1 | Adopt | `motion-film/scripts/compare_frames.py` closes the narrow paired-still gap exposed by howseen's comparison tools. Local inputs, explicit event times, actual timestamps, aspect fitting, source hashes and new-directory writes; no extra Python dependency |
| C2 | Adopt | `render-review.md` separates reference conformance from blind comprehension, compares adopted relationships, and invalidates dependent evidence after shared timing edits. The production record gains a conformance status |
| C3 | Retain | Film step 2 already owns sources, metric meanings, disputed-number routing, fictional labels and one checked data snapshot. No second data schema needed |
| C4 | Retain | `production.md` and `direction.md` already require a brief, scene purpose, reference specification, staged stills/animatic/full pass and specific repair ownership |
| C5 | Retain | Film step 4, Remotion guidance and production revision checks already cover explicit time, frame-order independence, readiness and cache identity |
| C6 | Retain | Reuse the project's renderer. `animate` and `ui-motion` own live interfaces. Engine libraries are functional dependencies, not replacement review skills |
| C7 | Retain | Existing delivery rules already distinguish render, encoded acceptance, approval and publication. The post grants no authority for this round to export, post or install |
| C8 | Gap | Reference event/beat analysis and audio-cue measurement: owned by film direction/timing. Need a local analyzer with tempo/phase uncertainty, source timestamps and manual correction; acceptance must include half/double tempo and offset cues. Next action: bound a music-led task before choosing an analyzer |
| C9 | Gap | Reviewed speech cleanup with original-to-edited transcript mapping and EDL playback: film footage/narration owns it. `repurpose-long-video` selects clips but does not provide this whole edit bay. Need local reviewed-cut application plus retimed words/captions; acceptance preserves emphasis, context, source and A/V sync. Next action: use a cleared or synthetic recording and explicit edit scope |
| C10 | Gap | Complete authored-film template, soundtrack and integrated QA: film renderer/audio owns it. Existing local probe and sheets are partial. Need one selected project adapter and a difficult-shot render with encoded sound/cue checks. Next action: select a concrete film and existing engine; do not build a universal studio |
| C11 | Reject | Mandatory six filenames or one file per stage would duplicate existing manifests and impose packaging without a consumer need |
| C12 | Reject | Guaranteed one-line isolation, instant revision and no re-render. Shared cues, data, typography and encoded output can change together |
| C13 | Reject | Fixed passes, self-awarded taste scores, mandatory ambient layers and universal UI distance/timing bans. They neither prove acceptance nor fit every film |
| C14 | Reject | Blanket free/open-source claims and a mandatory taste-plus-pipeline pairing. Rights and missing capability must be assessed separately |

Fresh design: keep the current film owner and project renderer, with a reusable comparison
adapter at its review boundary. A second studio skill or general orchestration service adds
ownership without closing these gaps. The conformance distinction belongs in render review,
not a competing critic protocol. Existing direction, production, render-review, Remotion,
data/reconciliation and UI owners received the refinement pass before retaining their rules.

## Applied changes and validation

Added the original comparison helper, its usage reference and three decoder-backed regression
tests. Extended render review, production-record checks and source provenance, and updated the
research navigation/registry. The helper copies no upstream code or assets. Its repeated
extraction operation belongs in a script; it does not judge pictures or synthesize a film.
The source index crossed the 20,000-byte commit limit after adding its review pointer.
Moved its existing craft-source section verbatim to `sources-craft.md`, keeping the original
index anchor and a link. This preserves the prior evidence without bypassing the size gate.

| Final check | Result |
| --- | --- |
| `python3 scripts/check.py` | PASS: 45 skills, zero errors |
| Installer/checker and all bundled Python suites | PASS: 124 tests across ten suites, including eight film tests |
| `node --test skills/diagram-design/scripts/test-graph.mjs` | PASS: six tests; also exercised by the diagram Python wrapper |
| `git diff --check`, task-file size/whitespace and research links | PASS |
| `gitleaks dir --no-banner --redact .` | PASS: no leaks found |
| Synthetic paired-image inspection | PASS for extraction, left/right order and aspect fitting only |
| Blind skill/no-skill behavior, automatic selection and installed state | NOT RUN |
| Exact post video | UNAVAILABLE in the browser player |
| Upstream runtime, real authored film, playback and listening | NOT RUN |

These are single local checks, not pass-rate or quality-improvement measurements.
Three focused tests cover
mixed frame rates and actual source timestamps, reference/draft orientation, non-square pixel
aspect fitting, existing-output preservation, missing-frame failure and invalid times.
One early fixture expectation used an ideal 1/6 second for Matroska; the decoded file actually
uses millisecond timestamps, 0.167. The expectation was corrected to the source's real time.
This reinforces why the manifest reports decoded timestamps rather than a nominal frame grid.

Procedural behavior with a blind no-skill control is **NOT RUN**. Tool integration tests are
not that comparison. Run `/harden-skill motion-film` or `$harden-skill motion-film` when
behavioral evaluation is wanted; this explicit-only workflow was not invoked. Automatic
selection, installed state, upstream runtimes, a real authored film, playback and listening
were not tested. The local synthetic comparison image was opened and inspected.

## Process lessons and recheck triggers

The prior studio report identified exactly which evidence was shallow; this round pinned
licenses and inspected tools instead of repeating an overview. GitHub license metadata said
Other for several repositories whose actual file grants MIT with asset exceptions. Read the
file before deciding rights. Some early combined reads exceeded their output budgets; the
relevant omitted sections were recovered with bounded source ranges. Search failed to locate
the exact wording, while the author's public profile exposed the original immediately.

The prior report already records oversized reads and repeat-source discovery. Current source
intake and output-budget instructions cover these lessons; no additional research-skill rule
is justified. No worker reports were used. No upstream installer, scraper or account change
was needed. The exact post's media failure remains visible rather than being replaced with a
different demo.

Recheck the post's video when playable, any selected component's exact license before reuse,
the three functional gaps when a film task makes their scope concrete, and comparative claims
only with matched tasks, raw outputs, review burden, costs and an independent acceptance bar.
Keep library clock behavior, media rights and final-export approval separate. Commit, push,
PR, merge and installation remain **NOT RUN** and outside this round's authority.
