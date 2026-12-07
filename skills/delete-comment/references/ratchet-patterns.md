# Comment-Ban Ratchet Patterns

> **Observed:** 2026-11-21. Checked tool and rule scope: ESLint v9+ flat config
> (`context.sourceCode.getAllComments()`), Biome (no general comment-ban lint rule), Ruff rule
> groups `ERA001`, `FIX`, `RUF100`, `TD`, and `scripts/scanners.py` structured-file directives
> (`yamllint`, `checkov:`, `tfsec:`, `trivy:`, `tflint-ignore:`, `sqlfluff:`, `noqa`).
> **Recheck trigger:** Re-verify when adopting a new ESLint, Biome, or Ruff major version, or when
> `scripts/scanners.py` `DIRECTIVE_PREFIXES` changes.

A ratchet lets a repository ban new non-directive comments immediately without forcing a massive
upfront cleanup PR. Existing files keep a per-file ceiling that only moves downward until it
reaches zero.

## Choose the ratchet branch

`<runner>` is `<skill>/scripts` for temporary runs or the authorized repository-local script
directory once installed. Step 4 in `SKILL.md` covers authorization and hook owners first.

- **(a) New ratchet setup (deferred `--init`):** When no `.comment-ratchet.json` exists yet (or
  when the user explicitly requests a baseline reset) and ratchet setup is authorized, confirm the
  target `.comment-ratchet.json` path and defer running `update-ratchet --init` to Step 5 after diff
  and test checks pass so any reverts cannot invalidate the ceiling.
- **(b) Verify existing ratchet path:** When `.comment-ratchet.json` already exists, verify the
  target path first with `check` before mutating anything (`update-ratchet` without `--init`
  creates a missing file, so checking first catches a typoed `--ratchet` path):
  ```sh
  python3 -B -I <runner>/comment_audit.py check --ratchet .comment-ratchet.json
  ```
  Defer tightening `update-ratchet` and the final `check` to Step 5 so they run once after cleanup
  diffs and tests pass.

## 1. Universal multi-language ratchet (bundled script)

Once the bundled `comment_audit.py`, `audit_paths.py`, `scanners.py`, `c_like_scanners.py`, and
`structured_scanners.py` runner and `.comment-ratchet.json` are authorized and initialized per the
ratchet section in `SKILL.md`, run the check in CI or locally:

```sh
python3 -B -I scripts/comment_audit.py check --ratchet .comment-ratchet.json
```

Files omitted from `.comment-ratchet.json` have an implicit ceiling of `0`, so every newly created
code, config (YAML including `.github/workflows/*.yml`, TOML), SQL, or HCL/Terraform file is blocked
from adding non-directive comments on day one.

## 2. ESLint (JavaScript and TypeScript)

ESLint has no built-in "ban all comments" rule, so combine `eslint-comments` controls (to require
reasons or forbid unused disables) with a lightweight local plugin rule or the bundled ratchet
script.

If you want a custom ESLint flat-config plugin that bans non-directive comments on new or cleaned
files while allowing overrides for legacy files:

```js
const DIRECTIVE_RE =
  /^\s*(?:eslint(?:-disable|-enable|\s)|(?:global|exported)\s|@ts-(?:ignore|expect-error|nocheck|check)|prettier-ignore|biome-ignore|oxlint-ignore|istanbul ignore|c8 ignore|v8 ignore|webpackChunkName|vite-ignore|@__PURE__|#__PURE__)/i;

export const noCommentsPlugin = {
  rules: {
    "no-non-directive-comments": {
      meta: { type: "suggestion", schema: [] },
      create(context) {
        return {
          Program() {
            for (const comment of context.sourceCode.getAllComments()) {
              if (comment.type === "Shebang") continue;
              if (DIRECTIVE_RE.test(comment.value)) continue;
              context.report({
                loc: comment.loc,
                message: "Remove non-directive comment or extract architectural rationale to docs/adr/.",
              });
            }
          },
        };
      },
    },
  },
};
```

Pair that plugin with a file-scoped `ignores` or override list generated from `.comment-ratchet.json`,
or run `comment_audit.py check --ratchet .comment-ratchet.json` directly alongside ESLint.

## 3. Biome (JavaScript and TypeScript)

Biome does not ship a general "forbid all comments" rule (`noUnusedTemplateLiteral` and formatting
rules do not flag comments). Keep Biome for formatting and lint checks, and run
`comment_audit.py check --ratchet .comment-ratchet.json` as the comment-ratchet gate right after
`npx biome check .`.

## 4. Python (Ruff + tokenizer ratchet)

Ruff catches commented-out code (`ERA001`), TODO/FIXME tags (`TD`, `FIX`), and suppression hygiene
(`RUF100`), while `comment_audit.py` uses Python's `tokenize` module so docstrings remain valid
and `#` comments are ratcheted per file:

```toml
[tool.ruff.lint]
extend-select = ["ERA001", "FIX", "RUF100", "TD"]
```

Run both in CI:

```sh
ruff check .
python3 -B -I scripts/comment_audit.py check --ratchet .comment-ratchet.json
```

## 5. Git pre-commit hook and GitHub Actions CI

### `.githooks/pre-commit` (or `.pre-commit-config.yaml`)

```sh
#!/bin/sh
set -eu
python3 -B -I scripts/comment_audit.py check --ratchet .comment-ratchet.json
```

For `.pre-commit-config.yaml`:

```yaml
repos:
  - repo: local
    hooks:
      - id: comment-ratchet
        name: Check non-directive comment ratchet
        entry: python3 -B -I scripts/comment_audit.py check --ratchet .comment-ratchet.json
        language: system
        pass_filenames: false
```

### GitHub Actions workflow snippet

```yaml
- name: Comment ratchet check
  run: python3 -B -I scripts/comment_audit.py check --ratchet .comment-ratchet.json
```
