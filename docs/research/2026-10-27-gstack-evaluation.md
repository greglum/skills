# gstack: evaluation, safety and portable tooling

Status: preliminary source findings, not an adoption decision. The user requested a
future-state assessment before further implementation. Candidate adoptions below remain
deferred. No skill changes or upstream runtime were installed; the isolated comparison-board
prototype is uncommitted and untested. Read the future-state assessment before acting.

Observed October 27, 2026. Source-only comparison at upstream
`d9b0d60082cca70d41522206b4301d790236f451` (MIT, copyright 2026 Garry Tan).
Local baseline: `6741ce1`, 45 skills. This note recommends changes; the parent owns adoption,
implementation and final verification. No upstream command, test, setup, hook, binary, account,
model provider or network integration was run. No upstream code or prose is bundled here.

## Highest-value findings

### Adopt: calibrate a judge against a plausible targeted defect

Our `skills/harden-skill/references/evaluation.md` Grading section requires a known-good and
empty answer. Those controls catch gross score inflation, but not a judge that passes a
credible-looking answer with one consequential missing step or violated invariant.

Upstream's [control runner][controls] builds positive, headings-only and targeted-defect
bundles through the production reader and prompt builders. Its [dated control record][c1]
reports 36 calls: the QA judge passed a bundle with its report phase removed, and the review
judge passed a bundle missing diff acquisition. Two other targeted controls failed as intended.
These are upstream historical observations, not our reproduced measurements. The current
runner computes a panel median for its verdict, while the dated table displays means; do not
present that old record as a fresh run of the pinned current code.

Proposed owner change: add at least one minimally broken, otherwise plausible control for each
material judgment-based acceptance boundary. Keep it independent of candidate outputs. A judge
that passes the defect has a named sensitivity gap and cannot establish that boundary. Retain
known-good and empty controls, shuffled labels, no-skill comparisons, independent adjudication
and the existing authoring gates. Do not add a fixed panel size or a new paid provider.

Upstream [required-step regressions][steps] then cover omitted phases mechanically. Local
acceptance should likewise use existing deterministic checks for objective input, artifact and
scope invariants, rather than assuming a high semantic score proves them. Do not pin every
English sentence or create a second global workflow-schema framework merely to copy this idea.

### Adopt: distinguish prompt-byte contracts from English wording

The [test-value guide][value] and its [resolver owner][value-code] distinguish exact bytes
consumed by software from ordinary prose read by a model. Local `tune-tests` already checks
observable behavior, credible regressions, unique detection and test-only seams; its ledger
also protects security, contract and prior-regression tests. It does not explicitly explain
this distinction for skill tests.

Proposed narrow refinement at `skills/tune-tests/references/ledger.md`: before downgrading a
copy or source assertion, trace whether a parser, hook, grader, generated-output contract or
consumer needs those exact bytes. Preserve that contract. A whole English sentence needs a
recorded behavioral reason or an independently consumed byte contract; otherwise prefer a
structural or behavioral assertion. Test deletion still needs the user's item-level approval.
Retain the local policy instead of adopting upstream's coverage percentages, stars or generation
quotas. A score and a grep-only caller search do not prove removal safety.

### Adopt: make CLI failure evidence useful for recovery

Our `agent-readiness/references/reliability.md` says checks should locate violations and state
supported corrections. Upstream's [agent-ready error contract][errors] and [data owner][error-code]
add useful distinctions: an unknown side-effect outcome needs reconciliation before retry;
non-interactive callers need a real failure signal and a safe recovery or precise escalation;
expected usage rejection does not need an unexpected-failure trace; remote callers receive
safe context and a correlation identifier rather than private server internals.

Extend the existing reliability reference conditionally for CLI or API/error work. Retain
caller-safe context, bounded retries, safe quoting and secret redaction. Do not require a new
error envelope for a repository that already has an owning interface, and do not import numeric
CAP4/CAP6 score caps or declare every CLI diagnostic a critical security vulnerability.

## Actual machinery gap: a supervised CLI error probe

[The CLI wrapper][capture-bin] enters [the implementation][capture-code], not merely a prompt.
It supplies closed stdin, a private temporary HOME/cwd, an environment allowlist, a deadline
supervisor, capped/redacted stream evidence and one structured record. It distinguishes the
helper succeeding from the observed command succeeding; a record can report a nonzero command
exit or a suspicious diagnostic with exit zero. The [tests][capture-tests] include terminal
refusal, bounded descendant termination, environment/config isolation, secret encodings,
malformed UTF-8 and preserving command outcome fields. These tests were inspected in selected
sections and were not executed.

