---
name: observability-and-instrumentation
description: Add structured logging, bounded-cardinality RED/USE metrics, OpenTelemetry tracing, symptom alerts, and runbooks for production services. Not for bug isolation (diagnosing-bugs), sensor contracts (telemetry-contract), sensor anomalies (telemetry-anomalies), or cloud billing alerts (cloud-ops-audit).
license: MIT
compatibility: Works with repository source using the project's existing logging, Prometheus or OpenTelemetry metrics, and tracing packages. Installs no telemetry backends and needs no live collector credentials to instrument code; when staging or a collector is unavailable, verify schemas, labels, and redaction locally and mark live telemetry checks unrun.
disable-model-invocation: true
---

# Observability and instrumentation

Read repository instructions and existing logging, metrics, and tracing modules first so new telemetry matches the stack. **Audit/review** requests inspect telemetry coverage, cardinality, redaction, and alert/runbook wiring without modifying files; **instrumentation** requests edit authorized paths only. Respect repository gates and never commit, push, deploy, or change infrastructure without explicit authorization.

## Instrumentation workflow

Load [signals, OpenTelemetry setup, and runbook templates](references/signals-and-runbooks.md) when writing code, metric schemas, alerts, or runbooks.

### 1. Define 2 to 4 on-call questions first

Before editing code, write down two to four questions an on-call engineer will ask when the feature fails or slows down. For an outbound webhook worker: first-attempt vs after-retry success share, which error codes and target hosts fail permanently, and whether response time or queue age shifted first.

Drop any signal that does not help answer one of these questions.

### 2. Choose the right signal

Use a structured `log` for **why** one request or job failed (`requestId`, `errorCode`), a `metric` for **that** and **how often or fast** in aggregate, and a `trace` for **where** time or errors occurred across hops.

### 3. Emit structured JSON logs with correlation and entry points

- Emit JSON objects with a stable snake_case `event` name and typed fields instead of interpolated strings.
- Use the [log levels](references/signals-and-runbooks.md#log-levels) consistently (`error`, `warn`, `info`, `debug`).
- Create or accept a `requestId` at every system boundary, bind it to a child logger, and forward it on outbound HTTP headers and queue metadata.
- When multiple entry points write to one log sink or run the same job (such as `scheduler`, `replay_endpoint`, and `cli`), set an explicit `entryPoint` field alongside `requestId` at startup and propagate both across HTTP and queue boundaries. Use `entryPoint`, not `source`, because Elastic Common Schema (ECS) reserves `source.*` for network fields; never guess entry points later from expiring scheduler or process logs.
- Enforce a strict field allowlist so secrets, tokens, passwords, cookies, payment fields, and raw PII never reach logs or spans. Never log whole request bodies or raw header maps; hand off unclear masking or allowlist rules to `security-audit`, or report that review as unrun when it is unavailable.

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
- Verify live telemetry before finishing via fault injection in staging (or a local collector harness), covering every item in [the pre-launch verification gate](references/signals-and-runbooks.md#pre-launch-telemetry-verification-gate). If staging or a collector is unavailable, validate schemas, allowlists, and label bounds locally and report live checks as unrun.

See [runbooks and alert hygiene](references/signals-and-runbooks.md#runbook-template-and-alert-hygiene).

## Completion

Report the on-call questions answered, modified or reviewed files (none in audit mode), and verification receipts separating `PASS`, `FAIL`, `UNAVAILABLE`, and `NOT RUN` with exact commands and exit codes: local schema/lint/test runs, redaction and label-cardinality checks, `security-audit` status if sensitive-data boundaries were unclear, and live staging or collector checks (`UNAVAILABLE` or `NOT RUN` when no live target exists).

## Provenance

- Adapted in part from `observability-and-instrumentation` in [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) (commit `e997ac5b9a74`, MIT, observed 2026-11-27).
- Local changes: added explicit `compatibility` fallback; mapped exclusions and handoffs to `diagnosing-bugs`, `telemetry-contract`, `telemetry-anomalies`, `cloud-ops-audit`, and `security-audit`; extracted details to `references/signals-and-runbooks.md`.
- Recheck trigger: recheck on OpenTelemetry or ECS `source.*` spec changes, or sibling scope changes.
