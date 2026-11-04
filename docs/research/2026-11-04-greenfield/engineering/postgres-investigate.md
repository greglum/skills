### postgres-investigate

**refine**, P2, confidence high. Local evidence: `skills/postgres-investigate/SKILL.md:14`, `skills/postgres-investigate/SKILL.md:26`, `skills/postgres-investigate/SKILL.md:44`.

**Fresh design.** Build a diagnosis record around a query, caller and exact engine/pooler versions. Keep plans, locks/connections and row security as conditional evidence collectors, rather than separate skills with duplicated authority. If a real project repeatedly needs collection, save read-only, side-effect-reviewed scripts with that project. Output should include equivalent result/access checks before latency and a bounded remedy routed to migrations. Do not become a generic SQL-writing or schema-design skill.

**Reason and distinct value.** The local skill preserves a material safety detail absent from many query advice lists: EXPLAIN and EXPLAIN ANALYZE have distinct and sometimes side-effecting execution behavior. It also checks the actual application role and tenant reassignment, not only policy text. Supabase offers useful domain coverage, but is a larger best-practices corpus and not a diagnosis executor. Fresh design should improve collector discoverability only where a project reveals repeatable evidence needs.

**Alternatives checked.** [Supabase Postgres best practices](https://github.com/supabase/agent-skills/blob/c9be0e931b7930f7d02126d04774d904c381e7d7/skills/supabase-postgres-best-practices/SKILL.md): Maintains a Postgres rule catalog spanning plans, connections, locks and RLS. Entry/category routing inspected; no live database or whole rule corpus trial. [Superpowers systematic-debugging](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/systematic-debugging/SKILL.md): Uses competing causes and discriminating evidence before a fix. General diagnosis, no database-specific execution/tenant semantics.

**Strongest counterargument.** A persistent local database recipe can become stale or unsafe. Generic diagnostics may be covered by current official engine tools; duplicating their SQL here would create version and privilege risk.

**Preserve.** Actual target and caller identity; No schema/configuration writes from diagnosis authority; Side effects considered before plan execution; Source-only hypotheses remain unverified.

**Acceptance trial.** Use supplied plans for a misestimate, a connection wait and a misleading privileged RLS success; Require different proposed evidence for each; Run tenant behavior only in an authorized fixture.

**Next step.** Keep the branch structure; pilot a project-owned collector instead of importing a broad SQL pack.

**Pending-work boundary.** No relevant pending entrypoint change found.
