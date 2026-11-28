# Signals, OpenTelemetry Setup, and Runbooks

Conventions verified `2026-11-28` against `@opentelemetry/api`, `@opentelemetry/sdk-node`, `prom-client`, and Elastic Common Schema (`source.*` network reservation). Recheck on major OpenTelemetry SDK upgrades or log schema changes.

## Structured logging and runLog patterns

Emit JSON objects with a stable snake_case `event` name and typed allowlisted fields:

```typescript
// Avoid: unqueryable prose or raw tenant PII
logger.info(`Webhook ${deliveryId} failed for ${tenantEmail}: ${err.message}`);

// Prefer: stable event key and allowlisted structured fields
logger.warn(
  { event: 'webhook_delivery_failed', deliveryId, targetHost: url.hostname, statusCode: res.status, attempt, errorCode: err.code },
  'webhook delivery attempt failed',
);
```

### Log levels

| Level | Meaning | On-call action |
|---|---|---|
| `error` | Broken invariant or exhausted retries | Investigate now |
| `warn` | Degraded step handled by retry or fallback | Watch rate trend |
| `info` | Key milestone (job finished, replay queued) | None |
| `debug` | Diagnostic detail (off in production) | Enable briefly when isolating |

### Correlation and entryPoint propagation (`runLog`)

When a scheduler, replay API, and CLI trigger the same worker or log sink, stamp both `requestId` and `entryPoint` at startup. Use `entryPoint` instead of `source` because ECS reserves `source.*` for network fields. Forward both across HTTP headers and queue payloads so workers never guess how a run began.

```typescript
import crypto from 'node:crypto';
import type { NextFunction, Request, Response } from 'express';

export type EntryPoint = 'scheduler' | 'replay_endpoint' | 'cli';

export const runLog = (entryPoint: EntryPoint, requestId: string) =>
  baseLogger.child({ entryPoint, requestId });

export const replayLogMiddleware = (req: Request, res: Response, next: NextFunction) => {
  const incoming = req.header('x-request-id');
  const valid = incoming && /^[A-Za-z0-9._-]{1,128}$/.test(incoming);
  const requestId = valid ? incoming : crypto.randomUUID();
  const entryPoint: EntryPoint = 'replay_endpoint';
  req.requestId = requestId;
  req.entryPoint = entryPoint;
  req.log = runLog(entryPoint, requestId);
  res.setHeader('x-request-id', requestId);
  res.setHeader('x-entry-point', entryPoint);
  next();
};

const schedulerLog = runLog('scheduler', crypto.randomUUID());
const cliLog = runLog('cli', process.env.CLI_REQUEST_ID || crypto.randomUUID());
```

Forward both fields on queue messages (and read `job.meta` in workers with `runLog(job.meta.entryPoint, job.meta.requestId)`):

```typescript
await queue.publish('webhook.dispatch', {
  deliveryId,
  meta: { requestId: req.requestId, entryPoint: req.entryPoint, traceCarrier },
});
```

### Allowlist redaction

Pick allowlisted keys explicitly rather than trying to blacklist secrets from full payloads:

- Allow: `event`, `requestId`, `entryPoint`, `deliveryId`, `attempt`, `statusCode`, `durationMs`, `errorCode`, `targetHost`.
- Block: `authorization`, `cookie`, `set-cookie`, `x-api-key`, tokens, signing secrets, passwords, `req.body`, raw query strings, emails, and full addresses.
- Hand off uncertain sensitive-data handling or masking rules to `security-audit` when available.

## RED and USE label-budget rules

| Pattern | Signals | Applies to |
|---|---|---|
| **RED** | Rate, Errors, Duration (histogram) | Endpoints, webhooks, external API clients |
| **USE** | Utilization, Saturation (depth/wait), Errors | Worker pools, DB pools, bounded queues |

Use OpenTelemetry Metrics for vendor neutrality or extend the repo's Prometheus client; label rules are identical:

```typescript
import { metrics } from '@opentelemetry/api';

const meter = metrics.getMeter('webhook-worker');
export const deliveryDurationMs = meter.createHistogram('webhook.delivery.duration', {
  description: 'Outbound webhook duration in ms',
  unit: 'ms',
});
deliveryDurationMs.record(elapsedMs, {
  method: 'POST',
  status_class: `${Math.floor(statusCode / 100)}xx`,
  entry_point: entryPoint,
});
```

