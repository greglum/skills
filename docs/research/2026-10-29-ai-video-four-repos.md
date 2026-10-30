# Four AI video repositories: source and edit boundaries

October 29, 2026, Pacific/Honolulu (October 30 UTC). Focused local harvest from the
[Shoumya Vishwakarma post](https://x.com/Shoumya23/status/2115634257314107707), displayed
October 28, 2026 at 4:38 PM; display timezone unknown. Base main:
`e282b35ecb0228e3bd1be54fdf4a935a0dcc6e44`. The parent selected the adoption and is the
single integrator in the isolated worktree named `skills-ai-video-20261030`.
The shared checkout was clean. Other research worktrees were preserved. Initial scope excluded publication,
installation, model downloads, inference, spending and provider changes. The follow-up
"Review revise merge" authorizes delivery to the private `greglum/skills` repository.
Window: the supplied post through this observation, not a catalog sweep.

## Result

Useful discovery list, with a material identity error: the post labels its first destination
LTX-2 but links LTX-Video. Its attachment shows LTX-2. The official legacy README points to
the separate successor repository. The four linked projects supply real generation or editing
machinery, but do not establish cinematic quality, unrestricted checkpoint rights, or a
working local production workflow.

Applied one refinement in motion-film's generated-plate procedure: preview prepared source
and masks, verify polarity and alignment, then inspect edited and preserved regions through
playback. No inference adapter or mask-processing tool was built. Existing rights, resource,
provenance and take-acceptance rules already cover the other supported lessons.

## Method and bounded coverage

Three independent read-only lanes covered LTX/CogVideo, Wan-wrapper/VACE, and the local
owner. The parent recovered the seed, searched independent evidence, inspected adoption
sources and licenses itself, checked selected implementation excerpts, and made all edits.
Lane agreement is not runtime proof.

The web reader returned 403. The in-app browser was disabled; inventory showed native Safari,
which recovered the complete author body, displayed date and four actual repository URLs
without login. Screenshot inspection covered the visible LTX-2/CogVideo attachment portions.
Remaining carousel images and gallery videos were deferred: promotional stills cannot settle
inference behavior, rights or quality. Replies, profiles, engagement and unrelated reply
links were excluded. No author-published off-X copy was found by exact-ID search.

All four substantive seed links were inspected through pinned README/license and selected
inference paths. Further links were followed only for successor identity, task semantics,
model-license distinctions and independent limitations. This was not a recursive review of
all models, demos, extensions, weights or dependencies. The parent shell retrieval failed DNS;
web retrieval and lane-provided public-source snapshots supplied the needed evidence. Lanes
also successfully retrieved pinned public sources with approved read-only GitHub API calls.

Inherited queue: the latest security-audit report leaves blind/control, native selection and
live enforcement unrun; OpenFilm leaves editor/capture gaps. These unrelated tasks were not
reopened. The October 26 AI-video assessment already documented LTX/CogVideo and the absent
generation machinery; current pins match those two earlier inspections.

## Source inventory and rights

| Source and inspected revision | Date | Coverage, rights and consequence |
| --- | --- | --- |
| [Seed post](https://x.com/Shoumya23/status/2115634257314107707) | Displayed October 28, 2026 | Full body; media partial. Discovery only, reuse rights unknown; no copied text or images |
| [LTX-Video](https://github.com/Lightricks/LTX-Video/tree/4b2d053057623ddd4d0a1d3e9cd28890e9ef487f) | January 5, 2026 | README, Apache-2.0 code license, `ltx_video/inference.py`: conditioning validation, device choice, generated-frame export. Weight terms separate. Retain exact-path checks |
| [ComfyUI-WanVideoWrapper](https://github.com/kijai/ComfyUI-WanVideoWrapper/tree/088128b224242e110d3906c6750e9a3a348a659b) | May 24, 2026 | `readme.md`, Apache-2.0 LICENSE, requirements and selected `nodes.py` I2V/VACE/decode paths. ComfyUI custom nodes, not official Wan weights. Retain existing integration choice |
| [CogVideo](https://github.com/zai-org/CogVideo/tree/7a1af7154511e0ce4e4be8d62faa8c5e5a3532d2) | November 4, 2025 | README, code LICENSE, MODEL_LICENSE and `inference/cli_demo.py`. Code and 2B Apache-2.0; 5B uses custom terms; inspect each chosen variant. Retain |
| [VACE](https://github.com/ali-vilab/VACE/tree/48eb44f1c4be87cc65a98bff985a26976841e9f3) | October 17, 2025 | README, UserGuide, Apache-2.0 LICENSE.txt, task registration, Wan inference and mask-encoding excerpt. Model table distinguishes Apache Wan from RAIL-M LTX weights. Adopt original acceptance refinement |
| [LTX-2 license routing](https://github.com/Lightricks/LTX-2/blob/e98f6d927d83c92ef2be6aec76c8440b19306e39/LICENSE) | October 18, 2026 | Followed legacy successor link; separate January/August community agreements. No LTX-2 implementation review or blanket checkpoint clearance |
| [Edit-A-Video](https://proceedings.mlr.press/v222/shin24a.html), Chaehun Shin and colleagues | PMLR 2024 | Abstract: unwanted temporal changes outside requested edits. Independent mechanism corroboration, not a VACE benchmark. Reuse rights unassessed; no material copied |
| [VideoPhy v2](https://arxiv.org/abs/2406.03520v2), Hritik Bansal and colleagues | October 3, 2024 | Abstract: caption/physics failures in evaluated generators including CogVideoX-5B. Historical contrary quality evidence, not a score for current variants; no copied material |

All adopted guidance is original synthesis. No code, prompt, media, weights or external
license text was adapted. Upstream code licenses do not license every model or demo asset.

## Claims and independent checks

| Author claim or review question | Support and limitation | Verdict and local consequence |
| --- | --- | --- |
| Four useful video creation repositories | Pinned generation/export, wrapper nodes and VACE conditioning paths exist | Supported as implementation existence; no runtime reliability claim. G1 |
| First link is LTX-2 | Actual URL is LTX-Video; its README routes current development to LTX-2 | Contradicted identity; correct this record, retain existing exact-checkpoint rule R1 |
| Generate videos and animate photos | LTX conditioning, CogVideo's task-specific pipelines, wrapper I2V and VACE reference tasks | Supported for selected compatible paths; not every mode in every checkpoint. G1 |
| Review question: does cinematic imagery establish dependable output? | Promotional stills and project demos do not measure take acceptance; VideoPhy documents physical failure on older evaluated models | Quality unverified, not disproved for every model. Retain bounded shot trial R3 |
| Review question: does the open-source label establish uniform use rights? | Code licenses are permissive; model terms differ, including CogVideo 5B and LTX variants | Reject blanket rights inference X1; retain per-variant checks R2 |
| Review inference: does mask conditioning prove preservation? | VACE guide defines polarity and shape; encoding conditions latents. Edit-A-Video independently identifies unrelated-region drift | Mask is intent, not preservation proof. Adopt A1 |
| Review choice: prescribe the wrapper as the default Wan route? | Its maintainer advises native ComfyUI unless required functionality is missing; calls wrapper experimental | Reject default wrapper addition X2; use existing owner/dependency selection |

Independent searches covered LTX identity/licenses, VACE masks/background preservation and
CogVideo limitations. The VACE paper was checked for original task definitions, not counted
as independent validation of its own performance. No useful current comparative benchmark
was found that establishes this four-project list as a superior stack.

## Capability comparison and decisions

| Outcome | Upstream mechanism | Local evidence and status | Decision |
| --- | --- | --- | --- |
| Produce T2V/I2V footage | LTX/CogVideo pipelines and wrapper loaders/encoders/samplers | `generated-plates.md` instructions only; no checkpoint runner | G1 gap |
| Edit source video with reference/masks | VACE preprocessing, prepared source, mask/reference encoding and inference | No preprocessing/inference adapter or mask-aware temporal checker | G1 gap, with A1 procedural refinement only |
| Record provenance and qualify an accepted clip | Upstream settings and encoded output; quality not run | Existing generated-plate sidecar procedure plus runnable `probe_export.py`, `pair_event_frames.py`, `compare_frames.py` and `contact_sheet.py`; no inference | R3 retain at this limited scope |
| Choose exact implementation and hardware settings | Model/task/device/offload constraints differ | `generated-plates.md` binding and effective-settings paragraphs | R1 retain after refinement inspection; no additional rule needed |
| Clear code, weights and output terms separately | Mixed checkpoint terms above | `production.md` rights paragraph explicitly covers variant and output terms | R2 retain after inspecting owner; no duplicated legal checklist |

G1 extends the existing generation gap, not a newly discovered implementation. Owner:
motion-film. Smallest complete implementation would support one explicitly selected existing
runtime/checkpoint and one synthetic shot, preserve prepared conditioning and output identity,
probe the file, inspect motion and unintended edits, and join it into the existing film.
Dependencies and cost include compatible hardware, checkpoint rights/storage, runtime upkeep
and an agreed take/time budget. Next action requires a concrete shot and execution target;
this source list does not choose a provider, checkpoint or new GPU environment for the user.
A generic adapter without such a target would be speculative scaffolding.

A1 addresses a concrete omission: the old procedure recorded masks and reviewed generated
subjects, but did not require polarity/alignment checks or acceptance of untouched areas.
It changes only `references/generated-plates.md`; that reference is already routed for
replacement takes. Source links and limits stay in the bundle. README routes to the improved
branch; registry and source index record this round. No new skill or dependency is needed.

Totals: adopt 1, retain 3, gap 1, reject 2. X1 rejects unrestricted-rights inference, not the
repositories themselves. X2 rejects prescribing the experimental wrapper, not its useful
features. A fresh design would still use one task-matched inference path and import accepted
clips into the existing film owner. Rebuilding the catalog or adding four skills would not
supply the missing inference machinery.

## Validation

PASS: `sh scripts/verify.sh`, exit 0: catalog checker and all bundled suites. The catalog
checker was rerun after the conditional-mask wording correction: 48 skills, zero errors.
The correction changed prose only, so existing tool-test evidence remains applicable.
PASS: `git diff --check` and `gitleaks dir . --redact --no-banner`, no leaks found.
Static review caught and corrected an unconditional mask check for unmasked V2V paths.
No new tests added: this is a conditional prose refinement;
word-presence tests would not prove useful behavior. Existing bundled tests remain intact.
NOT RUN: GPU inference, source/mask runtime trial, encoded generated shot, blind skill/control
comparison, native discovery/selection and installed-state checks. The adoption is behaviorally
untested. Explicitly invoke `/harden-skill skills/motion-film` for a matched evaluation; this
round does not invoke that explicit-only workflow.

## Process lessons, not done and rechecks

The labels in the post and screenshot disagree with the actual first link. Following the
actual URL prevented applying successor claims to legacy code. Local owner inspection also
prevented repeating the October 26 settings/rights rules. The three lanes returned useful
leads; the parent independently checked the adoption's exact guide, encoding and code license.
Case-sensitive `readme.md` and `LICENSE.txt` paths corrected initial raw-source 404s.
A combined read exceeded its output budget; relevant omitted content was reread in bounded
calls before decisions. No recurring new skill-research defect warranted changing its body.

Recheck identity and license conclusions when upstream/checkpoints change. Recheck A1 when
mask semantics, resizing/sampling, timeline mapping or preservation requirements change.
Gallery playback and remaining attachment images remain deferred; they do not establish
local output quality. Revisit G1 when a concrete shot, authorized runtime and compatible
hardware are supplied. Installation and GPU execution remain outside this delivery.
The follow-up authorizes commit, push, PR and merge after required review and exact-head
local CI; delivery results are recorded in the PR and final response.


## Delivery review

The authorized follow-up received independent standards/simplicity and source/license/privacy
review. Revised the report to distinguish author claims from review inferences, kept mask
checks conditional on masked paths, and scoped region/boundary comparisons to localized edits.
Both reviewers approved the revised text with no remaining concrete findings. Catalog and
diff checks passed after revision. Exact-head local CI and guarded merge follow the repository's
local-delivery procedure; their revision-bound receipts remain with the PR.
