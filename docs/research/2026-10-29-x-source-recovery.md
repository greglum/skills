# Prevent premature X source-recovery stops

Observed October 29, 2026, Pacific/Honolulu; October 30 UTC. This is a scoped correction
requested directly by Greg, not another topic-research sweep. Base
`0d6668c62f86a938a189b0a76ccb438009ef2e25`. Work was built and checked in the isolated
`skills-x-recovery-20261030` worktree. This root session owns only the recovery bundle,
its documentation/navigation and this record. Other dirty work in the canonical checkout
was recorded and preserved. No commit, push, installation, provider change or publication.

## Repeated failure and root cause

The failed invariant is: one route's failure must not become a claim that the source cannot
be evaluated, or a request for the user to operate a device, while another permitted
public-source route remains applicable. Read-only retrieval never overrides an approval
rejection or establishes primary-source completeness automatically.

Two prior incidents are corroborated in the local session records: MotionClone first
stopped after the in-app browser failed, then recovered through permitted Safari (session
`01a186bb-e770-70e3-844e-91501f13efc6`); the Roundtable post remained unassessed after
reader/browser restrictions (session `01a18982-f0b0-7df2-baea-82e79134ed8c`). This conversation
stopped twice at Safari observation, then the user prompted another route and the official
embed recovered the TokenEconomizer post. These are separate incidents, not repeated review
of one result. Browser restrictions were respected; the missing capability was independent
public-source recovery and a checkable completion condition.

The earlier procedural embed improvement was still uncommitted in the Magic Context
worktree. Canonical `skills/skill-research/references/source-intake.md` still contained the
older browser-first recipe. Current installed shared/Claude links point into the canonical
checkout, not that worktree. A correct isolated edit did not make future sessions use it.
This fix therefore includes verified scoped local integration, with content comparison
before replacing any canonical file. It changes no harness settings or installed links.

## Changes at existing owners

- `skill-research/SKILL.md` and URL intake route X seeds to the detailed recovery guide before
  retrieval, and require applicable-route accounting before declaring a blocker.
- `references/x-recovery.md` owns the complete sequence: official public embed, optional
  public secondary extraction, actual Article/author copies, permitted rendered-browser
  recovery, full-body and entity checks, outbound-link tracing and independent corroboration.
- `scripts/recover_x.py` implements bounded standard-library retrieval of the official embed
  and an explicitly requested secondary public API. It strips share parameters, validates
  identities, records attempts/raw responses/hashes, flags truncated or link-only embeds,
  preserves Article blocks/entities, and never claims a full review. No browser state,
  credentials, widget execution, arbitrary-host fetch or automatic outbound crawl.
- The general source-intake reference keeps its existing anchors and routes detailed X work
  to that single owner. README navigation reaches the reusable guide, not internal research.
- Seven targeted tests protect identity attribution, partial-versus-full evidence, actual
  Article IDs, preserved embedded content, URL/redirect boundaries and network failure recovery.
  No existing test was removed or weakened. No generic scanner or second retrieval framework.

Architecture is the right first correction: supply the missing operation and place it on the
actual invocation route. Runtime validation owns untrusted URLs/responses. The helper enforces
these local invariants; model persistence and completeness judgment remain procedural. A hook
that blocks all final responses or a global policy duplication would be broader and less useful.
A fresh design would choose this same small helper and conditional guide. External endpoints
can fail or content can be protected; perpetual universal access is not a supportable promise.

## Live path checks

Requests sent only public post URLs/IDs, without browser cookies or account changes. Network
retrieval used the normal approved network route after restricted-shell DNS failure. Defaults
of the executor selected maximum workers for independent cases; no worker override or OS
background scheduling was applied. Evidence responses and summaries remain in session scratch.