Local status: **absent machinery**. `agent-readiness` gives a method and has no bundled process
capture tool. The general harness can run commands, but does not supply a portable error-audit
artifact to a single-skill installation. This is separate from app-verifier's application
launch/feature record.

Smallest useful owned slice: a standard-library Python tool that accepts an explicit reviewed
argv, closes stdin, uses temporary HOME/cwd, passes only minimal selected environment, enforces
a deadline on its owned process group, limits capture, and reports argv, child exit/signal,
launch/timeout, truncation and redaction status as JSON. Begin with local read-only synthetic
commands. Preserve helper versus child status and do not forward credentials by default.

Required acceptance before adoption:

- no real harness home or credential variables reach a default child;
- a known child failure remains a child failure even though JSON capture succeeds;
- an EOF/refusal is distinct from a timeout; unavailable containment is explicit;
- a timeout cleans up its owned descendants under each supported platform contract;
- output is bounded, redacted before release, and no-trust output is withheld when safe
  redaction cannot be established;
- existing files, configs and real home remain unchanged, with only owned temporary data
  eligible for cleanup.

Maintenance cost is material: child process ownership, Windows containment, signal forwarding,
secret detection and output boundaries are not a tiny logger. Upstream depends on a large
QA-deadline, redaction and state runtime. Do not copy it wholesale or claim a temporary HOME is
a filesystem/network sandbox. A child that escapes its process group can outlive ordinary
supervision; unknown or hostile commands still require a real sandbox or static inspection.
A smaller implementation can explicitly support POSIX only and keep Windows unavailable.

## Retain or reject

| Candidate | Local evidence and disposition |
| --- | --- |
| Independent per-kind evidence ownership | Retain: harden-skill separates static structure, supplied-skill behavior, no-skill controls and native invocation; security-audit separates source, reproduction and deployed proof. Do not count one capture as multiple independent runs. |
| Candidate blinding and shuffled arm names | Retain: harden-skill already requires neutral project-shaped copies, fresh contexts, hidden answer keys, no other-session tools and shuffled labels. Upstream [candidate-side blinding][testing] is useful corroboration, not a new need for a second runner. |
| Real-home mutation tripwire | Gap/conditional: upstream's free suite snapshots selected real config roots and has private-HOME attribution. Our installer suite uses temporary homes and checks conflicts. A global tripwire is unnecessary until another test can touch real state; preserve the existing isolated fixtures. |
| Generated multi-host adapters | Reject for this harvest: upstream [host guide][hosts] and `hosts/define-host.ts` support capabilities, generated rewrites and shared runtime assets. Our two-harness installer and invocation metadata avoid that runtime. Broader host support needs concrete consumers and native conformance proof, not claimed portability from renamed tool strings. |
| Guard/freeze hooks | Retain scope awareness, reject automatic installation: the four inspected skills say freeze covers certain edit tools, not shell writes, and host support varies. They are accident prevention, not security isolation. Our trust intake and task authority are the stronger portable boundary. |
| Outside-model reviews and model defaults | Reject defaults: our user owns provider, model, effort and data scope. A second provider is not implied by a review request. |
| Shared state, memory and update machinery | Reject installation here: no proven local need for persistent GBrain, a shared state runtime, background updates or transcript synchronization. Their operational costs do not follow from source popularity. |
| Paid evaluator tiers/caches | Gap only for a future sustained eval program: upstream has readiness, exact-input cache, shard and report machinery. Our small free suite and explicit bounded evaluations do not justify its service/runner framework. |

## Source privacy observations

The [privacy guide][privacy] distinguishes opt-in telemetry from default-on update checks,
default-on outside reviews and functional local state. [Outside-consent code][consent]
confirms that an unset outside-review setting permits sends; disabled, malformed or unreadable
settings refuse automatic sends, while a named user invocation is a separate path. This is
not the default that our portable catalog should import.

Telemetry sync's [implementation][telemetry] removes repository/branch fields before its
receipted upload, buffers batches and advances its cursor on successful insertion. Its jq-less
fallback is different code and was not independently exercised. The direct [outside API
transport][api] catches a receipt-write failure and explicitly continues before `fetch`.
Therefore this inspection does not support repeating a blanket assurance that every outgoing
request always has a successfully written receipt. This is a source-level caveat, not a full
security audit, exploit finding or live-data-transfer observation.

