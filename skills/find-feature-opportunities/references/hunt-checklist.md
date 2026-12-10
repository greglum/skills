# Hunt checklist

Load this during step 2 of the sweep. Adapt the searches to the stack you found. Every hit is a
lead, not a finding: open it and confirm in source before it enters the ledger.

## 1. Dormant data and dropped metrics

- Database: list columns, views, and functions in migrations or the schema. For each, grep the
  application for a reader. A column written but never selected is a lead.
- Timestamps and status fields (`*_at`, `status`, `score`, `count`, `duration`) that are stored
  and never grouped, filtered, or trended.
- API: response fields the client type or UI never reads; computed fields on the server with no
  consumer.
- Audit, event, or history tables with writers but no screen.

## 2. Half-way and siloed workflows

- Export-only loops: a CSV or PDF export with no matching import, share link, or saved view.
- Read-only discovery screens that cannot act on what they list (no bulk action, no link to the
  next step).
- Entities that relate in the schema (foreign keys, join tables) but have no cross-entity view.
- Manual jobs: scripts, admin buttons, or runbooks that a scheduler or background worker could run.
- Search or filter state that cannot be saved, shared, or subscribed to.

## 3. Visualization and trend blind spots

- Read `package.json` or the lockfile for chart libraries. List the chart types used in
  production code, then the types the library offers that nothing uses.
- Views that show only a point-in-time total where snapshots or events already exist for a
  history, burnup, burndown, or waterfall.
- Numeric forms or settings with no preview of their effect (what-if, dry run, diff).

## 4. Unsurfaced backend and AI or MCP capabilities

- Routes, handlers, endpoints, and background jobs: map each to a UI caller. Zero callers is a lead.
- AI tool, MCP, or function catalogs: compare registered tools to the backend operations a user
  can already perform. Missing read tools are the cheapest wins.
- Feature flags, policy tables, and kill switches whose names or defaults disagree with what the
  code enforces.
- Platform features the stack offers and the repository never calls (queues, notifications,
  full-text search, row-level security, realtime).

## 5. Role and permission asymmetries

- List the roles from the auth model. For each, list the screens and actions it can reach.
  Roles with almost none are lead candidates.
- Actions gated to admins that need no admin judgment (approvals with a clear rule, read-only
  reports).
- Missing in-app alerts, digests, or notification preferences for events the system already
  records.

## Evidence rules

- Cite `file:line` for the gap and for each asset you plan to reuse.
- Check `git log -S<symbol>` or the changelog before you call something unused: it may be
  retired on purpose or arriving in a recent commit.
- Do not count tests, fixtures, or generated code as consumers.
