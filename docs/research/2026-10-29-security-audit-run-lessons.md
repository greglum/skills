# Security-audit repository trial and refinements

Observed October 29, 2026, Pacific/Honolulu. The user authorized review/revision/merge of the
Grim Prompter harvest, a run on the private website repository, pushing that run's changes,
and further skill improvement. Initial skill PR #57 merged at `9adb3d0`. This iteration is
isolated from the shared skills checkout, which another session advanced with unrelated
motion-film PR #58. Base `80f21241f9f69be231d300cc561bb2edeb0523a5`, branch
`research/security-audit-run-lessons-20261029`; this session is the single writer/integrator.
No deployment, production writes, provider selection or installation is implied.

## Trial identity and outcome

Repository: private `greglum/greg-lum-dot-com`. Source base
`4caef26b8d1ecf171dfcff97e7c5b367234292b1`; supplied security-audit skill revision `9adb3d0`.
Run branch `audit/security-skill-reviewed-20261029`, head `bfa5ca961`.
[Website PR #824](https://github.com/greglum/greg-lum-dot-com/pull/824) contains the bounded
remediation, synthetic regression, private audit and source documentation. This is a
single supplied-skill trial. No control arm, blind judge or automatic-selection test ran.

The run used three independent read-only lanes and parent source verification. It found
one conditional response-privacy defect: during certain caught dependency failures,
known and unknown membership states produced different handler outcomes. Three fault
cases failed on the vulnerable source, then the complete 23-test closest suite passed
with the correction. The fix preserves the existing failure-event/metric path. Deployed
code, actual notifications, timing and platform-level failures remain outside that proof.
No private addresses, raw requests, credentials or exploit material are copied here.

Required website `make check` passed before and after a move-only documentation split.
A file-size hook blocked an oversized scorecard. An extra-blank-line check then stopped
the intended split commit; the next command mistakenly combined it with the fix. The
published branch was preserved and a fresh task branch restored two coherent commits,
without force-push or deletion. Its source fix is unchanged. Exact-head CI and final review
receipts belong to website PR #824 rather than being inferred from the earlier checks.

The prior audit's fixed source finding and unresolved hosting-cost gap kept their identities
and evidence limits. The trial did not claim full remediation or deploy a speculative fix
for the hosting decision. Current implementation, documentary records and live enforcement
were recorded separately.

## Evidence and candidate decisions

| Candidate | Observation and evidence | Disposition |
| --- | --- | --- |
| Response guarantees need failure-state comparisons and preserved detection | Parent red/green execution in the existing subscription harness; explicit status/body/header comparisons, sanitized event assertions and unchanged error behavior on another route. Current fix emits the existing alarm event; no live notification was induced | A1 adopt in security-audit coverage |
| Historical artifacts can contaminate implementation discovery | The first broad CodeGraph result included an archived assessment probe among production owners. The parent narrowed subsequent queries and treated prior report claims as carried analysis | A2 refine system mapping in security-audit |
| Grade controls by evidence and preserve model identity | Current run distinguished source implementation from local tests, configured alarms from delivery, and old findings from new failure prerequisites | R1 retain; the initial harvest already owns these distinctions |
| Build a scanner or broad threat-model schema from this one run | The defect was reproduced in the existing project harness; no missing deterministic scanner or model-exchange consumer was demonstrated | X1 reject speculative machinery |
| General effectiveness of these skill changes | No no-skill control or blind judgment | G1 gap: explicitly invoke harden-skill on security-audit for a matched comparison; do not claim effectiveness from this run |

Adopt (2), retain (1), gap (1), reject (1). No external author or living page was newly
reviewed; the initial [Grim assessment](2026-10-29-grim-prompter.md) retains source identity,
rights and corroboration. Local evidence belongs to Greg's private repository; reusable
procedures are original synthesis. No upstream or project code is adapted into the bundle.

## Applied owners and acceptance

- `security-audit/SKILL.md`: extend the existing current-source rule to distinguish archived
  probes, carried claims and independent observations. This prevents circular evidence without
  excluding relevant project documentation or historical baselines.
- `references/coverage.md`: conditional response-contract checks under dependency errors,
  timeouts and exhaustion. Preserve detection and distinguish event/configuration/delivery.
  This generalizes a response invariant instead of adding a subscription-specific rule.
- `references/sources.md`: record the empirical basis and unrun comparison honestly.
- README, source index and registry: route to the reusable owner and this internal record.

A fresh design would still use the existing audit owner and project test harness. No new
skill, provider, fixed worker topology or extra test framework is needed. No behavior test
that merely checks the presence of these words is added. Required catalog checks and scans
are recorded with delivery. Independent final reviewers check scope, evidence and source
truth; static approval is not a behavioral comparison.

## Process lessons and rechecks

The useful lesson is to trace a guarantee through dependency failure and the monitoring path,
not to turn this incident into a universal endpoint checklist. Archived reports remain useful
as baselines, with their provenance intact. Existing preservation and commit-status rules
already address the commit sequencing mistake; no duplicate skill rule is warranted.

A generic post-failure review principle already appears in the initial harvest's evidence
limits; this run supplies the concrete response/detection mechanism. No recurring new defect
in skill-research itself was demonstrated, so its workflow is unchanged. The user directly
requested this empirical iteration; no memory store was changed.

NOT RUN: blind skill/control comparison, native selection, paid inference and live remediation.
Recheck on a contrary audit result, response/monitoring redesign, discovery-tool changes,
or a matched behavioral evaluation. Publication remains to the identified private skills
repository under the user's merge request; website merge/deploy are not assumed.


## Local validation and review

PASS: `sh scripts/verify.sh`, exit 0; 48 skills, no catalog errors, all bundled suites.
PASS: `git diff --check`, exit 0. PASS: `gitleaks dir . --redact --no-banner`, exit 0,
no leaks found. Independent source/scope/evidence review: APPROVE, no material findings.
Website exact-head local CI also passed, and fresh dedicated security and integration
reviewers approved all nine changed paths with no blocking findings. The website PR stores
those revision-bound receipts. Skills delivery still uses its own exact-head local-ci gate;
none of these results substitutes for native selection or a blind/control comparison.
