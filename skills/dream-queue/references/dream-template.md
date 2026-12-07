# Dream Queue Template

Use this structure when writing `.dreams/<night_date>.md` (with `night_date` in the filename and `next_day_date` in the priorities heading). Keep the file under two screens. Use absolute dates (`YYYY-MM-DD`), never "tomorrow" or "yesterday".

Keep metadata header keys (`Written:`, `Mode:`, `Repo:`, `Branch:`, `HEAD:`, `Upstream:`, `Fingerprint:`) in English even when translating section headings into the user's language.

```markdown
# Dream Queue: <night_date> (plan for <next_day_date>)

Written: <YYYY-MM-DDTHH:MM:SS±HH:MM>
Mode: night | scheduled
Repo: <~-relative primary repo path>
Branch: <branch> | HEAD: <short-sha> | Upstream: <upstream or none>
Fingerprint: <state_fingerprint from gather.py>
Worktrees checked: <count> (<summary of dirty, locked, or conflicted siblings, or all clean>)
GitHub checked: ok | partial | error | unavailable (<reason>)

## Risk tonight

- <Evidence-backed risk (uncommitted no-upstream work, active merge/rebase, red default branch)>
  - Where: <~-relative worktree path> @ <branch>
  - Fix command (not run): `<exact command>`

## Priorities for <next_day_date> (max 3)

1. <Verb + object> [carried over from YYYY-MM-DD if applicable]
   - Where: <~-relative worktree path> @ <branch>
   - Why now: <one clause with file:line, commit SHA, PR/issue #, or CI run>
   - First move (<15m): <exact file, command, or PR comment to open>
   - Done when: <checkable finish condition>

2. <Verb + object>
   - Why now: <evidence>
   - First move (<15m): <concrete starting action>
   - Done when: <checkable finish condition>

## Dead ends and key context

- <Failed approach, settled decision, running server/watcher, or repo gate obligation>

## Parked

- <Short item left out of the top 3>

## Done on <night_date>

- <One-line completed item with commit SHA or PR #>

## Morning recheck cues

- Run `python3 -B -I <skill-dir>/scripts/gather.py --repo <repo-path> --since auto` and compare `Branch`, `HEAD`, and `Fingerprint` against this file.
- Recheck <PR # / CI run / open blocker> before starting Priority 1.
```

Rules when filling the template:

- Omit `## Risk tonight` or write `None.` when no active risk exists.
- Omit `- Where:` on a priority only when it belongs to the primary `Repo` checkout and `Branch` in the header.
- Omit `## Dead ends and key context` if there are none to carry forward.
- If nothing earns priority status, replace the numbered list with `Open day: no urgent carryover or blockers.`
- Strip em dashes and `<!--` from copied titles, write local paths `~`-relative, and never write API keys, tokens, `.env` secrets, authenticated URLs, or PII into `.dreams/`.
