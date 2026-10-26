# Ten design skills: ownership, refinements and functional gaps

Observed October 25, 2026, Pacific/Honolulu. Focused local harvest from the user's pasted
ten-item list. Base `main` at `62ea521f018640c7f06ad9507dbb20a79bb73f62`; initially clean.
The parent performed source research, comparison and local edits. No catalog sweep,
installation, commit, push, PR or merge was requested. Decisions below are this round's
assessment, not user endorsement of each source.

The list is useful for discovery. Five entries already have fitting local procedures,
three support refinements, and two supply substantial machinery absent locally. No inspected
evidence establishes that installing all ten produces better design or eliminates a generic
AI appearance. Quality still needs product-specific rendered assessment.

## Method and limits

The post's author, URL and publication date were not supplied. The pasted text is the seed;
shortened links were resolved by the named owner and repository, rather than invented as
original post URLs. Six GitHub entrypoints, current commit metadata and recursive file trees
were retrieved. Primary files were read at the pins below through the GitHub connector after
shell DNS failed. No upstream script or installer ran. Public sources were treated as data.

Coverage is the ten named skills and implementation paths needed for the decisions, not
every skill in the six repositories. Anthropic's two skill bodies and server helper, Emil's
four named bodies, ibelick's design-document body, and Vercel's review body were retrieved.
The longer Emil design body was inspected by topic, including motion decisions, component
feedback, performance, accessibility and review. Impeccable's README, clarify and polish
references, critique orchestration/storage sections, detector entrypoints, project-token
resolution and live dispatcher were inspected. UI UX Pro Max's skill workflow, search CLI,
core search configuration, generator/persistence entrypoints and palette/font data samples
were inspected. These selected reads establish mechanisms, not complete implementation or
security audits. No images, generated designs or user flows were evaluated.

Read authoring, curation, workflow navigation, research indices, current registry, checker
and the newest listed film report. Its unresolved film machinery and diagram browser checks
remain with those owners. The October 24 AI-design assessment's reference/access limits
remain dated, not refreshed here. Scratch state is outside the repository. No unrelated
dirty paths existed at binding.

During the round, concurrent Moran/HyperFrames work appeared in three motion-film references,
its report and the shared README/research indices. Those changes belong to another task;
this round preserves them and adds only its own entries to the shared files.

## Pinned source ledger

Dates below are repository head commit dates, not necessarily individual skill edit dates.
No upstream prose, scripts, datasets, fonts or schemas were copied into the catalog.

