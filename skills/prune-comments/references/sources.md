# Comment review provenance

Original local procedure informed by Lauren Tan's pstack at
`c86f349b102feb91f1966f8a6a60882a4e601b50`, observed October 13, 2026:

- [No Comments entrypoint](https://github.com/cursor/plugins/blob/c86f349b102feb91f1966f8a6a60882a4e601b50/pstack/skills/no-comments/SKILL.md)
- [Comment Sicko worker](https://github.com/cursor/plugins/blob/c86f349b102feb91f1966f8a6a60882a4e601b50/pstack/agents/comment-sicko.md)
- [MIT license, Lauren Tan](https://github.com/cursor/plugins/blob/c86f349b102feb91f1966f8a6a60882a4e601b50/pstack/LICENSE)

Adopted idea: verify comment claims against behavior and investigate workarounds at
their responsible owner. Local departures: default to audit, retain unresolved
constraints, protect tool-consumed comments, and keep behavior fixes separate.
No upstream prose, agent, or implementation is bundled. Recheck when source revisions,
comment tooling, or the destination repository's preservation rules change.

Structural validation does not prove safe cleanup across every language. Use the
destination language's tools and existing gates for each requested edit.
