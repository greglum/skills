# Eight code-film repositories: refresh and capability comparison

Observed October 25, 2026, Pacific/Honolulu. Base `main` at
`65fd797b34c0e5b9342b985aa3722b61a1d10055`. Focused local harvest from the supplied
eight-repository list, not a catalog sweep. Parent research and decisions; no worker agents.

Useful sources, with different jobs: Lemo and MG Styles provide production machinery and
style examples; AnimationBase provides an actual character rig; Mexicat provides a demanding
music-film implementation. The other collections are reference discovery. Our film procedure
already cites all eight in its October 21 provenance. This refresh adds two bounded refinements
and makes the remaining functional gaps explicit. It does not install another film stack.

## Method, scope and inherited work

Resolved the eight shortened links by repository name and owner. Opened all eight GitHub
entrypoints through web retrieval, then retrieved pinned READMEs and root `LICENSE` paths
through the GitHub connector. Read operational, rights and production sections; gallery
entries were sampled, not exhaustively followed. Selected implementation and guide reads are
listed below. No upstream script, dependency install, model call, render or video playback ran.
The original post's URL, author and publication date were not supplied; its pasted text is
the seed. Star counts and largest-collection claims were not independently measured.

The prior production provenance and Movez report already cover these sources' general film
lessons. The latest Portlock record leaves API/billing and behavioral checks open; the current
diagram record leaves browser checks separate. Those remain with their owners and do not
expand this round. Scratch state outside the repository records the base, exact initial dirty
paths and hashes, source statuses and dispositions.

Unrelated pending work: diagram machinery, Archify and Portlock reports, curation/workflow
navigation, and research-workflow changes. Preserve all of it. This round changes only the
film genre/provenance references, this report, its author registry, and additive links in
README and the research indices. No commit, push, merge, install or publication authority.

## Source ledger

Every row is a supplied seed. Dates are commit dates, not the date a video was produced.
Root-license checks do not clear third-party media, prompts, music or fonts.

