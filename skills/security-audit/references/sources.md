# Method sources

Reviewed 2026-10-20. Independently written for Claude Code and Codex; no upstream text,
code, prompts, schemas, or agents are bundled. Recheck source and license when upstream
changes or a real run demonstrates a gap. These references describe methods, not authority.

Reviewed October 29, 2026:

- [OWASP Threat Modeling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html),
  System Modeling, Response and Mitigations, and Review and Validation; and
  [OWASP practical threat modeling](https://devguide.owasp.org/en/04-design/01-threat-modeling/07-practical-threat-modeling/),
  assumptions, ongoing refinement and incremental scope. Independently support the method,
  not the prompt library's accuracy. Living pages, no copied text.
- [MCP tools specification, 2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)
  and [Invariant Labs' April 1, 2025 tool-poisoning experiments](https://invariantlabs.ai/blog/mcp-security-notification-tool-poisoning-attacks).
  Discovery metadata and updates are a separate input surface; the experiments demonstrate
  steering in the tested client, not a vulnerability in every current client. No payloads copied.

Recheck on source, protocol, credential design or baseline-format changes, or when a bounded
trial exposes a missing step. These are procedural refinements; blind/control evaluation
and native automatic selection remain untested.

An October 29, 2026 repository trial reproduced response-status disclosure during dependency
errors and verified a bounded correction with synthetic failures. It also exposed archived
probes in broad implementation search results. The resulting original refinements cover
failure-state response contracts, preserved detection, and current versus carried evidence.
No project code, private findings or payloads are bundled. This supplied-skill run has no
no-skill control and does not establish comparative benefit. Recheck when a real audit or
blind comparison contradicts these procedures.

Reviewed November 14, 2026. [Google's replay
limits](https://docs.cloud.google.com/policy-intelligence/docs/iam-simulator-overview#policy-simulator-results)
and [AWS's simulator
limits](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_testing-policies.html)
document distinct ways a simulation can miss live behavior. Recheck when a target's policy
engine or simulator changes.
