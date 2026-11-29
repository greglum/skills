# Idempotency and Interface Contract Patterns

Reference patterns for implementing mutating endpoint idempotency, pagination, partial updates, and typed cross-boundary interfaces.

## 1. Idempotency keys for mutating endpoints

Accepting an `Idempotency-Key` header creates a contract promising that network retries will not duplicate side effects. Honouring that contract requires atomic state transitions, payload verification, and failure recovery.

### Deriving intent-based keys

An idempotency key must stay identical across every retry of one logical operation and differ across separate operations:

```typescript
// Bad: changes on every retry or collapses distinct operations
const badRetryKey = crypto.randomUUID();
const badTimestampKey = `${merchantId}:${Date.now()}`;
const badCoarseKey = `${merchantId}:${amountCents}`;

// Good: generated once by the caller per user action, or derived from immutable domain ID
const clientKey = req.headers['idempotency-key'];
const eventKey = `payout:v1:${invoiceId}`;
```

Scope keys on the server by caller identity and operation (`${tenantId}:${method}:${route}:${key}`) so two tenants using the same key string never collide or leak responses.

### Atomic claim replacing TOCTOU check-then-act

Checking for a key before inserting creates a time-of-check to time-of-use race under concurrent retries. Let a database unique constraint arbitrate who runs the side effect:

```typescript
// Bad: concurrent requests both pass exists() and trigger double side effects
if (!(await repo.findKey(scope, key))) {
  const result = await gateway.transfer(payload);
  await repo.saveKey(scope, key, result);
}

// Good: atomic unique constraint claim before calling the external side effect
const requestHash = sha256Canonical({ method: req.method, path: req.path, body: req.body });

const claimed = await db.query(
  `INSERT INTO idempotency_records (scope, key, request_hash, state, created_at)
   VALUES ($1, $2, $3, 'IN_PROGRESS', NOW())
   ON CONFLICT (scope, key) DO NOTHING
   RETURNING id`,
  [scope, key, requestHash]
);

if (claimed.rowCount === 0) {
  return handleExistingRecord(scope, key, requestHash);
}
```

Any backing store that cannot enforce uniqueness atomically in one operation (such as an unguarded cache read-then-write) cannot protect mutating endpoints.

### Payload hash guard (422 IDEMPOTENCY_KEY_REUSED)

If an existing record has a different `request_hash`, the client reused an old key with altered arguments. Fail loudly instead of replaying a mismatched response:

```typescript
if (existing.requestHash !== requestHash) {
  return res.status(422).json({
    error: {
      code: 'IDEMPOTENCY_KEY_REUSED',
      message: 'Idempotency key was already used with a different request payload',
    },
  });
}
```

### In-flight duplicate handling

When a duplicate arrives while `state === 'IN_PROGRESS'`, return one deliberate response rather than letting the second call race:

| Strategy | Response | When to use |
|---|---|---|
| Reject immediately | `409 Conflict` (`IDEMPOTENCY_IN_PROGRESS`, optional `Retry-After`) | Simplest and safest default when callers use backoff retries |
| Bounded wait | Poll or subscribe up to a short cap (e.g., 2s); return `409` or `202` on timeout | Caller needs a synchronous result for fast operations |
| Pending handle | `202 Accepted` + `Location: /api/payouts/status/:id` | Long-running asynchronous workflows |

Never expire an `IN_PROGRESS` lock just to let a second attempt execute while the first attempt may still be running downstream.

### Three call outcomes: success, failure, and unknown

External mutations have three outcomes, not two:

1. **Success**: Downstream confirms completion. Store the HTTP status and serialized body in the idempotency record (`state = 'SUCCEEDED'`) and return it on replays.
2. **Failure**: Downstream returns a deterministic pre-effect rejection (for example, invalid destination account or insufficient balance). Persist `state = 'FAILED_TERMINAL'` with the safe error payload so retries match deterministically, or document that terminal rejections require a new key only if fixed.
3. **Unknown**: Network timeout, `502`/`504`, or process crash after calling out leaves side-effect state uncertain.

