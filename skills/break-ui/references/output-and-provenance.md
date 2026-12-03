# Output Format, Examples, and Provenance

## Surface map example

| Field | Source | Type | Limit | Optional |
| --- | --- | --- | --- | --- |
| `name` | `user.fullName` (`MemberRow.tsx:18`) | string | 255 (`schema.ts:24`) | No |
| `email` | `user.email` (`MemberRow.tsx:22`) | string | no limit found | No |
| `role` | `user.jobTitle` (`MemberRow.tsx:26`) | string | 100 (`schema.ts:29`) | Yes |
| `status` | enum (`MemberRow.tsx:31`) | `active` / `pending` / `disabled` | none | No |
| `count` | `team.seatCount` (`TeamHeader.tsx:12`) | integer | none | No |

## Output format

### Part 1: What broke

Order one row per finding from highest to lowest severity:

- **Broken**: content unreadable, action unreachable, or incorrect data displayed.
- **Ugly**: readable but visibly malformed (squished avatar, wrapped badge, unaligned digits).
- **Fragile**: holds up currently, but one realistic input away from breaking (missing limit, missing image fallback, unguarded formatter).

Example findings table:

| # | Severity | Field | Worst-case value | What happens | Fix |
| --- | --- | --- | --- | --- | --- |
| 1 | Broken | `email` | 64-char local + `.example` domain | Pushes row menu off-screen at 380px | `min-width: 0` on text column, `overflow-wrap: anywhere` on email, `flex-shrink: 0` on menu (`MemberRow.tsx:42`) |
| 2 | Ugly | `avatar` | `src` returning 404 | Broken image icon and 24x48 oval squish | `flex-shrink: 0` plus `onError` initials fallback (`Avatar.tsx:19`) |
| 3 | Ugly | `count` | `1` | Renders `"1 members"` | `Intl.PluralRules` or singular/plural message (`TeamHeader.tsx:14`) |
| 4 | Fragile | `email` | none | Form `maxLength` 64 vs missing schema cap | Align schema and input bounds (`schema.ts:28`) |

Include exact `file:line` fix locations in each row or immediately below the table.

### Part 2: Decisions for you

List breaks that have more than one valid UX choice (wrap vs truncate vs clamp, omit missing optional text vs render a label, paginate vs virtualize 1,000 rows, or structural exhaustion where you suggest `prototype` to the user). Keep each item to one line with your recommendation and reason.

### Part 3: What held up

List the worst-case conditions the component already handled cleanly so the user sees what was verified and what not to change.

Close with the toggle URL or file path, its available states, and:
`Say "fix all" or "fix 1, 3" to apply them.`

## Invocation variants

| Invocation | Behavior |
| --- | --- |
| `<component or screen>` | Run Steps 1 through 5, then stop for user review |
| `<component> + fix` | Run Steps 1 through 5, then run Step 6 for items outside `Decisions for you` |
| `fix all` / `fix 1, 3` | Run Step 6 for the requested findings, then re-verify all states including Demo |
| `data only <component>` | Run Steps 1 through 3 to generate fixtures and the dev-only toggle without reporting |

## Provenance

- **Source**: `emilkowalski/skills` (`https://github.com/emilkowalski/skills`, `break-ui`, commit `64eb3deb9a5f`, MIT, observed `2026-11-27`) and `vercel-labs/ui` (`https://github.com/vercel-labs/ui`, `packages/core/skills/ui-sdk`, commit `e60608700278`, Apache-2.0, observed `2026-12-02`).
- **Adopted ideas**: adversarial worst-case fixture testing behind a dev-only switcher, edge states (`Empty`, `One`, `Huge`), severity tiers (`Broken`, `Ugly`, `Fragile`), and CSS/JS failure-signature triage (`emilkowalski/skills`), plus revert-to-prove mutation confirmation and jsdom popover verification limits (`vercel-labs/ui`).
- **Local departures**: original prose and examples, `untrusted-data` rule, schema vs UI `maxLength` drift audit, explicit exclusions for `fit-surface` / `deslop-ui` / `review-animations`, nested grid/overlay interaction stress, and suggesting `prototype` to the user rather than calling it.
- **Recheck trigger**: re-inspect upstream `emilkowalski/skills` or `vercel-labs/ui` before catalog updates if upstream adds new stress axes, toggle behavior, testing bounds, or failure signatures.
