---
name: observability-and-instrumentation
description: Add structured logging, bounded-cardinality RED/USE metrics, OpenTelemetry tracing, symptom alerts, and runbooks for production services. Not for bug isolation (diagnosing-bugs), sensor contracts (telemetry-contract), sensor anomalies (telemetry-anomalies), or cloud billing alerts (cloud-ops-audit).
license: MIT
compatibility: Works with repository source using the project's existing logging, Prometheus or OpenTelemetry metrics, and tracing packages. Installs no telemetry backends and needs no live collector credentials to instrument code; when staging or a collector is unavailable, verify schemas, labels, and redaction locally and mark live telemetry checks unrun.
---

# Observability and instrumentation

Instrument production paths alongside feature code so on-call responders can query failures directly. Read repository instructions and existing logging, metrics, and tracing modules first so new telemetry matches the stack. **Audit/review** requests inspect telemetry coverage, cardinality, redaction, and alert/runbook wiring without modifying files; **instrumentation** requests edit authorized paths only. Respect repository gates and never commit, push, deploy, or change infrastructure without explicit authorization.

## Scope and sibling boundaries

Use this skill when adding or reviewing telemetry for production services, endpoints, queues, retries, external integrations, alerts, or runbooks.

Route adjacent tasks to their owners:

- Isolate an active failure or latency regression now: `diagnosing-bugs`.
- Validate sensor channels against a unit, rate, and timestamp contract: `telemetry-contract`.
- Detect or score anomalies in valid sensor streams: `telemetry-anomalies`.
- Audit cloud spend, free-tier cliffs, or cloud account alerts: `cloud-ops-audit`.
- Review sensitive-data boundaries when masking or allowlist rules are uncertain: check whether `security-audit` is available and delegate that check (if unavailable, name `security-audit` and report that review as unrun).

## Instrumentation workflow

Load [signals, OpenTelemetry setup, and runbook templates](references/signals-and-runbooks.md) when writing code, metric schemas, alerts, or runbooks.

### 1. Define 2 to 4 on-call questions first

Before editing code, write down two to four questions an on-call engineer will ask when the feature fails or slows down. For an outbound webhook worker:

1. What share of deliveries succeed on the first attempt vs after retries?
2. When deliveries fail permanently, which error codes and target hosts fail most?
3. Did downstream response time or queue wait age shift before failures spiked?

Drop any signal that does not help answer one of these questions.

### 2. Choose the right signal

- **Structured log (`log`)**: answers **why** one specific request or job failed (`requestId`, `errorCode`). Cost grows with traffic.
- **Metric (`metric`)**: answers **that** something broke or slowed and **how often or fast** in aggregate. Cost stays fixed per label set.
- **Trace (`trace`)**: answers **where** time or errors occurred across internal stages and downstream hops for one run. Usually head-sampled with error retention.

### 3. Emit structured JSON logs with correlation and entry points

- Emit JSON objects with a stable snake_case `event` name and typed fields instead of interpolated strings.
- Use consistent levels: `error` (broken invariant or unrecovered failure needing investigation), `warn` (degraded path handled by retry or fallback), `info` (lifecycle milestone), and `debug` (diagnostic detail off in production by default).
- Create or accept a `requestId` at every system boundary, bind it to a child logger, and forward it on outbound HTTP headers and queue metadata.
- When multiple entry points write to one log sink or run the same job (such as `scheduler`, `replay_endpoint`, and `cli`), set an explicit `entryPoint` field alongside `requestId` at startup and propagate both across HTTP and queue boundaries. Use `entryPoint`, not `source`, because Elastic Common Schema (ECS) reserves `source.*` for network fields; never guess entry points later from expiring scheduler or process logs.
- Enforce a strict field allowlist so secrets, tokens, passwords, cookies, payment fields, and raw PII never reach logs or spans. Never log whole request bodies or raw header maps; hand off unclear sensitive-data cases to `security-audit` when available.

