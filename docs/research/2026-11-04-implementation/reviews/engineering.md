# Engineering and gate integration review

APPROVE WITH ONE NONBLOCKING NIT.

Reviewed base `4fc370754e709518d3b2e32fe1395fa84d8642e4` against the current integration content for the16 engineering allowlisted paths plus scripts/check.py, scripts/test_check.py, scripts/verify.sh and docs/verification.md. Historical research and the other implementation lanes were excluded. All20 content fingerprints remained unchanged during this review.

## Finding

- P3, skills/app-verifier/references/record-shape.md:78: “Re-run its documented setup and one feature” is unconditional, while the existing maintenance path checks source drift and reruns changed/new entries. An already-proven unchanged native recipe could therefore repeat expensive setup merely because it is native. Consider: “When execution is unverified or its evidence is invalidated, run the needed setup and one feature under this task's authority.” Keep the existing explicit cold-run proof for a newly written record. This is a proportionality clarification, not a correctness or delivery blocker.

## Correctness and preservation

The scorer adds one concrete task/harness profile without changing the default product profile, eight-dimension inventory, criterion identity, immutable plan/scope hashes, evidence-file hashing, unknown denominators, critical blockers or score arithmetic. Unknown/mixed profiles fail at the input boundary. The new tests protect meaningful inventory and uncertainty contracts rather than duplicating a score formula. No generic configurable scoring framework or new dependency was introduced.

The metadata gate reuses the inspector's existing recognized fields and enforces the authoring guide's model/effort preservation rule. Compatible optional metadata remains accepted. Its test covers both refusal and valid metadata. Conditional maintainer-suite discovery adds the private snapshot-preservation tests and leaves public archives using the same portable verification entrypoint.

Native verification reuse stays within the existing record, preserves fixture and process ownership, and does not authorize generator commits or dependency installation. The integration boundary ledger distinguishes declaration, supplied capture and runtime proof. Structural-query guidance retains the known seed and checks safe lookalikes instead of adopting broad sanitizer names or template confidence. Trail of Bits' pinned root license header is CC BY-SA4.0; the change is original procedural guidance, with no copied template/code. Other changes preserve explicit action scope, partial evidence and current invocation/naming contracts.

The scanner-only security route remains bounded to supplied reports/affected source and does not claim whole-system coverage. The Decision Budget change correctly leaves routine implementation choices to repository rules while preserving material product/contract/authority decisions. No test deletion, provider change, service setup, new backend, launcher or scheduler was found.

## Independent checks

PASS: scorer suite12 tests; root checker suite11 tests; public-sync preservation suite4 tests. Reviewed changed code, relevant surrounding scorer arithmetic/input validation, the authoring guide and global coding standards. Existing formatting/portability enforcement was not repeated as manual findings.

NOT RUN: full integrated suite, native app/recipe execution, automatic skill selection, blinded task benefit, publication or installation. Parent owns those applicable final gates. This approval concerns the20 reviewed contents, not later changes to them or unrelated lanes.

Parent resolution: adopted the P3 correction. New records still need cold proof; refreshes reuse valid evidence and rerun only unverified/invalidated steps.
