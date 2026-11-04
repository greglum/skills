# deslop

Decision: **keep**. Priority P2; confidence high.

**Current owner and value.** The bundle ships a regex scanner and optional Vale wrapper, plus surface-sensitive preservation procedure. It does not implement semantic equivalence checking. Optional humanizer/no-ai-slop helpers are explicitly unavailable rather than silently claimed as passed. Local evidence: `skills/deslop/SKILL.md:12`; `skills/deslop/SKILL.md:33`; `skills/deslop/scripts/tells.sh:1`.

**Alternatives.** [Humanizer3.1](https://github.com/blader/humanizer/blob/0ef9fe5bc3572734fd3ae6c448fe00a30cd5dcf0/SKILL.md) (blader): Writer-relative rewriting with stronger structural tells, file mode and embedded mode. Static source inspection only; no local runtime or comparative quality trial. [Impeccable clarify routing](https://github.com/pbakaus/impeccable/blob/5af4319c4e7a7ee3e5e2b9fe899bcfb21c6190cb/.claude/skills/impeccable/SKILL.md) (pbakaus): UX-copy specialization inside the broader UI router. Only router behavior, not the full clarify reference, was inspected. Static source inspection only; no local runtime or comparative quality trial.

**Built today.** Keep a prose-preservation owner whose input is the requested text surface, writer sample and protected spans, and whose output is a small factual rewrite or read-only findings. Treat scanners as leads with explicit dispositions. Load UI string preservation only for code-embedded copy. A checklist and known files are sufficient; no universal AI-text detector is needed.

**Why and what could change the decision.** The main incremental value is preservation of commands, anchors, placeholders and facts during cleanup. A stronger prose model or current Humanizer may already write more naturally, but that does not replace a repository-safe edit boundary. The current fallback and reporting avoid making optional helpers a portability failure. The scanner treats punctuation and stock phrases as strong signals and can encourage mechanical rewrites. It could be reduced to a wrapper around a maintained humanizer if a control trial preserves all protected content equally well.

**Preserve and test.** Writer examples outrank generic tells; Audit is read-only; Facts, links, placeholders and code survive; No helper installation or fabricated evaluations. Acceptance: Use quoted technical text, i18n placeholders and required anchors; Judge meaning/voice preservation independently; Keep justified scanner hits rather than optimize a tell count.

**Next move.** Keep; test false positives and semantic preservation before changing its scope or replacing helper guidance. No relevant pending refinement established.

[Source ledger and coverage](../creative.md#primary-source-ledger).
