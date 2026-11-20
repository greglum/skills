# Hardening and data onboarding skills

November 20, 2026, afternoon. Branch `greg/harden-data-skills`, based on `2ee9068`. The owner
asked by name for `/harden-skill` on the three data skills and `skill-research`, and for new
domain-neutral skills that help a user and agent learn unfamiliar data and an unfamiliar
domain at the start of a project. The integrating session chose the changes.

## Hardening

Each target ran in an isolated worker following `harden-skill`: rubric audit, a candidate in an
external workspace, baseline, candidate and no-skill control in fresh `claude -p` sessions
(Claude Code 2.1.325, `claude-opus-5-5`), a blind judge calibrated on known-good and empty
answers, and trigger tests with the user's installed skills and siblings competing.
`--bare` needed an API key, so every arm also loaded the user-level instructions.

| Skill | Disposition | Evidence |
| --- | --- | --- |
| `temporal-validation` | Description changed | A paired two-model comparison loaded this skill in 2 of 3 runs instead of `compare-experiments`; the candidate loaded it 0 of 3 and kept positives at 5 of 5. Body unchanged: an elicitation paragraph was a no-op |
| `skill-research` | Candidate applied | Five cited contradictions fixed (pinning for papers and pages, ledger and archive upkeep, URL-round wording). Case 2 scored 6 of 6 against a no-skill control's 2 of 6. Owner rule settled: assessment-only rounds make no skill edits but still write their record |
| `telemetry-anomalies` | No supported change | 20 of 20 rubric, triggers 5 of 5 and 0 of 5, +2 over control on one case. A one-line `--tolerance` note fixes a step mismatch |
| `telemetry-contract` | No supported change | Candidate showed no gain and lost one process assertion. Two documentation corrections only: stacked files and the codes that mean "not checked" |

Single runs per arm on one model. Measured outcome gains over a no-skill control were small;
the clearest difference was process: skill arms ran the bundled, rerunnable checkers.

## Data onboarding research

Two lanes: existing skills (34 repositories pinned by clone) and published methods. No source
shipped machinery for grain and key inference, value-overlap join discovery, multi-file drops
with drift, claim re-checking, SME question generation or a cited domain primer. Formats came
from GoogleCloudPlatform/data-agent-kit-plugin `curate-context` at `716f429` (Apache-2.0; a
"no description in source" marker and open questions) and openai/plugins
`create-data-context` at `981b02c` (marked proprietary; idea only: an evidence register and
coverage labels). Methods: Kimball's grain declaration, Rostin et al. 2009 on foreign keys
from value inclusion, Gebru et al. datasheets, Data Package Table Schema, Wretblad et al.
2024 on generated column descriptions, Koesten et al. 2021 on how people engage with data,
and BEAVER (arXiv 2409.02038) on what agents lack with unfamiliar enterprise data. Details
and pins are in each bundle's `references/sources.md`, labeled as research-lane pins.

## Added skills

| Skill | Machinery | Proof |
| --- | --- | --- |
| `map-data-source` | Survey with drift grouping, exact key search, scored joins, claims re-check | 13 tests; 21 of 23 own mutants and all 14 reviewer mutants killed |
| `learn-domain` | Structural checker for sources, glossary, primer and questions | 7 tests; 39 of 39 first-pass and 14 of 15 review mutants killed |
| `onboard-data` | Explicit-only orchestrator; no scripts | Inspector clean; children named by step |

## Gaps

- `telemetry-contract` cannot split a stacked file by key; it documents exporting one file per
  key instead.
- An independent review of the new skills found four blocking bugs in `map-data-source`
  (leading-zero IDs coerced and dropped from joins, SQLite generated columns misaligned,
  vacuous claim passes on all-null columns, and values leaking under `--no-values`) and seven
  false passes in the `learn-domain` checker. All are fixed with regression tests; the
  reviewer's mutants now fail. Cross-skill conventions were settled: question IDs `Q<n>` and
  `Q-<table>-NN`, `data:` evidence, and steps named by heading.
- Not run for the new skills: a blind comparison against a no-skill control and trigger
  traces. The catalog baseline scoring round is asked to include them.

## Process lessons

- Hardening workers could not isolate user-level instructions without an API key; they
  recorded it rather than claiming isolation.
- A harness can pass shell variables holding commands as one word; scripts files avoided it.
- An orchestrator written before its children referenced step names that did not exist.
  Reconcile names against the children before landing.
