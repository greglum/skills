# Fixes for extract-documents

Mean 9.16, scored at 2ee9068. Back to the [index](../fixes.md).

- **trigger_precision** 8.5: Rewrite the description to name common formats and intents ('convert PDFs, DOCX, PPTX or XLSX to Markdown or text') and add 'or reconcile an existing extraction manifest against the requested inputs', staying within 360 characters.
- **boundary_clarity** 8: Add to the description: 'For audience or competitor research from posts use social-research; for improving skills from sources use skill-research.' Optionally add a matching 'for document conversion use extract-documents' clause to social-research.
- **unique_value** 9: Add a short reference with known per-format failure modes (PDF reading order and scanned pages, spreadsheet formula and displayed values, slide notes and images) and how to detect each, loaded at step 3.
- **token_economy** 9: State each disclaimer once, in SKILL.md, and delete the copies in the references. Drop SKILL.md:31 and keep the stop rule at step 4.
- **procedural_clarity** 8: In step 4, say: 'When no project format exists, use the field set in references/manifest-check.md.' State whether sampled coverage can support 'verified' or requires 'partial'.
- **completion_verification** 9: Make the checker the required finish check for local bundles, with exit 0 as the finish condition. Specify the report: counts by status, sources needing another pass with reasons, verification coverage, and whether the checker ran and with what result.
- **failure_handling** 9: Add one line per checker exit: fix and rerun on 1, report as unreconciled on 2. Add 'If OCR or a provider is not authorized, mark the source partial with the unread text in known_loss and ask the user.'
- **evaluation_readiness** 8: Add an evals file with 3 to 5 trigger and non-trigger queries, including the social-research and skill-research confusables. Add one small mixed fixture with named assertions: scanned page reported as partial or unread, formula versus displayed value stated, no invented page locators.
- **writing_clarity** 9: Replace 'bind' with 'record' or 'confirm and record'. Rewrite line 17-18 as 'If copying originals breaks storage rules, record a path or URI to each instead.'
