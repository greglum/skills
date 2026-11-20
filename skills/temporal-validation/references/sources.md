# Sources and departures

Observation date 2026-11-20. Revisions, dates, licenses and ideas below were pinned by
research lane 2026-11-20, not rechecked, unless a row says otherwise. All local prose, code
and fixtures are original; no upstream text, code or fixture was copied.
Recheck trigger: a new revision of a listed source, or a real audit that misses a leak.

| Source | Revision | License | Idea restated | Local departure |
| --- | --- | --- | --- | --- |
| [mospira/walkforward-audit](https://github.com/mospira/walkforward-audit) | `ef3e1f1`, 2026-06-13 | MIT | Write temporal contract fields first; keep a fixture that must fail on a leak | Contract fields cover hierarchy, group key, a numeric horizon and regime breaks; fixtures include a planted lookahead and an unpurged overlap |
| [ml4t/skills](https://github.com/ml4t/skills) | `6918575`, 2026-09-01 | Apache-2.0 | Join features on the time a value became available | Availability is a per-feature column that the audit checks row by row |
| [sreedhararolla/enterprise-data-science-skill](https://github.com/sreedhararolla/enterprise-data-science-skill) | `1915698`, 2026-09-29 | MIT | Scan single features for out-of-fold leakage; keep a change only if it beats seed noise | The audit checks availability times, not model scores; fold spread is reported instead of a single mean |
| [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills), timesfm-forecasting and experimental-design | `ec59a29`, date not pinned | MIT (repository root) | Rolling origins with preprocessing refit at each origin; repeated measures are not independent | Rolling origin is by group; the metrics note treats races, not laps, as the effective sample |
| Peng et al., [arXiv 2010.01707](https://arxiv.org/abs/2010.01707) | Version not pinned | Not assessed | Pit stops are rare events that need event-aware evaluation | Metrics reference uses precision, recall, PR-AUC and false alerts per race, not accuracy |

## Rejected source

[GoogleCloudPlatform/data-agent-kit-plugin](https://github.com/GoogleCloudPlatform/data-agent-kit-plugin),
ml-best-practices at `83c53b5`, Apache-2.0, pinned by research lane 2026-11-20. The
coordinator checked that its line 77 says to retrain on the test and validation sets. The
instruction to fit preprocessing on train and test independently was reported by research
lane 2026-11-20, not rechecked.
Read literally, both are evaluation errors: the first leaves no untouched test result to
report, and the second scales test rows with statistics the model never saw in training.
This bundle requires a final score on untouched test folds and preprocessing fit on train
rows only. Refitting on all data after reporting is a separate deployment choice.
