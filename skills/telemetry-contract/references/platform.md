# Enforcing the contract in a pipeline

Reported by research lane 2026-11-20; recheck for the version in use. Recheck these notes
after a major release of BigQuery, Apache Beam, polars, DuckDB, pandera or Great Expectations.

The local checker is for a sample or one file. When the same data flows through a pipeline,
enforce the same contract where the data lands. Keep one contract file as the owner and
generate or review pipeline rules from it, so units and limits do not drift between copies.
Use a tool the project already uses. Do not add a validation framework for this alone.

## Where each check can live

- **BigQuery.** A table schema enforces column names and types, not units or ranges. Put the
  unit in each column's description and in the column name suffix. Express ranges,
  saturation counts, missing fractions, duplicate times and lag limits as SQL assertions
  (for example, Dataform assertions or scheduled queries that fail on violating rows).
  Store sensor time and ingest time as separate columns. Partition by one of them and say
  which in the contract.
- **Apache Beam in Dataflow** (version unconfirmed; the current pydoc showed 2.76.0 when checked on 2026-11-20). Schema-aware transforms give named, typed fields. Add a
  validation step that routes violating elements to a dead-letter output with the reason,
  rather than dropping them. Use event time from the sensor timestamp, and set allowed
  lateness from `max_lag_s`. Late data beyond it should be counted, not silently discarded.
- **pandera or Great Expectations.** If the project already uses one, translate each channel
  into column checks: range, allowed sentinel set, null fraction, and monotonic time within a
  sorted frame. Keep saturation counts as their own check so they are not merged with nulls.

## Engine notes

Reported by research lane 2026-11-20, not rechecked. No release-note URL was confirmed for
either claim below; verify against the version in use.

- **polars 2.0** does not guarantee row order after `join` or `group_by`. Sort by sensor time
  before any rate, gap or monotonic check, and before export to the local checker. When a
  session or car key is present, export one file per key. Otherwise the checker reports false
  regressions.
- **DuckDB 2.0** changed its storage format. Older database files may need an export and
  re-import. Export the checked slice to CSV or Parquet with explicit column types rather
  than relying on a database file across versions.

These notes are reported, not checked against each tool's release notes in this bundle.
Verify version-specific behavior in the official documentation before relying on it.
