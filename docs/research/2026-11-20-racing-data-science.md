# Racing data science skills and catalog structure

November 20, 2026. A new-domain research round with a catalog structure pass. Branch
`greg/racing-data-science-skills`, based on `a03ac4b`. Window: open, observed November 20.
The owner asked in plain language for data science, ML and motorsport skills for a work
device, then asked mid-round to extract process lessons and reconsider catalog structure
greenfield. The integrating session chose the changes. Research lanes ran on a stronger
model the owner chose; writers inherited the session model.

## Method and limits

Seven read-only lanes ran in parallel: vendor skills, community skills, motorsport methods,
current tool versions, suite best practice, a greenfield catalog audit, and history. Five
writers then worked in separate worktrees, one per new skill plus packs and checks, with no
commits. The integrator copied each result in, reran its tests and the full suite.

- Lanes read GitHub through unauthenticated REST or cached raw files; `gh` failed TLS in the
  sandbox. One lane hit the 60-request API limit, so some dates are repository HEAD only.
- The integrator rechecked at primary sources what the skills encode: the INDYCAR 2026
  Rulebook dated September 10 (7.1.3.3 and 14.21.5), BigQuery `AI.DETECT_ANOMALIES` and
  `ML.DETECT_CHANGE_POINTS` reference pages, Beam's anomaly detector pydoc, the telemanom
  license file, two arXiv records, and four vendor skill files from a lane's cache.
- Not run: blind with-and-without-skill comparisons, native selection traces, any cloud call.

## Sources

| Source | Revision | License | Idea in our words | Disposition |
| --- | --- | --- | --- | --- |
| google/skills `bigquery-ai-ml` | `bf80eb9`, 2026-11-06 | Apache-2.0 | Choose point-anomaly, change-point, forecast and driver functions by question | Adopt in `telemetry-anomalies` methods. Reject its usage-attribution instructions |
| google/skills `agent-platform-eval-flywheel` | `bf80eb9` | Apache-2.0 | Never lower a threshold to pass; report only numbers read from results | Adopt in `temporal-validation` step rules |
| GoogleCloudPlatform/data-agent-kit-plugin `ml-best-practices` | `83c53b5`, 2026-09-29 | Apache-2.0 | Checklist; line 77 says to retrain on test and validation sets | Reject; recorded as a cautionary source |
| K-Dense-AI/scientific-agent-skills `timesfm-forecasting`, `simpy`, `exploratory-data-analysis`, `experimental-design` | `ec59a29`, 2026-10-01 | MIT root | Fix origin, horizon and known covariates; seed manifests and replication intervals; keep missing, zero and saturated apart; laps in a stint are not independent | Adopt across the three skills; simulation ideas go to the project backlog |
| sreedhararolla/enterprise-data-science-skill | `1915698`, 2026-09-29 | MIT | Single-feature leak scan; keep a change only above seed noise | Adopt idea in `temporal-validation` sources; scan itself is a gap |
| mospira/walkforward-audit | `ef3e1f1`, 2026-06-13 | MIT | Write the temporal contract first; a fixture must fail on a leak | Adopt in `temporal-validation` |
| ml4t/skills | `6918575`, 2026-09-01 | Apache-2.0 | Join on availability time, not event time | Adopt in `temporal-validation`, `telemetry-contract` |
| timwukp/MLOps-agent-skills `data-validation` | `6426013`, 2026-07-27 | Apache-2.0 | A contract file checked by a small script | Adopt in `telemetry-contract` |
| openai/plugins `data-analytics` | `981b02c`, 2026-08-27 | Marked proprietary | Late data and backfill check families | Idea only, no text |
| wandb/skills, mlflow/skills | `10aac21`, `6303169` | Apache-2.0 | Expected result before looking; count failed and skipped cases | Retain: `compare-experiments` already owns both |
| Databricks, Snowflake skills | `5efd843`, `e4201fb` | Vendor-only licenses | Point-in-time joins; one registered model | Reject for reuse; ideas covered elsewhere |
| Heilmeier et al., Applied Sciences 10(12):4229 and 10(21):7805 | 2020 | Paper | Monte Carlo race simulation; linear degradation per compound | Recorded for the project skill backlog |
| TUMFTM/race-simulation | `96ef2c2`, 2021-09-18 | LGPL-3.0 | Reference implementation | Ideas only, no code |
| Cappello and Hoegh, J. Sports Analytics | 2026-04-27 | Paper | Pace state space with fuel term and skewed errors | Recorded for the project skill backlog |
| INDYCAR 2026 Rulebook | 2026-09-10 | Rules | Pits close on full-course yellow; fuel allotment by mpg factor | Checked; recorded for the project skill backlog |
| Kim et al. arXiv 2109.05257; Wu and Keogh arXiv 2009.13807 | 2021; 2020 | Papers | Point adjustment inflates scores; many benchmarks are trivial | Checked; adopt in `telemetry-anomalies` evaluation |
| khundman/telemanom | `2e6c5b6` | Caltech BSD-style (file), Apache-2.0 (metadata) | Per-channel forecast residual thresholds | Ideas only; license file wins |
| SkillsBench (arXiv 2602.12670); "More Skills, Worse Agents?" (arXiv 2605.24050) | 2026 | Papers | Compact curated skills help; wrong selection grows with library size | Adopt as authoring guidance. Lanes cited different versions, so no numbers are quoted |
| Claude Code skills and plugin docs; agentskills.io | Observed 2026-11-20 | Docs | Orchestrators explicit-only; no standard for skill dependencies | Adopt in authoring guide |

