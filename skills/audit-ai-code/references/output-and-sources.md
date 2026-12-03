# Output Format and Source Note

## Output template

```markdown
## LLM tendency pass: <target> (<N> files, mode: report|fix)
**Scope:** <files read> | **Gates:** <command -> exit code (passed|failed|unavailable|not run), or none in report mode>

### [T<n>] <tendency> at <file:line>
- **Evidence:** <verified fact satisfying Confirmed when and surviving Not this>
- **Fix:** <smallest correction, or handoff target> | **Applied:** yes | no | reverted
- **Acceptance preserved:** <behavior that stays intact>
- **Verification:** <command (exit code) -> passed | failed | unavailable | required, not run: reason>

### Summary
<per-tendency counts, or "no tendency confirmed">; unresolved: <count or none>; coverage limits: <unverified callers, files, or gates, or none>
```

Omit tendencies with no confirmed findings. A clean result on a small diff is normal.

## Source note

T2 serialization checks draw on [`getsentry/skills` `secret-serialization`](https://github.com/getsentry/skills/blob/a582c51ee29d0f35e6ac321340796f77d43da733/skills/secret-serialization/SKILL.md) (Apache-2.0, 2026-11-14). T2 reinvented UI behavior checks draw on [`vercel-labs/ui` `ui-sdk`](https://github.com/vercel-labs/ui/tree/e60608700278/packages/core/skills/ui-sdk) (Apache-2.0, 2026-12-02) and [`shadcn-ui/ui` `shadcn`](https://github.com/shadcn-ui/ui/tree/4233ed1caded/skills/shadcn) (MIT, 2026-12-02). T4 stubbed-success checks, T5 matcher/value-object rules, and the `--fix` simplicity floor draw on [`guard-skills` `clean-code-guard`](https://github.com/amElnagdy/guard-skills/blob/95a54f2e366aafa0c2fd5fb7ee7e9c18e6779bee/skills/clean-code-guard/SKILL.md) and [`test-guard`](https://github.com/amElnagdy/guard-skills/blob/95a54f2e366aafa0c2fd5fb7ee7e9c18e6779bee/skills/test-guard/SKILL.md) (MIT, 2026-11-24). Observed December 2, 2026; original wording only. Recheck when cited repositories release breaking updates or local audit patterns change.
