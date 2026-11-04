# repurpose-long-video

Decision: **rebuild**. Priority P1; confidence high.

**Current owner and value.** The standard-library selector is implemented: sentence snapping, duration constraints, candidate validation, score ordering and overlap suppression. Transcription, speaker tracking, crop generation, caption creation and encoding remain project-tool procedures rather than bundled repeatable implementations. Local evidence: `skills/repurpose-long-video/SKILL.md:68`; `skills/repurpose-long-video/SKILL.md:95`; `skills/repurpose-long-video/scripts/select_clips.py:99`.

**Alternatives.** [Clipify](https://github.com/hadimousavi79/clipify-skill/blob/621855bdc0ea67c40d872ffb8f216f5f10c7bc73/scripts/build_pan.py) (hadimousavi79): Implements ROI-based speaker timeline, crop-expression generation and ASS-caption helper paths. analyze.py hardcodes 30fps, so its timing model is not generally safe to copy. Static source inspection only; no local runtime or comparative quality trial. [Media Production long-to-short mode](https://github.com/salomonMuriel/media-production-skills/blob/6ba42845c9d355776fb10091e47ee32e035509fc/skills/video-director/SKILL.md) (salomonmuriel): Explicit speech-clocked recut mode plus project template and final QA plumbing; complete reframing path not executed. Static source inspection only; no local runtime or comparative quality trial.

**Built today.** Build a complete local clip pipeline around the existing selector: source-bound transcript input, an explicit crop plan, a caption artifact and a cutter/probe step into new files. Start with manual or already-supplied subject tracks, then add a detector only for a demonstrated need. Preserve rational/video timestamps rather than assuming 30fps. Keep clip selection and context review independently usable if export tooling is absent.

**Why and what could change the decision.** The name promises short clips, while reusable implementation currently stops at selection. External crop/caption scripts demonstrate a functional gap even when our procedural context/rights checks are better. A small end-to-end fixture can close more value than another selection rubric. It must retain exact-frame export and meaning checks; a humor-first, fast stream-copy workflow is not a general replacement. Media decoding, speech alignment and subject tracking are substantial dependencies and can fail on diverse languages or camera cuts. The smallest complete slice may still belong to a particular consuming project rather than this portable catalog.

**Preserve and test.** Footage/republication and subject rights; Original unchanged and exclusive output files; Context and referent checks; No virality promises or hidden provider choice. Acceptance: A non30fps two-speaker sample keeps crop changes on source timestamps; Every output has edit list, captions, probe and listening/context verdict; A subject loss falls back to fit/padding and preserves meaningful content.

**Next move.** Implement one offline supplied-transcript/manual-crop export slice, retaining selector behavior; defer automatic tracking until that slice is useful. No relevant pending refinement established.

[Source ledger and coverage](../creative.md#primary-source-ledger).
