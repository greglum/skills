### security-audit

**refine**, P1, confidence high. Local evidence: `skills/security-audit/SKILL.md:29`, `skills/security-audit/SKILL.md:55`, `skills/security-audit/references/sarif-ledger.md:20`, `skills/security-audit/scripts/sarif_review.py:1`.

**Fresh design.** Keep the audit outcome and make evidence intake a clear conditional module. Input is a bounded system, threat assumptions, existing model/reports and exact remediation authority. Output is a source-grounded trust map, coverage ledger, challenged findings and distinct local/merged/deployed states. Reuse the existing SARIF reader only for supported scanner artifacts, retaining original input and incomplete execution metadata. Keep scanners and target-specific exploit probes separate adapters, not an always-on global pipeline.

**Reason and distinct value.** The SARIF reader is real shipped machinery with source digest, record identity and explicit unsupported semantics. That deserves preservation and targeted growth; it is not a scanner or security certificate. Trail of Bits offers richer source-analysis workflows, while its parser use cases differ from this evidence-preserving ledger. A fresh design should simplify routing between threat-model updates, source hunting and report intake, while retaining common authority and refutation rules in one owner.

**Alternatives checked.** [Trail of Bits audit-context-building](https://github.com/trailofbits/skills/blob/470419e16f97e112d01fc32f4898aea1755015d9/plugins/audit-context-building/skills/audit-context-building/SKILL.md): Source-bound function assumptions and cross-function dossier before hunting. Entry contract inspected, no performed audit or verified workflow guarantees. [Trail of Bits SARIF parsing](https://github.com/trailofbits/skills/blob/470419e16f97e112d01fc32f4898aea1755015d9/plugins/static-analysis/skills/sarif-parsing/SKILL.md): Scanner-report routing, filtering/deduplication/conversion guidance. Broader transformation workflows; local reader intentionally preserves original candidate identities.

**Strongest counterargument.** Splitting intake into an independent skill could make discovery clearer for scanner-only work. Yet that output is already requestable through security-audit, and a split would add packaging and installation seams without measured selection failures.

**Preserve.** No live probes from source-audit authority; Uninspected guards retain needs-validation; Scanner outage is not clean evidence; Stable IDs and staged remediation status.

**Acceptance trial.** Ingest a failed scan with findings and a suppressed result; Confirm candidates are retained and completeness fails honestly; Challenge one source candidate with a guard outside its initial layer.

**Next step.** Use a scanner-only and a threat-model update case to test routing before changing the bundle.

**Pending-work boundary.** No relevant pending entrypoint change found.
