# Secret serialization leaks (holder and sink)

Use this procedure when reviewing code that adds credentials to models, configs, or client
objects, or adds wholesale serialization sinks (logging, tracing spans, error reports, caches,
queues, or HTTP responses).

## Two-sided failure model

Credential leaks through generated serialization typically require two independently innocent
changes, often authored months apart:

1. **Holder:** a secret or token is stored as a field on a type with auto-generated
   representation or serialization (`__repr__`, `__str__`, `asdict`, `model_dump`, `toJSON`,
   or enumerable object property walks such as `JSON.stringify` or `util.inspect`).
2. **Sink:** upstream logging, OpenTelemetry/tracing spans, error context, cache keys, or
   response serializers stringify whole objects or dump all keyword arguments (`str(obj)`,
   `logger.info("%s", cfg)`, `span.set_data(k, v)`, `JSON.stringify(args)`).

Always search the full repository for the opposite side. A new holder in a diff is high-risk if
an existing sink anywhere in the tree can serialize it, and a new wholesale sink is high-risk
if existing holders store credentials.

## Identifying credential holders

Treat fields as credential-bearing when their name (`secret`, `token`, `password`, `passwd`,
`api_key`, `private_key`, `signing_key`, `client_secret`, `bearer`, `credential`,
`authorization`, `cookie`, `session_key`, `dsn`, `connection_string`, `webhook_secret`, `hmac`,
`refresh_token`), wrapper type (`SecretStr`, `SecretBytes`, `Redacted`), or assignment source
(env var, secrets manager, credential constructor argument) carries secret data.

## Generated paths versus raw attribute access

Verify every generated path the language/framework exposes, and check separately for raw
attribute sinks:

| Mechanism | Paths blocked | Still exposed |
| --- | --- | --- |
| `dataclasses.field(repr=False)`, `attrs.field(repr=False)` | `__repr__`, `__str__` | `asdict`, `astuple`, `vars`/`__dict__`, `pickle` |
| Pydantic `Field(repr=False)` | `__repr__`, `__str__` | `model_dump`, `model_dump_json`, response serialization, raw access |
| Pydantic `Field(exclude=True)` | `model_dump`, `model_dump_json` | `__repr__`, `__str__`, raw access |
| Pydantic `Field(repr=False, exclude=True)` | Generated repr and model dumps | Raw attribute access (`vars`, `__dict__`, `pickle`) |
| JavaScript `#private` field | Generated `JSON.stringify`, `util.inspect`, spread | Class-internal reads |
| `Object.defineProperty(..., { enumerable: false })` | Enumerable walks (`JSON.stringify`, spread) | Explicit property reads, `Object.getOwnPropertyNames` |
| Redacting wrapper (`SecretStr`, custom `Redacted`) | Generated string/dict serialization | `pickle` and recursive `__dict__` / `default=vars` dumps |
| Underscore prefix, TS `private`, `__slots__`, type hints | None | All generated and raw paths |

## Investigation and fix bar

- Inspect the full class hierarchy, decorators, and model config for each credential field.
- Trace callers passing instances through decorators, `**kwargs`, middleware, background jobs,
  and telemetry wrappers.
- Search the repository for both generated-path callers and raw attribute sinks (`vars(`,
  `__dict__`, `pickle.dumps(`, `default=vars`).
- **Fixes:** block every generated path (or store lazily / inside a closure instead of an object
  field) on holders; allowlist scalar keys, redact by credential pattern, or log
  `type(value).__name__` on sinks; serialize through the sink's actual serializer in a
  regression test and assert the credential value is absent.
- Exclude placeholder literals in test fixtures unless tests pass real credentials or test the
  production sink itself.

## Provenance

Adapted from [`getsentry/skills` `secret-serialization`](https://github.com/getsentry/skills/blob/a582c51ee29d0f35e6ac321340796f77d43da733/skills/secret-serialization/SKILL.md),
Apache-2.0, pinned commit `a582c51ee29d0f35e6ac321340796f77d43da733` (2026-11-14, observed
November 25, 2026). Original synthesis only; no upstream text copied.
