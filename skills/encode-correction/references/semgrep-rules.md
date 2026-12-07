# Semgrep forbidden-pattern rules

Use only when the repository already runs Semgrep as a required gate. Do not add Semgrep as
a second lint framework when ESLint, Ruff, or another owner already enforces the same check.

## Author a rule

Define a custom rule with a stable `id`, `languages`, and a `message` that names the forbidden
API or import and the supported replacement so an agent can repair the call site.

```yaml
rules:
  - id: no-legacy-http-client
    languages: [typescript, javascript]
    message: >-
      Use `fetchWithRetry` from `@/lib/http` instead of `axios` for outbound HTTP.
    pattern-either:
      - pattern: import $X from "axios"
      - pattern: import { ... } from "axios"
      - pattern: import * as $X from "axios"
      - pattern: require("axios")
    severity: ERROR
```

Pair forbidden-import or forbidden-API patterns with `pattern-not` or `metavariable-regex`
only when the repository already uses those Semgrep features elsewhere.

## Prove with rule tests

Add a sibling test file. Mark violating lines with a `ruleid: <id>` comment and allowed lines
with `ok: <id>`, using the test file's comment syntax.

```typescript
// ruleid: no-legacy-http-client
import axios from "axios";

// ok: no-legacy-http-client
import { fetchWithRetry } from "@/lib/http";
```

Run:

```bash
semgrep --test --config path/to/rules.yaml path/to/rules.test.ts
```

Expect exit code 0 when positives and negatives match the rule.

## Wire CI

In repositories that already invoke Semgrep, confirm CI runs both:

1. The rule scan on the scoped tree (same config as local required gates).
2. `semgrep --test` against the rule test file whenever rules change.
