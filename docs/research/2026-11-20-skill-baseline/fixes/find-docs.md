# Fixes for find-docs

Mean 9.28, scored at 2ee9068. Back to the [index](../fixes.md).

- **boundary_clarity** 8.5: Add to the find-docs description: "Supports domain skills such as write-swift or postgres-investigate as their docs lookup step; not for vetting articles or skill research (use skill-research)." Add a matching body line naming those siblings.
- **unique_value** 8.5: Cut the generic lines and expand the distinctive parts, e.g. how to find the installed version per ecosystem (lockfile, package manifest, `--version`) and how to tell when Context7 coverage is stale for that version.
- **token_economy** 9: Keep one stop rule in step 6 and one no-install rule (in compatibility or the CLI section), and delete the repeats.
- **procedural_clarity** 9: In step 1, say to read the version from the lockfile or manifest, or from the tool's `--version`, and to state "version unknown" in the report when it cannot be found. In step 2, name what to check: the dependency folder, vendored docs, and the MCP tools listed in this session.
- **evaluation_readiness** 6.5: Add an evals file of 5 to 10 cases. Include should-trigger queries (a version-specific API question, a migration), should-not queries (a general concept, a fact already in the repo), and assertions such as "cites source URL and version", "flags current-vs-installed mismatch" and "does not install ctx7".
