# Workflow tools independent review

REVISE: two reproduced P2 boundary defects. Base `4fc370754e709518d3b2e32fe1395fa84d8642e4`.
All27 allowlisted file fingerprints remained unchanged during this review. No source edits,
commits, upstream execution, model calls or credentials were used.

## Findings

1. **P2: hard-linked originals pass the output-alias check.**
   `skills/extract-documents/scripts/check_manifest.py:122` compares resolved path names,
   which catches an identical path or symlink but not a second hard link to the same file.
   Reproduced with `source.txt` and `output.md` created using `os.link`: `samefile` is true,
   but a verified manifest returns `RECONCILED` with no errors. This contradicts the documented
   original/output separation and alias refusal. A later edit to that apparent output would
   also change the original. Compare filesystem identity against existing requested inputs
   rather than names alone. Extend the existing alias-preservation test with a real hard link;
   failed/unsupported missing inputs must remain valid accounting cases.

2. **P2: out-of-turn responses can falsely complete runtime evidence.**
   `skills/harden-skill/scripts/import_codex_receipt.py:63-66` counts any completed agent
   message globally without requiring an active turn. Both `[turn.started, turn.completed,
   item.completed(agent_message)]` and `[item.completed(agent_message), turn.started,
   turn.completed]` returned `run_status: completed`, no warnings and12 tokens in a real
   import probe. These sequences do not establish a response within the completed turn.
   Mark relevant out-of-turn events as broken/incomplete and retain the existing unknown
   aggregate-usage behavior for broken ordering. Add before/after ordering cases to the
   closest boundary test. Runtime completion must remain separate from import success and
   grading, as the current docs correctly state.

## Independent checks

PASS: extraction4 tests; harden49 tests; cleanup inventory5 real-Git tests; X recovery7 tests.
Each producer exited0. The inventory regression's configured-monitor control genuinely ran,
while the hardened inventory suppressed it and preserved index bytes. The fixed-host X helper
keeps public URL parsing, same-host HTTPS redirects, response size limits, provenance and
partial coverage explicit. Its code executes no returned widget or outbound content.

Read the new tools and their tests/references completely, the inventory implementation and
change, X helper and tests, workflow skill diffs and adjacent authority/evaluation contracts.
The two new helpers use only the standard library, preserve unknown evidence and avoid
rewriting original inputs or existing timing outputs. No new common runtime, provider,
account connection or automatic candidate application was introduced.

The extraction checker still does not establish text fidelity or locator truth; native
receipt import does not establish invocation, judging or control effectiveness. Those limits
are documented honestly. Full integration/release gates, native model execution, automatic
selection and blind skill/no-skill performance are outside this review. Remaining prose
changes have source/contract review, not measured behavioral-lift proof.
