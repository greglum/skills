# Scenario Content Engine assessment

November 7, 2026 (Pacific). Focused URL round, covering the November 6 announcement and
its linked bundle as observed that day. At intake, the isolated worktree was based on
`db5f7593b15d0e2251ed302e514df94f42c0d589` (observed `origin/main`). Shared `main` was six
commits behind that ref and had an unrelated untracked `.claude/`; it was left alone.
No catalog-wide lanes. The session chose and applied the initial local edit.

## Source coverage

| Source | Inspected and limits | Rights |
| --- | --- | --- |
| [Emm's X post](https://x.com/emmanuel_2m/status/2118698100709621865), November 6, 13:32 UTC | Direct web reader missed; exact ID search found no author copy. Helper's sandbox DNS failed; approved public network retry recovered a truncated [official embed](https://publish.x.com/oembed?url=https%3A%2F%2Fx.com%2Femmanuel_2m%2Fstatus%2F2118698100709621865&omit_script=1) and the full [secondary text](https://api.fxtwitter.com/2/status/2118698100709621865). Safari confirmed the full primary body and its ending. No Article or quoted post. | Unknown; no post text or media reproduced. |
| X links and attached demo | Both download shortlinks (`9YIOpQTPY3` and `Rdf9n2hgQB`) resolve to Content Engine. `6yy6PbtMe4` resolves back to the status with its attached 49-second video. Playback confirmed; visuals sampled around 0:17 (reference URL and new topic) and 0:26 (ranking sequence). Audio and full sequence comparison not reviewed. The [example Instagram reel](https://www.instagram.com/reel/DfGJovKskRC/) visible in the video was unavailable to the reader; no fidelity judgment. The visible author reply promotes Scenario; the full reply thread is outside scope. | Unknown. |
| [Content Engine](https://www.scenario.com/explorations/content-engine/) | Read the full landing-page text, especially How it works and prerequisites; followed the download, [Scenario MCP overview](https://mcp.scenario.com/) and [Scenario Skills catalog](https://github.com/scenario-labs/skills). Skipped sign-up, unrelated skills and the rest of the video gallery; these do not establish how the linked ZIP works. | Living-page rights unestablished. The linked catalog's license is not evidence that it covers the standalone download. |
| [scenario-remake ZIP](https://iieqkinwjorxrzjp.public.blob.vercel-storage.com/explorations/1bd3eb59a361e67edde6be79b72d97ca6196b27443e3df6d1c26bbde0e366d9f/scenario-remake-skill.zip?download=1) | Ten entries, read as data. SHA-256 `1bd3eb59a361e67edde6be79b72d97ca6196b27443e3df6d1c26bbde0e366d9f`; no declared version; ZIP timestamps September 26, 2026 do not establish release date. Inspected the reference and logic guides and the relevant paths in all three scripts; no execution or install. | No license notice in ZIP. Do not assume redistribution rights. |
| [Higgsfield Content Factory](https://higgsfield.ai/blog/higgsfield-introduces-content-factory), October 22, 2026 | Read settings, reference workflow and availability. Independent implementation and a commercial source for its own features. | Living-page rights unestablished. |
| [TransNet V2](https://arxiv.org/html/2008.04838#S1), v1, August 11, 2020 | Abstract and §1 document false positives from abrupt motion and missed long or novel transitions. Independent research; it did not test Scenario's detector. | arXiv non-exclusive deposit license; no text or code reused. |

## Claims and local capability

| Candidate | Source mechanism and verdict | Local coverage and disposition |
| --- | --- | --- |
| Map the reference's story to a different topic | `references/read-the-reference.md` and `logic-gate.md` specify a reference timeline, topic-neutral structure and a review against the new story's rules. Higgsfield independently documents borrowing format and pacing. This supports the method's use, not a result or audience effect. | **Adopt.** `motion-film/references/direction.md` already measured visual events and separated inspiration from reconstruction, but lacked the handoff for the whole story. The existing storyboard now links source ranges and viewer purpose to new actions, with a payoff check and a short moving draft. Reuses the local contact sheet and project renderer. |
| Produce a reference measurement pack | `breakdown.sh` prepares sheets, threshold-based cut candidates, native-resolution samples and optional Whisper output; `measure.py` estimates motion, palette, upper-frame dark bands and audio levels. Static support for the mechanism. The fixed threshold can miss or overcount cuts, the dark-band proxy is not text recognition, and the cut pipeline masks errors with `|| true`. A blank cut list is ambiguous. | **Gap.** `motion-film` ships `contact_sheet.py` for timestamped sheets and `pair_event_frames.py` for explicit event pairs. It has no automatic cut and regional event report. Keep this in the existing [measurement gap](2026-11-04-hyperframes-refresh.md#actionable-gaps). Next step on a cleared reference: try a local-only FFmpeg candidate pass with true cuts, flashes, pans and a bad decode; require actual timestamps and separate empty results from errors. Do not add a model or import the combined analyzer for this round. |
| Generate assets from a reviewed beat plan | `SKILL.md` and the job example describe agent calls to Scenario MCP with price estimates and keyframe review gates. The ZIP supplies no generation client; the account and MCP provide that capability. Costs, outputs and retry behavior were not measured. | **Gap.** `motion-film` routes generated plates but does not orchestrate hosted jobs. For an authorized project, trial one cleared shot with a named provider and budget. Record the quoted and actual cost, asset identity, retry outcome and approval before the next spend. Integration adds service and job-state maintenance. |
| Render and revise an editable episode from saved assets | `build.py` uses Python 3.9+, Pillow, FFmpeg and ffprobe to implement stills, previews and a master with clips, captions, counters and audio. It reports missing clips and guards output collisions. The example JSON is bundled; its referenced media and fonts are separate. Static inspection only. | **Gap.** `motion-film` ships `probe_export.py` for encoded-output checks and uses the project's renderer; it does not provide a renderer for the upstream manifest. With the next requested film, use that project's renderer to trial a three-beat editable sequence. Check caption timing, audio and whether a single saved beat change survives reopening and rerendering. A generic renderer would add a second asset, font and render pipeline to maintain. |
| Reuse `repurpose-long-video` for remakes | Cutting existing media and writing a new episode are different outputs. | **Retain.** Its `export_clips.py` delivers trimmed, cropped clips and caption sidecars from cleared footage. Its rights and context checks remain appropriate; the new story handoff belongs to `motion-film`. |
| Any reel can be cloned, a new cut will go viral, or Scenario replaces Content Factory | **Unsupported.** The announcement's selected example and Scenario's gallery establish neither arbitrary link handling nor replication of audience outcomes. The actual workflow adapts structure. Higgsfield documents its own reference workflow; independent search for a matched Scenario/Higgsfield trial or replication found none. No comparative speed, quality or cost result. | **Reject.** No universal support, virality, or product replacement claim in the skill. |

A fresh catalog would still keep this with film direction. A story adaptation changes the
storyboard before asset work, while a reconstruction measures and verifies the original.
The branch clarifies that difference without a new skill, schema or provider dependency.

## Validation and next checks

- PASS: public source recovery with the bundled helper, browser confirmation of the primary
  body, download identity and archive inventory. This does not verify the vendor workflow.
- PASS at initial intake: `sh scripts/verify.sh` and `git diff --check`.
- PASS in one supplied-skill trial: an independent Codex worker used the bundled contact
  sheet extractor on a six-second synthetic reference, mapped three timed beats to a
  fictional relay, and rendered a 3.5-second silent draft of its payoff. FFmpeg decoded all
  84 frames. A 14-frame visual review confirmed the baton drop, pass, finish and winner
  caption in order. This covers one input, without a no-skill control.
- UNAVAILABLE: original Instagram example via the web reader. The demo's audio and complete
  scene comparison were not reviewed.
- NOT RUN: upstream scripts, hosted generation, price estimates, full episode render,
  blind supplied-skill/control comparison, native selection, or installed state.
  To test the procedure, explicitly invoke `/harden-skill` on `motion-film` with a cleared
  reference and a different topic; compare whether the storyboard pays off its opening
  without carrying over source wording or unsupported facts.
- No vendor software was installed or run. Recheck the ZIP hash and license before
  considering code adoption. Use matched inputs and a declared metric before making
  comparative claims.

## Process lessons

The web reader could read the landing page but not the ZIP. Downloading the linked archive
for static inspection showed a real renderer and analysis scripts the marketing page alone
could not establish. The current X page and official embed also showed different shortlinks;
resolving both confirmed the same destination. As in the
[HyperFrames review](2026-11-04-hyperframes-refresh.md), source existence, runtime proof and
measurement accuracy remain separate. The existing intake and comparison guides already
cover those distinctions.
