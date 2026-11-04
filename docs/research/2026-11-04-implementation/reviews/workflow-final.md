# Workflow tools focused re-review

APPROVE. Both reproduced P2 defects are corrected. Base `4fc370754e709518d3b2e32fe1395fa84d8642e4`; corrections are the six-file delta recorded in the parent correction receipt. All27 workflow-scope fingerprints match the original21 unchanged files plus these six after-hashes, before and after independent checks.

## Corrected boundaries

- Extraction reconciliation now collects filesystem identities for every requested original, then rejects matching output device/inode identities as well as path aliases. Independent real-hardlink probes refused both an output linked to its own source and an output linked to a different requested source. Explicit failed/missing-source accounting remains supported by the affected suite. The checker stays read-only and does not claim content fidelity.
- Receipt import now marks an agent-message completion outside an active turn as broken ordering. Both original early/late response repros return incomplete, no response proof, null aggregate metrics and a warning. A correctly ordered control still returns completed and12 total tokens from10 input plus2 output, without adding8 cached input again. Runtime status and import success remain separate from evaluation acceptance.

## Independent validation

PASS: extraction suite4 tests, harden suite49 tests; each producer exited0. PASS: two real-hardlink probes, both out-of-turn message variants, valid-order/cached-token control, and all27 source fingerprint comparisons. The unchanged inventory5 and X recovery7 suites passed in the preceding review and were not needlessly rerun.

No further source, contract or documentation issue found in the corrected scope. Full integrated/release checks remain parent-owned. No native model execution, installed selection, full document fidelity or blind skill/control benefit is established. No source edits, commits, provider calls or upstream execution were performed.

## Exact corrected file identities

| Path | SHA-256 |
| --- | --- |
| `skills/extract-documents/references/manifest-check.md` | `8ab19f8f2618b4408bef24c836fb2b13ad1be9d8c8a5a83d662f97ec2efa0428` |
| `skills/extract-documents/scripts/check_manifest.py` | `e442ca1cad04f13babb9701032dc3f91149ea683cf6695b09db0636e7bcf8cd2` |
| `skills/extract-documents/scripts/test_check_manifest.py` | `ccf66fcc5add1170f2aa102c7fa2882961ade27ccb81b25471c8438ccc6c310d` |
| `skills/harden-skill/references/native-receipts.md` | `18fceb098ae56513fa0532bd442ef3b48257513bcd0f58dffdc93c2053bd4735` |
| `skills/harden-skill/scripts/import_codex_receipt.py` | `f72b829be08990980a575d0d9df33ab987a005e8832a669ee3abd2c47923b9bb` |
| `skills/harden-skill/scripts/test_import_codex_receipt.py` | `ff4f83f1afa65cc69da8d2ed04b3dd95f161f7bc2e7c9c5c9df607f3be615638` |