See [structured logging and runLog patterns](references/signals-and-runbooks.md#structured-logging-and-runlog-patterns).

### 4. Add bounded-cardinality RED and USE metrics

- Record **RED** on every handler and external dependency (**R**ate, **E**rrors, **D**uration) and **USE** on bounded resources such as pools and queues (**U**tilization, **S**aturation, **E**rrors).
- Use histograms and read `p50`, `p95`, and `p99` quantiles rather than averages.
- Bound every label to a small fixed set (`method`, parameterized `route`, `status_class`, `dependency`, `entry_point`). Never use `userId`, `requestId`, `email`, raw URLs, or raw error text as metric labels; put those in logs and traces.
- Use the OpenTelemetry Metrics API for vendor neutrality or extend the repo's Prometheus client; label rules apply equally to both.

See [RED and USE label-budget rules](references/signals-and-runbooks.md#red-and-use-label-budget-rules).

### 5. Trace across boundaries with OpenTelemetry

- Initialize the OpenTelemetry SDK before importing HTTP, database, or queue modules so auto-instrumentation hooks register.
- Add manual spans only around key internal stages with bounded attributes, `recordException`, error status on failures, and `span.end()` in `finally`.
- Propagate W3C trace headers (`traceparent`, `tracestate`) across HTTP calls and queue messages alongside `requestId` and `entryPoint` so traces never break across async hops.
- Sample baseline traffic head-based at a low rate and retain 100% of error or slow traces when tail sampling is available.

See [OpenTelemetry setup and manual spans](references/signals-and-runbooks.md#opentelemetry-setup-and-manual-spans).

### 6. Set symptom alerts, runbooks, and staging verification

- Alert on user-facing symptoms (`5xx` rate, `p99` latency, queue age), not isolated resource causes (CPU load, single pod restart), which belong on dashboards.
- Keep two severities only: `page` (user impact now, act immediately) and `ticket` (degradation trend, act this week). Require an SLO or baseline threshold plus duration, require a real human action (delete self-healing noise), and link a runbook.
- Add runbooks under `docs/runbooks/<alert-slug>.md` using a minimum three-line structure (what it means, first check, escalation path). Expand only when branching requires it, and update runbooks before closing incidents.
- Verify live telemetry before finishing via fault injection in staging (or a local collector harness): locate an induced failure in JSON logs by `requestId` and `entryPoint` with zero leaked secrets, confirm bounded RED/USE series and `p95`/`p99` quantiles, trace one request across service and queue boundaries, and test-fire each alert to confirm routing and runbook links. If staging or a collector is unavailable, validate schemas, allowlists, and label bounds locally and report live checks as unrun.

See [runbooks and alert hygiene](references/signals-and-runbooks.md#runbook-template-and-alert-hygiene) and [the pre-launch verification gate](references/signals-and-runbooks.md#pre-launch-telemetry-verification-gate).

## Anti-patterns to reject

- Shipping retries, queues, or external API calls with no new telemetry.
- String-interpolated logs, missing `requestId`, missing `entryPoint` on multi-entry sinks, or logged request bodies and secrets.
- Unbounded metric labels (`userId`, raw URL, error text) or mean latency without histograms.
- Paging on CPU/disk while user errors go unmonitored, or alerts without runbooks.

## Completion

Report the on-call questions answered, modified or reviewed files (none in audit mode), and verification receipts separating `PASS`, `FAIL`, `UNAVAILABLE`, and `NOT RUN` with exact commands and exit codes: local schema/lint/test runs, redaction and label-cardinality checks, `security-audit` status if sensitive-data boundaries were unclear, and live staging or collector checks (`UNAVAILABLE` or `NOT RUN` when no live target exists).

## Provenance

- Source: `addyosmani/agent-skills` (`https://github.com/addyosmani/agent-skills`), `observability-and-instrumentation`, verified commit `e997ac5b9a74`, license MIT, observed `2026-11-27`.
- Local adaptation: original prose and examples; added explicit `compatibility` fallback; mapped exclusions and handoffs to `diagnosing-bugs`, `telemetry-contract`, `telemetry-anomalies`, `cloud-ops-audit`, and `security-audit`; removed nonexistent upstream links; extracted details to `references/signals-and-runbooks.md`.
- Recheck trigger: recheck upstream `observability-and-instrumentation` past `e997ac5b9a74` on catalog syncs, OpenTelemetry or ECS `source.*` spec changes, or sibling scope changes.