Record intent and a downstream correlation ID *before* calling the provider. When an outcome is `unknown`, transition to `state = 'UNKNOWN_RECONCILE'` (do not delete the key or unlock retries). Resolve `UNKNOWN_RECONCILE` by querying the provider using the stored correlation ID before deciding whether to mark `SUCCEEDED` or `FAILED_TERMINAL`:

```typescript
const correlationId = `corr_${claimedId}`;
await repo.attachCorrelation(scope, key, correlationId);

try {
  const transfer = await gateway.transfer({ ...input, clientReference: correlationId });
  const response = { status: 201, body: transfer };
  await repo.markSucceeded(scope, key, response);
  return res.status(201).json(transfer);
} catch (err) {
  if (isDeterministicPreEffectRejection(err)) {
    const errResponse = { status: 422, body: toAPIError(err) };
    await repo.markTerminalFailure(scope, key, errResponse);
    return res.status(422).json(errResponse.body);
  }
  await repo.markUnknown(scope, key);
  return res.status(503).json({
    error: {
      code: 'TRANSFER_OUTCOME_UNKNOWN',
      message: 'Transfer status pending reconciliation; retry with the same key or query status',
    },
  });
}
```

### Sizing TTL retention

Set idempotency retention longer than the longest path capable of redelivering the same intent:

```text
required_ttl >= max(client_retry_window, queue_plus_dlq_replay_age, webhook_retry_window, dispute_window)
```

| Delivery path | Typical replay age | Risk if TTL is only 24 hours |
|---|---|---|
| Mobile client offline queue | 1 to 3 days | Reconnected client triggers duplicate charge |
| Dead-letter queue (DLQ) manual replay | 7 to 14 days | Operator replay creates duplicate transfers |
| Payment or settlement dispute check | 30 to 90 days | Cannot correlate or defend duplicate claims |

If table size is a concern, compact large cached bodies after the fast-retry window while keeping `(scope, key, request_hash, state, resource_id)` for the full retention horizon.

## 2. REST pagination, filtering, and PATCH contracts

### Cursor vs page pagination

Use cursor (keyset) pagination for mutable collections so concurrent inserts do not skip or duplicate rows, and always sort with a deterministic unique tie-breaker such as `(createdAt DESC, id DESC)`:

```typescript
// Request: GET /api/payouts?limit=25&cursor=eyJjcmVhdGVkQXQiOiIyMDI2...&status=SETTLED
interface CursorPage<T> {
  data: T[];
  pageInfo: {
    nextCursor: string | null;
    hasMore: boolean;
    limit: number;
  };
}

// Bounded page-based alternative for static or low-churn admin reports
interface OffsetPage<T> {
  data: T[];
  pagination: {
    page: number;
    pageSize: number;
    totalItems: number;
    totalPages: number;
  };
}
```

Clamp `limit` and `pageSize` on the server (for example, default `25`, maximum `100`) and validate filter/sort query parameters against an explicit field allowlist using `camelCase` names and ISO-8601 UTC timestamps (`?status=SETTLED&createdAfter=2026-01-01T00:00:00Z`).

### Partial updates (PATCH) and optimistic concurrency

Design `PATCH` DTOs so omitted fields remain unchanged, explicit `null` clears optional nullable fields, and concurrent edits detect stale versions via `If-Match` / ETag or a `version` field (`409 Conflict` or `412 Precondition Failed`):

```typescript
interface UpdatePayoutInput {
  label?: string;
  memo?: string | null;
  expectedVersion?: number;
}
```

## 3. Typed interface patterns across boundaries

### Discriminated unions for lifecycle states

```typescript
type PayoutState =
  | { status: 'PENDING'; queuedAt: string }
  | { status: 'SETTLED'; settledAt: string; settlementRef: string }
  | { status: 'FAILED'; failedAt: string; reasonCode: string }
  | { status: 'CANCELLED'; cancelledAt: string; cancelledBy: UserId };
```

### Input and output type separation

Keep caller inputs free of server-owned fields (`id`, `createdAt`, `updatedAt`, `state`):