```typescript
import { Histogram } from 'prom-client';

export const httpDuration = new Histogram({
  name: 'http_request_duration_seconds',
  help: 'HTTP handler duration seconds',
  labelNames: ['method', 'route', 'status_class'],
  buckets: [0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5],
});
```

### Label-budget rules

- Budget active series: `metrics_count * product(distinct values per label)`. Keep each metric bounded (target under 1,000 active series per service).
- Allowed labels: small enums and route templates (`method`, `route="/v1/webhooks/:id"`, `status_class="5xx"`, `dependency="carrier_api"`, `entry_point`).
- Banned labels: `userId`, unbounded `tenantId`, `requestId`, `deliveryId`, `email`, raw URLs, and error strings.
- Read `p50`, `p95`, and `p99` quantiles from histograms; never alert on mean latency.

## OpenTelemetry setup and manual spans

Start the SDK before importing HTTP, DB, or queue modules so auto-instrumentation patches libraries at load time:

```typescript
import { NodeSDK } from '@opentelemetry/sdk-node';
import { getNodeAutoInstrumentations } from '@opentelemetry/auto-instrumentations-node';

new NodeSDK({
  serviceName: 'webhook-worker',
  instrumentations: [getNodeAutoInstrumentations()],
}).start();
```

Wrap key internal steps in manual spans and propagate W3C context across queue boundaries:

```typescript
import { SpanStatusCode, context, propagation, trace } from '@opentelemetry/api';

const tracer = trace.getTracer('webhook-worker');

export async function signAndSendWebhook(deliveryId: string, entryPoint: string) {
  return tracer.startActiveSpan('webhook.sign_and_send', async (span) => {
    span.setAttribute('app.entry_point', entryPoint);
    try {
      const res = await deliverPayload(deliveryId);
      span.setAttribute('http.status_class', `${Math.floor(res.status / 100)}xx`);
      return res;
    } catch (err) {
      span.recordException(err as Error);
      span.setStatus({ code: SpanStatusCode.ERROR });
      throw err;
    } finally {
      span.end();
    }
  });
}

const traceCarrier: Record<string, string> = {};
propagation.inject(context.active(), traceCarrier);
const parentCtx = propagation.extract(context.active(), job.meta.traceCarrier);
await context.with(parentCtx, () => processWebhookJob(job));
```

Keep head-based baseline sampling low (for example 1% to 5%) and use collector tail sampling to retain 100% of error and slow traces.

## Runbook template and alert hygiene

| Page on symptoms | Keep on dashboards only |
|---|---|
| Outbound webhook 5xx rate > 2% for 5 min | Single worker CPU > 85% |
| Endpoint `p99` latency > 1.5s for 5 min | Pod restarted and recovered |
| Oldest queued webhook age > 10 min | Disk usage at 70% |

- **Two severities only:** `page` (user impact now) and `ticket` (degradation to handle this week).
- **Actionable and SLO-backed:** anchor thresholds and `for` windows to SLOs or baselines; delete alerts people ignore or close without action.
- **Runbook link required:** every alert must link to `docs/runbooks/<alert-slug>.md`.

Minimum viable 3-line runbook (`docs/runbooks/webhook-delivery-errors.md`):

```markdown
# Runbook: Webhook Delivery Error Spike
**Means:** Target webhook endpoints are failing or worker outbound DNS/TLS is degraded.
**First check:** Query logs for `event:"webhook_delivery_failed"` grouped by `statusCode` and `targetHost` over 15m.
**Escalate to:** `#platform-oncall` or the integrations secondary rotation if errors span multiple target hosts.
```

Expand beyond three lines only when branching needs concrete checks (aim for at most five steps) and update the runbook before closing any incident that used it.

## Pre-launch telemetry verification gate

1. **Questions mapped:** 2 to 4 on-call questions exist and every emitted signal answers one.
2. **Staging log check:** Inject a fault, find it by `requestId` and `entryPoint`, and confirm valid JSON with zero `[object Object]` strings and zero secrets/PII.
3. **Metric check:** Send traffic and verify bounded RED/USE labels and `p50`/`p95`/`p99` histogram output.
4. **Trace continuity:** Follow one request across HTTP and queue hops with unbroken parent-child spans.
5. **Alert dry-run:** Temporarily lower thresholds in staging to confirm alert routing and runbook links, then restore production thresholds.
6. **Unrun fallback:** If staging or a collector is unavailable, test log schemas, allowlists, label bounds, and context injection locally and report live checks as unrun.