| Source, pinned revision and date | Inspected scope, reuse rights and useful result |
| --- | --- |
| [yihui-dev](https://github.com/yihui-dev/awesome-opus5-5-videos/tree/92aee2f586ac0715cb3cbcb6384834f98a33383d), October 13 | README and MIT license. Original/remake and prompt-availability distinctions aid discovery. Creator works retain their own rights; no renderer inspected here |
| [LemoLab](https://github.com/lemomo-ai/lemo-opuscar/tree/413a6bd6d78ebd3bdd5abaec9538a26867f890df), October 24 | README, `MY-STYLES.md`, `TECHNIQUE.md`, `core/README.md`, complete `core/render/video.mjs`, root license. MIT code/docs; demo films CC BY 4.0 with third-party exceptions and three excluded voice tracks. Style variants, renderer and audio tooling are substantive capabilities |
| [Giacomo Magnanini / Mexicat](https://github.com/mexicat/pdoom-video/tree/fa164b74fd0b26a99375715b619c55b4a0fb3d05), October 5 | README, ENGINE sections on scene contract, 4K and sampling; selected renderer sections and mode entrypoints. MIT code, separate font/song/lyric obligations. Ships alignment data and an offline renderer; not a measured local 4K result |
| [John Heibel, PDoomVideo](https://github.com/JohnHeibel/PDoomVideo/tree/fa546a38092e75f2b079e6a86d6abc54dd525d17), September 25 | README chapter, render and production history. Root `LICENSE` request returned 404; no reuse grant established. Distinct project sharing the song, not an independent controlled model comparison |
| [Vincentwei1021](https://github.com/Vincentwei1021/mg-styles-15/tree/49052d80bfaf9fa8412cc9710530e5e95a3b8d8c), October 5 | README, selected harness code and complete rubric. MIT project material, separate third-party obligations, omitted font files. Fifteen demo styles with rendering/audio machinery; jury scores are not acceptance proof |
| [John Heibel, AnimationBase](https://github.com/JohnHeibel/ClaudeAnimationBase/tree/0ac8bf2b31942376cb6b8c4074715595d512acd2), September 24 | README, selected rig/view/seed code and renderer modes. MIT. Real pose/expression/prop hooks and review captures; changing-cast seed default is traced at `src/clawd.js:64-67` |
| [Athemeroy](https://github.com/athemeroy/awesome-claude-5-5-videos/tree/87e5cbfaa4bf1f6516a6c69be58c42a9b85a1041), October 11 | README methods, findings and production routes; license. CC BY 4.0 original annotations, third-party works excluded. 301 Opus source posts are a dated collection count; nine-frame sampling does not prove full motion |
| [joeseesun](https://github.com/joeseesun/opus-video-prompts/tree/7977c807781d4ba7c235247b8899a72575a30d00), September 27 | README overview, route table, limitations and selected prompt structures. Root `LICENSE` returned 404; no reuse grant established. Chinese discovery resource, with partial and paraphrased cases; no prompts copied |

## Claims and independent checks

Web searches beyond the seed covered the exact repo names, rendering failures, missing fonts
and frame-order behavior. They found an independently maintained renderer's primary
[flickering guidance](https://www.remotion.dev/docs/flickering), sections Multi-threading
issue and Why Remotion works this way, observed today. It supports deterministic frame state
and asset readiness, not the eight projects' quality or speed. No version-specific API change
is adopted. Search also surfaced derivative repo roundups; these repeat the same discovery
chain and were not treated as independent performance evidence.

| Claim | Verdict, evidence and local consequence |
| --- | --- |
| Must bookmark all eight to make videos | Unsupported necessity. Libraries, finished projects and galleries serve different needs. Keep the project's renderer unless a concrete gap calls for another |
| Lemo has 51 styles | Stale: pinned README advertises 59, plus custom-style workflow. Treat the list as dated, not fixed catalog metadata |
| Largest gallery, stars imply value | Unverified ranking and mutable counts. No selection rule based on stars |
| Mexicat supports local 4K60 | Supported as a documented render path with source entrypoints. Hardware cost, output quality, preview/export equality and successful local completion remain unverified |
| The two P(doom) projects reveal comparative model performance | They expose different production choices. No shared controlled task, timing or output evaluation; reject a model ranking |
| AnimationBase has 31 expressions | README links expression sheets and source implements named moods. Exact count and all expression transitions were not exhaustively audited; acting quality unverified |
| Every gallery entry includes a complete prompt | Overbroad: Yihui allows original-post-only entries, and joeseesun labels paraphrased/indirect sources. Inspect each selected case before treating it as a reproducible recipe |
| One prompt or pure-code production means few inputs and no rights work | Unsupported. READMEs identify fonts, music, audio tools and downloads; code licensing does not clear these inputs |

## Capability comparison and dispositions

Local inspection covered the film entrypoint, genres, production, production record,
render-review, sources and export-checks. Its only bundled runtime is `probe_export.py` with
tests. Instructions to create a renderer, rig or score are not those implementations.

| Outcome | Source mechanism | Local status and disposition |
| --- | --- | --- |
| Choose examples with source attribution | Yihui, Athemeroy and joeseesun curate posts, prompts and metadata | **Retain:** genres already distinguishes originals, remakes, partial prompts and sampled frames; no local gallery service claimed |
| Make and preserve a reusable personal style | Lemo MY-STYLES records invariants, base, changes, demo and rebuild source | **Adopt:** refine genres' handoff procedure; no implementation of a personal-style store claimed |
| Keep procedural character appearance stable as cast changes | AnimationBase `boilKey` and per-part seeds | **Adopt:** name stable actor/part identity and the changing-cast inspection in genres; no mascot or rig imported |
| Select a ready-made style and render it with coordinated audio | Lemo style library/core renderer and MG demos/harness/audio library | **Gap G1:** local procedure only; no packaged style scenes, synth library or general renderer |
| Animate a reusable character with views and expression/prop hooks | AnimationBase `src/clawd.js`, core and timeline | **Gap G2:** local model-sheet and contact guidance only; no bundled rig or sheet assets |
| Derive lyric timing and render adaptive music-film blur | Mexicat analysis/data and app renderer | **Gap G3:** local cue/alignment/review guidance only; no forced aligner, beat analyzer or adaptive sampler |
| Check requested export metadata | Local `probe_export.py` checks dimensions, fps, duration, streams and optional codecs | **Retain:** implemented bounded checker, distinct from playback/listening; no claimed upstream feature parity |
| Preserve render order, caches and prior exports | Upstream render machinery plus local production/review procedure | **Retain:** local instructions already cover worker results, source-bound cache identity and staging; no local capture engine claimed |
| Require a model, fixed interview, style ban or jury threshold | Source-specific recommendations and MG rubric | **Reject:** inherit provider/settings and task authority; aesthetic prescriptions and subjective scores do not establish acceptance |
| Infer fast, cheap, complete generation or model superiority | Promotional claims and project anecdotes | **Reject:** no matched cost/quality comparison or reproducible full-task evaluation |

Totals: **2 adopt, 3 retain, 3 gap, 2 reject** at candidate level. Source rows can support
several candidates; these totals count decisions, not repositories.

G1's smallest useful slice is one selected licensed style with picture/audio cues and a
one-command browser-to-video render. Compare an owned project adapter with Lemo/MG reuse
before owning a new general engine. Acceptance: changed content, out-of-order frames,
missing required asset failure, joined export, playback/listening and metadata checks.
Dependencies: chosen runtime, browser, encoder and cleared assets; ongoing browser/encoder upkeep.

G2 starts with one user-selected character and a small actor-local rig. Acceptance: model
sheet, expressions, prop contact, changed cast, arbitrary seeks and a short encoded performance.
Dependencies: chosen drawing runtime and cleared design; ongoing rig/asset maintenance.

G3 starts with one cleared recording, its exact lyrics, reviewed alignment and a simple fixed
sampler before adaptive sampling. Acceptance: ambiguous/repeated words, pickups and final
glyph holds checked against encoded audio/picture; measured render budget on one difficult shot.
Dependencies: selected local models and licenses, model downloads, GPU/browser/encoder budget.

These are larger production implementations, not bounded fixes to this research procedure.
Next action for each is a named film/character/recording brief that settles runtime, assets
and desired output. Building all three speculatively would create a second production stack.
No machinery gap is represented as closed by this round's prose changes.

## Applied changes and refinement pass

Extended `motion-film/references/genres.md` in two existing branches. Reusable styles now
retain base/change identity and rebuildable examples outside upstream update paths, and
prove transfer with different content. Character variation now uses stable actor/part keys
and checks entries/exits. These prevent demo-story reuse, lost variants and call-order noise
changes. Evidence is the pinned Lemo guide and AnimationBase implementation above, with the
independent frame-state constraint as corroboration. All wording is original; no upstream
text, code, prompt or media copied, and no new dependency or authority introduced.

Production already separates shared inputs from episodes and preserves released snapshots;
the new style paragraph supplies the reusable-style handoff details without duplicating the
whole production contract. Existing genre seed guidance lacked the actor-identity distinction.
Music/typography, render-review and the metadata helper need no further supported change.
A fresh design would keep the same film owner and project renderer seam, with selected
runtime adapters only when a concrete production task justifies them.

Added source provenance, this report, a per-author registry and links in README/source index.
No change to skill descriptions, selection, installation, or research-workflow policy.

## Validation

Single local runs on the working tree, including unrelated pending work:

| Check | Result |
| --- | --- |
| `python3 scripts/check.py` | PASS: 40 skills, zero errors |
| Catalog and bundled Python unittest discovery | PASS: 78 tests across six suites |
| JavaScript test discovery | No `test_*.mjs` files found |
| `git diff --check` | PASS |
| `gitleaks dir --no-banner --redact .` | PASS: no leaks found |
| New report/registry relative links | PASS |
| Initial unrelated file hashes | PASS: unchanged outside the three additive shared indices |

Behavioral proof, automatic harness selection, upstream installation,
video rendering, media playback/listening and the paired no-skill control are **NOT RUN**.
The procedural edits are behaviorally untested. For that evaluation, explicitly invoke
`$harden-skill motion-film` in Codex or `/harden-skill motion-film` in Claude Code.
No new test is justified for these prose changes; existing suites remain intact.

## Process lessons and rechecks

Existing provenance revealed this was a refresh, avoiding duplicate film rules. Whole README
batches produced excessive output; scoped operational/rights reads and stored connector
responses made follow-up inspection clearer. A file blob hash is not a repository commit:
commit search supplied the immutable refs used for reads. Two missing LICENSE paths returned
404; they establish only that those paths were absent, not that no license exists anywhere.

Prior production-studio and Portlock reports already warn against counting procedural
overlap as delivered machinery. The capability-comparison reference now covers it, so no
further research-skill edit is justified. No worker claims needed correction.

Recheck source revisions and asset terms before any reuse. Follow a selected case's creator
post, media and prerequisites before promising its recipe. Gallery clips, all individual
style definitions, linked songs, external services, recursive project links, complete rigs,
dependency trees and full renderer security were deferred because no specific film or install
was requested. Build commands, source-guide links and selected implementation paths relevant
to the decisions were inspected; promotional links, badges and profiles were excluded.
No claim of exhaustive recursive review or runtime safety is made.

Recheck claimed speed, cost and quality only with a matched task, measured full production
cost and rendered outputs. Recheck functional gaps when a concrete production brief identifies
which capability to own. Publication remains local and uncommitted.


## Delivery review

The user subsequently authorized review, revision and merge of all remaining local work.
This seven-file batch was isolated on `review/video-research-closeout` after the diagram
implementation merged at `93b0f3b`. The owned-marketing workflow and updated Portlock
assessment remain intact. Separate standards and behavior reviews found no actionable issues.
The parent rechecked the two adopted ideas against the pinned style guide and actor-seed code.

Final local checks passed: 41 skills, 84 Python tests including the six Node graph checks,
relative Markdown links, file sizes, whitespace and Gitleaks. Original counts above describe
the earlier working tree. No film runtime or blind/control trial was added for these prose
changes, and no style library, rig or renderer is claimed as delivered. The PR records CI
availability and merge outcome separately from these local checks.