```typescript
interface CreatePayoutInput {
  merchantId: MerchantId;
  amountCents: number;
  currency: 'USD' | 'EUR';
  memo?: string;
}

interface Payout {
  id: PayoutId;
  merchantId: MerchantId;
  amountCents: number;
  currency: 'USD' | 'EUR';
  memo: string | null;
  state: PayoutState;
  version: number;
  createdAt: string;
  updatedAt: string;
}
```

### Branded IDs

```typescript
type Brand<K, T extends string> = K & { readonly __brand: T };
type PayoutId = Brand<string, 'PayoutId'>;
type MerchantId = Brand<string, 'MerchantId'>;
type UserId = Brand<string, 'UserId'>;

function parsePayoutId(raw: string): PayoutId {
  if (!/^po_[a-zA-Z0-9]{12,}$/.test(raw)) {
    throw new BoundaryValidationError('INVALID_PAYOUT_ID', 'Malformed payout identifier');
  }
  return raw as PayoutId;
}
```

### Non-REST surface parity

- **GraphQL**: Return typed payload unions (`CreatePayoutSuccess | ValidationError | ConflictError`) instead of nullable fields with vague top-level errors; use Relay-style `edges` and `pageInfo` cursors for collections.
- **RPC / Protobuf**: Never reuse or renumber field tags; add new fields as `optional`, map failures to canonical RPC status codes, and carry idempotency keys in request metadata or message fields.
- **CLI / SDK**: Keep exit codes stable (`0` success, `1` unexpected failure, `2` invalid invocation/arguments), support a stable `--json` output envelope for machine callers, and emit structured `APIError`-like errors to stderr.

## 4. Common rationalizations and red flags

| Excuse | Reality |
|---|---|
| "Schema later after it works" | The contract is the design spec; coding first leaks DB shape and breaks callers. |
| "List is small, skip pagination" | Unbounded lists break memory and timeouts as data grows. Paginate from day one. |
| "PUT is simpler than PATCH" | `PUT` risks lost updates by forcing full resends; `PATCH` isolates changes. |
| "Version later when needed" | Unplanned breaking changes break callers now. Keep one version via additive changes. |
| "Nobody uses undocumented quirks" | Hyrum's Law turns every observable quirk into a dependency. |
| "Internal APIs skip contracts" | Internal callers are still consumers; contracts stop coupling and speed parallel work. |
| "Queue gives exactly-once delivery" | Broker acks and side effects rarely share one transaction. Design for at-least-once. |
| "Duplicates are rare" | Retries spike together during outages, causing correlated double-charges. |

Watch for these red flags in reviews:
- Endpoints returning different shapes per branch or inconsistent error envelopes.
- Internal validation repeated across helpers, or unvalidated third-party API responses.
- Action verbs in REST paths (`/api/createPayout`), unpaginated lists, or breaking field edits.
- Idempotency check-then-insert (`SELECT` then `INSERT`), per-attempt UUID/timestamp keys, silent replay on payload mismatch, or TTL shorter than DLQ/dispute windows.

## 5. Verification checklist and provenance

- [ ] Input/output schemas and types are defined contract-first and committed with code.
- [ ] All errors use one `APIError` shape and consistent status mapping.
- [ ] Validation happens strictly at trust boundaries (including third-party responses).
- [ ] List endpoints enforce pagination, deterministic sort order, and bounded limits.
- [ ] Changes stay additive under the One-Version Rule.
- [ ] Naming, unions, input/output split, and branded IDs are consistent.
- [ ] Mutating endpoints enforce atomic idempotency (intent key, payload guard, explicit in-flight policy, 3-outcome tracking, full-chain TTL) or document non-retryability.
- [ ] Available linters, typecheckers, or tests pass; report unrun checks explicitly.

Provenance: adapted from `addyosmani/agent-skills` (`https://github.com/addyosmani/agent-skills`, `api-and-interface-design`, commit `e997ac5b9a74`, MIT, observed `2026-11-27`) with original prose, user-suggested explicit `architect-modules` handoff, and non-HTTP parity. Recheck when upstream updates or sibling boundaries shift.
