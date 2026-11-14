# Ten video-editing tools for agents

November 6, 2026. Focused review and local harvest from Rimsha Bhardwaj's
[November 6 X post](https://x.com/heyrimsha/status/2118662273044807904).
Base was the locally known development main snapshot
`1bde7405772f04a285ee2d4d1929517ad88090bc`, in a separate detached clone.
The round covers the single post and its ten linked repositories. The November 14 recovery
retained the two refinements below and integrated them against current catalog guidance.

The strongest functional leads are FFmpeg Skill for inspecting and proposing edits to
local media and OpenChatCut for working with a saved multitrack project. The catalog
has a smaller offline clip exporter and film review tools. It lacks both a general
rough-cut toolkit and a timeline editor with a proposal lifecycle.

## Source coverage

| Route | Result |
| --- | --- |
| Direct web reader and exact-ID/author search | Direct X returned 403. Search found profile previews and no verified author copy. |
| Official X embed | Retrieved on the approved public network route after sandbox DNS failed. Confirmed author, status ID and publication date. The embed stopped during item 1. |
| [FxEmbed response](https://api.fxtwitter.com/2/status/2118662273044807904) | Secondary extraction recovered ten sections, their expanded links, closing text and three image IDs. No Article or video in the payload. |
| Safari | The original status displayed the opening, all ten numbered sections and the ending. The in-app browser was unavailable. Safari confirmed three image links, but X gated the viewer behind sign-in. The public image CDN requests also returned 403. Full post text reviewed. Images unavailable. Replies were outside this round. |

Each of the ten substantive post links resolved to the GitHub repository below.
Inspected its README sections for the claimed capability, the license at the pin,
and selected implementation paths. This was a source review, with no upstream
installs or executions. Linked demos, dependency trees, paid services, and model
weights were outside the review unless needed to qualify a claim. The post's reuse
rights are unestablished. The license column describes repository material only.
All sources observed November 6 Pacific time (November 7 UTC).

## Repository and claim ledger

| Post item and inspected pin | Commit date, license | Inspected mechanism and verdict |
| --- | --- | --- |
| [1. FFmpeg Skill](https://github.com/kajisho5/ffmpeg-skill/tree/9bdb444fdd569bcf50276337b36164fadf54b363) | Nov 6, 2026, MIT | README tool table, `docs/contract.md`, `tests/test_contract.py` count assertion, `scripts/silence.py` range/margin/time-map logic. Counted 42 public Python entry points at the pin. Speech transcription is optional and needs a separate local engine/model. Quality across commands was untested. |
| [2. Herk Edit Kit](https://github.com/nateherkai/herk-edit-kit/tree/10511e5af86fc47756ea89803b397422e2d89284) | Oct 14, 2026, MIT root with separate notices | README harness and integrations sections, `.agents/skills/cut-silences/scripts/cut-silences.mjs` word gaps, padding, keep ranges, timed-word remap and optional FFmpeg apply. Supports transcript-based cuts and HyperFrames-based workflows. Transcription setup and provider choice vary. |
| [3. OpenChatCut](https://github.com/0xsline/OpenChatCut/tree/9242a95aea248ff3a8dab495514384e858320d47) | Nov 6, 2026, AGPL-3.0 root | README Codex/Claude bridge, `src/agent/external-edit-session.ts` approval mode, `src/agent/external-bridge-session.ts` base revision check, `server/external-agent/offline-runtime.ts` stale handling. Supports preview and approval in manual sessions. Auto can apply directly. Tool-call permission and draft approval are separate. |
| [4. Remotion Agent Skills](https://github.com/remotion-dev/skills/tree/a2824c67f8b4585c294a8101db9f9f0ad3c643f8) | Nov 5, 2026, no root license found | README create, markup, Studio and render routes and bundled composition guidance. Supports the claimed React workflows through a separate renderer with its own terms. |
| [5. Auto-Editor](https://github.com/WyattBlue/auto-editor/tree/a602b0e5e2e3120e00e279ee69207d5738e2ed03) | Nov 7, 2026, Unlicense | README thresholds, margins and timeline export. `src/main.nim` parses export and margins and `src/edit.nim` supplies the editing path. Supports a threshold-based rough cut with configurable padding. Natural pacing requires review. This pin is newer than the post. |
| [6. FireRed-OpenStoryline](https://github.com/FireRedTeam/FireRed-OpenStoryline/tree/c9e945215586f45c12a61c1951ee9a8e9c43a027) | Jul 31, 2026, Apache-2.0 | README skill setup and Codex experimental label. `.storyline/skills/` workflow definitions and `src/open_storyline/nodes/core_nodes/` speech cut, timeline and render nodes. Supports an orchestrated workflow. Setup calls for API configuration, with no proof of local-only operation or Codex reliability. |
| [7. Motion Video Kit](https://github.com/echris6/motion-video-kit/tree/e4b1c0004080fe6a0deb883631bad5eba1e5f339) | Oct 14, 2026, MIT | README bundle and requirements, `business-motion-film/scripts/offline-mix.py`, frozen-time and contact-sheet scripts, and component-lab template inventory. Supports craft guidance and actual mixing and review utilities. Claimed production quality was untested. |
| [8. Stable-ts](https://github.com/jianfch/stable-ts/tree/e312072cc024ae9fceb25b057d7d18524873a02b) | May 30, 2026, MIT | README transcription and output sections, `stable_whisper/whisper_word_level/cli.py` format dispatch and `stable_whisper/text_output.py` writers. Supports timed words and SRT, VTT and ASS export. Word-level timestamps do not establish that every spoken word was captured or aligned. |
| [9. PySceneDetect](https://github.com/Breakthrough/PySceneDetect/tree/0fa2c858b9f50786a289251d2cb31b42c77c6b83) | Nov 6, 2026, BSD-3-Clause | README CLI examples and detector modules for content, adaptive and threshold modes. Supports boundary proposals, image export and splitting. Detector type and thresholds affect coverage. |
| [10. Editly](https://github.com/mifi/editly/tree/dc46674052eacd15ef6e0f563a58eb378b3804ad) | Feb 20, 2025, MIT | README edit-spec and feature sections, `src/cli.ts` and `src/index.ts` configuration, frame and encode path. Supports declarative assembly and batch rendering. Repeatable quality and equivalent output across hosts were untested. |

## Independent checks and limits

- [FFmpeg filter reference, silencedetect](https://ffmpeg.org/ffmpeg-filters.html#silencedetect)
  and the [8.0 filter source](https://ffmpeg.org/doxygen/8.0/af__silencedetect_8c_source.html) describe a level-and-duration condition. The filter has no speech or meaning judgment. A local
  FFmpeg 9.0.2 check classified the same continuous quiet one-second sine as silence at
  −30 dB and emitted no silence markers at −60 dB. This isolates the threshold mechanism.
  It does not test speech or any linked wrapper.
- [CrisperWhisper, introduction and section 4.3.2](https://www.isca-archive.org/interspeech_2024/zusag24_interspeech.pdf)
  describes transcription omissions and tests alignment separately. It supports checking
  timed transcript gaps against source audio. It did not evaluate the linked editors.
- [PySceneDetect's command-line guide](https://www.scenedetect.com/cli/) distinguishes
  abrupt content changes from fades and explains how statistics can help choose thresholds.
  This is first-party clarification, not independent validation of detection quality.
- [OpenTimelineIO adapter documentation](https://opentimelineio.readthedocs.io/en/latest/tutorials/adapters.html)
  documents format-specific conversions. Timeline import/export does not ensure that
  effects survive in the receiving editor. Review approval on a specific project version
  comes from OpenChatCut's own source.
- [Remotion's terms](https://www.remotion.dev/docs/terms) distinguish use cases and licensing
  conditions. The presence of a public skill repository does not establish the terms
  for a specific automated service.

Independent searches covered silence thresholds, ASR omissions, shot-detection failures,
timeline interchange and comparisons of editing agents. No usable comparative benchmark
for the linked agent workflows surfaced. Living reference redistribution rights were
unestablished. Procedures are original, with no upstream implementation or media adapted.

## Capability comparison and dispositions

| Decision | Upstream result | Local coverage and next step |
| --- | --- | --- |
| **A1 Adopt** | FFmpeg Skill, Herk and Auto-Editor supply proposed cuts from audio levels or timed words. | [Recorded-footage procedure](../../skills/motion-film/references/genres.md#recorded-footage-edits) already separated source and output time and warned about incomplete transcripts. It now requires auditioning every proposed removal with surrounding audio on the selected track before keeping or moving the cut. This addresses quiet speech, breaths and meaningful pauses that a threshold or word gap can misclassify. |
| **A2 Adopt** | OpenChatCut separates calling permission, manual draft approval, and auto apply, with base revision checks. | [Editable handoff](../../skills/motion-film/references/production.md#verify-an-editable-studio-handoff) already checked saved edits and stale previews. It now requires a manual preview bound to the saved revision when approval is required, and renewed approval if the project or proposal changes. |
| **G1 Gap** | FFmpeg Skill has dry-run and time-map machinery, Herk remaps timed words, and Auto-Editor can export an editable rough cut. | `repurpose-long-video/scripts/select_clips.py` and `export_clips.py` select and render fixed-crop clips from supplied transcripts. They do not propose speech removals or round-trip a rough cut to an editor. For a named production, the smallest trial is a dry-run edit list with one selected track, retained source ranges and cue remap. Check quiet speech, short pauses, changed joins, source identity and reopen/export. Keep a general wrapper out until there is recurring demand. |
| **G2 Gap** | OpenChatCut ships an editable timeline, draft storage, preview, approval and apply. FireRed supplies a separate multi-node edit pipeline and renderer. Editly renders an edit spec. | `motion-film` uses the project's editor or renderer and ships review tools such as `pair_event_frames.py` and `probe_export.py`. There is no editor, proposal transaction, orchestrator or generic renderer in this bundle. A project-owned trial would pick one editor and use a synthetic copy to prove rejection, stale-draft handling, saved edits, reopen, and encoded playback. Avoid owning an editor or provider-backed pipeline in the catalog. |
| **G3 Gap** | Stable-ts generates word timing and subtitle files. PySceneDetect detects boundaries and emits stills or clips. | The existing exporter consumes supplied timed segments. `motion-film/scripts/contact_sheet.py` samples supplied media for review. Neither produces ASR timing or detects shot boundaries. When a source needs either, compare a versioned external tool on a cleared fixture. Check word coverage against source audio, or missed and spurious boundaries against known hard cuts and fades. Keep detector and model setup project-owned. |
| **G4 Gap** | Motion Video Kit has an offline mix utility, event measurements and visual lab assets. | `motion-film` has contact sheets, paired frames and encoded probes plus listening and mixing guidance. It has no event-based mix solver or editable lab. Trial the mix utility only against a named film's stems and cue sheet. Check the encoded mix for intelligibility, sync and headroom. Inspect dependency and asset rights before adapting anything. |
| **T1 Retain** | Remotion skills route creation, markup, Studio and render on their runtime. | [Existing Remotion guidance](../../skills/motion-film/references/remotion.md) already routes to the maintained installed skill for the operation and requires frame-driven review. Its link and timing rules fit the reviewed bundle. |
| **T2 Retain** | Motion Video Kit and Editly demonstrate repeatable, reviewable builds from source. | The production gates, encoded checks and contact-sheet procedure already establish the catalog's review path. `thumbnail-production` owns cover assets and its own platform proof. No shared review change followed from the source. |
| **R1 Reject** | Treating the list as a single stack or adopting provider integrations based on the roundup. | The entries range from portable CLI tools to renderers and configured apps. They solve different steps. Source and license checks establish neither comparative quality nor authorization to install or send footage. |

The two edits extend the film procedure where the decisions already happen. For a fresh
catalog the same film and clip-export owners would hold the review procedure and the
narrow exporter. Runtime-specific tools and integrations would remain with the production
that uses them.

## Validation

- **PASS** Synthetic FFmpeg threshold check, one run on FFmpeg 9.0.2 with two thresholds.
- **PASS** Original November 6 draft: `sh scripts/verify.sh` (exit 0). Checked 52 skills,
  229 Python tests and 13 Node tests.
- **UNAVAILABLE** Full-size attached images. The post body and all ten repository links were available.
- **NOT RUN** Blind supplied-skill and no-skill comparison, native selection checks, linked
  tool runtime trials, and a rendered edit. The changed guidance is behaviorally untested.
  An explicit `/harden-skill motion-film` trial can test it on a quiet-speech cut and a stale proposal.

## Process lessons and rechecks

The official embed verified attribution and date but clipped the long post. Safari exposed
all ten items and the ending. Media access was a separate gate. The same access distinction
appeared in the [October 29 recovery round](2026-10-29-x-source-recovery.md) and is already
covered by the X recovery guide. The broad search also surfaced unrelated forks. The
assessment uses the repository identities linked in the verified post.

Recheck on a named production needing one of the four capabilities, or when the relevant
tool version, provider, editor approval behavior, model or asset license changes. Media
coverage can be updated if an accessible author copy becomes available.
