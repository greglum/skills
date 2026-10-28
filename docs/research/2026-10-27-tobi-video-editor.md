# Tobia Donadon Video Editor V2 assessment

Observed October 27, 2026, Pacific/Honolulu (October 28 UTC). Focused URL harvest;
no catalog sweep. Base `f0d62f5a40e0accce616e6ab91c35351e231ea25`, branch
`research/tobi-video-editor-20261027`, isolated worktree `skills-tobi-video-editor-20261027`.
This Codex session is its sole writer and integrator. Main was clean when bound; other
worktrees and installed links are excluded. Resumable state stays outside Git.
The initial invocation covered local research, edits and checks. The user's follow-up
authorized review, revision, commit, push, PR creation and merge in `greglum/skills`.
Purchase, installation and publication to other targets remain outside scope.

## Result and limits

Useful editing-workflow leads, insufficient evidence to endorse replacing a human editor.
Two procedural refinements were applied to motion-film: preserve verbatim evidence for
speech cuts, and compare color corrections at matching source frames. Neither implements
an automatic editor. Package inspection, real footage review and blind skill/control
comparison remain unrun. Invoke `/harden-skill skills/motion-film` in Claude Code or
`$harden-skill skills/motion-film` in Codex for an explicitly requested behavioral audit.

A fresh design would keep the project's renderer, timeline and style owner, adding an
editing adapter only for a concrete footage brief. Existing ownership fits these checks;
a new skill, effects library or general editor framework would add no supported value here.

## Source coverage and rights

