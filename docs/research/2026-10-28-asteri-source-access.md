# Asteri MotionClone assessment and browser recovery

Observed October 28, 2026, Pacific/Honolulu (October 29 UTC). Focused URL harvest,
not a catalog sweep. Base `3f12a0787e6eb06ccb0f1c171c66d7190fde0006`, branch `main`.
This session is the sole writer/integrator of the five changed paths listed below. The
initial checkout was clean; all current changes belong to this round. Other worktrees
are excluded. Scratch source, state and logs stay outside Git. Local research, edits and
checks were authorized during intake. The follow-up authorizes review, revision, commit,
push, PR creation and merge to private `greglum/skills` on branch
`research/x-browser-recovery-20261028`. Other publication, account connection and upstream
execution remain outside scope.

## Result

Safari recovered the primary post without signing in. This supersedes the initial blocked
assessment. The earlier stop was premature: only the in-app browser backend was disabled.
The user corrected that stop and requested durable workaround documentation.

MotionClone supplies implemented reference reconstruction, comparison playback and exports.
It is useful as a source of workflow ideas, but its quality, speed and reliability remain
unverified here. No project-wide open-source license is assigned. No upstream code, prompts or media
were adapted into the catalog. No upstream software was installed or executed. The supported edit strengthens the existing X recovery
procedure; it does not introduce a new browser tool or film engine.

## Recovery and source coverage

