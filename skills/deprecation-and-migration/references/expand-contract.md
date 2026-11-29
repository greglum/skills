# Expand/contract and migration patterns

Reference patterns for zero-downtime schema changes, tested rollbacks, online indexes, strangler cutovers, adapter or feature-flag templates, and internal same-wave migrations.

## Phased column and table rollout

Example scenario: migrating `shipments.carrier_ref` to `shipments.tracking_code` (with a final `NOT NULL` guarantee) while rolling deploys keep old and new application versions active simultaneously.

### Phase 1: Expand (additive deploy)

Add the new nullable column and concurrent index. Existing code ignores the new column.

```sql
ALTER TABLE shipments
  ADD COLUMN tracking_code TEXT;

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_shipments_tracking_code
  ON shipments (tracking_code);
```

For table replacements or structural splits, create the replacement table (`shipment_events_v2`) alongside the legacy table with no destructive changes to the old table.

### Phase 2: Dual-write (application deploy)

Update application write paths (inserts and updates) to populate both `carrier_ref` and `tracking_code`. Keep reads pointing at `carrier_ref` during this release so any new record still matches old expectations. Deploy and confirm zero write errors.

### Phase 3: Throttled batch backfill (background job)

Populate historical rows where `tracking_code IS NULL` in bounded primary-key chunks off the request path. Never run one unthrottled `UPDATE` across an entire large table.

```sql
UPDATE shipments
SET tracking_code = carrier_ref
WHERE id > :last_seen_id
  AND id <= :last_seen_id + 1000
  AND tracking_code IS NULL
  AND carrier_ref IS NOT NULL;
```

Backfill operating rules:
- Advance by primary key or indexed cursor in chunks of 500 to 2,000 rows depending on row width and write load.
- Pause briefly (for example 50 to 200 ms) between batches and check replica lag or lock wait queues.
- Make each batch idempotent (`AND tracking_code IS NULL`) so a stopped job resumes cleanly from `:last_seen_id`.

### Phase 4: Switch reads and validate constraints

1. Switch application reads to `tracking_code` (falling back to `coalesce(tracking_code, carrier_ref)` only while any lagging writer could still exist, or gated behind a per-tenant feature flag).
2. Keep dual-writing both columns through a full bake window. If read behavior degrades, revert the read deploy without losing writes to `carrier_ref`.
3. Once backfill completes and no nulls remain, enforce non-null without taking a long `ACCESS EXCLUSIVE` lock:

```sql
ALTER TABLE shipments
  ADD CONSTRAINT chk_shipments_tracking_code_not_null
  CHECK (tracking_code IS NOT NULL) NOT VALID;

ALTER TABLE shipments
  VALIDATE CONSTRAINT chk_shipments_tracking_code_not_null;
```

### Phase 5: Separate-deploy contract

Split removal into two deploys so no active reader or writer touches the dropped column:

1. **Contract step A (stop writing old shape):** Remove all application reads, writes, defaults, and constraints referencing `carrier_ref` (if `carrier_ref` was `NOT NULL`, drop that `NOT VALID`/`NOT NULL` constraint first so new writers omitting it succeed). Deploy and observe through a full release cycle.
2. **Contract step B (drop old shape):** Confirm zero queries or code references use `carrier_ref`, then run the drop alone:

```sql
DROP INDEX CONCURRENTLY IF EXISTS idx_shipments_carrier_ref;
ALTER TABLE shipments DROP COLUMN carrier_ref;
```

## Tested down path requirements

Every migration script needs an explicit rollback verification before merge:

- **Rehearsal sequence:** On an authorized disposable database, seed realistic rows, run `up`, verify expected schema and data, run `down`, verify old code compatibility, and run `up` again to prove idempotency.
- **Additive migrations:** Every Phase 1 `ADD COLUMN`, `ADD CONSTRAINT ... NOT VALID`, or `CREATE INDEX CONCURRENTLY` pairs with a clean `DROP` in `down`.
- **Contract drops:** Dropping a column or table cannot restore deleted values via `down`. Isolate drops in Phase 5 alone, confirm backups or archival snapshots if required, and document that recovery relies on backup restore rather than `down`.
- **Offline fallback:** If no disposable target database is available, audit `up` and `down` statically for symmetry, lock behavior, and transaction safety, and report live `down` rehearsal as unverified.

## Online index creation and lock-safe DDL

- **PostgreSQL concurrent indexes:** `CREATE INDEX CONCURRENTLY` and `DROP INDEX CONCURRENTLY` cannot execute inside a `BEGIN ... COMMIT` migration transaction. Configure the migration runner to disable transaction wrapping for those files.
- **Detect invalid index residue:** If a concurrent build fails mid-run, Postgres leaves an `INVALID` index that adds write cost without serving reads. Inspect `pg_index` before retrying:

```sql
SELECT indexrelid::regclass AS index_name
FROM pg_index
WHERE NOT indisvalid;
```

Drop any invalid index with `DROP INDEX CONCURRENTLY` and rerun the build.
- **Constraint validation without write stalls:** Adding `CHECK (...) NOT VALID` checks future writes immediately with only a brief metadata lock; `VALIDATE CONSTRAINT` scans existing rows under `SHARE UPDATE EXCLUSIVE`, letting concurrent reads and writes proceed.
- **Other engines:** On MySQL or MariaDB, specify `ALGORITHM=INPLACE, LOCK=NONE` where supported or run an online schema-change runner when modifying large tables.

## Strangler traffic splitting

Use staged routing when migrating live service endpoints or background pipelines:

| Stage | Old path | New path | Exit check before advancing |
|---|---|---|---|
| 1. Shadow read | 100% live | 0% live, async read comparison | Zero payload mismatches for read-only calls; never shadow-run non-idempotent writes |
| 2. Canary | 99% | 1% or internal test accounts | Error rate and p95 latency match or beat baseline |
| 3. Ramp | 50% | 50% | Resource usage, downstream quotas, and error budgets stay green |
| 4. Cutover | 0% | 100% | Full bake window completes with zero traffic hitting old route |
| 5. Retire | Removed | 100% | Zero logs/metrics on old path; delete route, config, and flags |

## Adapter and feature-flag templates

Keep adapters and flags temporary and attach an explicit removal condition.

### Adapter template (TypeScript)

```typescript
interface LegacyInvoiceSummary {
  invoiceNumber: number;
  totalCents: number;
  settled: boolean;
}

class LegacyInvoiceAdapter implements LegacyInvoiceApi {
  constructor(private readonly storeV2: InvoiceRepositoryV2) {}

  async fetchSummary(invoiceNumber: number): Promise<LegacyInvoiceSummary> {
    const record = await this.storeV2.getByExternalKey(String(invoiceNumber));
    return {
      invoiceNumber: Number(record.externalKey),
      totalCents: record.amountMinorUnits,
      settled: record.lifecycleState === 'settled',
    };
  }
}
```

Delete `LegacyInvoiceAdapter` as soon as the final caller switches to `InvoiceRepositoryV2`.

### Feature-flag selector template (TypeScript)

```typescript
function selectInvoiceBackend(
  tenantId: string,
  flags: FeatureFlagClient,
  legacyBackend: InvoiceBackend,
  nextBackend: InvoiceBackend,
): InvoiceBackend {
  if (flags.isEnabled('use-invoice-backend-v2', { tenantId })) {
    return nextBackend;
  }
  return legacyBackend;
}
```

Once `use-invoice-backend-v2` reaches 100% and bakes cleanly, inline `nextBackend`, remove the flag check, and delete `legacyBackend` and `LegacyInvoiceAdapter`.

## Internal same-wave migration checklist

Use this checklist for Lane 2 changes where no external compatibility guarantee applies:

- [ ] Confirm zero external clients, public packages, serialized queue messages, or rolling mixed-version workers depend on the legacy API.
- [ ] Locate all internal references: direct imports, re-exports, factory registrations, mocks, test helpers, and developer docs.
- [ ] Migrate every caller directly to the replacement contract in the same change set without creating deprecated aliases or pass-through shims.
- [ ] Update test assertions to verify the new contract and failure modes.
- [ ] Delete tests whose sole purpose was checking pre-refactor internals or legacy adapter plumbing.
- [ ] Delete the legacy symbols, helper modules, and dead config keys before merging.
- [ ] Run the repository test suite, typechecker, and linter after the final deletion.

## Red flags and common rationalizations

Watch for these red flags:
- Deprecating before a production-proven replacement exists or posting a removal date without migration docs, tooling, or owner support
- Letting advisory notices sit idle while adding features to the legacy path, or deleting code without verifying zero live usage
- Renaming/dropping an active column in place, coupling drops to read switches, skipping a tested `down` path, or running unthrottled backfills
- Keeping pass-through shims for internal-only APIs instead of migrating all callers in one wave

| Rationalization | Reality |
|---|---|
| It works, so leave it alone | Unmaintained code builds security, dependency, and onboarding debt. |
| Keep it just in case | Git keeps history; carrying unused paths costs more than rebuilding. |
| Callers will migrate on their own | Callers stall without friction removal; own migration under the Churn Rule. |
| Maintain both versions long-term | Two implementations double bug surface, test load, docs, and patches. |
| Column rename is a safe one-liner | Rolling deploys overlap old and new code; use expand/contract. |
| Add new and drop old column together | Drops need their own later deploy after zero code reads or writes the old column. |
| Write rollback only during an outage | Untested `down` scripts fail under stress; test rollback before merge. |
| Keep an internal shim for now | Shims split idioms and linger forever; migrate internal callers and delete now. |

## Verification checklists

### Deprecation completion
- [ ] Replacement is production-proven across required workflows; notice and migration guide (plus tooling if compulsory) exist
- [ ] Zero active usage verified across code and telemetry (or telemetry noted unverified); legacy code, adapters, flags, tests, configs, docs, and notices removed

### Schema migration completion
- [ ] Rollout uses expand, dual-write, throttled backfill, read switch, and separate-deploy contract, keeping schema compatibility across deploy boundaries
- [ ] Tested `down` path verified (or live rehearsal marked unverified), backfills chunked, concurrent indexes non-blocking, and destructive drops shipped alone last

### Internal same-wave migration completion
- [ ] Zero external compatibility obligations or deploy skew verified; all internal callers migrated directly with zero shims
- [ ] Tests match the new contract, pre-refactor-only tests removed, legacy internal API deleted, and repository checks pass

## Provenance

- **addyosmani/agent-skills** (`https://github.com/addyosmani/agent-skills`, `deprecation-and-migration`, commit `e997ac5b9a74`, MIT, observed `2026-11-27`): adopted code-as-liability framing, Hyrum's Law reminder, decision gate, advisory/compulsory modes with Churn Rule, strangler/adapter/flag patterns, expand/contract phases, zombie triage, and checklists. Departures: added Lane 2 same-wave migration, moved SQL/templates to `references/expand-contract.md`, and rewrote all prose and examples.
- **Lauren Tan, cursor/plugins** (`https://github.com/cursor/plugins`, `pstack/skills/principle-migrate-callers-then-delete-legacy-apis`, commit `9e278fe4d4ec`, MIT, observed `2026-11-27`): adopted same-wave internal caller migration, deleting legacy APIs without shims, and dropping pre-refactor-only tests. Departures: bounded as Lane 2 with an explicit check against deploy skew and external consumers.
- **Recheck trigger:** Review upstream commits when updating schema rules, codemod automation, or deprecation gates.