The seed is [How to Get Rid of Your $25/Video Editor with Claude](https://x.com/tobiadonadon_/status/2115190452202660333).
Chrome recovered the whole article through its closing paragraph, author and displayed
11:14 AM, October 27, 2026 timestamp; display timezone unknown. The in-app browser failed
with a socket error, web fetch had a cache miss, and exact-ID search returned no results.
Chrome initially timed out to a blank tab; inspected that tab before navigating successfully.
The author sells the promoted bundle. No engagement or income figure is treated as proof.

Both substantive outbound links were inspected in full public-page text. Navigation,
profiles, footers and unrelated examples are excluded. Embedded demos, cover media and
audio were not reviewed, so this assessment makes no audiovisual quality claim.

| Source | Coverage, identity and rights | Use |
| --- | --- | --- |
| Seed article, Tobia Donadon / Tobi | Full text, date above; reuse rights unknown | Discovery and claims only |
| [Video Editor V1](https://www.tobiadonadon.com/projects/construct/material/skills/video-editor) | Full public text including prerequisites, plan and examples; email-delivered package unavailable, no license inspected | Workflow leads; no delivery requested |
| [Video Editor Pro](https://www.tobiadonadon.com/projects/construct/material/setups/video-editor-pro) | Full public offer, feature list and closing price; paid package/masterclass unavailable, rights unknown | Advertised capabilities; no checkout opened |
| [HyperFrames](https://github.com/heygen-com/hyperframes/tree/8b1f88b3c06175f43fbdbe1af6e53933847cb195) | Pin dated October 28 UTC; README quickstart, skills and requirements; license header Apache-2.0; audio-effects documentation, tracks-add-up section. No renderer source audit or execution | Dependency context, not evidence of V2's implementation |
| [CrisperWhisper](https://www.isca-archive.org/interspeech_2024/zusag24_interspeech.pdf), Wagner, Thallinger and Zusag, Interspeech 2024 | Abstract/introduction, section 4.3.2 and limitations; figures not inspected, redistribution rights unestablished | Independent evidence for A1, no model adoption |
| Adobe [frame comparison](https://helpx.adobe.com/uk/premiere/desktop/edit-projects/compare-edits-to-source-clips/compare-edits-to-clips-in-the-program-monitor.html), January 21, 2026 | Comparison modes, same-frame review and before/after placement; living-page rights unestablished | Independent mechanism for A2 |
| Adobe [color matching](https://helpx.adobe.com/premiere/desktop/correct-color/add-color-effects/match-color-between-shots.html), August 18, 2026 | Reference selection, changing brightness and face-region weighting; living-page rights unestablished | Scope and limitations for A2 |

No source text, prompts, code or media were copied. Public access and the engine's license
do not establish redistribution rights for the author's packages or demonstrations.
Secondary links from the engine README were not crawled: no CLI recipe or engine adaptation
is adopted. The article's masterclass remains inaccessible; its advertised duration is not
content coverage.

## Claims and independent checks

| Claim | Evidence and limitation | Verdict and consequence |
| --- | --- | --- |
| One workflow handles cuts, captions, face correction, masking and mixing | Article and product pages are one vendor evidence chain. No package source or runtime; Adobe establishes existing editing mechanisms, not this product's quality | Advertised, unverified implementation; G1-G2 |
| Assessment inference: word timings alone establish filler locations | This is a method being assessed, not an explicit author claim. The paper distinguishes verbatim speech and disfluency localization; cleaned ASR output can omit audible events. No model benchmark was reproduced | Insufficient on their own; A1 requires source-audio verification |
| Before/after previews help assess changes | Adobe separates same-frame effects review from different-shot comparison and asks for representative changing footage | Mechanism supported; A2 maps through cuts before comparing |
| Editing is free or costs one payment | V1's page requires a paid Claude plan and other tools. Article says $15; V2 page displays €15. These establish advertised prices, not total cost or checkout terms | Mixed; R2 rejects a zero-total-cost claim |
| A large preset set and learned style replace an editor | Public V2 lists 63 effects, six caption styles and nine moods; article also advertises 20 templates. Counts and preference machinery cannot be verified from the package | Unverified; R1/G3 |
| The workflow scales paid client work | No controlled quality, time, repair-cost or business results found | Unsupported effectiveness claim; R3 |

Independent searches covered exact author/product reviews and limitations, speech-timestamp
and disfluency failures, and same-frame color comparison. The two exact author/product
review queries returned no results. Search absence does not refute the product. FFmpeg
loudness and Whisper source results were discovery leads, not adopted API evidence.
The engine's current README requires Node 22+, while V1's offer says 18+. Without its
bundle pin this is a compatibility question, not proof the offered version is broken.

## Capability comparison and decisions

The local film bundle ships `probe_export.py`, `contact_sheet.py`, `compare_frames.py` and
`pair_event_frames.py`. Their roles are export measurements, review sheets, pixel differences
and paired extraction. The extractor was read: it binds media digests and requested/decoded
times, fits frames without cropping and writes to a new directory. It does not choose edits,
correct footage, transcribe speech or judge visual quality. The neighboring long-video skill
ships sentence-boundary selection; that does not supply within-sentence retake removal.

| ID / decision | User outcome and source evidence | Local owner and actual coverage | Action |
| --- | --- | --- | --- |
| A1 adopt | Speech cuts supported by complete spoken evidence; independent ASR research | `genres.md`, Recorded-footage edits: existing timing rules, no ASR bundled | Distinguish verbatim from cleaned text and verify proposed removals against audio |
| A2 adopt | Fair correction previews; Adobe same-frame mechanism | Same branch plus existing paired extractor: extraction implemented, correction not implemented | Map output to source frame; hold crop/viewing conditions and inspect moving footage |
| T1 retain | Captions, safe areas and intelligible mixed sound | `narration.md` and `render-review.md`: procedural checks; probe helper measures metadata only | Owner refinement found no further supported change |
| T2 retain | Plan first, saved versions and reusable style | `production.md` gates/saved-source round trip and `genres.md` reusable-style handoff; procedural coverage | Existing source ownership and persistence checks suffice at this scope |
| T3 retain | Reuse an existing rendering engine | `SKILL.md` steps 1 and 4: project renderer first | No engine migration or new dependency |
| G1 gap | Automatic retake/filler editing and caption production | `motion-film`, with long-video selection nearby; no complete raw-footage editor shipped | Next: a selected local ASR plus editable cut list and renderer adapter. Accept on cleared footage with retakes/meaningful pauses, correct retained words and remapped captions. Medium maintenance; package/version evidence or a concrete project brief needed |
| G2 gap | Face correction and text behind a moving subject | Film direction/review exists; no face tracker or matting pipeline bundled | Next: selected local correction/matte path into existing renderer. Accept moving hair/hands, occlusion edges, skin detail and encoded output. High dependency/model cost; needs footage, rights and runtime choice |
| G3 gap | Automatically learn editing preferences across videos | Explicit reusable-style handoff is already covered by T2; no automatic preference-extraction implementation | Next: first prove project-owned explicit style settings on different content. Add automatic extraction only for a concrete recurring need, preserving the accepted settings and checking proposed changes. Automatic learning remains unverified and needs package or runtime evidence |
| R1 reject | Import a fixed effects/moods/templates catalog | No verified package source or reuse rights, no requested aesthetic | Counts do not justify copying or building a library |
| R2 reject | Adopt free-editing or fixed universal-cost copy | Paid plan and price/currency limits above | Preserve actual prerequisites and costs |
| R3 reject | Adopt editor-replacement, speed or income promises | Vendor examples lack independent comparators | No performance or business promise added |

Totals: 2 adopt, 3 retain, 3 gap, 3 reject. Gaps describe useful missing local machinery;
they do not establish that the source reliably implements it. Procedural changes close none
of G1-G3. No upstream package install or execution, model download or account change ran.

## Applied changes

- `skills/motion-film/references/genres.md`: A1 prevents absent transcript words from being
  mistaken for absent sound. A2 prevents comparisons of unrelated raw/trimmed moments and
  a flattering still from establishing correction quality.
- `pair-event-frames.md`: broadened its documented use to before/after checks, explicitly
  requiring the caller to map source/output times. No extractor code changed.
- `sources-editing.md`: provenance, independent sources, rights and recheck triggers stay
  inside the portable bundle. Existing source routing reaches this file; no new skill.
- Registry and source index link this report. README links portable source notes rather
  than the internal report because source archives exclude `docs/research/`.
- The staged-size hook required a separate index split before the refinement commit.
  Entries through October 24 moved verbatim into dated source-index and author-registry
  archives. Current indexes link them, and the Roundtable registry's UX anchor now points
  to the archive. Historical evidence and review dates were not refreshed.

## Validation

| Check | Result |
| --- | --- |
| `sh scripts/verify.sh` | PASS, exit 0: 48 skills, zero catalog errors and all bundled suites passed |
| Final `python3 scripts/check.py` and `git diff --check` | PASS |
| `gitleaks dir . --redact --no-banner` | PASS, no leaks found |
| Synthetic trimmed/corrected clip through existing paired extractor | PASS: raw 0.8 s paired with edited 0.3 s after 0.5 s trim, manifest times verified |
| Synthetic pair inspected | PASS for same visible source moment and changed brightness only |
| Real footage, face/matte quality, demo playback, listening | NOT RUN |
| Native selection and blind skill/control evaluation | NOT RUN; procedural edits remain behaviorally untested |
| V1/V2 package implementation, license and masterclass | UNAVAILABLE within public-page access |

The synthetic check generated two local clips, ran the existing extractor end to end and
verified its decoded timestamps. It proves reuse and mapping mechanics, not an editor,
face correction, caption quality or a skill-level benefit. Scratch commands, logs and
images remain outside Git. No new tests were added or existing tests changed. After the
full suite, only reference/report documentation changed; final structural and secret checks
cover those edits. The authorized delivery review reruns required checks on the final files;
the PR carries its exact head, CI and merge evidence.

## Process lessons and rechecks

The delivery review checked the seven refinement files against the unchanged main base and
the authoring, contribution and global coding standards. It corrected the attribution of
an assessment inference, separated automatic preference learning from the existing explicit
style handoff, and updated authority and execution-scope wording. The final full suite
passed. A local `gemma4:31b-mlx` advisory review compared the footage documentation with
the extractor source. Its sole finding misread the two 360 px cells as a claimed 360 px
total width; source inspection and the 720 by 360 synthetic image refuted it. No unresolved
material finding remains. This review is not a blind skill/control evaluation.
The required index split was reviewed separately: both moved bodies match the original
base verbatim, and the incoming UX anchor and new archive links resolve.

The local Ollama worker `gemma4:31b-mlx` extracted a claim shortlist from supplied public
text, request `704de579aeec4380a92afa7772c2da5b`. Parent verification accepted it as a lead,
corrected its cost-evidence rationale, and kept implementation existence separate from
runtime quality. It was not an independent source or blind behavioral test. No cloud call.

Early batched output clipped; adoption-bearing owner passages and Adobe sections were read
in bounded follow-ups. Engine README coverage is its named sections, not a repository audit.
Browser fallback and bounded reads already exist in the research procedure, as also noted
in the [Hi3D report](2026-10-27-hi3d.md#process-lessons-and-rechecks); no duplicate rule added.
That report's model/runtime gaps are unrelated and remain open.

Recheck when an authorized source bundle and license become available, its dependency pin
resolves the Node mismatch, a concrete footage brief warrants an adapter, or independent
quality/cost results appear. Review demos and the masterclass only with accessible media
and appropriate access. Delivery to `greglum/skills` is authorized by the follow-up request;
installation and publication to other repositories or audiences are outside scope.
