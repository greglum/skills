# Security coverage lanes

Select lanes from the actual system map. For each applicable lane, record the invariant,
source and observation, method, disposition, and untested states. Follow requests through
all relevant layers; a browser restriction such as CORS is not server authorization.

| Lane | Trace and challenge |
|---|---|
| Identity and isolation | Session/token creation, validation, expiry, revocation, object ownership on every read/write (sibling exports, audit-history reads and delegated grants included), exclusion predicates on nullable columns (`IS DISTINCT FROM 'x'` admits `NULL` rows), not-found answers given before the ownership check, administrator scope, cross-tenant IDs, cache keys and response leakage |
| Inputs and outputs | Parser limits and content types, injection sources and sinks, loopback/origin pinning and protocol-relative (`//host`) rejection, private localhost UI servers (strict `Host: 127.0.0.1:<port>` verification against DNS rebinding, `Sec-Fetch-Site: same-origin` plus a custom header on state-changing routes, and one-time launch tickets exchanged for `HttpOnly; SameSite=Strict` cookies rather than reusable secrets on CLI arguments visible in process listings), path/URL allowlists (a name allowlist admitting `.` or `..` can resolve to the root), redirects and SSRF, output encoding, streaming download checksum/size caps and zip-header bounds, file upload/extraction bounds, descriptor-pinned `O_NOFOLLOW`/TOCTOU checks, Unicode/canonical forms |
| State and concurrency | Atomic quotas and reservations, fresh state re-read before enforcement, replay, idempotency, double-spend, expiration races, superseded-stream pruning and epoch fencing, partial writes, cleanup, retry and rollback behavior |
| Browser and public delivery | Script and markup sinks, CSP and headers on each serving path, external links, cache-sensitive responses, source maps and embedded secrets, privacy promises versus shipped assets |
| APIs and availability | Server-enforced authorization and limits, bypass origins, request/body/token caps, timeouts, concurrency and backpressure, amplification, per-project worst-case cost and kill-switch behavior; cross-cloud cost-bound parity (hard spend or overage caps versus laggy billing alerts before migrating or enabling billing) |
| Infrastructure and data | IAM/OIDC conditions and resource scope, public storage/network paths, encryption, key/secret lifecycle, log redaction and retention (redact secrets after bounding input length against ReDoS and before truncating display text so credentials are never split in half; treat regex redaction as a floor and bind human review of unredacted media/exports to a content hash), [secret serialization](secret-serialization.md) (holder + wholesale-sink leaks), backups and recovery, source configuration versus observed deployment; live account-wide or regional privilege grants shared across sibling projects (for example regional email production access, shared trust policies, or quotas) that lift documented sandbox limits; fail-open defaults when required environment variables, secrets, or config keys are absent (challenge each candidate independently so safe fallbacks are not reported as defects) |
| CI and supply chain | [CI workflow exploitation](ci-workflows.md) (untrusted fork PRs, `pull_request_target`, `run:` and code-evaluating `with:` expression injection (for example `actions/github-script`'s `script:`), config poisoning), workflow permissions, action/dependency pins and advisories, install hooks, artifact provenance/digests, release branch binding, deploy target checks, public package exposure; agentic CI workflows where untrusted PR titles, bodies, diffs, issue text, or review comments reach an AI coding agent with repository write permissions or secrets |
| AI and external tools | Prompt and model-output trust boundaries, tool allowlists and argument validation, provider inputs, data egress, generated code execution, token/call budgets, credentials and model authority; discovery metadata and definition updates, including steering other tools; caller identity through handler to downstream principal and effective resource/operation grants; shared credentials and which runtimes can obtain them; review what committed `.mcp.json`, Antigravity `.agents/hooks.json` and `.agents/mcp_config.json`, harness settings and `.claude/agents/**/*.md` subagent files launch or approve: unpinned package runners (`npx`, `uvx`, `dlx`, `pipx`), inline shell launchers, non-local plain `http://` servers, literal credentials in `env` or `headers` instead of `${VAR}`, and auto-approve or bypass settings (`autoApprove`, `alwaysAllow`, `enableAllProjectMcpServers`, `bypassPermissions`), judged against the harness version (Claude Code ignores `permissions.defaultMode: "bypassPermissions"` in project or local settings since v2.1.257, and ignores a project's `enableAllProjectMcpServers` in untrusted folders; this does not protect `claude -p` or SDK runs, which in a never-trusted folder connect `.mcp.json` servers without asking (SDK: only when `settingSources` includes project settings) and use settings-file hooks, `env`, `apiKeyHelper`, and project skill hooks and `allowed-tools`); in each subagent file, read `permissionMode` (since v2.1.267 Claude Code ignores a subagent's `bypassPermissions` when the main conversation is in `default` or `dontAsk`; a main conversation already in `bypassPermissions` passes that mode down), inline `mcpServers` (folder-trust gated since v2.1.238) and `hooks` (both require trust of the folder that holds the agent file), and the body instructions, which become the subagent's system prompt |

Intake check for indirect rule-file injection and skill supply chains: list every instruction or
rule file the agent loads automatically, imports, or that a build writes (AGENTS.md, CLAUDE.md,
GEMINI.md, rule and skill files, and `.claude/agents/**/*.md`), and who can change each. Look for hidden Unicode (tag,
zero-width and bidirectional characters) and Markdown or HTML comment directives that a reader
cannot see but an agent follows. For each skill, trace its arguments and frontmatter to first-party
execution (shell, interpreter, installer) and to sinks that print credentials to stdout or logs.
Untrusted text that reaches either one is a finding; a hidden-character count alone is a lead.

For scanners, record version, configuration, rules, paths, advisory observation date, and
result or failure. Use tools already owned by the project when suitable. Scanner download,
configuration changes, and uploading source are separate choices subject to task authority.
Avoid treating missing optional tools as a reason to skip source analysis.

A coverage row can be PASS only for an assertion the method can establish. For example,
source review can establish that a handler checks a bearer token; it cannot establish that
all deployed routes reach that handler. Keep that deployment claim in its own row. Distinguish
enforced invariants (code that blocks, rejects, or raises) from monitoring-only controls
(logging, alerting, or metrics), and never count monitoring as enforcement.

Verify live account-wide and regional grants against repository docs rather than trusting
source comments alone: an approval granted to a sibling project in the same cloud account
and region can silently lift a documented sandbox guardrail on an idle public endpoint.

When reviewing a policy change backed by a simulator, tie the result to the tested
policy revision, principals, actions, resources and context. Record replay errors,
indeterminate outcomes and cases the tool could not cover, including access absent from
historical logs. An empty diff or zero revocations supports only the cases that were
successfully evaluated. Check critical uncovered cases with targeted policy tests and
report live enforcement separately.

For tool integrations, distinguish advertised read-only behavior from enforced backend
authority. Map credential references without reading secret values. A shared identity
increases the possible blast radius but does not alone prove an exploitable path. Check
which attacker capability can reach broader authority and which independent control stops it.

## Response contracts under failure

When an endpoint promises response privacy or fail-closed behavior, compare the relevant
identity and input states during dependency errors, timeouts and exhausted resources as
well as normal operation. Check status, body and headers; keep timing and failures outside
the handler's control explicit. Use synthetic failures in the closest existing harness.

When a fix normalizes error responses, preserve the intended detection path. Verify the
emitted event and configured metric/alarm separately from actual delivered notification.
A uniform success response must not turn an outage into an unobserved failure.

For deletion, revocation and other completion promises, trace an empty lookup through the
response. An eventually consistent index can miss valid state. Identify the authoritative
read, conditional mutation or durable reconciliation that completes the operation. Bounded
retries alone do not resolve a final miss. Preserve response privacy while stating what the
caller can rely on; check compatibility, availability and cost before choosing a remedy.
