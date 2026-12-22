# Sources and departures

Observation date 2026-11-20. All repository revisions, commit dates, licenses and paper
versions below were verified against their primary sources on 2026-11-20. All local prose,
code and fixtures are original; no upstream text, code or fixture was copied.
Recheck trigger: a new revision of a listed source, or a real audit that misses a leak.

| Source | Revision | License | Idea restated | Local departure |
| --- | --- | --- | --- | --- |
| [mospira/walkforward-audit](https://github.com/mospira/walkforward-audit) | `ef3e1f19785553ba3782bf7f250c4b94169669ab`, 2026-06-13 | MIT | Write temporal contract fields first; keep a fixture that must fail on a leak | Contract fields cover hierarchy, group key, a numeric horizon and regime breaks; fixtures include a planted lookahead and an unpurged overlap |
| Peng et al., *Rank Position Forecasting in Car Racing*, [arXiv:2010.01707v2](https://arxiv.org/abs/2010.01707v2) | `v2` (published 2020-10-04, updated 2020-10-23) | arXiv non-exclusive distribution license | Pit stops are irregular, rare events needing event-aware evaluation | Metrics reference uses precision, recall, PR-AUC and false alerts per race, not accuracy |