## Applied changes

| Owner | Change | Failure it prevents | Proof |
| --- | --- | --- | --- |
| New `telemetry-anomalies` | Mode-aware robust detection, budget calibration across channels, event-level scoring with baseline | Point-adjusted scores; mode changes flagged as faults | 6 tests incl. random-scorer guard |
| New `telemetry-contract` | Contract checker and draft inference | Silent unit errors; saturation read as data; clock skew | 4 tests incl. bar-vs-kPa fixture |
| New `temporal-validation` | Fold planner and leakage audit, MASE and pinball baseline | Lookahead features; group leaks; missing purge | 6 tests incl. planted lookahead |
| `packs.json`, `install.py`, `check.py` | Install packs, companion warnings, pack and workflow-map checks | Installing a subset by hand; orchestrators installed without children | New installer and checker tests |
| `test_shared_copies.py` | Flag same-named files only when they look like a drifted copy | Hand-kept lists; false alarms on unrelated files with one name | Planted-drift test |
| `skill-research` | Destination and isolation in step 1; lane presets; read caps; route failures; ledger and promotion on URL rounds; size gate | Lessons below; see the [ledger](lessons.md) | Static; behavior untested |
| `docs/maintainers/authoring.md` | Compose skills section; ship machinery; dated version facts; routing descriptions | Broad tool-tour skills; stale facts in bodies | Static |
| `curation.md`, `pr-lifecycle.md` | Link dispositions to their owner; name `land-pr`; point profiles at packs | Weaker duplicate definitions; missing owner | Static |

**Owner decision, November 20:** a `race-strategy` prototype was built and reviewed, then
withdrawn from this catalog. It depends on project data and team practice that this round
could not see, so it would add guesses rather than method. The owner moved the idea to a
private project skill backlog, to be built against real data. The three remaining skills
keep motorsport only as worked examples; their descriptions and steps are domain-neutral.

## Gaps and retained

- **Gap: single-feature leak scan** for `temporal-validation`. Owner: that skill. Accept when a
  planted target-proxy column is ranked first.
- **Gap: model evaluation, experiment tracking, notebooks.** Retained in `compare-experiments`
  for paired runs. A tracking or notebook skill waits for a demonstrated need.
- **Gap: Bayesian fit checks** (baygent-skills, MIT) for pace models. Owner decision.
- **Gap from the structure audit:** a shared handoff schema across about 12 skills; the
  repeated-mistakes collision among `retro-guardrails`, `encode-correction`, `learn-taste` and
  `analyze-agent-history`; distinct nouns for the simplify trio; `retro` children named by step
  number. All need owner decisions or a `harden-skill` run.
- **Observed:** about 21 catalog skills were listed by name only in one session's listing.
  Packs reduce listing load on a device; the cause is unconfirmed.

## Validation

- PASS `sh scripts/verify.sh`, exit 0: 66 skills, 0 errors, every suite OK.
- PASS each new skill's unit tests after integration.
- An independent reviewer read the bundles and ran mutants. It found three blocking bugs
  (a header-only CSV passing the contract, a missing label window disabling purge, and a
  withdrawn-skill simulation bug) and many planted defects the tests missed. Writers fixed
  them; each listed mutant now fails a test. Alarm-time share was added after one long
  event was shown to game event-level scores.
- A second independent review covered the installer, checks, `skill-research` and docs. It
  found no script bugs. Fixed: companion wording that contradicted standalone bundles, `retro`
  naming children by step number, URL rounds skipping step 1, an unconditional worktree rule,
  three repeated lessons left unpromoted, and stale counts. Not fixed (nits): installer edge
  cases for malformed `packs.json` that `check.py` already rejects, and companion presence
  checked only in `~/.agents/skills` for the default harness.
- NOT RUN: blind comparisons, selection traces, real-home installs, Antigravity companions.

## Process lessons

- The destination was named loosely; three candidate repositories existed. Now step 1.
- Topic lanes again replaced the four standard lanes (fifth round); now a preset.
- The registry reached the commit gate; archived move-only before appending.
- A lane missed a Preview label and a new function; another lane's license was wrong in
  metadata. Rechecking what the skills encode caught both.
- Writers hit the sandbox write boundary on new worktrees; Write and Edit tools worked.
- The first shared-copy auto-discovery flagged every new skill that reused a common file name.
  Similarity, not the name alone, identifies a drifted copy.

## Not done and recheck triggers

- BigQuery TimesFM 3.0 pricing change on 2026-12-01 and any Beam release: recheck the
  `telemetry-anomalies` methods reference.
- Run `/harden-skill` on the three new skills and on `skill-research` before relying on them.
- Validate the three skills on real project data before trusting their defaults.