State relocation also has operational semantics: [state-root guidance][state] describes a
single selected state location plus restrictive privacy values merged from old roots. Preserve
revocation and policy semantics if any future catalog tool gains persistent state; do not add
such a state system to make that principle visible.

## Coverage ledger

Depth is source inspection, not runtime exercise. Large generated preambles were not counted
as independently reviewed behavioral implementations.

| Source | Depth and boundary |
| --- | --- |
| `docs/privacy.md`, `docs/agent-ready-errors.md`, `docs/test-value-bar.md` | Full guide text |
| `docs/evals/judge-controls-2026-10.md`, `docs/evals/judge-low-samples-2026-10.md` | Full dated records; no rerun or external CI verification |
| `docs/hosts.md` | Full guide text; host runtime installation unrun |
| `docs/state-root.md` | Selected root selection, restrictive merge, migration and cleanup sections; some broader platform detail deferred |
| `docs/TESTING_INTERNALS.md` | Heading inventory and selected test tiers, free-runner/tripwire, candidate-blinding and detachment sections; VM, every E2E and deployment internals deferred |
| `docs/TEST_PORTFOLIO.md` | Evidence ownership and measurement/retention sections; historical measurements not reproduced |
| `lib/dx-error-capture.ts` | First 305 lines including flags, environment, file copying and redaction; terminal/release/runner remainder not fully inspected |
| `test/dx-error-capture.test.ts` | Selected fixtures, terminal, environment/config and own-error controls; not every assertion read |
| `scripts/judge-controls.ts`, `test/workflow-required-steps.test.ts` | Full runner and deterministic required-step test |
| `test/helpers/workflow-judge-input.ts` | Prompt schema and input-reader sections; complete dependencies not recursively audited |
| `lib/dx-error-contract.ts`, `test/dx-error-contract-grader.test.ts` | Contract items and selected grader/negative controls |
| `lib/outside-consent.ts`, `lib/outside-voice-api.ts` | Full files |
| `bin/gstack-telemetry-sync` | Tier/field stripping/upload/cursor sections; dependencies not recursively audited |
| `hosts/define-host.ts`, `scripts/eval-readiness.ts` | Selected defaults/runtime-root and readiness decision sections |
| `careful`, `freeze`, `guard`, `unfreeze` `SKILL.md` | Full skill text; hook executables not run or exhaustively audited |
| `eval-plan`, `test-audit`, `benchmark-models`, `benchmark`, `cso`, `context-save`, `context-restore`, `learn`, `skillify`, `gstack-upgrade`, `setup-gbrain`, `sync-gbrain` `SKILL.md` | Entrypoint/heading inventory; eval-plan template blinding sections inspected; other procedural bodies remain deferred to relevant follow-up/lane |
| Local harden-skill evaluation and entrypoint | Evaluation full text; entrypoint trust/apply/invocation sections |
| Local tune-tests and ledger | Value, speed, approval and mutation sections; no suite changes proposed |
| Local agent-readiness reliability and security-audit | Reliability full text; security audit source/authority/evidence sections |
| Local `scripts/test_install.py` | Harness-selection, no-write dry run, conflict, stale links and rollback sections |

## Next action and limits

Parent should verify targeted-control and failure-recovery candidates at their source owners,
then select bounded edits. No behavioral effect or tool safety has been measured by this lane.
A structural pass after a prose edit will not establish better judge sensitivity. Any implemented
capture tool needs its own adversarial local fixtures and clear support boundaries. No public
benchmark, popularity or productivity claim follows from this note.

[controls]: https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/scripts/judge-controls.ts
[c1]: https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/docs/evals/judge-controls-2026-10.md
[steps]: https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/test/workflow-required-steps.test.ts
[value]: https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/docs/test-value-bar.md
[value-code]: https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/scripts/resolvers/test-value.ts
[errors]: https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/docs/agent-ready-errors.md
[error-code]: https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/lib/dx-error-contract.ts
[capture-bin]: https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/bin/gstack-error-capture
[capture-code]: https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/lib/dx-error-capture.ts
[capture-tests]: https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/test/dx-error-capture.test.ts
[testing]: https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/docs/TESTING_INTERNALS.md#candidate-side-blinding
[hosts]: https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/docs/hosts.md
[privacy]: https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/docs/privacy.md
[consent]: https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/lib/outside-consent.ts
[telemetry]: https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/bin/gstack-telemetry-sync
[api]: https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/lib/outside-voice-api.ts
[state]: https://github.com/garrytan/gstack/blob/d9b0d60082cca70d41522206b4301d790236f451/docs/state-root.md