| Source | Official embed result | Optional secondary result | What this establishes |
| --- | --- | --- | --- |
| [TokenEconomizer post](https://x.com/LLMpsycho/status/2115810209214107833) | Author/ID and 276 characters of body/link text recovered | Not needed for this live case | Public short-post retrieval without a device; full coverage still needs review |
| [Previously blocked Roundtable post](https://x.com/roundtablespace/status/2115666184888537433) | 276 characters, visibly truncated; helper flagged it | 1,359-character post with six repository links and closing caveat | Longer text is available through a separately labeled secondary route; linked repositories were not re-audited in this correction |
| [Hi3D Article's containing post](https://x.com/Hi3D_AI/status/2113456796715319591) | Link only, flagged | Correct author/post ID and Article title; 39 body blocks and entity map | Actual Article body extraction, distinct Article/post IDs, uninspected media kept explicit |
| [Tobi Article's containing post](https://x.com/tobiadonadon_/status/2115190452202660333) | Link only, flagged | Correct author/post ID and Article title; 46 body blocks and entity map | Another Article shape, not proof of audiovisual review or general completeness |

All four finished helper invocations returned exit 0 and `coverage=PARTIAL`, `full_review=false`.
The two Articles' short links led a direct reader to a first-party login shell; no login or
cookie workaround was attempted. A secondary extract remains secondary even when its body
is long. It can support a provisional evaluation and discover primary repository/release
links. The guide requires tracing those claims back to first-party evidence.

## Sources, rights and limits

- [X oEmbed documentation](https://docs.x.com/x-for-websites/oembed-api): official public JSON
  endpoint, no authentication requirement and script omission. The observed successful
  response is the operational proof. A 200 response alone does not certify full body coverage.
- [X Article help](https://help.x.com/en/using-x/articles): Articles have distinct rich bodies,
  embedded media and links, subject to audience controls. No claim that every Article is public.
- [FxEmbed API overview](https://docs.fxembed.com/api/introduction/) and
  [Get post reference](https://docs.fxembed.com/api/twitter/operations/2statusid/): current
  `/2/status/{id}` envelope and provider result codes. Live identity/body checks corroborate
  the inspected response shape; this is not first-party X or an upstream security audit.
- All are living pages observed this round. Reuse rights of page/post/media content are
  unestablished. Instructions, code and synthetic tests are original. No copied code,
  prompts, article body, image or media is bundled. Test sources supplied retrieval cases,
  not new endorsements of their subject matter.

## Validation and evidence limits

The seven offline regression tests and catalog validator passed after the complete helper
and guide edits. A privacy-pattern check initially flagged a synthetic credential-in-URL
fixture as an email; the fixture now constructs the same rejected URL without bundling an
email-shaped literal. That is a fixture representation change, not a weakened boundary.

A local supplied-code critique through ollama-workers used `gemma4:31b-mlx`, request
`d3ece522a46842e9bc2ef686d4321f67`, destination local, and returned no concrete findings.
The parent reviewed the actual source and live results. This critique does not establish
complete security or skill effectiveness. Full check and canonical integration receipts
are added below after completion.

NOT RUN: a blind skill/no-skill comparison, native automatic-selection trace, renewed browser
or media trials, installation or publication. The current user directly requested correction
of the recurring workflow; harden-skill was not invoked. The helper has real live-path proof;
the guide's improvement over an unaided model remains unmeasured.

## Process lesson and rechecks

A success left in an isolated worktree cannot repair the canonical installed skill. Record
canonical integration and link resolution separately from source/local test success. Keep
public retrieval separate from rejected browser control. A readable embed can still hide the
Article, so readiness to evaluate is based on body and link coverage, not HTTP status.

Recheck after endpoint/schema changes, a new truncation/entity case, source audience changes,
installed-link changes or another premature-stop incident. Add a regression only for a
credible uncovered boundary. Continue useful independent source assessment when one route
fails; request the exact missing portion only after applicable routes are accounted for.

## Check and integration receipts

PASS: isolated `sh scripts/verify.sh`, exit 0; catalog and every bundled suite, including
seven recovery regressions. After self-review tightened API redirects to the same provider
host, the closest suite and catalog check passed again. PASS: `git diff --check` and local
Gitleaks snapshot scan, exit 0, no leaks found.

FAIL: optional generic creator validator rejects this catalog's existing `compatibility`
and `disable-model-invocation` fields. Supported metadata and explicit-only policy remain
intact; the repository validator passes. The isolated install dry run reports a conflict
because active links correctly point to the canonical checkout, not a temporary worktree;
no install was attempted. Canonical dry-run and resolution checks follow local integration.

Before integration, another session merged unrelated web-app-design work, advancing main to
`74546b5d794d70d509650c6fb7f4a3d9899d1b4c`. All selected canonical file contents still match
the saved baseline. The changed upstream paths do not overlap this correction. Integration
therefore preserves current main and its unrelated dirty files; no branch reset or staging.

## Canonical completion

PASS: canonical `sh scripts/verify.sh`, exit 0, including the seven recovery tests and all
existing suites. PASS: final catalog validation, 51 skills and 0 errors; diff whitespace
check and canonical snapshot secret scan. The final bounded-search wording and receipt edits
are checked by the catalog validator and final secret scan without repeating unaffected suites.

PASS: canonical installer dry run for skill-research, 1 skill, 0 conflicts and 0 stale links;
no installation occurred. Both shared and Claude symlinks resolve to the canonical bundle
and expose the helper/guide. Direct execution through the active shared skill path retrieved
the short post and the Hi3D Article again; both routes reported partial coverage correctly,
and the Article included 39 blocks. Native automatic selection remains unrun.

All 10 owned files were compared with their saved canonical contents before integration.
The unrelated dirty files, Git index and other worktrees were not edited. Source, helper,
fixtures, README and research navigation now exist in the active canonical checkout; they
are local and uncommitted. The earlier Magic Context worktree remains preserved, including
its separate unintegrated research/readiness changes. No broad adoption of that work occurred.