The supplied [post URL](https://x.com/asteri_eth/status/2115496727893410053?a=4OGKZ-deEt22uEYPdHE&s=46)
was opened at its [canonical address](https://x.com/Asteri_eth/status/2115496727893410053).
It identifies Asteri, `@Asteri_eth`, and displays 7:31 AM, October 28, 2026; display timezone
unknown. Its opening introduces MotionClone and its closing asks readers to bookmark the
repository. Accessibility text included the opening and end but truncated a long middle node.
Scrolled screenshots recovered the exports, editable-project commands and Windows setup
paragraphs. Primary post text was read in full across those views. A video frame was visible;
full playback, audio and demonstration accuracy were not reviewed.

Recovery ledger:

| Route | Result |
| --- | --- |
| In-app browser | UNAVAILABLE: local browser use disabled in Work settings |
| Web reader | Cache miss; no primary text |
| Exact quoted status-ID search | No results |
| Available-surface inventory | Found Chrome extension and native app controls |
| Chrome extension tab request | Automatic approval review rejected it under the user's installed-Chrome restriction, citing persistent keychain entries. No retry or indirect Chrome route |
| Native Safari through computer-use controls | PASS: primary post text, author, displayed date, link and closing text recovered without login or settings changes |

| Source | Inspected scope and identity | Rights and use |
| --- | --- | --- |
| Asteri post above | Full body across accessibility and scrolled screenshots; October 28, 2026 | Rights unknown; discovery/claims only |
| `https://t.co/C5aaEcvy5N` | Visible destination `https://github.com/blixvip/MotionClone.git` | Followed as primary tool source |
| [MotionClone](https://github.com/blixvip/MotionClone/tree/9873ef2760a721b085d0c397ac46c598fb48676e), blix / blixvip | Pin dated October 26, 2026, 19:00 -06:00; README, THIRD_PARTY.md and root tree; bounded code sections below | No project-wide license; component notices do not license the whole app. No adaptation |
| [Recording and exports](https://github.com/blixvip/MotionClone/blob/9873ef2760a721b085d0c397ac46c598fb48676e/docs/RECORDING.md) | Full text; project export versus full archive and comparison outputs | Source's documentation, no copied procedure |
| [MotionClone agent guide](https://motionclone.lol/agents) | Full page, observed date above; Windows scope, approximate results, editable formats and limits | Same vendor evidence chain; living-page rights unestablished |
| [Meta engineering: quality assessment](https://engineering.fb.com/2018/03/09/video-engineering/quality-assessment-of-360-video-view-sessions/), March 9, 2018 | Conventional non-360 SSIM section and limitations of representation, alignment and averaging | Independent primary implementation account; no copying. Does not evaluate MotionClone |
| [Quoted October 13 launch-video playbook](https://x.com/Asteri_eth/status/2109983305034563817) | Preview only; DEFERRED as a separate marketing/income branch, not needed to assess the linked implementation | No claim or lesson adopted from it |

Other repository projects, social/community/donation links and general navigation were not
followed. They do not support the adoption. Provider-pricing guidance was not verified because
no pricing or CLI integration recipe is adopted. Repository checkout was retrieved to scratch
for static reading only; a sandbox DNS failure was resolved by the approved public-source
retrieval path. No upstream launcher, dependency installer or tests ran.

## Claims and independent checks

Searches covered MotionClone/blixvip implementation limitations and security, plus synchronized
reference comparison and metric limitations. Search also surfaced an unrelated ICLR research
project named MotionClone; it was excluded by repository identity. Repetitions of the vendor's
claims were not independent corroboration.

| Claim | Evidence and verdict | Local consequence |
| --- | --- | --- |
| X/YouTube/Vimeo/local references become editable HyperFrames scenes | `app/media.py:37-55` uses yt-dlp for listed public hosts. `scene_pipeline.py:163-257` samples scenes, calls analysis, validates/caches scene projects and performs bounded corrections. `rebuild_author.py:130-155` invokes Codex with images and validates structured output | Implemented source paths, runtime unverified. G1 |
| Original and reconstruction play together with seeking and speed controls | `web/comparison.js:17-27,70-99` sets both times and rates and corrects drift above 0.12 seconds | Implemented synchronization, not proof of exact frame lock. Existing event-pair review remains necessary. R1/G2 |
| Comparison MP4, rebuilt MP4 and editable ZIP are distinct outputs | RECORDING.md distinguishes those outputs; `app/reconstruction.py:145-160` writes rebuilt project files/assets; full archive includes source/app code | Supported export distinction. Legacy faithful export in `hyperframes.py:184-192` includes source.mp4 and must not be confused with independent reconstruction. R2/G2 |
| No pasted API key means free, offline or inherited agent settings | README explicitly states account limits and reference-frame transmission. `rebuild_author.py:137-147` ignores user config and selects a model default | Keyless login is documented; stronger privacy/cost/settings conclusions are unsupported. X1 |
| A high metric proves accurate reconstruction or saved effort | Scene correction uses sampled SSIM-based comparisons and fixed acceptance values; Meta describes frame alignment and averaging limits for a different encoding task | No independent MotionClone quality/time trial found. Scores are diagnostic; no universal threshold adopted. X2/R1 |
| 500+ stars and reduced guesswork establish effectiveness | Historical star count and claimed workflow savings were not measured | Not used as evidence. X2 |

## Capability comparison and decisions

| Outcome | Source mechanism | Local owner and actual coverage | Disposition |
| --- | --- | --- | --- |
| Recover an X source after one browser fails | Actual Safari recovery through native app controls | skill-research/source-intake has browser fallback but did not explicitly test alternatives after a backend failure | A1: inspect inventory, use another permitted route and recover truncated text with screenshots |
| Reconstruct arbitrary reference clips into editable scenes | Scene sampling, Codex requests, validated scene schema, merge, checkpoints and bounded repair | motion-film supplies reference measurement and project-driven production; no bundled reference-to-scene reconstruction engine | G1: missing implementation, not feature parity |
| Interactive synchronized comparison and branded comparison MP4 | comparison.js plus recording export machinery, inspected at bounded depth, unrun | pair_event_frames.py produces identified static event pairs; compare_frames.py compares still pixels. No synchronized player/comparison-MP4 product | G2: useful missing machinery, separate from static checks |
| Verify adopted motion relationships and preserve editability | Reference comparison plus saved editable project | direction.md, render-review.md, pair-event-frames.md and production.md already require measured relationships, explicit time pairs, consecutive frames, independent playback and saved edit round trips | R1/R2: retain within that procedural and static-tool scope |

Adopt (1): A1 is an original refinement to source-intake. It prevents one disabled backend or
truncated text node from ending source recovery prematurely. It preserves access barriers,
user browser restrictions and approval decisions. The direct user correction supports this
immediate fix. Maintenance cost is seven conditional lines and a clarified fallback sentence.
The original recovery owner remains the simplest fresh design.

Retain (2): R1 measured reference matching and bounded pixel evidence; R2 saved-source round
trip, media clearance and truthful export proof. Inspected all four owner references above,
plus frame-comparison.md, for partial guidance and navigation gaps. No further supported film
edit remained: the missing functions are actual tooling, and repeating checks would not build
them. No new film skill, engine or metric threshold was added.

Gaps (2): G1 needs a project-owned, provider-authorized reconstruction adapter with a schema,
cleared short reference, checkpoint identity and an editable export that passes a saved copy
and timing edit. It carries model/runtime/dependency cost; unknown upstream rights prevent
code adaptation. G2 needs a synchronized comparison surface or encoded paired sequence with
explicit time mapping, verified seeks, rate changes, drift behavior and output-frame checks.
Use an existing project tool first; otherwise scope it against an actual film brief. Neither
substantial product is justified solely by this source intake. Select the project and the
requested output before implementation; no installation or provider selection is implied.

Reject (2): X1 equating keyless access with offline/free/config-preserving use; X2 treating
stars, vendor examples or sampled metric scores as independent quality or savings evidence.
These reject inferences, not claims that the author supplied those stronger guarantees.

## Applied paths and validation

Changed source-intake.md, this report, source index, author registry and README navigation.
README links the reusable recovery procedure, not this internal report. Research remains
outside public archives. No source copies, account details or media are committed.

`sh scripts/verify.sh`: PASS, catalog validator and all bundled suites, exit 0.
`git diff --check`: PASS. `gitleaks dir . --redact --no-banner`: PASS, no leaks found.
Final documentation validator: PASS, 48 skills and zero errors.
Final-file supplied-procedure trial: PASS, one manual run. After reading the final
source-intake text, inventoried permitted surfaces, selected native Safari, refreshed its app
control state and reloaded the canonical post. The accessibility view again truncated the
middle text node; scrolling screenshots exposed the export/setup paragraphs. Confirmed the
author, displayed date, repository destination and closing text without login or settings
changes. This demonstrates the documented route on this post.
Paired blind skill/control evaluation: NOT RUN; A1's general behavioral benefit remains
untested. This trial does not show that future agents will independently select the route. Explicitly invoke
`$harden-skill skills/skill-research` or `/harden-skill skills/skill-research` for that comparison.
Native selection, MotionClone execution and complete demo playback: NOT RUN.

## Process lessons and rechecks

The initial answer generalized an in-app backend failure to all browser access and asked for
pasted text too soon. Inventory plus a permitted native browser resolved it. Accessibility
output then truncated the post's middle despite the full rendered text; screenshots completed
coverage. The user correction is recorded in A1 rather than copied into global instructions.
No memory store was changed. Large batched reads clipped output; adoption-bearing source and
owner sections were recovered in bounded follow-ups. No process change is needed for that
already documented output rule.

Recheck on browser/backend/tool policy changes, altered X rendering, source/license changes,
a concrete reference-reconstruction brief or independent matched evaluation. Preserve the
Chrome rejection; do not treat Safari success as permission to use a prohibited browser.
Prior Tobi package/license, footage-adapter and behavioral-evaluation rechecks remain unrelated
and open. The initial harvest made no commit, push, PR or merge. Private delivery proceeds
under the follow-up authorization; no installation or publication to other destinations.

## Delivery review

Independent standards, task-scope and source/license/privacy reviews found no implementation,
rights or privacy blocker. Revised the stale authority statement and clarified that scratch
source retrieval did not adapt upstream material into the catalog. The standards review
requested a final-file recovery trial; the single supplied-procedure Safari run above closes
that gap. Blind/control and automatic-selection evidence remain unrun. Delivery uses the
repository's exact-head local CI and guarded merge path, without changing protection.