| Repository and pin | Date, rights checked and inspected scope |
| --- | --- |
| [Anthropic skills](https://github.com/anthropics/skills/tree/dbd4588f9e1033efb41dad4bef2f7947c8993d44) | October 9. Component `LICENSE.txt` files for frontend-design and webapp-testing are Apache-2.0. Two skill bodies and `webapp-testing/scripts/with_server.py` |
| [Next Level Builder](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/d14efff8ed1faa4187f004f79926f428c8074ec7) | October 23. Root MIT license. `.claude/skills/ui-ux-pro-max/SKILL.md`, `src/ui-ux-pro-max/scripts/{search,core,design_system}.py` selected sections; `data/colors.csv` and `typography.csv` samples. Font binaries keep their own rights |
| [Paul Bakaus / Impeccable](https://github.com/pbakaus/impeccable/tree/3671d50f0ac9a662ce0615e85a256110c9cd720b) | October 25. Root Apache-2.0. README; `skill/reference/{critique,clarify,polish}.md` scope above; `crates/detect/src/{cli,project_tokens}.rs`, `crates/context/src/critique_storage.rs`, `crates/live/src/lib.rs` selected sections |
| [Emil Kowalski](https://github.com/emilkowalski/skills/tree/2d228630ba1446365f614a108cb8252f1feda202) | October 11. Root MIT license. `skills/{emil-design-eng,review-animations,mobile-native,break-ui}/SKILL.md`. Same revision already cited by local motion and mobile owners |
| [Julien Thibeaut / ibelick](https://github.com/ibelick/ui-skills/tree/59193a75432e5f41c6980f53b9e6a7bd56919947) | October 25. Root MIT license. `skills/create-design-md/SKILL.md`, including repository/URL evidence, schema, validation and reporting |
| [Vercel](https://github.com/vercel-labs/agent-skills/tree/063bee94c3f4df8453406c830b0a7df0f2860278) | August 28. `skills/web-design-guidelines/SKILL.md` delegates to a mutable external rule file. No LICENSE path in retrieved tree; fresh repository-wide reuse rights not established here. Existing maintained local adaptation records MIT provenance; no new upstream content adopted |

## Claims and independent checks

Searches beyond the supplied list covered exact repository identities, design-skill
limitations, Playwright readiness, mobile hover/zoom and design-token formats. Secondary
skill directories helped resolve names but were not treated as primary behavior evidence.
No inspected controlled comparison supports the post's overall quality promise.

| Claim or proposed lesson | Evidence and limitations | Verdict and local consequence |
| --- | --- | --- |
| The ten skills make projects look less AI-generated | Sources describe design procedures and tools. No matched accepted-output trial was supplied or run; marketing and directory ratings are not independent quality measurements | Unverified causal benefit. Do not install the list or claim improved design outcomes |
| UI UX Pro Max finds palettes, font pairings and UX advice | Pinned CLI routes explicit domains into CSV-backed search; generator combines product/style/color/type results and supports persisted output. Sample tables contain real entries | Supported implementation existence, unrun relevance and quality. Record a functional gap rather than equate web reference research with a database |
| Impeccable supplies critique, clarification and polish | Pinned command references support these procedures. Detector CLI, token resolver, critique storage and live dispatcher show broader machinery; README advertises 62 rules | Supported selected mechanisms; rule total, browser round trip and comparative quality not independently exercised. Record missing runtime capability |
| DESIGN.md should distinguish product rules from incidental styling | ibelick traces active owners and labels URL reconstruction. [DTCG Format 2025.10](https://www.designtokens.org/tr/2025.10/format/), sections Design Token and References and Aliases, independently describes named reusable values and references | Supported engineering distinction. DTCG does not prescribe DESIGN.md or prove design intent. Adopt evidence provenance; preserve project format |
| Mobile checks need hover/input and zoom evidence | Emil's hover and focus sections identify these symptoms. [MDN hover](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@media/hover), Syntax, describes the primary input's hover capability. [WAI Resize Text](https://www.w3.org/WAI/WCAG21/Understanding/resize-text), Intent, supports preserving enlargement without loss of functionality | Supported platform checks, not universal device fixes. Adopt explicit probes; do not infer hardware success from emulation or suppress zoom |
| Dynamic app inspection must wait for networkidle | Anthropic's skill mandates it. Independent [Playwright v1.63.0 params](https://github.com/microsoft/playwright/blob/v1.63.0/docs/src/api/params.md), wait-for-load-state-state, discourages networkidle for testing in favor of web assertions | Contradicted as a mandatory testing prescription. Context7 resolved the exact version and returned the same guidance. Adopt observable readiness in the local verification record |
| Motion always needs GPU-only properties, fixed short timings or another effect | Upstream motion advice includes categorical acceleration and timing claims; local standards already qualify driver/browser behavior, layout needs and product timing ownership | Retain local qualifications. No new API or universal motion rule adopted from this round |

Living MDN and WAI pages were read on the observation date; their text is reference material
with no new redistribution rights assumed. Context7's versioned Playwright source and the
official current Page documentation agreed. No destination app runner version is implied.

## Capability comparison and ten dispositions

Source capability is distinguished from local procedure and runtime proof. Each numbered
seed has exactly one disposition. Subordinate rejected practices are listed separately.

| # / source | Delivered source outcome | Local owner and actual coverage | Disposition |
| --- | --- | --- | --- |
| 1 frontend-design | Design direction, type, palette and composition guidance | `web-app-design` builds through existing project primitives; installed frontend-design is an optional companion. No reusable palette database | **Retain** product-specific direction, compact brief and rendered checks. Inspected brief and craft reference already qualify defaults by task |
| 2 UI UX Pro Max | Python search over design datasets; generated system recommendations and persistent master/page output | `web-app-design` has reference navigation and design synthesis, not CSV search or generator machinery | **Gap G1**: searchable design reference corpus and evidence-bearing recommendations |
| 3 Impeccable | Critique/copy/polish procedures plus deterministic detection, stored critiques and live variant tooling | `deslop-ui` ships `scripts/ui-tells.sh PATH...`, a source-pattern scanner with bounded output and failure codes; design/copy/render guidance is distributed across existing owners. No comparable browser detector/live engine | **Gap G2**: structured detector and browser iteration tooling. Procedural overlap does not close it |
| 4 emil-design-eng | Purpose/frequency decisions, control feedback, origins, retargeting and craft | `animate`, `ui-motion`, `review-animations`, and web-app-design craft guide cover these procedures. Their source references already pin this revision | **Retain** existing owners after checking timing, acceleration and layout qualifications; no new functional implementation in this seed |
| 5 create-design-md | Evidence-derived repository or URL design document, with schema/export workflow | Existing design-synthesis applied a contract but did not give a distinct derivation method; web-app-design did not advertise documentation-only work | **Adopt A1** evidence-based derivation and trigger/routing refinement |
| 6 review-animations | Read-only findings and approval/block review | `review-animations` inventories all motion, checks local standards and reports rendered uncertainty; standards already adapt this revision | **Retain** with no duplicate review skill or timing policy |
| 7 mobile-native | Mobile viewport, input, touch and scroll diagnosis | `fit-surface` already measures mobile viewport/keyboard/safe areas. Its mobile reference lacked explicit tap/hover and input-focus scale probes | **Adopt A2** those probes in the existing mobile method |
| 8 break-ui | Schema/plausibility-based fixtures and dev comparison toggle | `fit-surface/references/measuring.md` covers field limits, separate empty/one/huge states, data-boundary fixtures, provider checks and remeasurement. No prebuilt fixture generator in either inspected skill body | **Retain** existing method; keep existing fixture harness rather than require a new toggle |
| 9 web-design-guidelines | Source compliance review against externally fetched rules | Maintained installed adaptation has a vendored reviewed rule snapshot, project precedence and source/render evidence limits; outside this repo's custom catalog | **Retain** maintained owner. No installed or package cache edit |
| 10 webapp-testing | Browser scripting examples and a server lifecycle helper | `app-verifier` records actual launch, fixture entrypoints and feature outcomes. It has no generic multi-server helper; destination project tooling owns launch | **Adopt A3** observable readiness and diagnostic evidence in the feature record; retain existing project lifecycle ownership |

### Applied refinements

- **A1**, `web-app-design/SKILL.md` and `references/design-synthesis.md`: documentation-only
  selection and finish path; active-source tracing; scoped rules and measured URL values;
  preserved names, aliases, accepted decisions and project format. Source: ibelick pin above.
  Prevents accidental restyling and promoting unused or incidental values into policy.
- **A2**, `fit-surface/references/mobile-fit.md` and `sources.md`: tap/hover and focus-scale
  observations, mixed-input checks and preserving user zoom. Source: Emil plus MDN/WAI.
  Prevents a geometry pass from being mistaken for complete mobile input proof.
- **A3**, `app-verifier/references/record-shape.md`: an observable Ready field distinct from
  server readiness and final result, retrying state checks and scoped console/request evidence.
  Source: Anthropic inspection corrected against versioned Playwright documentation.
  Prevents recording network silence or a listening port as proof the app is ready.

These are original procedural refinements with small text maintenance cost. They supply no
new runtime machinery and have no measured behavioral benefit. Fresh design: keep the current
small set of task owners and make their missing branches explicit; ten overlapping installs
would add discovery and maintenance cost without demonstrated local need.

### Actionable gaps

**G1, owner web-app-design.** Missing corpus, query tool and recommendation persistence.
Smallest useful owned slice: a licensed, curated palette/font-role corpus with provenance,
explicit-domain search, a no-match outcome and a brief output that maps suggestions into the
existing design owner. Dependencies are ongoing data curation and asset/font rights, not just
an algorithm. Acceptance: representative relevant queries, an unrelated no-match query,
source/rights traceability, no overwrite of accepted tokens, and rendered contrast/type
verification on a named product. Next action: select a real reference-selection task and
compare current research with a bounded licensed corpus pilot. A toy search over existing
links would not reproduce the source's capability. This broader corpus is not built here.

**G2, owner deslop-ui, with web-app-design owning browser iteration.** Missing structured,
token-aware detection and source-linked live variants, acceptance and recovery. Start with
one confirmed pattern the grep scanner cannot distinguish from valid project usage, typed
findings and good/bad fixture validation; then consider browser overlays only if findings
need spatial inspection. Full parity also needs source mapping, framework adapters and
recoverable source acceptance. Acceptance: no findings on approved brand choices, reproducible
defect on a realistic fixture, correct theme/package tokens, explicit scan failures, and a
browser round trip whose rejection preserves source. Next action: choose that fixture and
evaluate extending the owned scanner versus a separately reviewed external tool. No broad
engine port or binary/hook installation is justified by this list alone.

### Rejected practices

Five independent candidate practices rejected: blanket bans on fonts/colors; mandatory new
fixture toggles; treating unknown field limits as confirmed defects; enforcing an external
DESIGN.md schema/exporter on every project; and adopting mandatory networkidle waits.
Reasons: product rules outrank stylistic defaults; fixture infrastructure already has an
owner; absent evidence is not a failure; document formats are project contracts; and official
runner guidance contradicts the wait prescription. None of these rejects denies the tools'
usefulness within their actual scope.

## Validation and publication

| Check | Result |
| --- | --- |
| `python3 scripts/check.py` | PASS: 41 skills, zero errors |
| Installer/validator unittest suite | PASS: 14 tests |
| All bundled Python suites | PASS: 70 tests across metrics, marketing, UI, diagrams, hardening and film; diagram wrapper includes six Node graph checks |
| `git diff --check` | PASS |
| `gitleaks dir --no-banner --redact .` | PASS: no leaks |
| Bundled creator `quick_validate.py`, web-app-design | PASS |
| Same supplementary validator, app-verifier and fit-surface | FAIL: its allowlist rejects their existing `compatibility` metadata. Metadata unchanged; owning catalog checker accepts it |

These are working-tree checks, not released or installed-state evidence. No tests were added
for the prose edits. The task diff was reviewed for owner boundaries, reference routing and
preserved audit/authority constraints. Supplementary validator failures do not justify
removing supported compatibility metadata.

Behavioral evaluation with a
blind no-skill control, automatic selection, installed-state changes, device tests, app
renders and upstream tool trials are **NOT RUN**. The three procedural changes remain
behaviorally untested. Use `/harden-skill skills/web-app-design`,
`/harden-skill skills/fit-surface`, or `/harden-skill skills/app-verifier` in Claude Code,
or the corresponding `$harden-skill` invocation in Codex, for paired evaluation. No audit
was invoked automatically. No claim of design improvement follows from static checks.

Publication remains local and uncommitted on the existing branch. Committing, pushing,
opening a PR and merging require the user's authority for this round and target.

## Process lessons and recheck triggers

- Resolving shortened links by author/name recovered six primary repositories. Directory
  descriptions were leads only; the current Impeccable is more than a prompt collection.
- Shell networking was unavailable; the GitHub connector recovered pinned material without
  installing anything. Large outputs required narrower topic reads. Coverage above states
  what was inspected rather than treating retrieval as a full implementation review.
- Existing provenance already used Emil's current revision. Re-reading owning references
  still exposed two missing mobile probes, consistent with the prior AI-design report's
  refinement lesson. The research workflow already requires that pass; no new process rule
  is warranted.
- Recheck G1/G2 when a real task makes the machinery useful. Recheck derivation on a monorepo
  or URL-only request, readiness against the target runner, and mobile changes on supported
  hardware. Source pins, licenses and browser behavior need fresh checks before reuse or install.
- Original-post attribution, full recursive source coverage, source effectiveness and tool
  runtime behavior remain unverified. No missing author decision blocks these local edits.


## Local-work closeout

The user subsequently authorized review, revision, completion and merge of unfinished local
work. This round was integrated from the archived original into a clean branch based on
`b3be62a`, preserving later catalog changes. Original observations and tests above remain
dated evidence. Current static checks, independent review and delivery status are recorded
in the [closeout record](2026-10-25-local-closeout.md). No film/app build, upstream
installation or blind/control evaluation is claimed by this integration.
