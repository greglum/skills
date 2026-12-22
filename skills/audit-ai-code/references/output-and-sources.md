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
